"""
Builds the small extra summary tables used by app.py (blueprint stages 2-6).
Run once, after the notebook export:

    python scripts/prepare_extra_data.py path/to/dataset_bersih.xlsx

Needs: pandas, numpy, scipy, scikit-learn, openpyxl (analysis only; NOT needed by the dashboard).
The dashboard itself only reads the CSV files in data/, so no model is trained at runtime.
"""
import sys, itertools
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

SRC = sys.argv[1] if len(sys.argv) > 1 else "dataset_bersih.xlsx"
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)
df = pd.read_excel(SRC, sheet_name="transaksi_bersih")
df["origin"] = np.where(df.asal_wisatawan.eq("Domestik"), "Domestic", "International")
df["city"] = df.AttractionCity
N = len(df)

# ---------------------------------------------------------------- Stage 2: descriptive
(df.Rating.value_counts().sort_index().rename_axis("rating").reset_index(name="count")
   .assign(pct=lambda x: x["count"] / N)).to_csv(OUT / "rating_dist.csv", index=False)
df.groupby(["VisitYear", "city"]).size().rename("count").reset_index().to_csv(OUT / "year_city.csv", index=False)
df.groupby(["VisitMonth", "city"]).size().rename("count").reset_index().to_csv(OUT / "month_city.csv", index=False)
df.groupby(["city", "VisitMode"]).size().rename("count").reset_index().to_csv(OUT / "mode_city.csv", index=False)
df.groupby(["city", "AttractionType"]).size().rename("count").reset_index().to_csv(OUT / "type_city.csv", index=False)
(df.groupby("UserCountry").agg(count=("Rating", "size"), avg_rating=("Rating", "mean"), continent=("UserContenent", "first"))
   .reset_index().sort_values("count", ascending=False)).to_csv(OUT / "country.csv", index=False)
df.groupby(["city", "origin"]).size().rename("count").reset_index().to_csv(OUT / "origin_city.csv", index=False)
(df.groupby(["AttractionId", "Attraction", "VisitMonth"]).size().rename("count").reset_index()
   ).to_csv(OUT / "attraction_month.csv", index=False)
(df.groupby(["AttractionId", "origin"]).agg(count=("Rating", "size"), avg_rating=("Rating", "mean")).reset_index()
   ).to_csv(OUT / "attraction_origin.csv", index=False)
(df.groupby(["AttractionType", "VisitMode"]).agg(count=("Rating", "size"), pct5=("puas", "mean")).reset_index()
   ).to_csv(OUT / "type_mode_satisfaction.csv", index=False)

# ---------------------------------------------------------------- Stage 3: hypothesis tests
def eps2(H, n, k): return max(0.0, (H - k + 1) / (n - k))

def dunn(data, val, grp):
    d = data[[val, grp]].dropna().copy()
    d["rk"] = stats.rankdata(d[val])
    n = len(d)
    t = d[val].value_counts().values
    tie = 1 - (t ** 3 - t).sum() / (n ** 3 - n)
    g = d.groupby(grp).rk.agg(["mean", "size"])
    rows = []
    m = len(g) * (len(g) - 1) / 2
    for a, b in itertools.combinations(g.index, 2):
        se = np.sqrt(n * (n + 1) / 12 * tie * (1 / g.loc[a, "size"] + 1 / g.loc[b, "size"]))
        z = (g.loc[a, "mean"] - g.loc[b, "mean"]) / se
        p = min(1.0, 2 * stats.norm.sf(abs(z)) * m)
        rows.append({"group_a": a, "group_b": b, "z": z, "p_bonferroni": p})
    return pd.DataFrame(rows)

tests = []
for name, col in [("RQ2 Rating by city", "city"), ("RQ3 Rating by visit mode", "VisitMode")]:
    arrs = [g.Rating.values for _, g in df.groupby(col)]
    kw = stats.kruskal(*arrs)
    tests.append({"test": name, "method": "Kruskal-Wallis", "statistic": kw.statistic, "p_value": kw.pvalue,
                  "effect_size_name": "epsilon-squared", "effect_size": eps2(kw.statistic, N, len(arrs))})
    d = dunn(df, "Rating", col); d["test"] = name
    d.to_csv(OUT / f"dunn_{col}.csv", index=False)
dom = df.loc[df.origin.eq("Domestic"), "Rating"]; intl = df.loc[df.origin.eq("International"), "Rating"]
mw = stats.mannwhitneyu(dom, intl, alternative="two-sided")
z = stats.norm.isf(max(mw.pvalue, 1e-300) / 2)
tests.append({"test": "RQ4 Rating: domestic vs international", "method": "Mann-Whitney U", "statistic": mw.statistic,
              "p_value": mw.pvalue, "effect_size_name": "r = Z/sqrt(N)", "effect_size": z / np.sqrt(len(dom) + len(intl))})

def chi(rowc, colc, tag, name):
    tab = pd.crosstab(df[rowc], df[colc])
    c2, p, dof, exp = stats.chi2_contingency(tab)
    v = np.sqrt(c2 / (tab.values.sum() * (min(tab.shape) - 1)))
    res = ((tab - exp) / np.sqrt(exp)).stack().rename("residual").reset_index()
    res.columns = ["row", "col", "residual"]
    res.to_csv(OUT / f"residual_{tag}.csv", index=False)
    tests.append({"test": name, "method": "Chi-square", "statistic": c2, "p_value": p,
                  "effect_size_name": "Cramer's V", "effect_size": v})
    return tab

tab = chi("VisitMode", "AttractionType", "mode_type", "RQ5a Visit mode x attraction type")
chi("VisitMode", "city", "mode_city", "RQ5b Visit mode x destination city")
pd.DataFrame(tests).to_csv(OUT / "hypothesis_tests.csv", index=False)

# Correspondence analysis (mode x type), plain SVD
P = tab.values / tab.values.sum()
r, c = P.sum(1), P.sum(0)
S = np.diag(r ** -.5) @ (P - np.outer(r, c)) @ np.diag(c ** -.5)
U, sv, Vt = np.linalg.svd(S, full_matrices=False)
rowc = np.diag(r ** -.5) @ U[:, :2] * sv[:2]
colc = np.diag(c ** -.5) @ Vt.T[:, :2] * sv[:2]
inertia = sv ** 2 / (sv ** 2).sum()
ca = pd.concat([
    pd.DataFrame({"label": tab.index, "kind": "Visit mode", "dim1": rowc[:, 0], "dim2": rowc[:, 1], "mass": r}),
    pd.DataFrame({"label": tab.columns, "kind": "Attraction type", "dim1": colc[:, 0], "dim2": colc[:, 1], "mass": c})])
ca["inertia_dim1"], ca["inertia_dim2"] = inertia[0], inertia[1]
ca.to_csv(OUT / "correspondence.csv", index=False)

# ---------------------------------------------------------------- Stage 4a: logistic regression (rating 5 vs rest)
def irls_logit(X, y, iters=50):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        eta = X @ b; mu = 1 / (1 + np.exp(-eta)); w = mu * (1 - mu)
        H = X.T @ (X * w[:, None]) + 1e-6 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (y - mu))
        b += step
        if np.abs(step).max() < 1e-8: break
    cov = np.linalg.inv(H)
    return b, np.sqrt(np.diag(cov))

big_types = df.AttractionType.value_counts()
big_types = big_types[big_types >= 500].index
d = df.copy()
d["type_grp"] = np.where(d.AttractionType.isin(big_types), d.AttractionType, "Other types")
d["holiday"] = np.where(d.musim_libur.eq(1), "Holiday months", "Regular months")
spec = [("VisitMode", "Business", "Visit mode"), ("origin", "Domestic", "Origin"),
        ("type_grp", "Beaches", "Attraction type"), ("city", "Bali", "Destination city"),
        ("holiday", "Regular months", "Season")]
cols, meta = [], []
for col, ref, grp in spec:
    for lv in sorted(d[col].unique()):
        if lv == ref: continue
        cols.append((d[col] == lv).astype(float).rename(lv)); meta.append((grp, lv, ref))
X = np.column_stack([np.ones(len(d))] + [c.values for c in cols])
b, se = irls_logit(X, d.puas.values.astype(float))
orr = pd.DataFrame(meta, columns=["group", "level", "reference"])
orr["odds_ratio"] = np.exp(b[1:]); orr["ci_low"] = np.exp(b[1:] - 1.96 * se[1:]); orr["ci_high"] = np.exp(b[1:] + 1.96 * se[1:])
orr["p_value"] = 2 * stats.norm.sf(np.abs(b[1:] / se[1:]))
orr.to_csv(OUT / "odds_ratios.csv", index=False)

# ---------------------------------------------------------------- Stage 4b: Poisson IRR by calendar month
def poisson_irr(sub, formula_cols):
    X = sub[formula_cols].values.astype(float); y = sub["count"].values.astype(float)
    b = np.zeros(X.shape[1]); b[0] = np.log(y.mean() + 1e-9)
    for _ in range(100):
        mu = np.exp(X @ b); W = mu
        H = X.T @ (X * W[:, None]) + 1e-8 * np.eye(X.shape[1])
        step = np.linalg.solve(H, X.T @ (y - mu)); b += step
        if np.abs(step).max() < 1e-9: break
    mu = np.exp(X @ b)
    disp = ((y - mu) ** 2 / mu).sum() / (len(y) - X.shape[1])
    cov = np.linalg.inv(X.T @ (X * mu[:, None])) * max(disp, 1)
    return b, np.sqrt(np.diag(cov)), disp

attr = df.groupby(["AttractionId", "city", "AttractionType"]).size().reset_index()[["AttractionId", "city", "AttractionType"]]
grid = attr.merge(pd.DataFrame({"VisitMonth": range(1, 13)}), how="cross")
cnt = df.groupby(["AttractionId", "VisitMonth"]).size().rename("count").reset_index()
grid = grid.merge(cnt, on=["AttractionId", "VisitMonth"], how="left").fillna({"count": 0})
irr_rows = []
for scope in ["All cities", "Bali", "Malang", "Yogyakarta"]:
    g = grid if scope == "All cities" else grid[grid.city.eq(scope)]
    g = g.copy()
    mon = pd.get_dummies(g.VisitMonth, prefix="m", drop_first=True, dtype=float)
    ctrl = pd.get_dummies(g.AttractionId, prefix="a", drop_first=True, dtype=float)   # attraction fixed effects
    G = pd.concat([pd.Series(1.0, index=g.index, name="const"), mon, ctrl], axis=1)
    b, s, disp = poisson_irr(pd.concat([G, g["count"]], axis=1), list(G.columns))
    irr_rows.append({"scope": scope, "month": 1, "irr": 1.0, "ci_low": 1.0, "ci_high": 1.0, "p_value": np.nan, "dispersion": disp})
    for i, name in enumerate(G.columns):
        if name.startswith("m_"):
            mth = int(name.split("_")[1])
            irr_rows.append({"scope": scope, "month": mth, "irr": np.exp(b[i]), "ci_low": np.exp(b[i] - 1.96 * s[i]),
                             "ci_high": np.exp(b[i] + 1.96 * s[i]), "p_value": 2 * stats.norm.sf(abs(b[i] / s[i])), "dispersion": disp})
pd.DataFrame(irr_rows).sort_values(["scope", "month"]).to_csv(OUT / "irr_month.csv", index=False)

# ---------------------------------------------------------------- Stage 6C: satisfaction probability lookup
feat = lambda x: pd.get_dummies(x[["VisitMode", "origin", "AttractionId", "VisitMonth"]].astype(str), dtype=float)
Xf = feat(df)
Xtr, Xte, ytr, yte = train_test_split(Xf, df.puas, test_size=.2, random_state=42, stratify=df.puas)
clf = LogisticRegression(max_iter=3000, C=1.0).fit(Xtr, ytr)
auc = roc_auc_score(yte, clf.predict_proba(Xte)[:, 1])
clf = LogisticRegression(max_iter=3000, C=1.0).fit(Xf, df.puas)
meta_a = df.groupby("AttractionId").agg(Attraction=("Attraction", "first")).reset_index()
combo = (meta_a.merge(pd.DataFrame({"VisitMode": sorted(df.VisitMode.unique())}), how="cross")
               .merge(pd.DataFrame({"origin": ["Domestic", "International"]}), how="cross")
               .merge(pd.DataFrame({"VisitMonth": range(1, 13)}), how="cross"))
Xc = feat(combo).reindex(columns=Xf.columns, fill_value=0.0)
combo["p_satisfied"] = clf.predict_proba(Xc)[:, 1]
combo[["AttractionId", "VisitMode", "origin", "VisitMonth", "p_satisfied"]].round(4).to_csv(OUT / "pred_satisfaction.csv", index=False)
pd.DataFrame({"metric": ["holdout ROC-AUC", "n_train"], "value": [auc, len(Xtr)]}).to_csv(OUT / "pred_satisfaction_meta.csv", index=False)

# ---------------------------------------------------------------- Stage 6D: association rules (pairs)
bask = df.groupby("UserId").Attraction.apply(lambda s: sorted(set(s)))
bask = bask[bask.apply(len) >= 2]
nb = len(bask)
single = pd.Series(list(itertools.chain.from_iterable(bask))).value_counts()
pair = pd.Series(list(itertools.chain.from_iterable(itertools.combinations(b_, 2) for b_ in bask))).value_counts()
rows = []
for (a, c_), n_ab in pair.items():
    if n_ab < 20: continue
    for x, y in [(a, c_), (c_, a)]:
        conf = n_ab / single[x]; lift = conf / (single[y] / nb)
        rows.append({"if_visited": x, "then_also": y, "support": n_ab / nb, "confidence": conf, "lift": lift, "n_users": n_ab})
rules = pd.DataFrame(rows)
rules = rules[rules.lift > 1].sort_values(["if_visited", "lift"], ascending=[True, False])
rules.to_csv(OUT / "association_rules.csv", index=False)
print("done | baskets:", nb, "| rules:", len(rules), "| AUC:", round(auc, 3))

# ---------------------------------------------------------------- extra: rating distribution per group (Stage 2 boxplot substitute)
parts = []
for gb, col in [("City", "city"), ("Visit mode", "VisitMode"), ("Origin", "origin")]:
    t = df.groupby([col, "Rating"]).size().rename("count").reset_index().rename(columns={col: "group"})
    t["pct_within"] = t["count"] / t.groupby("group")["count"].transform("sum")
    t.insert(0, "group_by", gb)
    parts.append(t)
pd.concat(parts).to_csv(OUT / "rating_group_dist.csv", index=False)

"""
Jelajah Yuk! - Tourism Dashboard (Bali, Malang, Yogyakarta)
Two roles: Attraction Owner / Manager  and  Visitor.
All numbers come from pre-computed CSV files in ./data (no model is trained at runtime).
"""
import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Jelajah Yuk!", page_icon="🌴", layout="wide")
DATA = Path(__file__).resolve().parent / "data"

# ----------------------------------------------------------------------------------------
# Theme
# ----------------------------------------------------------------------------------------
TEAL, SKY, CORAL, SUN, LAV, MINT, PINK = "#5FC4BD", "#8FD3F4", "#FF9E8A", "#FFD86B", "#C9B8F0", "#A8E6CF", "#FFB7D5"
INK, MUTED = "#27424B", "#6C8790"
COLORWAY = [TEAL, CORAL, SKY, SUN, LAV, MINT, PINK]
CITY_COLORS = {"Bali": TEAL, "Yogyakarta": CORAL, "Malang": SKY}
MODE_LABEL = {"Solo": "🧍 Solo", "Couples": "💑 Couples", "Family": "👨‍👩‍👧 Family",
              "Friends": "🧑‍🤝‍🧑 Friends", "Business": "💼 Business"}
TYPE_EMOJI = {"Beaches": "🏖️", "Water Parks": "💦", "Religious Sites": "🛕", "Volcanos": "🌋", "Waterfalls": "🏞️",
              "Nature & Wildlife Areas": "🌿", "Points of Interest & Landmarks": "📍", "Flea & Street Markets": "🛍️",
              "History Museums": "🏛️", "Historic Sites": "🏰", "Ancient Ruins": "🗿", "National Parks": "🌲",
              "Ballets": "🎭", "Caverns & Caves": "🦇", "Neighborhoods": "🏘️", "Speciality Museums": "🖼️", "Spas": "💆"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
MON3 = [m[:3] for m in MONTHS]


def inject_css(page: str):
    bg = {"home": "#FFF9F0",
          "owner": "linear-gradient(180deg,#F1FAF8 0%,#FFF9F0 100%)",
          "visitor": "linear-gradient(180deg,#DDF3FF 0%,#FFF4DC 48%,#FFE3DA 100%)"}[page]
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
html, body, [class*="css"] {{font-family:'Nunito',sans-serif}}
.stApp {{background:{bg};color:{INK}}}
.block-container {{padding-top:1.4rem;max-width:1300px}}
h1,h2,h3,h4 {{color:{INK};font-weight:900}}
.hero {{background:linear-gradient(115deg,#D9F4F0,#E6F3FF 55%,#FFF0D2);border:1px solid #E1EEE8;border-radius:28px;
        padding:26px 32px;margin-bottom:18px;position:relative;overflow:hidden}}
.hero h1 {{font-size:2.7rem;margin:0 0 4px}}
.hero p {{color:#476870;margin:0;font-size:1.05rem}}
.hero .tag {{font-weight:900;letter-spacing:2px;color:#4A9A94;font-size:.8rem}}
.hero .deco {{position:absolute;right:26px;top:14px;font-size:2.2rem;opacity:.9}}
.vhero {{background:linear-gradient(120deg,#8FD3F4 0%,#FFD86B 55%,#FF9E8A 100%);border-radius:30px;padding:26px 32px;
         margin-bottom:18px;color:#fff;position:relative;overflow:hidden;box-shadow:0 10px 26px #ff9e8a33}}
.vhero h1 {{color:#fff;font-size:2.6rem;margin:0;text-shadow:0 2px 0 #00000014}}
.vhero p {{color:#fffffff2;margin:4px 0 0;font-size:1.08rem;font-weight:700}}
.vhero .deco {{position:absolute;right:22px;top:10px;font-size:2.4rem}}
.role-card {{background:#fff;border:1px solid #E6EFEB;border-radius:24px;padding:22px;min-height:165px;
             box-shadow:0 6px 20px #27424b10}}
.role-card.v {{background:linear-gradient(135deg,#fff 0%,#FFF3D6 100%)}}
.role-card.o {{background:linear-gradient(135deg,#fff 0%,#DDF4F1 100%)}}
.soft-card {{background:#fff;border:1px solid #E8EFEB;border-radius:18px;padding:16px 18px}}
.howto {{background:#FFF6DA;border-left:6px solid {SUN};border-radius:12px;padding:10px 16px;margin:6px 0 14px;color:#5B4A12;font-size:.95rem}}
.vcard {{background:#fff;border-radius:24px;overflow:hidden;box-shadow:0 8px 22px #27424b14;margin-bottom:6px;border:2px solid #fff}}
.vcard .top {{padding:14px 18px;color:#fff;font-weight:900;font-size:1.12rem}}
.vcard .body {{padding:12px 18px 16px}}
.chip {{display:inline-block;background:#EEF8F7;color:#2F6F6A;border-radius:99px;padding:3px 11px;margin:2px 4px 2px 0;font-size:.82rem;font-weight:800}}
.chip.warm {{background:#FFEDE7;color:#B4553F}} .chip.sun {{background:#FFF3C9;color:#8A6B00}} .chip.lav {{background:#EFE9FB;color:#5B46A0}}
.bar {{height:12px;background:#EEF3F2;border-radius:99px;overflow:hidden;margin:6px 0 2px}}
.bar > div {{height:100%;border-radius:99px;background:linear-gradient(90deg,{TEAL},{SUN},{CORAL})}}
.big {{font-size:1.9rem;font-weight:900;line-height:1}}
.prio {{display:inline-block;border-radius:8px;padding:2px 9px;font-size:.75rem;font-weight:900;color:#fff;margin-right:8px}}
div[data-testid="stMetric"] {{background:#fff;border:1px solid #E8EFEB;padding:12px 16px;border-radius:16px}}
div.stButton>button {{border:0;border-radius:15px;background:{TEAL};color:#10393D;font-weight:900;min-height:2.8rem}}
div.stButton>button:hover {{background:#86D9D2;color:#10393D}}
button[data-baseweb="tab"] {{font-weight:800}}
.footer {{color:#7D9295;text-align:center;padding:22px 0 4px;font-size:.85rem}}
</style>""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------------------
# Small UI helpers (work on old and new Streamlit versions)
# ----------------------------------------------------------------------------------------
def plot(fig, key=None):
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=key)


def button(label, key=None, **kw):
    try:
        return st.button(label, key=key, width="stretch", **kw)
    except TypeError:
        return st.button(label, key=key, use_container_width=True, **kw)


def table(df, **kw):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def style(fig, h=360, legend=True, title=None):
    fig.update_layout(height=h, title=title, colorway=COLORWAY, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(255,255,255,.6)", font=dict(family="Nunito, sans-serif", color=INK),
                      margin=dict(t=48 if title else 18, b=10, l=10, r=10), showlegend=legend,
                      legend=dict(orientation="h", y=-0.2))
    fig.update_xaxes(gridcolor="#E9F0EE", zeroline=False)
    fig.update_yaxes(gridcolor="#E9F0EE", zeroline=False)
    return fig


def howto(text):
    st.markdown(f"<div class='howto'>💡 <b>How to read this:</b> {text}</div>", unsafe_allow_html=True)


def pct(x, d=1):
    return f"{x:.{d}%}"


def effect_label(name, v):
    if name.startswith("epsilon"):
        return "negligible" if v < .01 else "small" if v < .08 else "moderate" if v < .26 else "strong"
    if name.startswith("r ="):
        return "negligible" if v < .1 else "small" if v < .3 else "moderate" if v < .5 else "strong"
    return "negligible" if v < .1 else "small" if v < .3 else "moderate" if v < .5 else "strong"   # Cramer's V


def p_text(p):
    return "p < 0.001" if p < .001 else f"p = {p:.3f}"


# ----------------------------------------------------------------------------------------
# Data
# ----------------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def read_csv(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


REQUIRED = ["cluster_atraksi.csv", "rekomendasi_bayesian.csv", "kpi_dashboard.csv"]
missing = [f for f in REQUIRED if not (DATA / f).exists()]
if missing:
    st.error(f"Missing data files: {', '.join(missing)}. Put the notebook exports in the `data/` folder "
             "(see README).")
    st.stop()

A = read_csv("cluster_atraksi.csv")                 # one row per attraction (+ cluster, PCA, gap text)
KPI = read_csv("kpi_dashboard.csv")
BAYES = read_csv("rekomendasi_bayesian.csv")
RATING_DIST = read_csv("rating_dist.csv")
RATING_GRP = read_csv("rating_group_dist.csv")
YEAR_CITY = read_csv("year_city.csv")
MONTH_CITY = read_csv("month_city.csv")
MODE_CITY = read_csv("mode_city.csv")
ORIGIN_CITY = read_csv("origin_city.csv")
COUNTRY = read_csv("country.csv")
ATTR_MONTH = read_csv("attraction_month.csv")
TESTS = read_csv("hypothesis_tests.csv")
DUNN_CITY = read_csv("dunn_city.csv")
DUNN_MODE = read_csv("dunn_VisitMode.csv")
RES_MT = read_csv("residual_mode_type.csv")
RES_MC = read_csv("residual_mode_city.csv")
CA = read_csv("correspondence.csv")
OR = read_csv("odds_ratios.csv")
IRR = read_csv("irr_month.csv")
TYPE_MODE = read_csv("type_mode_satisfaction.csv")
PRED = read_csv("pred_satisfaction.csv")
PRED_META = read_csv("pred_satisfaction_meta.csv")
RULES = read_csv("association_rules.csv")

NUM = ["jumlah_kunjungan", "rata_rating", "median_rating", "persen_rating5", "persen_mancanegara", "cv_kunjungan_bulanan"]
A[NUM] = A[NUM].apply(pd.to_numeric, errors="coerce")
BAYES[["R", "v", "peluang_puas", "bayesian_rating"]] = BAYES[["R", "v", "peluang_puas", "bayesian_rating"]].apply(pd.to_numeric, errors="coerce")
MODE_COLS = [c for c in A.columns if c.startswith("prop_mode_")]
CONT_COLS = [c for c in A.columns if c.startswith("prop_benua_")]
mode_name = lambda c: c.replace("prop_mode_", "")
cont_name = lambda c: c.replace("prop_benua_", "").replace("_", " ")


def get_kpi(name, default):
    x = KPI.loc[KPI.indikator.eq(name), "nilai"]
    return float(x.iloc[0]) if len(x) else default


TOTAL = int(get_kpi("Total transaksi ulasan", A.jumlah_kunjungan.sum()))
N_PLACES = int(get_kpi("Jumlah tempat wisata", len(A)))
AVG_RATING = get_kpi("Rata-rata rating", np.average(A.rata_rating, weights=A.jumlah_kunjungan))
N_COUNTRY = int(get_kpi("Jumlah negara asal", COUNTRY.shape[0] if not COUNTRY.empty else 0))
PCT5 = get_kpi("Persentase rating 5", np.average(A.persen_rating5, weights=A.jumlah_kunjungan) * 100) / 100
YEARS = f"{int(YEAR_CITY.VisitYear.min())}–{int(YEAR_CITY.VisitYear.max())}" if not YEAR_CITY.empty else ""


# ---- cluster naming (descriptive segmentation of 30 attractions) ----
def name_clusters(df):
    prof = df.groupby("cluster_kprototypes").agg(v=("jumlah_kunjungan", "mean"), r=("rata_rating", "mean"))
    med_v, avg_r = df.jumlah_kunjungan.median(), df.rata_rating.mean()
    names = {}
    for k, row in prof.iterrows():
        if row.v >= med_v:
            names[k] = "🌊 Crowd Magnets" if row.r >= avg_r - 0.1 else "🔥 Busy but Bittersweet"
        else:
            names[k] = "💎 Hidden Gems" if row.r >= avg_r else "🌱 Quiet Corners"
    # make sure names are unique
    seen = {}
    for k in list(names):
        seen[names[k]] = seen.get(names[k], 0) + 1
        if seen[names[k]] > 1:
            names[k] = f"{names[k]} {k}"
    return names


CLUSTER_NAME = name_clusters(A)
A["cluster_name"] = A.cluster_kprototypes.map(CLUSTER_NAME)
# reference cluster = the one used as benchmark in gap_analysis.csv (fallback: highest traffic)
GAP = read_csv("gap_analysis.csv")
if not GAP.empty and "rata_cluster_acuan" in GAP.columns:
    ref_val = GAP.rata_cluster_acuan[GAP.fitur.eq("rata_rating")].iloc[0]
    REF_CLUSTER = int((A.groupby("cluster_kprototypes").rata_rating.mean() - ref_val).abs().idxmin())
else:
    REF_CLUSTER = int(A.groupby("cluster_kprototypes").jumlah_kunjungan.mean().idxmax())
MED_V, MED_R = A.jumlah_kunjungan.median(), A.rata_rating.median()
MED_5, MED_INTL, MED_CV = A.persen_rating5.median(), A.persen_mancanegara.median(), A.cv_kunjungan_bulanan.median()


def position(r):
    hv, hr = r.jumlah_kunjungan >= MED_V, r.rata_rating >= MED_R
    return ("⭐ Star attraction" if hv and hr else "🔥 Busy, could delight more" if hv else
            "💎 Hidden gem" if hr else "🌱 Growing spot")


A["position"] = A.apply(position, axis=1)
EMOJI_OF = lambda t: TYPE_EMOJI.get(t, "✨")

# ----------------------------------------------------------------------------------------
# Navigation
# ----------------------------------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"


def go_to(p):
    st.session_state.page = p


def back_button(key):
    if button("← Back to lobby", key=key):
        go_to("home")
        st.rerun()


# ========================================================================================
# LOBBY
# ========================================================================================
def home():
    st.markdown("""<div class="hero"><div class="deco">🏖️ 🌊 🌞 🐚</div>
<div class="tag">HOLIDAY • DISCOVER • ENJOY</div><h1>Jelajah Yuk! 🌴</h1>
<p>Know your market. Find your perfect getaway. Insights from TripAdvisor reviews of Bali, Malang &amp; Yogyakarta.</p>
<p style="margin-top:8px;font-weight:800">👇 Scroll down for the data snapshot, then pick your role.</p></div>""", unsafe_allow_html=True)

    st.subheader("✨ Data snapshot")
    st.caption(f"Based on {TOTAL:,} TripAdvisor review transactions ({YEARS}). Counts are reviews, not total visitors.")
    c = st.columns(5)
    c[0].metric("🧾 Review transactions", f"{TOTAL:,}")
    c[1].metric("📍 Attractions", N_PLACES)
    c[2].metric("⭐ Average rating", f"{AVG_RATING:.2f} / 5")
    c[3].metric("🌟 5-star share", pct(PCT5))
    c[4].metric("🌏 Origin countries", N_COUNTRY)

    t1, t2, t3, t4, t5 = st.tabs(["🏝️ Destinations", "👥 Visitors", "📅 Timing", "⭐ Ratings", "ℹ️ About data & methods"])

    with t1:
        l, r = st.columns(2)
        city = A.groupby("kota", as_index=False).jumlah_kunjungan.sum().sort_values("jumlah_kunjungan", ascending=False)
        f = px.bar(city, x="kota", y="jumlah_kunjungan", color="kota", text_auto=".3s", color_discrete_map=CITY_COLORS)
        style(f, 340, False, "Reviews per city").update_layout(xaxis_title="", yaxis_title="Reviews")
        with l: plot(f)
        top = A.nlargest(10, "jumlah_kunjungan").sort_values("jumlah_kunjungan")
        f = px.bar(top, x="jumlah_kunjungan", y="Attraction", color="kota", orientation="h", color_discrete_map=CITY_COLORS)
        style(f, 340, True, "Top 10 attractions by reviews").update_layout(xaxis_title="Reviews", yaxis_title="")
        with r: plot(f)
        l, r = st.columns(2)
        ty = A.groupby("jenis", as_index=False).jumlah_kunjungan.sum().sort_values("jumlah_kunjungan")
        ty["label"] = ty.jenis.map(lambda t: f"{EMOJI_OF(t)} {t}")
        f = px.bar(ty, x="jumlah_kunjungan", y="label", orientation="h", color_discrete_sequence=[CORAL])
        style(f, 440, False, "Reviews by attraction type").update_layout(xaxis_title="Reviews", yaxis_title="")
        with l: plot(f)
        with r:
            st.markdown("#### 🏖️ Quick takeaways")
            top1 = A.loc[A.jumlah_kunjungan.idxmax()]
            share_bali = city.loc[city.kota.eq("Bali"), "jumlah_kunjungan"].sum() / city.jumlah_kunjungan.sum()
            top_type = ty.iloc[-1]
            st.markdown(f"- **{top1.Attraction}** is the most-reviewed attraction ({int(top1.jumlah_kunjungan):,} reviews).\n"
                        f"- **Bali** accounts for **{pct(share_bali, 0)}** of all reviews.\n"
                        f"- **{top_type.jenis}** is the most-reviewed attraction type.\n"
                        f"- The data covers **{N_PLACES} attractions**, so clusters are descriptive rather than population-wide.")

    with t2:
        l, r = st.columns(2)
        if not MODE_CITY.empty:
            m = MODE_CITY.copy()
            m["pct"] = m["count"] / m.groupby("city")["count"].transform("sum")
            f = px.bar(m, x="city", y="pct", color="VisitMode", text=m.pct.map(lambda z: f"{z:.0%}"),
                       category_orders={"VisitMode": list(MODE_LABEL)})
            style(f, 360, True, "Visit mode mix by city (100%)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Share")
            with l: plot(f)
            st.caption("Top mode in each city: " + " · ".join(
                f"**{c}** → {m[m.city.eq(c)].sort_values('pct').iloc[-1].VisitMode} ({m[m.city.eq(c)].pct.max():.0%})"
                for c in m.city.unique()))
        if not ORIGIN_CITY.empty:
            o = ORIGIN_CITY.groupby("origin", as_index=False)["count"].sum()
            f = px.pie(o, names="origin", values="count", hole=.55, color_discrete_sequence=[TEAL, CORAL])
            style(f, 360, True, "Domestic vs international reviewers")
            with r: plot(f)
        l, r = st.columns(2)
        if not COUNTRY.empty:
            t10 = COUNTRY.head(10).sort_values("count")
            f = px.bar(t10, x="count", y="UserCountry", orientation="h", color_discrete_sequence=[SKY])
            style(f, 380, False, "Top 10 origin countries").update_layout(xaxis_title="Reviews", yaxis_title="")
            with l: plot(f)
            cc = COUNTRY.assign(log_reviews=np.log10(COUNTRY["count"]))
            f = px.choropleth(cc, locations="UserCountry", locationmode="country names", color="log_reviews",
                              hover_name="UserCountry", hover_data={"count": True, "log_reviews": False},
                              color_continuous_scale=["#E8F7F5", TEAL, "#2E8F89"])
            style(f, 380, False, "Where visitors come from").update_layout(
                coloraxis_colorbar=dict(title="log10<br>reviews", thickness=10), margin=dict(t=48, b=0, l=0, r=0))
            f.update_geos(showframe=False, showcountries=True, countrycolor="#ffffff", bgcolor="rgba(0,0,0,0)")
            with r: plot(f)

    with t3:
        l, r = st.columns(2)
        if not YEAR_CITY.empty:
            f = px.line(YEAR_CITY, x="VisitYear", y="count", color="city", markers=True, color_discrete_map=CITY_COLORS)
            style(f, 360, True, "Reviews per year and city").update_layout(xaxis_title="", yaxis_title="Reviews")
            with l: plot(f)
        if not MONTH_CITY.empty:
            f = px.line(MONTH_CITY, x="VisitMonth", y="count", color="city", markers=True, color_discrete_map=CITY_COLORS)
            style(f, 360, True, "Reviews by calendar month (all years pooled)").update_layout(
                xaxis=dict(tickmode="array", tickvals=list(range(1, 13)), ticktext=MON3, title=""), yaxis_title="Reviews")
            with r: plot(f)
        st.caption("Review volume drops sharply in 2020–2021, which matches the pandemic period. "
                   "Calendar-month patterns pool several years, so read them as patterns within the observation period, not as a fixed annual season.")

    with t4:
        l, r = st.columns(2)
        if not RATING_DIST.empty:
            f = px.bar(RATING_DIST, x="rating", y="count", text=RATING_DIST.pct.map(lambda z: f"{z:.1%}"), color_discrete_sequence=[SUN])
            style(f, 340, False, "Rating distribution").update_layout(xaxis_title="Rating", yaxis_title="Reviews")
            with l: plot(f)
        if not RATING_GRP.empty:
            g = RATING_GRP[RATING_GRP.group_by.eq("Visit mode")].assign(Rating=lambda x: x.Rating.astype(str))
            f = px.bar(g, x="group", y="pct_within", color="Rating", color_discrete_sequence=[CORAL, "#FFB8A8", SUN, MINT, TEAL],
                       category_orders={"Rating": ["1", "2", "3", "4", "5"]})
            style(f, 340, True, "Rating mix by visit mode (100%)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Share")
            with r: plot(f)
        low = RATING_DIST.loc[RATING_DIST.rating.ge(4), "pct"].sum() if not RATING_DIST.empty else np.nan
        st.caption(f"Ratings pile up at 4–5 stars ({pct(low, 0)} of reviews), so the dashboard also tracks the share of 5-star reviews as a stricter satisfaction signal.")

    with t5:
        st.markdown("#### Data")
        st.markdown(f"- **Source:** TripAdvisor review transactions for **{N_PLACES} attractions** in Bali, Malang and Yogyakarta, {YEARS}; {TOTAL:,} reviews after cleaning.\n"
                    "- **Available:** visitor origin, visit mode, attraction / city / type, year-month, rating (1–5).\n"
                    "- **Not available:** ticket price, facilities, review text, transport, age/gender, spending, revenue or marketing cost.\n"
                    "- **Coverage:** only travelers who wrote a TripAdvisor review, so results may not represent all visitors.")
        st.markdown("#### Methods")
        table(pd.DataFrame({
            "Stage": ["2 Descriptive", "3 Hypothesis tests", "4 Regression", "5 Clustering", "6 Recommendation"],
            "Methods": ["Frequencies, shares, trends, distributions",
                        "Kruskal-Wallis + Dunn, Mann-Whitney U, Chi-square, Cramér's V, correspondence analysis",
                        "Logistic regression (odds ratios, 5-star vs. rest), Poisson regression with attraction effects (IRR by month)",
                        "K-Means / Hierarchical / K-Prototypes, PCA, gap analysis",
                        "Bayesian average, satisfaction-probability model, association rules (A → B)"],
            "Used in": ["Lobby, Owner › Market overview", "Owner › Market overview / What drives satisfaction",
                        "Owner › What drives satisfaction / When to promote", "Owner › Position & recommendations",
                        "Visitor mode"]}))
        st.caption("Recommendations describe historical patterns; they are not guarantees of individual satisfaction.")

    # ---- role selection
    st.markdown("### 🧭 So… who are you today?")
    x, y = st.columns(2, gap="large")
    with x:
        st.markdown("<div class='role-card o'><div style='font-size:2.5rem'>🏨</div><h3>Attraction Owner / Manager</h3>"
                    "<p>Know your market: visitor profile, what drives satisfaction, when to promote, how you stack up "
                    "against similar attractions — plus a growth playbook.</p></div>", unsafe_allow_html=True)
        if button("Enter as Owner / Manager →", key="go_owner"):
            go_to("owner"); st.rerun()
    with y:
        st.markdown("<div class='role-card v'><div style='font-size:2.5rem'>🎒</div><h3>Visitor</h3>"
                    "<p>Tell us how you travel and get place recommendations, your chance of loving them, "
                    "what to visit next, and side-by-side comparisons.</p></div>", unsafe_allow_html=True)
        if button("Enter as Visitor →", key="go_visitor"):
            go_to("visitor"); st.rerun()
    st.markdown("<div class='footer'>🌴 Jelajah Yuk! · Tourism insights for happier holidays</div>", unsafe_allow_html=True)


# ========================================================================================
# OWNER
# ========================================================================================
def seg_table(aid):
    s = BAYES[BAYES.AttractionId.eq(aid)][["VisitMode", "R", "v", "peluang_puas"]].copy()
    return s


def month_index(aid=None, ids=None):
    """Calendar-month visit index (100 = average month) for one attraction or a set of attractions."""
    d = ATTR_MONTH[ATTR_MONTH.AttractionId.eq(aid)] if aid is not None else ATTR_MONTH[ATTR_MONTH.AttractionId.isin(ids)]
    s = d.groupby("VisitMonth")["count"].sum().reindex(range(1, 13), fill_value=0)
    return (s / s.mean() * 100) if s.sum() else s


def advise(r):
    """Gap-analysis rules from the blueprint: compare an attraction with the reference cluster."""
    ref = A[(A.cluster_kprototypes == REF_CLUSTER) & (A.AttractionId != r.AttractionId)]
    if ref.empty:
        ref = A[A.AttractionId != r.AttractionId]
    out = []
    seg = seg_table(r.AttractionId).set_index("VisitMode")
    # 1. high rating, low visits
    if r.rata_rating >= MED_R and r.jumlah_kunjungan < MED_V:
        out.append(dict(p="High", icon="🔎", title="Great experience, low visibility",
                        ev=f"Average rating {r.rata_rating:.2f} is above the median attraction ({MED_R:.2f}), but only {int(r.jumlah_kunjungan):,} reviews versus a median of {int(MED_V):,}.",
                        do=["Push digital visibility: Google Maps / TripAdvisor profile, fresh photos, short-video content.",
                            "Ask happy visitors for reviews at the exit (QR code) — reviews feed discoverability.",
                            "Partner with nearby bigger attractions for combo tickets or itinerary listings."]))
    # 2. international market gap
    gap_intl = r.persen_mancanegara - ref.persen_mancanegara.mean()
    if gap_intl < -0.10:
        gaps = sorted(((r[c] - ref[c].mean(), cont_name(c)) for c in CONT_COLS if ref[c].mean() > .05))
        best = [n for _, n in gaps[:2]]
        out.append(dict(p="High", icon="🌍", title="International market is under-tapped",
                        ev=f"International reviewers are {pct(r.persen_mancanegara, 0)} of your reviews vs {pct(ref.persen_mancanegara.mean(), 0)} for reference attractions.",
                        do=[f"Prioritise campaigns aimed at {' and '.join(best)} travelers (largest gap vs the reference group)." if best else "Prioritise campaigns aimed at the top origin regions of the reference group.",
                            "Add multilingual descriptions, clear access info and online booking.",
                            "Work with tour operators and hotels in the same city to include you in packages."]))
    elif gap_intl > 0.10:
        out.append(dict(p="Low", icon="✈️", title="Strong international pull — protect it",
                        ev=f"International share {pct(r.persen_mancanegara, 0)} is above the reference group ({pct(ref.persen_mancanegara.mean(), 0)}).",
                        do=["Keep multilingual content up to date and monitor international ratings.",
                            "Grow domestic travelers during quiet months to balance the mix."]))
    # 3. segments: under-represented but happy
    for m in MODE_COLS:
        k = mode_name(m)
        if k in seg.index and seg.loc[k, "v"] >= 30:
            share, ref_share = r[m], ref[m].mean()
            if share < ref_share * 0.7 and ref_share - share > 0.04 and seg.loc[k, "R"] >= r.rata_rating:
                out.append(dict(p="Medium", icon="🎁", title=f"Create a package for {k} travelers",
                                ev=f"{k} visitors are only {pct(share, 0)} of your reviews (reference: {pct(ref_share, 0)}), yet they rate you {seg.loc[k, 'R']:.2f} — above your overall {r.rata_rating:.2f}.",
                                do=[f"Design a {k.lower()}-focused bundle or promotion and feature it in your listing.",
                                    "Target the segment through channels it uses (e.g., family groups, couple-travel creators)."]))
    # 4. segments: lower rating
    for k in seg.index:
        if seg.loc[k, "v"] >= 30 and seg.loc[k, "R"] <= r.rata_rating - 0.3:
            out.append(dict(p="Medium", icon="💬", title=f"Review the experience for {k} travelers",
                            ev=f"{k} visitors rate you {seg.loc[k, 'R']:.2f}, which is {r.rata_rating - seg.loc[k, 'R']:.2f} below your average ({int(seg.loc[k, 'v'])} reviews).",
                            do=["Collect direct feedback from this segment (short exit survey) — the dataset has no review text.",
                                "Check what this segment needs (queues, guidance, family/solo-friendly options) and test one change at a time."]))
    # 5. overall rating below reference
    if ref.rata_rating.mean() - r.rata_rating >= 0.2 and r.jumlah_kunjungan >= MED_V:
        out.append(dict(p="High", icon="🔥", title="Busy, but visitors are less delighted",
                        ev=f"Rating {r.rata_rating:.2f} and 5-star share {pct(r.persen_rating5, 0)} trail the reference group ({ref.rata_rating.mean():.2f} / {pct(ref.persen_rating5.mean(), 0)}) despite high traffic.",
                        do=["Run a visitor-experience audit: arrival, queues, crowd flow, guidance, complaint handling.",
                            "Respond publicly to low-rated reviews and publish improvements."]))
    # 6. monthly imbalance
    idx = month_index(aid=r.AttractionId)
    if r.cv_kunjungan_bulanan > MED_CV and r.jumlah_kunjungan >= 100 and idx.sum() > 0:
        quiet = [MONTHS[i - 1] for i in idx.index if idx[i] < 85]
        busy = [MONTHS[i - 1] for i in idx.index if idx[i] > 115]
        out.append(dict(p="Medium", icon="🗓️", title="Visits are uneven across the calendar",
                        ev=f"Monthly variation (CV {r.cv_kunjungan_bulanan:.2f}) is above the median ({MED_CV:.2f}). " +
                           (f"Quietest months: {', '.join(quiet)}. " if quiet else "") + (f"Busiest: {', '.join(busy)}." if busy else ""),
                        do=[f"Schedule promotions and local-market offers in {', '.join(quiet[:3])}." if quiet else "Schedule promotions in the lowest months shown in 'When to promote'.",
                            "Use off-peak pricing/bundles or events to smooth demand; prepare capacity for peak months."]))
    if not out:
        out.append(dict(p="Low", icon="🌴", title="Keep doing what works",
                        ev="No major gap versus the reference group on visibility, market mix, ratings or timing.",
                        do=["Maintain current strategy and monitor the profile every quarter.",
                            "Test small experiments (new segment bundle, new origin market) to keep growing."]))
    order = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(out, key=lambda d: order[d["p"]])


PRIO_COLOR = {"High": CORAL, "Medium": "#E8B100", "Low": TEAL}


def advice_cards(items):
    for d in items:
        with st.container(border=True):
            st.markdown(f"<span class='prio' style='background:{PRIO_COLOR[d['p']]}'>{d['p']} priority</span> **{d['icon']} {d['title']}**",
                        unsafe_allow_html=True)
            st.markdown(f"*What the data shows:* {d['ev']}")
            st.markdown("**What you can do:**\n" + "\n".join(f"- {a}" for a in d["do"]))


def owner():
    h, b = st.columns([5, 1])
    h.markdown("## 🏨 Owner / Manager Room")
    h.caption("Know your market → decide who to target, when to promote and how you compare.")
    with b: back_button("back_o")
    tabs = st.tabs(["1 · Market overview", "2 · My attraction", "3 · What drives satisfaction",
                    "4 · When to promote", "5 · Position & recommendations", "6 · Growth playbook"])

    # ------------------------------------------------------------------ 1
    with tabs[0]:
        howto("Pick cities and attraction types to see who visits, when they come and how ratings compare. Numbers are review counts.")
        c1, c2 = st.columns(2)
        cities = c1.multiselect("City", sorted(A.kota.unique()), default=sorted(A.kota.unique()), key="o1_city")
        types = c2.multiselect("Attraction type", sorted(A.jenis.unique()), default=sorted(A.jenis.unique()), key="o1_type")
        S = A[A.kota.isin(cities) & A.jenis.isin(types)]
        if S.empty:
            st.warning("No attractions match this filter."); 
        else:
            w = S.jumlah_kunjungan
            k = st.columns(4)
            k[0].metric("🧾 Reviews", f"{int(w.sum()):,}")
            k[1].metric("📍 Attractions", len(S))
            k[2].metric("⭐ Avg rating", f"{np.average(S.rata_rating, weights=w):.2f}")
            k[3].metric("🌏 International", pct(np.average(S.persen_mancanegara, weights=w), 0))
            l, r = st.columns(2)
            am = ATTR_MONTH.merge(S[["AttractionId", "kota"]], on="AttractionId").groupby(["kota", "VisitMonth"], as_index=False)["count"].sum()
            f = px.line(am, x="VisitMonth", y="count", color="kota", markers=True, color_discrete_map=CITY_COLORS)
            style(f, 340, True, "Reviews by calendar month").update_layout(
                xaxis=dict(tickmode="array", tickvals=list(range(1, 13)), ticktext=MON3, title=""), yaxis_title="Reviews")
            with l: plot(f)
            rows = []
            for m in MODE_COLS:
                for city_, g in S.groupby("kota"):
                    rows.append({"kota": city_, "Mode": mode_name(m), "n": (g[m] * g.jumlah_kunjungan).sum()})
            md = pd.DataFrame(rows); md["share"] = md.n / md.groupby("kota").n.transform("sum")
            f = px.bar(md, x="kota", y="share", color="Mode", text=md.share.map(lambda z: f"{z:.0%}"), category_orders={"Mode": list(MODE_LABEL)})
            style(f, 340, True, "Visit mode mix (100%)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="Share")
            with r: plot(f)
            l, r = st.columns(2)
            cd = pd.DataFrame({"Region": [cont_name(c) for c in CONT_COLS], "share": [np.average(S[c], weights=w) for c in CONT_COLS]}).sort_values("share")
            f = px.bar(cd, x="share", y="Region", orientation="h", text=cd.share.map(lambda z: f"{z:.0%}"), color_discrete_sequence=[SKY])
            style(f, 340, False, "Visitor origin by continent").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
            with l: plot(f)
            with r:
                if not RATING_GRP.empty:
                    g = RATING_GRP[RATING_GRP.group_by.eq("City")].assign(Rating=lambda x: x.Rating.astype(str))
                    f = px.bar(g, x="group", y="pct_within", color="Rating",
                               color_discrete_sequence=[CORAL, "#FFB8A8", SUN, MINT, TEAL], category_orders={"Rating": ["1", "2", "3", "4", "5"]})
                    style(f, 340, True, "Rating mix by city (100%, all attractions)").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
                    plot(f)
            st.markdown("##### 🔬 Do ratings differ? (hypothesis tests)")
            lines = []
            for _, t in TESTS.iterrows():
                if t.test.startswith(("RQ2", "RQ3", "RQ4")):
                    lines.append(f"**{t.test}** — {t.method}: {p_text(t.p_value)}, {t.effect_size_name} = {t.effect_size:.3f} "
                                 f"(**{effect_label(t.effect_size_name, t.effect_size)}** effect).")
            st.markdown("\n\n".join(lines))
            st.caption("With 50,000+ reviews even tiny differences are statistically significant, so effect size matters more than the p-value: "
                       "rating differences between cities and visit modes are real but small.")
            with st.expander("Post-hoc pairwise comparisons (Dunn, Bonferroni)"):
                if not DUNN_CITY.empty: table(DUNN_CITY.drop(columns="test").rename(columns={"group_a": "City A", "group_b": "City B", "p_bonferroni": "adjusted p"}))
                if not DUNN_MODE.empty: table(DUNN_MODE.drop(columns="test").rename(columns={"group_a": "Mode A", "group_b": "Mode B", "p_bonferroni": "adjusted p"}))

    # ------------------------------------------------------------------ 2
    with tabs[1]:
        howto("Choose your attraction. Cards show how you compare with other attractions in the same city and the same type.")
        c1, c2 = st.columns(2)
        city = c1.selectbox("City", sorted(A.kota.unique()), key="o2_city")
        name = c2.selectbox("Attraction", sorted(A[A.kota.eq(city)].Attraction), key="o2_place")
        r = A[A.Attraction.eq(name)].iloc[0]
        st.markdown(f"<div class='hero'><div class='tag'>ATTRACTION PROFILE</div><h1 style='font-size:2rem'>{EMOJI_OF(r.jenis)} {name}</h1>"
                    f"<p>📍 {city} · {r.jenis} · {r.cluster_name} · {r.position}</p></div>", unsafe_allow_html=True)
        peers_city = A[A.kota.eq(city) & A.Attraction.ne(name)]
        peers_type = A[A.jenis.eq(r.jenis) & A.Attraction.ne(name)]
        bench = peers_type if len(peers_type) else peers_city
        bl = f"same-type avg (n={len(peers_type)})" if len(peers_type) else f"{city} avg (no same-type peer)"
        k = st.columns(4)
        k[0].metric("🧾 Reviews", f"{int(r.jumlah_kunjungan):,}", f"{r.jumlah_kunjungan - bench.jumlah_kunjungan.mean():+,.0f} vs {bl}", delta_color="off")
        k[1].metric("⭐ Avg rating", f"{r.rata_rating:.2f}", f"{r.rata_rating - bench.rata_rating.mean():+.2f} vs {bl}")
        k[2].metric("🌟 5-star share", pct(r.persen_rating5, 0), f"{(r.persen_rating5 - bench.persen_rating5.mean()) * 100:+.1f} pp vs {bl}")
        k[3].metric("🌏 International", pct(r.persen_mancanegara, 0), f"{(r.persen_mancanegara - bench.persen_mancanegara.mean()) * 100:+.1f} pp vs {bl}", delta_color="off")
        if len(peers_city):
            st.caption(f"Same-city average (n={len(peers_city)}): {peers_city.rata_rating.mean():.2f} rating · {pct(peers_city.persen_rating5.mean(), 0)} 5-star · {peers_city.jumlah_kunjungan.mean():,.0f} reviews.")
        l, r_ = st.columns(2)
        md = pd.DataFrame({"Mode": [mode_name(c) for c in MODE_COLS], "Share": [r[c] for c in MODE_COLS]})
        f = px.pie(md, names="Mode", values="Share", hole=.55, color_discrete_sequence=COLORWAY)
        style(f, 330, True, "Visit mode mix")
        with l: plot(f)
        cd = pd.DataFrame({"Region": [cont_name(c) for c in CONT_COLS], "Share": [r[c] for c in CONT_COLS]}).sort_values("Share")
        f = px.bar(cd, x="Share", y="Region", orientation="h", text=cd.Share.map(lambda z: f"{z:.0%}"), color_discrete_sequence=[SKY])
        style(f, 330, False, "Visitor origin").update_layout(xaxis_tickformat=".0%", xaxis_title="", yaxis_title="")
        with r_: plot(f)
        seg = seg_table(r.AttractionId)
        if len(seg):
            seg["Mode"] = seg.VisitMode
            f = px.bar(seg, x="Mode", y="R", text=seg.apply(lambda z: f"{z.R:.2f}  (n={int(z.v)})", axis=1), color_discrete_sequence=[TEAL])
            f.add_hline(y=r.rata_rating, line_dash="dot", line_color=CORAL, annotation_text="overall avg")
            style(f, 320, False, "Average rating by visitor segment").update_layout(yaxis=dict(range=[0, 5], title="Avg rating"), xaxis_title="")
            plot(f)
            st.caption("Segments with few reviews (small n) are noisy — look at the label before drawing conclusions.")
        st.info(f"Monthly variation (CV): **{r.cv_kunjungan_bulanan:.2f}** (median attraction: {MED_CV:.2f}). Higher means more uneven visits across months.")

    # ------------------------------------------------------------------ 3
    with tabs[2]:
        howto("Odds ratios above 1 mean a group is *more likely to give 5 stars* than the reference group (all else equal); below 1 means less likely. "
              "If the bar does not cross the dashed line at 1, the difference is statistically clear.")
        if OR.empty:
            st.info("Odds-ratio table not found (run scripts/prepare_extra_data.py).")
        else:
            groups = st.multiselect("Factors to show", list(OR.group.unique()), default=["Visit mode", "Origin", "Destination city", "Season"], key="o3_groups")
            o = OR[OR.group.isin(groups)].copy()
            o["label"] = o.group + ": " + o.level + " (vs " + o.reference + ")"
            o = o.sort_values("odds_ratio")
            colors = [TEAL if (lo > 1) else CORAL if (hi < 1) else "#B9C7CB" for lo, hi in zip(o.ci_low, o.ci_high)]
            f = go.Figure(go.Scatter(x=o.odds_ratio, y=o.label, mode="markers", marker=dict(size=11, color=colors),
                                     error_x=dict(type="data", symmetric=False, array=o.ci_high - o.odds_ratio, arrayminus=o.odds_ratio - o.ci_low, color="#9FB3B8"),
                                     hovertemplate="%{y}<br>OR = %{x:.2f}<extra></extra>"))
            f.add_vline(x=1, line_dash="dash", line_color=INK)
            style(f, max(340, 26 * len(o) + 80), False, "Odds of a 5-star rating (95% CI)").update_xaxes(type="log", title="Odds ratio (log scale)")
            plot(f)
            st.caption("Model: logistic regression, 5-star vs. other ratings (the blueprint's fallback when ratings pile up at 4–5). Teal = more satisfied, coral = less satisfied, grey = not clearly different.")
            m = OR[OR.group.eq("Visit mode")]
            best_mode = "Business" if (m.odds_ratio < 1).all() else m.sort_values("odds_ratio").iloc[-1].level
            st.success(f"Most satisfied travel segment overall: **{best_mode}** "
                       f"(reference group; other modes have odds {m.odds_ratio.min():.2f}–{m.odds_ratio.max():.2f}× of it). "
                       "Note that business travelers are a small group, so treat this as a signal, not a promise.")
        st.markdown("##### 🎯 Most satisfied segment for your attraction type")
        tsel = st.selectbox("Attraction type", sorted(A.jenis.unique()), key="o3_type")
        tm = TYPE_MODE[TYPE_MODE.AttractionType.eq(tsel)]
        if len(tm):
            f = px.bar(tm, x="VisitMode", y="pct5", text=tm.apply(lambda z: f"{z.pct5:.0%} (n={int(z['count'])})", axis=1), color_discrete_sequence=[CORAL])
            style(f, 300, False, f"5-star share by visit mode · {tsel}").update_layout(yaxis_tickformat=".0%", xaxis_title="", yaxis_title="5-star share")
            plot(f)
            ok = tm[tm["count"] >= 30]
            if len(ok):
                b = ok.sort_values("pct5").iloc[-1]
                st.info(f"For **{tsel}**, the happiest segment is **{b.VisitMode}** ({pct(b.pct5, 0)} give 5 stars, n = {int(b['count'])}).")
            else:
                st.warning("Too few reviews per segment (< 30) to name a happiest segment.")
        st.markdown("##### 🧩 Which segments favour which attraction types?")
        if not RES_MT.empty:
            pv = RES_MT.pivot(index="row", columns="col", values="residual")
            f = go.Figure(go.Heatmap(z=pv.values, x=pv.columns, y=pv.index, zmid=0, text=np.round(pv.values, 1), texttemplate="%{text}",
                                     colorscale=[[0, CORAL], [.5, "#FFFFFF"], [1, TEAL]], zmin=-15, zmax=15, colorbar=dict(title="Residual")))
            style(f, 340, False, "Standardized residuals: visit mode × attraction type").update_xaxes(tickangle=-40)
            plot(f)
            howto("Teal cells (> +2) = this segment visits this type MORE than expected → strong market. Coral cells (< −2) = LESS than expected → untapped market.")
            tt = TESTS[TESTS.test.str.startswith("RQ5")]
            for _, t in tt.iterrows():
                st.markdown(f"- **{t.test}**: χ² = {t.statistic:,.0f}, {p_text(t.p_value)}, Cramér's V = {t.effect_size:.2f} ({effect_label(t.effect_size_name, t.effect_size)} association)")
        if not CA.empty:
            with st.expander("🗺️ Correspondence analysis map (segments ↔ attraction types)"):
                f = px.scatter(CA, x="dim1", y="dim2", text="label", color="kind", color_discrete_sequence=[CORAL, TEAL],
                               symbol="kind", size_max=10)
                f.update_traces(textposition="top center", marker=dict(size=11))
                f.add_hline(y=0, line_color="#C8D5D8"); f.add_vline(x=0, line_color="#C8D5D8")
                style(f, 480, True, f"Dimension 1 ({CA.inertia_dim1.iloc[0]:.0%}) vs 2 ({CA.inertia_dim2.iloc[0]:.0%})")
                plot(f)
                st.caption("Points that sit close together tend to co-occur: a visit mode near an attraction type means that segment is over-represented there.")

    # ------------------------------------------------------------------ 4
    with tabs[3]:
        howto("Bars above 1.0 are months with more reviews than January; the quiet months are good times for campaigns. "
              "Data pools several years (2013–2022), so this is a pattern in the observation period, not a guaranteed season.")
        c1, c2 = st.columns(2)
        scope = c1.selectbox("City", ["All cities"] + sorted(A.kota.unique()), key="o4_city")
        tsel = c2.selectbox("Attraction type", ["All types"] + sorted(A.jenis.unique()), key="o4_type")
        if not IRR.empty:
            g = IRR[IRR.scope.eq(scope)].copy()
            g["month_name"] = g.month.map(lambda i: MON3[i - 1])
            g["sig"] = np.where(g.month.eq(1), "reference", np.where(g.p_value < .05, np.where(g.irr < 1, "quieter", "busier"), "no clear difference"))
            f = px.bar(g, x="month_name", y="irr", color="sig", error_y=g.ci_high - g.irr, error_y_minus=g.irr - g.ci_low,
                       color_discrete_map={"busier": TEAL, "quieter": CORAL, "no clear difference": "#C8D5D8", "reference": SUN},
                       category_orders={"month_name": MON3})
            f.add_hline(y=1, line_dash="dash", line_color=INK)
            style(f, 340, True, f"Incidence rate ratio vs January · {scope}").update_layout(xaxis_title="", yaxis_title="IRR (95% CI)", legend_title="")
            plot(f)
            disp = g.dispersion.iloc[0]
            st.caption(f"Poisson regression with attraction effects. Overdispersion detected (Pearson χ²/df = {disp:.1f}), so standard errors are scaled accordingly (quasi-Poisson).")
            quiet = g[g.sig.eq("quieter")].month_name.tolist()
            busy = g[g.sig.eq("busier")].month_name.tolist()
            if scope == "All cities":
                st.markdown("**Reading:** " + (f"quieter than January: **{', '.join(quiet)}**; " if quiet else "") + (f"busier: **{', '.join(busy)}**." if busy else ""))
            else:
                st.markdown("**Reading:** " + (f"quieter than January: **{', '.join(quiet)}**; " if quiet else "no clearly quieter months; ") + (f"busier: **{', '.join(busy)}**." if busy else "no clearly busier months."))
        mask = pd.Series(True, index=A.index)
        if scope != "All cities": mask &= A.kota.eq(scope)
        if tsel != "All types": mask &= A.jenis.eq(tsel)
        ids = A.loc[mask, "AttractionId"]
        if len(ids):
            idx = month_index(ids=ids)
            d = pd.DataFrame({"Month": MON3, "Index": idx.values})
            d["Signal"] = np.where(d.Index < 85, "Quiet — run promotions", np.where(d.Index > 115, "Peak — manage capacity", "Normal"))
            f = px.bar(d, x="Month", y="Index", color="Signal", category_orders={"Month": MON3},
                       color_discrete_map={"Quiet — run promotions": CORAL, "Peak — manage capacity": TEAL, "Normal": "#C8D5D8"})
            f.add_hline(y=100, line_dash="dash", line_color=INK)
            style(f, 320, True, f"Monthly visit index (100 = average month) · {scope} · {tsel}").update_layout(xaxis_title="", yaxis_title="Index", legend_title="")
            plot(f)
            qm = d[d.Signal.str.startswith("Quiet")].Month.tolist()
            st.success("📣 Suggested promo months: **" + (", ".join(qm) if qm else "none clearly quiet — visits are fairly even") + "**.")
            st.caption("Index is based on total reviews per calendar month for the selected attractions; a few attractions with large volumes can dominate it.")
        else:
            st.warning("No attractions match that city/type combination.")

    # ------------------------------------------------------------------ 5
    with tabs[4]:
        howto("Each dot is an attraction. Attractions close together have similar market profiles. Your attraction is compared with the reference cluster, then turned into concrete recommendations.")
        c1, c2 = st.columns(2)
        city = c1.selectbox("City", sorted(A.kota.unique()), key="o5_city")
        name = c2.selectbox("Attraction", sorted(A[A.kota.eq(city)].Attraction), key="o5_place")
        r = A[A.Attraction.eq(name)].iloc[0]
        st.markdown(f"**{EMOJI_OF(r.jenis)} {name}** is in cluster **{r.cluster_name}** and is positioned as **{r.position}**.")
        st.caption("The 30 attractions form a descriptive segmentation (not a population-wide result). "
                   f"Reference cluster used for gap analysis: **{CLUSTER_NAME.get(REF_CLUSTER, REF_CLUSTER)}**.")
        l, rr = st.columns(2)
        d = A.copy(); d["selected"] = np.where(d.Attraction.eq(name), "Selected", "Other")
        f = px.scatter(d, x="PC1", y="PC2", color="cluster_name", hover_name="Attraction", size=np.where(d.Attraction.eq(name), 22, 11),
                       hover_data={"kota": True, "jenis": True, "PC1": False, "PC2": False}, color_discrete_sequence=[TEAL, CORAL, SUN, LAV])
        sel = d[d.Attraction.eq(name)].iloc[0]
        f.add_annotation(x=sel.PC1, y=sel.PC2, text=f"📍 {name}", showarrow=True, arrowhead=2, ay=-40, font=dict(size=12))
        style(f, 400, True, "Cluster map (PCA, 2 components)")
        with l: plot(f)

        feats = {"Visits (log)": np.log1p(A.jumlah_kunjungan), "Avg rating": A.rata_rating, "5-star share": A.persen_rating5,
                 "International %": A.persen_mancanegara, "Steady visits": -A.cv_kunjungan_bulanan}
        norm = {k: (v - v.min()) / (v.max() - v.min() + 1e-9) for k, v in feats.items()}
        pos = A.index[A.Attraction.eq(name)][0]
        refmask = (A.cluster_kprototypes == REF_CLUSTER)
        radar = go.Figure()
        for lbl, vals, col in [(name, [norm[k][pos] for k in feats], CORAL),
                               (f"Reference cluster avg", [norm[k][refmask].mean() for k in feats], TEAL),
                               ("All attractions avg", [norm[k].mean() for k in feats], "#B9C7CB")]:
            radar.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=list(feats) + [list(feats)[0]], name=lbl, fill="toself", opacity=.55, line=dict(color=col)))
        radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1], showticklabels=False)))
        style(radar, 400, True, "Profile vs reference (0–1 scaled)")
        with rr: plot(radar)

        st.markdown("### 💡 Recommendations from gap analysis")
        st.caption("Rules compare your attraction with the reference cluster (excluding yourself). Insights stay within what the data can support: market, segments, timing and experience — not prices or facilities.")
        advice_cards(advise(r))
        if not RULES.empty:
            nxt = RULES[RULES.if_visited.eq(name)].sort_values("lift", ascending=False).head(3)
            if len(nxt):
                with st.container(border=True):
                    st.markdown("**🤝 Cross-promotion partners**")
                    for _, q in nxt.iterrows():
                        st.markdown(f"- {pct(q.confidence, 0)} of reviewers of {name} who visit 2+ attractions also reviewed **{q.then_also}** (lift {q.lift:.2f}×, {int(q.n_users)} travelers) → candidate for a joint itinerary or ticket bundle.")

    # ------------------------------------------------------------------ 6
    with tabs[5]:
        howto("A data-backed checklist to attract more visitors in a chosen city. Each lever links to evidence in the earlier tabs.")
        city = st.selectbox("Your city", sorted(A.kota.unique()), key="o6_city")
        S = A[A.kota.eq(city)]
        w = S.jumlah_kunjungan
        items = []
        intl = np.average(S.persen_mancanegara, weights=w)
        items.append(("🌍", "Grow the right origin markets",
                      f"{pct(intl, 0)} of {city} reviewers are international. Check the continent mix in tab 1 and add multilingual content, online booking and operator partnerships for the biggest under-served regions."))
        mc = []
        for m in MODE_COLS:
            mc.append((mode_name(m), np.average(S[m], weights=w)))
        mc = sorted(mc, key=lambda z: -z[1])
        items.append(("🎁", "Build packages around your biggest segments",
                      f"Top segments in {city}: " + ", ".join(f"**{a}** ({pct(b, 0)})" for a, b in mc[:3]) +
                      ". Create bundles for these groups (couples' sunset packages, family tickets, friends' group deals) and test one for under-represented segments."))
        if not OR.empty:
            hol = OR[OR.level.eq("Holiday months")]
            if len(hol):
                h0 = hol.iloc[0]
                items.append(("🎄", "Protect experience in holiday months",
                              f"5-star odds in holiday months are {h0.odds_ratio:.2f}× regular months ({'clearly lower' if h0.ci_high < 1 else 'not clearly different'}). Add staff, crowd flow and timed entry when demand peaks."))
        g = IRR[IRR.scope.eq(city)] if not IRR.empty else pd.DataFrame()
        if len(g):
            qm = [MON3[int(m) - 1] for m in g[(g.p_value < .05) & (g.irr < 1)].month]
            items.append(("🗓️", "Use quiet months for campaigns",
                          f"{city} months clearly quieter than January: **{', '.join(qm) if qm else 'none'}**. Schedule promos, events and local offers there."))
        hid = S[S.position.str.contains("Hidden")]
        if len(hid):
            items.append(("💎", "Lift hidden gems",
                          "High rating, few reviews: " + ", ".join(hid.Attraction.head(5)) + ". Focus on visibility — reviews, photos, short videos, itinerary listings."))
        bus = S[S.position.str.contains("could delight")]
        if len(bus):
            items.append(("🔥", "Fix busy-but-bittersweet places",
                          "High traffic, below-median rating: " + ", ".join(bus.Attraction.head(5)) + ". Audit queues, crowd flow and service; respond to low reviews."))
        for ic, t, txt in items:
            with st.container(border=True):
                st.markdown(f"**{ic} {t}**")
                st.write(txt)
        st.warning("The dataset has no revenue, cost or ticket-price data. Recommendations focus on market development, experience quality and demand timing.")
    st.markdown("<div class='footer'>🌴 Jelajah Yuk! · Owner / Manager Room</div>", unsafe_allow_html=True)


# ========================================================================================
# VISITOR
# ========================================================================================
def sat_prob(aids, mode, origin, month):
    if PRED.empty:
        return pd.Series(dtype=float)
    p = PRED[PRED.VisitMode.eq(mode) & PRED.origin.eq(origin) & PRED.AttractionId.isin(aids)]
    if month:
        p = p[p.VisitMonth.eq(month)]
    return p.groupby("AttractionId").p_satisfied.mean()


def card_html(rank, r, mode, month):
    colors = [f"linear-gradient(120deg,{TEAL},{SKY})", f"linear-gradient(120deg,{CORAL},{SUN})",
              f"linear-gradient(120deg,{LAV},{PINK})", f"linear-gradient(120deg,{SKY},{MINT})"]
    medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")
    chips = [f"<span class='chip'>📍 {html.escape(r.AttractionCity)}</span>",
             f"<span class='chip sun'>{EMOJI_OF(r.AttractionType)} {html.escape(r.AttractionType)}</span>"]
    if month:
        idx = month_index(aid=r.AttractionId)
        if r.v >= 0 and idx.sum() > 0 and ATTR_MONTH[ATTR_MONTH.AttractionId.eq(r.AttractionId)]["count"].sum() >= 100:
            if idx[month] >= 112: chips.append(f"<span class='chip warm'>🔥 Busier than usual in {MON3[month - 1]}</span>")
            elif idx[month] <= 88: chips.append(f"<span class='chip lav'>🧘 Quieter than usual in {MON3[month - 1]}</span>")
    if r.v < 30:
        chips.append("<span class='chip warm'>⚠️ few reviews</span>")
    p = r.get("p_sat", np.nan)
    pbar = ""
    if not np.isnan(p):
        pbar = (f"<div style='margin-top:8px'><span class='big'>{p:.0%}</span> <b>chance you'll love it</b>"
                f"<div class='bar'><div style='width:{min(p, 1) * 100:.0f}%'></div></div></div>")
    why = (f"{MODE_LABEL[mode].split(' ', 1)[1]} travelers rate it <b>{r.R:.2f}</b>/5 across {int(r.v):,} reviews "
           f"(adjusted score <b>{r.bayesian_rating:.2f}</b>).")
    return (f"<div class='vcard'><div class='top' style='background:{colors[(rank - 1) % 4]}'>{medal} {html.escape(r.Attraction)}</div>"
            f"<div class='body'>{''.join(chips)}<div style='margin-top:6px;color:{INK}'>{why}</div>{pbar}</div></div>")


def visitor():
    h, b = st.columns([5, 1])
    h.markdown("## 🎒 Holiday Finder")
    with b: back_button("back_v")
    st.markdown("<div class='vhero'><div class='deco'>🌊 🐚 🌺 🐬 🌞</div><h1>Where to next? 🏝️</h1>"
                "<p>Tell us how you roll — we'll find the places travelers like you loved most!</p></div>", unsafe_allow_html=True)
    tabs = st.tabs(["🔎 Find my place", "🧭 Where next?", "⚖️ Compare places"])
    modes = [m for m in MODE_LABEL if m in set(BAYES.VisitMode)]
    cities = sorted(BAYES.AttractionCity.unique())
    types = sorted(BAYES.AttractionType.unique())

    with tabs[0]:
        howto("Fill in your trip, press the button, and read the cards: the adjusted score favours places that many similar travelers rated highly, "
              "and the percentage is your estimated chance of giving 5 stars.")
        with st.container(border=True):
            st.markdown("### 🌈 Tell us about your trip")
            x, y = st.columns(2)
            with x:
                mode = st.selectbox("Who are you traveling with?", modes, format_func=lambda z: MODE_LABEL[z], key="v_mode")
                dest = st.multiselect("Destination city (leave empty for all)", cities, key="v_city")
                kinds = st.multiselect("Favourite attraction types (leave empty for all)", types, format_func=lambda t: f"{EMOJI_OF(t)} {t}", key="v_types")
            with y:
                month_name = st.selectbox("Planned month", ["Not sure yet"] + MONTHS, key="v_month")
                origin_label = st.selectbox("Where are you from?", ["Indonesia (domestic)", "Outside Indonesia (international)"], key="v_origin")
                sort_by = st.radio("Sort by", ["Best-rated by similar travelers", "Highest chance I'll love it"], horizontal=True, key="v_sort")
                topn = st.slider("How many places?", 3, 10, 6, key="v_n")
            c1, c2 = st.columns([3, 1])
            with c1: go_btn = button("✨ Recommend places for me!", key="v_go")
            with c2: surprise = button("🎲 Surprise me", key="v_surprise")
        if go_btn or surprise:
            month = MONTHS.index(month_name) + 1 if month_name != "Not sure yet" else None
            origin = "Domestic" if origin_label.startswith("Indonesia") else "International"
            res = BAYES[BAYES.VisitMode.eq(mode) & (BAYES.v >= 5)].copy()
            if dest: res = res[res.AttractionCity.isin(dest)]
            if kinds: res = res[res.AttractionType.isin(kinds)]
            res["p_sat"] = res.AttractionId.map(sat_prob(res.AttractionId.unique(), mode, origin, month))
            key = ["bayesian_rating", "v"] if sort_by.startswith("Best") else ["p_sat", "bayesian_rating"]
            res = res.sort_values(key, ascending=False).drop_duplicates("AttractionId")
            if surprise and len(res):
                res = res.head(10).sample(1, random_state=int(np.random.randint(0, 10_000)))
            else:
                res = res.head(topn)
            st.session_state.v_result = res
            st.session_state.v_ctx = dict(mode=mode, month=month, origin=origin_label, city=dest, kinds=kinds, surprise=bool(surprise))
        if "v_result" in st.session_state:
            res, ctx = st.session_state.v_result, st.session_state.v_ctx
            st.markdown("### 🎉 " + ("Your surprise pick!" if ctx["surprise"] else "Your holiday shortlist!"))
            st.caption(f"For **{MODE_LABEL[ctx['mode']]}** · {', '.join(ctx['city']) or 'all cities'} · "
                       f"{', '.join(ctx['kinds']) or 'all types'} · {MONTHS[ctx['month'] - 1] if ctx['month'] else 'any month'} · {ctx['origin']}")
            if res.empty:
                st.warning("No match yet — try more cities or attraction types! 🌴")
            else:
                cols = st.columns(2)
                for i, (_, r) in enumerate(res.iterrows()):
                    with cols[i % 2]:
                        st.markdown(card_html(i + 1, r, ctx["mode"], ctx["month"]), unsafe_allow_html=True)
            with st.expander("How are these scores calculated?"):
                st.markdown("**Adjusted (Bayesian) rating** = v/(v+m) × R + m/(v+m) × C, where R is the average rating from travelers with your travel mode, "
                            "v their number of reviews, m the median review count per attraction and C the overall average rating. "
                            "It stops a place with 2 five-star reviews from beating a place with 1,000 great reviews.\n\n"
                            "**Chance you'll love it** = a logistic model on visit mode, origin, month and attraction (5-star vs. other).")
                if len(PRED_META):
                    auc = PRED_META.loc[PRED_META.metric.eq("holdout ROC-AUC"), "value"].iloc[0]
                    st.caption(f"Model hold-out ROC-AUC = {auc:.2f}: it is a modest signal. Treat percentages as a rough guide, not a promise.")
        st.markdown("<div class='footer'>Have a sunny day and enjoy your trip! ☀️🌴</div>", unsafe_allow_html=True)

    with tabs[1]:
        howto("Pick a place you've visited or love. We show where travelers who reviewed it also went (association rules; lift > 1 means the pair appears together more than by chance).")
        if RULES.empty:
            st.info("Association rules not available.")
        else:
            places = sorted(set(RULES.if_visited))
            p0 = st.selectbox("I just visited…", places, key="v_next")
            sub = RULES[RULES.if_visited.eq(p0)].sort_values(["lift", "confidence"], ascending=False).head(5)
            st.markdown(f"### After **{p0}** travelers often go to…")
            for i, (_, q) in enumerate(sub.iterrows(), 1):
                info = A[A.Attraction.eq(q.then_also)]
                tag = f"{EMOJI_OF(info.jenis.iloc[0])} {info.jenis.iloc[0]} · 📍 {info.kota.iloc[0]}" if len(info) else ""
                with st.container(border=True):
                    st.markdown(f"**{i}. {q.then_also}**  \n{tag}")
                    st.progress(float(min(q.confidence, 1)), text=f"{q.confidence:.0%} of travelers who reviewed {p0} (and 2+ places) also reviewed it · lift {q.lift:.2f}×")
            st.caption("Based on travelers who reviewed at least two different attractions. Pairs with fewer than 20 shared travelers are left out.")

    with tabs[2]:
        howto("Pick 2–3 places to see them side by side. The travel mode and month come from the Find tab choices, or set them here.")
        names = st.multiselect("Choose 2–3 places", sorted(A.Attraction), max_selections=3, key="v_cmp")
        c1, c2, c3 = st.columns(3)
        mode = c1.selectbox("Travel mode", modes, format_func=lambda z: MODE_LABEL[z], key="v_cmp_mode")
        month_name = c2.selectbox("Month", ["Not sure yet"] + MONTHS, key="v_cmp_month")
        origin_label = c3.selectbox("Origin", ["Indonesia (domestic)", "Outside Indonesia (international)"], key="v_cmp_origin")
        if len(names) >= 2:
            month = MONTHS.index(month_name) + 1 if month_name != "Not sure yet" else None
            origin = "Domestic" if origin_label.startswith("Indonesia") else "International"
            cols = st.columns(len(names))
            sub = A[A.Attraction.isin(names)].set_index("Attraction")
            ps = sat_prob(sub.AttractionId.tolist(), mode, origin, month)
            for col, n in zip(cols, names):
                r = sub.loc[n]
                seg = BAYES[(BAYES.AttractionId.eq(r.AttractionId)) & BAYES.VisitMode.eq(mode)]
                with col:
                    with st.container(border=True):
                        st.markdown(f"### {EMOJI_OF(r.jenis)} {n}")
                        st.markdown(f"<span class='chip'>📍 {r.kota}</span><span class='chip sun'>{r.jenis}</span>", unsafe_allow_html=True)
                        st.metric("⭐ Avg rating (everyone)", f"{r.rata_rating:.2f}")
                        st.metric(f"💑 Adjusted rating · {mode}", f"{seg.bayesian_rating.iloc[0]:.2f}" if len(seg) else "n/a",
                                  f"{int(seg.v.iloc[0]):,} reviews" if len(seg) else None, delta_color="off")
                        st.metric("🌟 5-star share", pct(r.persen_rating5, 0))
                        st.metric("🧾 Total reviews", f"{int(r.jumlah_kunjungan):,}")
                        st.metric("😍 Chance you'll love it", pct(ps.get(r.AttractionId, np.nan), 0) if r.AttractionId in ps.index else "n/a")
                        st.caption(f"{pct(r.persen_mancanegara, 0)} international reviewers")
        else:
            st.info("Pick at least two places to compare. 🏝️")


# ----------------------------------------------------------------------------------------
page = st.session_state.page
if page not in ("home", "owner", "visitor"):
    page = st.session_state.page = "home"
inject_css(page)
{"home": home, "owner": owner, "visitor": visitor}[page]()

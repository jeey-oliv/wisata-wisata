# 🌴 Jelajah Yuk! — Tourism Dashboard

Interactive Streamlit dashboard built from TripAdvisor review data for **30 attractions in Bali, Malang and Yogyakarta**
(52,930 review transactions, 2013–2022). It follows the *Final Project Blueprint — TripAdvisor Tourism Dashboard*
and serves two roles: **Attraction Owner / Manager** and **Visitor**.

## App flow

```text
Lobby (descriptive statistics, stage 2)  ──►  choose a role
   ├─ 🏨 Owner / Manager
   │    1 Market overview            filters, monthly trend, visit mode mix, origin, rating tests (stage 2–3)
   │    2 My attraction              KPI cards vs. same-type / same-city average, segments, origin
   │    3 What drives satisfaction   odds-ratio forest plot, happiest segment, residual heatmap, correspondence map (stage 3–4)
   │    4 When to promote            IRR by month (Poisson), quiet/peak months (stage 4)
   │    5 Position & recommendations cluster map (PCA), radar vs. reference cluster, gap-analysis recommendations (stage 5)
   │    6 Growth playbook            data-backed checklist to attract more visitors per city
   └─ 🎒 Visitor
        Find my place   trip form → "Recommend places for me!" (Bayesian rating + chance you'll love it) + 🎲 Surprise me
        Where next?     association rules (A → B)
        Compare places  2–3 places side by side
```

## Repository structure

```text
JelajahYuk/
├── app.py
├── requirements.txt
├── README.md
├── scripts/
│   └── prepare_extra_data.py     # builds the extra summary CSVs from dataset_bersih.xlsx
└── data/
    ├── tabel_atraksi.csv  cluster_atraksi.csv  gap_analysis.csv  kpi_dashboard.csv
    ├── rating_per_kota.csv  rating_per_mode.csv  rekomendasi_bayesian.csv      ← exported by the notebook
    └── rating_dist.csv  rating_group_dist.csv  year_city.csv  month_city.csv  mode_city.csv  origin_city.csv
        country.csv  attraction_month.csv  attraction_origin.csv  type_city.csv  type_mode_satisfaction.csv
        hypothesis_tests.csv  dunn_city.csv  dunn_VisitMode.csv  residual_mode_type.csv  residual_mode_city.csv
        correspondence.csv  odds_ratios.csv  irr_month.csv  pred_satisfaction.csv  pred_satisfaction_meta.csv
        association_rules.csv                                                    ← built by scripts/prepare_extra_data.py
```

The dashboard only reads CSV files — **no model is trained at runtime**, and the large `.pkl` files
(`model_kepuasan_rf.pkl` ≈ 67 MB, `model_ordinal.pkl` ≈ 22 MB) are not needed in the repository.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Rebuild the extra tables (optional)

```bash
pip install pandas numpy scipy scikit-learn openpyxl
python scripts/prepare_extra_data.py path/to/dataset_bersih.xlsx
```

## Deploy to Streamlit Community Cloud

1. Push the whole folder to a GitHub repository (keep `data/` next to `app.py`).
2. On Streamlit Community Cloud, create a new app from that repository.
3. Set **Main file path** to `app.py` and click **Deploy**.

## Methods used in the dashboard

| Stage | Methods | Where |
|---|---|---|
| 2 Descriptive | counts, shares, trends, rating distributions | Lobby, Owner 1 |
| 3 Tests | Kruskal-Wallis + Dunn (ε²), Mann-Whitney U (r), Chi-square (Cramér's V), standardized residuals, correspondence analysis | Owner 1, 3 |
| 4 Regression | logistic regression for 5-star vs. rest (odds ratios), Poisson regression with attraction effects (IRR by month, overdispersion-adjusted SE) | Owner 3, 4 |
| 5 Clustering | K-Prototypes labels from the notebook, PCA map, radar, rule-based gap analysis | Owner 5 |
| 6 Recommendation | Bayesian average by travel mode, satisfaction-probability model, association rules | Visitor |

## Notes and limitations

- Counts are **review transactions on TripAdvisor**, not total visitors. Only reviewers are represented.
- The notebook found data covering **2013–October 2022**, so month patterns pool several years and the 2020–2021 pandemic drop.
  They are *patterns within the observation period*, not guaranteed annual seasons.
- The dataset has **no** price, facility, review text, transport, demographics, revenue or marketing cost. Owner advice therefore focuses on
  market segments, origin markets, timing and experience quality.
- Only 30 attractions: clustering (2 clusters) is a **descriptive segmentation**, not a population-wide result.
- Ratings pile up at 4–5, so the dashboard uses the **5-star share** as the satisfaction signal (the blueprint's binary fallback);
  the ordinal logit from the notebook is not shown because its pickle needs `statsmodels` at runtime.
- The satisfaction chance has a modest hold-out ROC-AUC (≈ 0.64): treat it as a rough guide.
- Collaborative filtering (SVD/KNN, optional component B) is not included.

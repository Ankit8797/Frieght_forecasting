# CargoPilot - Predict Freight. Optimize Chartering. Reduce Landed Cost.
Importer-centric Forecast-to-Optimise MVP for SIH26006 (dry bulk to the East Coast of India).

## Run
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py                                    # single command; DB is created and the dataset loaded on first start
python demo_workflow.py                                 # headless end-to-end demo -> exports/demo_report.pdf
pytest -q tests
```

## Fallbacks (never presented as the full model)
| Component | Full | Fallback when package is missing |
|---|---|---|
| Quantile model | CatBoost MultiQuantile (P10/P50/P90) | sklearn GradientBoosting quantile x3 |
| Decomposition | rolling-origin PyEMD (s<=t) | EMD features omitted |
| Explanations | SHAP TreeExplainer per quantile | impurity importance per quantile |
| ARIMA baseline | statsmodels ARIMA(1,0,0) | AR(1) by least squares |
| Port waiting | LightGBM (needs uploaded history) | HistGradientBoosting; otherwise SCENARIO inputs |
| MILP | PuLP + HiGHS | scipy.optimize.milp (HiGHS), same formulation |
The active engine is printed on every page and in the PDF. **Settings** shows what is installed.

## Data integrity
* Dataset v2 is copied unmodified to `data/`; sha256 and row counts are in the catalogue. Targets (`y_*`) and provenance flags are never features (checked in `tests/`).
* Chronological splits from the `split` column; production forecast uses only past rows; imputation medians come from train only.
* 9 unverified 2026 BDI closes are kept and flagged. BDRY (D3) is not used as BDI. Annual port data is never interpolated.
* D6-D8 are empty by design. The **Demonstration pack** (Vessel Management -> Load DEMONSTRATION values) fills illustrative, clearly labelled `DEMO_ASSUMPTION` values. Every recommendation is labelled DEMONSTRATION unless all vessel/port records are OFFICIAL/USER_VERIFIED and freight quotes are yours.
* No waiting-time history exists in the package: Port Congestion shows editable SCENARIO values, not predictions.

## Modelling assumptions you should review (all in code, all editable)
* P10/P50/P90 scenario probabilities 0.3/0.4/0.3 (`config.py`) - the report leaves these open.
* Freight scenarios = your quote x (BDI scenario / BDI now)^beta (beta=1). This is a proxy mapping, not an official relationship.
* Freight quotes are hire-basis; bunkers are added once (set bunker price 0 for all-in quotes). Ballast leg burn = laden burn.
* Period charter = quote x (1 + 5%); FFA = scenario analysis only (no execution).
* Policy backtest (VoF) uses an illustrative freight scale; it measures decision value on the proxy, not real savings.

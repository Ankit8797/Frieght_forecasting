"""Port waiting-time module.
No historical waiting-time data ships with the package (only annual throughput). Two modes:
  * SCENARIO: editable base waiting days per port x monsoon/cyclone multipliers (clearly labelled, not a prediction).
  * TRAINED : user uploads a CSV (port, month, wait_days, queue_vessels, ...) -> LightGBM (fallback: sklearn HistGradientBoosting).
"""
import numpy as np, pandas as pd
import config
try:
    import lightgbm as lgb; HAS_LGB = True
except Exception: HAS_LGB = False

MONSOON = {6, 7, 8, 9}; CYCLONE = {10, 11, 12}
DEFAULT_SCENARIO = {p: 2.0 for p in config.PORTS}   # DEMO assumption: 2 days everywhere; user must replace with IPA data

def season_factor(month, monsoon_mult=1.5, cyclone_mult=1.3):
    return monsoon_mult if month in MONSOON else cyclone_mult if month in CYCLONE else 1.0

def scenario_wait(base_days, month, congestion=1.0, monsoon_mult=1.5, cyclone_mult=1.3):
    """Expected waiting days (low/mid/high) for a month. label=SCENARIO."""
    mid = base_days * congestion * season_factor(month, monsoon_mult, cyclone_mult)
    return dict(low=0.5 * mid, mid=mid, high=2.0 * mid, label="SCENARIO (manual assumption, not a model prediction)")

def demurrage(wait_days, rate_usd_day):
    return None if rate_usd_day is None else float(wait_days) * float(rate_usd_day)

def risk_label(mid_days):
    return "Low" if mid_days < 2 else "Moderate" if mid_days < 4 else "High"

def train(df, features=("queue_vessels", "month", "monsoon", "dwt", "turnaround_days")):
    """Chronological 80/20 split; reports RMSE per port (no MAPE: zero waits are valid)."""
    d = df.sort_values("month").reset_index(drop=True).copy()
    d["monsoon"] = d["month"].str[5:7].astype(int).isin(MONSOON).astype(int); d["mon"] = d["month"].str[5:7].astype(int)
    feats = [f for f in features if f in d.columns or f == "month"]; feats = [("mon" if f == "month" else f) for f in feats]
    d["port_code"] = d["port"].astype("category").cat.codes; feats.append("port_code")
    n = int(len(d) * 0.8); tr, te = d.iloc[:n], d.iloc[n:]
    if HAS_LGB:
        m = lgb.LGBMRegressor(n_estimators=300, learning_rate=0.05, num_leaves=15, min_child_samples=5, random_state=config.SEED, verbose=-1); eng = "LightGBM"
    else:
        from sklearn.ensemble import HistGradientBoostingRegressor
        m = HistGradientBoostingRegressor(random_state=config.SEED); eng = "FALLBACK: sklearn HistGradientBoosting (not LightGBM)"
    m.fit(tr[feats], tr["wait_days"]); p = m.predict(te[feats])
    rm = {port: float(np.sqrt(np.mean((g["wait_days"] - p[te.index.get_indexer(g.index)]) ** 2))) for port, g in te.groupby("port")}
    return dict(model=m, features=feats, engine=eng, rmse_by_port=rm, rmse=float(np.sqrt(np.mean((te["wait_days"] - p) ** 2))), n_test=len(te))

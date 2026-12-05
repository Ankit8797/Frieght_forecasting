"""Load the SIH26006 dataset package. Flags/targets are never used as features; no future data enters features."""
import json
import pandas as pd
import config

FLAG_COLS = ["bdi_close_verified", "bdi_close_source", "bdi_close_verification", "wb_sa_coal_ref_month_is_estimate",
             "wb_iron_ore_lr3_uses_contract_era", "stale_row", "n_ffilled_cols"]

def _csv(name, **kw):
    return pd.read_csv(config.DATASETS / name, **kw)

def feature_sets():
    return json.load(open(config.DOCS / "feature_sets.json"))

def load_d1():
    return _csv("D1_bdi_monthly_features.csv")

def load_d4c():
    return _csv("D4c_commodity_monthly_features.csv")

def load_d4b():
    return _csv("D4b_commodity_focus_monthly.csv")

def load_d5b():
    return _csv("D5b_port_annual_wide.csv")

def load_d5a():
    return _csv("D5a_port_annual_long.csv")

def load_d3(freq="daily"):
    return _csv("D3a_proxy_daily_features.csv" if freq == "daily" else "D3b_proxy_weekly_features.csv", parse_dates=["date"])

def d1_features():
    """Recommended D1 feature list (docs/feature_sets.json). Raises if a target or flag leaks in."""
    cols = feature_sets()["D1"]["recommended"]
    bad = [c for c in cols if c.startswith("y_") or c in FLAG_COLS]
    if bad:
        raise ValueError(f"Target/flag columns in feature set: {bad}")
    return cols

def d4c_features():
    d = load_d4c()
    cols = feature_sets()["D4c"]["features"]
    bad = [c for c in cols if c.startswith("y_") or c in FLAG_COLS]
    if bad:
        raise ValueError(f"Target/flag columns in feature set: {bad}")
    return [c for c in cols if c in d.columns]

def check_no_leakage(df, feats, targets=None):
    """Chronological order, split order train<val<test, and no target in the features."""
    issues = []
    if not df["month"].is_monotonic_increasing:
        issues.append("rows not sorted by month")
    order = {"train": 0, "val": 1, "test": 2}
    sp = df["split"].map(order).dropna()
    if not sp.is_monotonic_increasing:
        issues.append("split labels are not chronological")
    if any(c.startswith("y_") for c in feats):
        issues.append("target column used as feature")
    if targets and set(targets) & set(feats):
        issues.append("target in features")
    return issues

def latest_prices():
    """Latest monthly commodity prices (USD) from D4b with provenance flags."""
    d = load_d4b().iloc[-1]
    return {"month": d["month"], "coal_aus": float(d["coal_australian_usd_mt"]), "coal_sa": float(d["coal_south_african_usd_mt"]),
            "iron_ore": float(d["iron_ore_cfr_spot_usd_dmtu"]), "brent": float(d["crude_oil_brent_usd_bbl"]),
            "coal_sa_is_estimate": bool(d["coal_south_african_is_estimate"]), "coal_aus_basis": d["coal_australian_basis"]}

def reference_template(name):
    return pd.read_csv(config.DATA / "reference_templates" / name)

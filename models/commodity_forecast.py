"""Next-month commodity price forecasts (D4c targets y_lr1_*), same quantile engine as freight."""
import numpy as np
from services import data_loader as dl
from models import freight_forecast as ff

TARGETS = {"coal_aus": ("y_lr1_coal_aus", "coal_aus_log", "Australian coal"), "coal_sa": ("y_lr1_coal_sa", "coal_sa_log", "South African coal"),
           "iron_ore": ("y_lr1_iron_ore", "iron_ore_log", "Iron ore"), "brent": ("y_lr1_brent", "brent_log", "Brent crude")}

def _prep(df, key):
    t, logc, _ = TARGETS[key]; d = df.copy(); d["_lvl"] = np.exp(d[logc]); return d, t

def run_all(include_backtest=True):
    d = dl.load_d4c(); f = dl.d4c_features(); out = {}
    for k, (t, logc, name) in TARGETS.items():
        dd, t = _prep(d, k)
        issues = dl.check_no_leakage(dd, f, [t])
        if issues: raise ValueError(issues)
        fc = ff.forecast_next(dd, f, target=t, level_col="_lvl", use_emd=False)
        out[k] = dict(name=name, forecast=fc, backtest=ff.backtest(dd, f, target=t, level_col="_lvl", use_emd=False) if include_backtest else None,
                      note="coal_sa contains estimated months (flagged is_estimate)" if k == "coal_sa" else "")
    return out

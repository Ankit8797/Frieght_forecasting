"""Value-of-Forecast backtest: spot vs deterministic (P50) vs probabilistic (P10/P50/P90 + CVaR) vs perfect-foresight Oracle.
Each month t the importer needs one cargo next month and picks one of: CHARTER_NOW (fix f_t), WAIT (pay realised f_{t+1}), PERIOD (trailing-12m mean x (1+premium)).
Freight is a PROXY: f = f_ref * BDI / BDI_ref (ref = train median). Absolute USD/t is illustrative; the policy ranking depends on BDI dynamics only."""
import numpy as np
import config
from optimization import cvar_optimizer as co

OPTIONS = ["Charter now", "Wait (spot next month)", "Period charter"]

def run(bt, split="test", f_ref=18.0, premium=0.05, lam=0.5, alpha=0.9, probs=config.SCENARIO_PROBS, bdi_hist=None):
    """bt: output of freight_forecast.backtest(). bdi_hist: Series of BDI closes by month (to build trailing means)."""
    P = bt["preds"][split]; months = bt["dates"][split]; base, y, Q = P["base"], P["actual"], P["Q"]
    ref = float(np.median(bdi_hist.values[: bdi_hist.index.get_loc(months[0])])) if bdi_hist is not None else float(np.median(base))
    f = lambda b: f_ref * np.asarray(b) / ref
    ft, fn = f(base), f(base * np.exp(y))
    trail = np.array([f(bdi_hist.iloc[max(0, bdi_hist.index.get_loc(m) - 11): bdi_hist.index.get_loc(m) + 1].values).mean() for m in months]) if bdi_hist is not None else ft
    per = trail * (1 + premium); probs = np.asarray(probs)
    real = np.column_stack([ft, fn, per])                       # realised cost of each option, USD/t
    spot = fn
    det_choice = np.argmin(np.column_stack([ft, f(base * np.exp(Q[:, 1])), per]), axis=1)
    pr_choice = np.empty(len(base), int)
    for i in range(len(base)):
        scen = [np.full(3, ft[i]), f(base[i] * np.exp(Q[i])), np.full(3, per[i])]
        pr_choice[i] = int(np.argmin([co.objective(s, probs, alpha, lam) for s in scen]))
    pick = lambda ch: real[np.arange(len(ch)), ch]
    cost = dict(spot=spot, deterministic=pick(det_choice), probabilistic=pick(pr_choice), oracle=real.min(1))
    m = {k: float(v.mean()) for k, v in cost.items()}
    vof = lambda b: m[b] - m["probabilistic"]
    cap = lambda b: (m[b] - m["probabilistic"]) / (m[b] - m["oracle"]) if m[b] > m["oracle"] + 1e-12 else float("nan")
    return dict(mean_cost=m, VoF_vs_spot=vof("spot"), VoF_vs_deterministic=vof("deterministic"), capture_vs_spot=cap("spot"), capture_vs_deterministic=cap("deterministic"),
                choices={"deterministic": [OPTIONS[i] for i in det_choice], "probabilistic": [OPTIONS[i] for i in pr_choice]}, months=months, cost=cost, n=len(base),
                note="PROXY backtest: freight = f_ref x BDI/BDI_ref (illustrative scale); not an operational saving.")

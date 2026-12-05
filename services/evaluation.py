"""Forecast metrics (RMSE, MAE, MAPE, pinball, PICP, MIW)."""
import numpy as np

def rmse(y, p): y, p = np.asarray(y, float), np.asarray(p, float); return float(np.sqrt(np.mean((y - p) ** 2)))
def mae(y, p): y, p = np.asarray(y, float), np.asarray(p, float); return float(np.mean(np.abs(y - p)))
def mape(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    m = y != 0
    return float(100 * np.mean(np.abs((y[m] - p[m]) / y[m]))) if m.any() else float("nan")
def pinball(y, q, tau):
    y, q = np.asarray(y, float), np.asarray(q, float); d = y - q
    return float(np.mean(np.maximum(tau * d, (tau - 1) * d)))
def mean_pinball(y, Q, taus=(0.1, 0.5, 0.9)):
    return float(np.mean([pinball(y, Q[:, i], t) for i, t in enumerate(taus)]))
def picp(y, lo, hi):
    y = np.asarray(y, float); return float(np.mean((y >= np.asarray(lo)) & (y <= np.asarray(hi))))
def miw(lo, hi): return float(np.mean(np.asarray(hi, float) - np.asarray(lo, float)))
def rearrange(Q):
    """Monotone rearrangement (Chernozhukov et al.): sort quantiles per row so P10<=P50<=P90."""
    return np.sort(np.asarray(Q, float), axis=1)

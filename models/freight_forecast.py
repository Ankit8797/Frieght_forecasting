"""Probabilistic forecaster for next-month log returns (BDI y_lr1, or any D4c target).

Primary: rolling-origin PyEMD features + CatBoost MultiQuantile.  Fallbacks (always reported in `engine`):
  - no PyEMD  -> EMD features omitted
  - no CatBoost -> three scikit-learn GradientBoosting quantile models (NOT CatBoost)
Baselines: random walk (zero return), AR(1)/ARIMA, RandomForest, RBF-SVR.
"""
import numpy as np, pandas as pd, warnings
import config
from services import evaluation as ev, data_loader as dl

try:
    from catboost import CatBoostRegressor; HAS_CB = True
except Exception: HAS_CB = False
try:
    from PyEMD import EMD; HAS_EMD = True
except Exception: HAS_EMD = False
try:
    from statsmodels.tsa.arima.model import ARIMA; HAS_SM = True
except Exception: HAS_SM = False

def rolling_emd_features(series, k=3, min_obs=36):
    """For each origin t, decompose series[:t+1] ONLY (s<=t) and keep the last value of the first k IMFs plus the residual."""
    s = np.asarray(series, float); out = np.full((len(s), k + 1), np.nan); emd = EMD()
    for t in range(min_obs, len(s)):
        imfs = emd.emd(s[: t + 1])
        n = imfs.shape[0]
        for j in range(min(k, n)): out[t, j] = imfs[j, -1]
        out[t, k] = imfs[min(k, n):, -1].sum() if n > k else 0.0
    return pd.DataFrame(out, columns=[f"imf{j+1}" for j in range(k)] + ["emd_resid"])

class QuantileForecaster:
    def __init__(self, quantiles=config.QUANTILES, seed=config.SEED):
        self.q, self.seed = list(quantiles), seed
        self.engine = "CatBoost MultiQuantile" if HAS_CB else "FALLBACK: sklearn GradientBoosting quantile (not CatBoost)"
    def fit(self, X, y):
        self.cols = list(X.columns); Xv = X.values
        if HAS_CB:
            self.m = CatBoostRegressor(loss_function="MultiQuantile:alpha=" + ",".join(map(str, self.q)), iterations=300, depth=4,
                                       learning_rate=0.05, random_seed=self.seed, verbose=0)
            self.m.fit(Xv, np.asarray(y).reshape(-1, 1) if False else y)
        else:
            from sklearn.ensemble import GradientBoostingRegressor
            self.ms = [GradientBoostingRegressor(loss="quantile", alpha=a, n_estimators=150, max_depth=2, learning_rate=0.05,
                                                 subsample=0.8, random_state=self.seed).fit(Xv, y) for a in self.q]
        return self
    def predict(self, X):
        Xv = X[self.cols].values
        Q = np.asarray(self.m.predict(Xv)) if HAS_CB else np.column_stack([m.predict(Xv) for m in self.ms])
        return ev.rearrange(Q)

def _impute(train, other):
    """Median imputation fitted on TRAIN only (no look-ahead)."""
    med = train.median()
    return train.fillna(med), [o.fillna(med) for o in other]

def build_xy(df, feats, target, use_emd=True, level_col="bdi_log"):
    X = df[feats].copy()
    notes = []
    if use_emd and HAS_EMD and level_col in df:
        X = pd.concat([X, rolling_emd_features(df[level_col].values).set_index(df.index)], axis=1); notes.append("rolling-origin PyEMD features (s<=t)")
    elif use_emd:
        notes.append("PyEMD not installed: EMD features omitted")
    return X, notes

def backtest(df, feats, target="y_lr1", level_col="bdi_close", use_emd=True):
    """Fit on train, evaluate on val+test. Returns dict of per-model predictions and metrics."""
    lab = df[df["split"].isin(["train", "val", "test"])].reset_index(drop=True)
    X, notes = build_xy(lab, feats, target, use_emd)
    tr, va, te = [lab["split"] == s for s in ("train", "val", "test")]
    Xtr, (Xva, Xte) = _impute(X[tr], [X[va], X[te]])
    y = lab[target]; res = {"notes": notes, "engine": None, "dates": {}, "preds": {}}
    qf = QuantileForecaster().fit(Xtr, y[tr]); res["engine"] = qf.engine
    out = {}
    for name, Xs, mask in (("val", Xva, va), ("test", Xte, te)):
        yt = y[mask].values; base = lab.loc[mask, level_col].values
        Q = qf.predict(Xs); lv = base[:, None] * np.exp(Q); ylev = base * np.exp(yt)
        m = {"quantile_model": dict(RMSE_logret=ev.rmse(yt, Q[:, 1]), MAE_logret=ev.mae(yt, Q[:, 1]), RMSE_level=ev.rmse(ylev, lv[:, 1]),
             MAE_level=ev.mae(ylev, lv[:, 1]), MAPE_level=ev.mape(ylev, lv[:, 1]), Pinball=ev.mean_pinball(yt, Q), PICP=ev.picp(yt, Q[:, 0], Q[:, 2]), MIW_logret=ev.miw(Q[:, 0], Q[:, 2]),
             MIW_level=ev.miw(lv[:, 0], lv[:, 2]), engine=qf.engine)}
        preds = {"quantile_model": Q[:, 1]}
        preds["random_walk"] = np.zeros_like(yt)
        preds.update(_baselines(Xtr, y[tr], Xs, lab, mask, tr))
        for k, p in preds.items():
            if k == "quantile_model": continue
            m[k] = dict(RMSE_logret=ev.rmse(yt, p), MAE_logret=ev.mae(yt, p), RMSE_level=ev.rmse(ylev, base * np.exp(p)), MAE_level=ev.mae(ylev, base * np.exp(p)), MAPE_level=ev.mape(ylev, base * np.exp(p)))
        out[name] = m; res["dates"][name] = lab.loc[mask, "month"].tolist()
        res["preds"][name] = dict(actual=yt, Q=Q, base=base)
    res["metrics"] = out
    return res

def _baselines(Xtr, ytr, Xs, lab, mask, tr):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.svm import SVR
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    P = {}
    P["random_forest"] = RandomForestRegressor(300, min_samples_leaf=5, random_state=config.SEED).fit(Xtr, ytr).predict(Xs)
    P["rbf_svr"] = make_pipeline(StandardScaler(), SVR(C=0.5, epsilon=0.02)).fit(Xtr, ytr).predict(Xs)
    # ARIMA on the 1-month return series: AR(1) with a one-step-ahead rolling forecast (no look-ahead beyond origin)
    r = lab["bdi_lr1"].values if "bdi_lr1" in lab else None
    if r is not None:
        idx = np.where(mask.values)[0]; preds = []
        for i in idx:
            hist = r[: i + 1]; hist = hist[~np.isnan(hist)]
            if HAS_SM:
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore"); preds.append(float(ARIMA(hist[-120:], order=(1, 0, 0)).fit().forecast(1)[0]))
                    continue
                except Exception: pass
            x0, x1 = hist[:-1], hist[1:]; b = np.polyfit(x0, x1, 1); preds.append(float(b[0] * hist[-1] + b[1]))
        P["arima" if HAS_SM else "ar1_fallback"] = np.array(preds)
    return P

def forecast_next(df, feats, target="y_lr1", level_col="bdi_close", use_emd=True):
    """Production forecast: fit on ALL labelled rows (all in the past), predict the 'inference' row (next month)."""
    X, notes = build_xy(df, feats, target, use_emd)
    lab = df["split"].isin(["train", "val", "test"]) & df[target].notna(); inf = df["split"] == "inference"
    Xl, (Xi,) = _impute(X[lab], [X[inf]])
    qf = QuantileForecaster().fit(Xl, df.loc[lab, target]); Q = qf.predict(Xi)[0]
    base = float(df.loc[inf, level_col].iloc[0]) if level_col in df else float("nan")
    return dict(origin=df.loc[inf, "month"].iloc[0], base=base, logret_q=Q, level_q=base * np.exp(Q), engine=qf.engine, notes=notes, model=qf, X_inf=Xi, X_train=Xl)

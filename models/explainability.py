"""Per-quantile explanations. SHAP TreeExplainer when CatBoost+SHAP are present; otherwise labelled permutation importance."""
import numpy as np, pandas as pd
import config
try:
    import shap; HAS_SHAP = True
except Exception: HAS_SHAP = False
from models import freight_forecast as ff

def explain(model, X, y=None, max_rows=200):
    """Return (DataFrame feature x quantile mean|SHAP| or importance, method_label)."""
    cols = model.cols; X = X[cols].tail(max_rows)
    if HAS_SHAP and ff.HAS_CB:
        sv = shap.TreeExplainer(model.m).shap_values(X.values)
        sv = np.asarray(sv)   # CatBoost MultiQuantile -> one set of values per quantile
        if sv.ndim == 3:
            imp = {f"P{int(q*100)}": np.abs(sv[:, :, i] if sv.shape[1] == len(cols) else sv[i]).mean(0) for i, q in enumerate(model.q)}
            return pd.DataFrame(imp, index=cols), "SHAP TreeExplainer (per quantile)"
    if hasattr(model, "ms"):   # fallback: one sklearn model per quantile
        imp = {f"P{int(q*100)}": m.feature_importances_ for q, m in zip(model.q, model.ms)}
        return pd.DataFrame(imp, index=cols), "FALLBACK: impurity importance per quantile (not SHAP)"
    raise RuntimeError("No explainable model available")

import streamlit as st, pandas as pd, platform
import config
from pages._common import *

def render():
    st.title("Data Management"); st.subheader("Dataset catalogue"); st.dataframe(db.df("SELECT code,file_name,frequency,date_from,date_to,row_count,use_label,validation_status,substr(sha256,1,12) sha FROM dataset"), hide_index=True)
    d = dl.load_d1(); issues = dl.check_no_leakage(d, dl.d1_features()) + dl.check_no_leakage(dl.load_d4c(), dl.d4c_features())
    st.success("Leakage checks passed: targets and provenance flags are not features; splits are chronological.") if not issues else st.error(issues)
    unv = d[~d["bdi_close_verified"].astype(bool)]; st.warning(f"{len(unv)} BDI closes ({unv.month.min()} to {unv.month.max()}) are single-source and flagged UNVERIFIED. They are kept, not replaced.")
    st.subheader("Reference templates (D6-D8, empty by design)")
    for f in ["D6_vessel_reference_TEMPLATE.csv", "D7_lane_reference_TEMPLATE.csv", "D8_port_reference_TEMPLATE.csv"]: st.dataframe(dl.reference_template(f), hide_index=True)
    st.subheader("Recent model runs"); st.dataframe(db.df("SELECT run_id,model_name,target,model_version,is_fallback,created_at FROM model_run ORDER BY run_id DESC LIMIT 10"), hide_index=True)
    st.subheader("Recent optimisation runs"); st.dataframe(db.df("SELECT opt_id,demand_tonnes,risk_lambda,alpha,mode,solver,created_at FROM optimisation_run ORDER BY opt_id DESC LIMIT 10"), hide_index=True)

def render_settings():
    from models import freight_forecast as ff, explainability as ex, port_waiting as pw
    import importlib.util as u
    st.title("Settings"); st.write(f"Model version `{config.MODEL_VERSION}` | seed {config.SEED} | Python {platform.python_version()}")
    st.write("Scenario probabilities for P10/P50/P90:", config.SCENARIO_PROBS, "(assumption - edit `config.py`).")
    rows = [(n, "available" if u.find_spec(m) else "MISSING -> fallback") for n, m in [("CatBoost", "catboost"), ("LightGBM", "lightgbm"), ("SHAP", "shap"), ("PyEMD", "PyEMD"), ("PuLP", "pulp"), ("HiGHS (highspy)", "highspy"), ("statsmodels", "statsmodels"), ("Plotly", "plotly")]]
    st.dataframe(pd.DataFrame(rows, columns=["Package", "Status"]), hide_index=True)

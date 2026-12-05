import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
import config
from services import data_loader as dl
from models import freight_forecast as ff, commodity_forecast as cf, explainability as ex
from database import db

@st.cache_resource(show_spinner="Training probabilistic freight model (rolling-origin)...")
def freight_bundle(use_emd=True):
    d = dl.load_d1(); f = dl.d1_features(); issues = dl.check_no_leakage(d, f)
    if issues: raise ValueError(issues)
    nxt = ff.forecast_next(d, f, use_emd=use_emd); bt = ff.backtest(d, f, use_emd=use_emd)
    imp, label = ex.explain(nxt["model"], nxt["X_train"])
    rid = db.log_model_run("quantile_model", "y_lr1", 1, d.loc[d.split == "test", "month"].max(), {"engine": nxt["engine"], "notes": nxt["notes"]}, "FALLBACK" in nxt["engine"])
    db.execute("INSERT INTO forecast(run_id,origin_date,target_date,p10,p50,p90) VALUES(?,?,?,?,?,?)", (rid, nxt["origin"], "next month", *map(float, nxt["level_q"])))
    return dict(d=d, nxt=nxt, bt=bt, imp=imp, imp_label=label)

@st.cache_resource(show_spinner="Training commodity forecasts...")
def commodity_bundle(): return cf.run_all()

def kpi(label, value, sub=""):
    st.markdown(f"<div class='kpi'><div class='kl'>{label}</div><div class='kv'>{value}</div><div class='ks'>{sub}</div></div>", unsafe_allow_html=True)

def badge(text, kind="warn"):
    st.markdown(f"<span class='badge {kind}'>{text}</span>", unsafe_allow_html=True)

def engine_banner(engine):
    if "FALLBACK" in engine: st.warning(f"Model engine: **{engine}**. Install `requirements.txt` to use CatBoost/LightGBM/SHAP. Results below are NOT CatBoost results.")
    else: st.success(f"Model engine: {engine}")

def style(fig, h=380):
    fig.update_layout(
        height=h,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="white",
        plot_bgcolor="#F8FAFC",
        font=dict(family="Inter, Segoe UI, sans-serif", color=config.THEME["ink"]),
        title_font=dict(color=config.THEME["navy"]),
        legend=dict(font=dict(color=config.THEME["ink"])),
    )
    fig.update_xaxes(title_font=dict(color=config.THEME["ink"]), tickfont=dict(color="#334155"), gridcolor="#E2E8F0")
    fig.update_yaxes(title_font=dict(color=config.THEME["ink"]), tickfont=dict(color="#334155"), gridcolor="#E2E8F0")
    return fig

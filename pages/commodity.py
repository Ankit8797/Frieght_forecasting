import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
from pages._common import *
from models.commodity_forecast import TARGETS

def render():
    st.title("Commodity Intelligence"); cm = commodity_bundle(); d = dl.load_d4c()
    engine_banner(next(iter(cm.values()))["forecast"]["engine"])
    k = st.selectbox("Commodity", list(cm), format_func=lambda x: cm[x]["name"]); v = cm[k]; f = v["forecast"]; t, logc, _ = TARGETS[k]
    hist = np.exp(d[logc]); q = f["level_q"]
    c = st.columns(3)
    for col, lab, val in zip(c, ["P10", "P50", "P90"], q):
        with col: kpi(f"{lab} next month", f"{val:,.1f}", "USD (see unit in data dictionary)")
    fig = go.Figure(); fig.add_scatter(x=d["month"].tail(72), y=hist.tail(72), name="Price", line=dict(color="#0B1F3A"))
    fig.add_scatter(x=[str(pd.Period(f["origin"], "M") + 1)] * 3, y=q, mode="markers", name="P10/P50/P90", marker=dict(color="#14B8A6", size=10))
    st.plotly_chart(style(fig.update_layout(title=f"{v['name']} - last 72 months and next-month forecast")), use_container_width=True)
    m = pd.DataFrame(v["backtest"]["metrics"]["test"]).T.drop(columns=["engine"], errors="ignore")[["RMSE_logret", "MAE_logret", "MAPE_level"]]
    st.subheader("Test-split accuracy vs baselines"); st.dataframe(m.round(3))
    if m["RMSE_logret"].idxmin() != "quantile_model": st.warning(f"On this series the quantile model is NOT the lowest-RMSE model ({m['RMSE_logret'].idxmin()} is). Treat the forecast accordingly.")
    if v["note"]: st.caption(v["note"])
    st.caption("Values for month t are used only from `available_from` (month t+1) - already encoded in the D4c feature rows.")

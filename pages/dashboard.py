import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
from pages._common import *

def render():
    st.title("Overview"); st.caption("Predict Freight. Optimize Chartering. Reduce Landed Cost.")
    b = freight_bundle(); d, n = b["d"], b["nxt"]; q = n["level_q"]; last = d.iloc[-1]
    engine_banner(n["engine"])
    direction = "Rising" if q[1] > n["base"] * 1.03 else "Falling" if q[1] < n["base"] * 0.97 else "Flat"
    vol = d["bdi_vol12"].dropna(); pct = float((vol < vol.iloc[-1]).mean() * 100)
    risk = "High" if pct > 75 else "Moderate" if pct > 40 else "Low"
    c = st.columns(5)
    with c[0]: kpi("Latest BDI", f"{n['base']:,.0f}", f"{n['origin']}" + ("  (unverified close)" if not bool(last["bdi_close_verified"]) else ""))
    with c[1]: kpi("Next-month BDI (P50)", f"{q[1]:,.0f}", f"{(q[1]/n['base']-1)*100:+.1f}% vs latest")
    with c[2]: kpi("P10 - P90 range", f"{q[0]:,.0f} - {q[2]:,.0f}", "80% interval (uncalibrated on 45 test months)")
    with c[3]: kpi("Market direction", direction, "median forecast vs latest")
    with c[4]: kpi("Volatility risk", risk, f"12m vol at {pct:.0f}th percentile of history")
    h = d.tail(60); fig = go.Figure(); fig.add_scatter(x=h["month"], y=h["bdi_close"], name="BDI close", line=dict(color="#0B1F3A"))
    nm = pd.Period(n["origin"], "M") + 1
    fig.add_scatter(x=[n["origin"], str(nm)], y=[n["base"], q[2]], line=dict(width=0), showlegend=False); fig.add_scatter(x=[n["origin"], str(nm)], y=[n["base"], q[0]], fill="tonexty", fillcolor="rgba(20,184,166,.25)", line=dict(width=0), name="P10-P90")
    fig.add_scatter(x=[n["origin"], str(nm)], y=[n["base"], q[1]], name="P50", line=dict(color="#14B8A6", dash="dash"))
    st.plotly_chart(style(fig.update_layout(title="BDI, last 60 months and next-month forecast")), use_container_width=True)
    cm = commodity_bundle(); c2 = st.columns(4)
    for i, (k, v) in enumerate(cm.items()):
        f = v["forecast"]
        with c2[i]: kpi(v["name"], f"{f['level_q'][1]:,.1f}", f"P10 {f['level_q'][0]:,.1f} / P90 {f['level_q'][2]:,.1f}" + (" (est. months in history)" if k == "coal_sa" else ""))
    t = dl.load_d5b(); fig2 = go.Figure(); fig2.add_bar(x=t["fiscal_year"], y=t["focus4_total_mmt"], marker_color="#0E7490")
    st.plotly_chart(style(fig2.update_layout(title="Annual traffic, four focus East Coast ports (MMT, context only - never interpolated)"), 300), use_container_width=True)
    st.info("The freight series is the Baltic Dry Index (public proxy), not the S8_58 route. Last data month: " + n["origin"])

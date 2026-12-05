import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
from pages._common import *

def render():
    st.title("Freight Forecasting"); st.caption("Target: next-month BDI log return (y_lr1) -> converted to BDI level. Chronological split: train to 2019-12, validation 2020-22, test from 2023.")
    use_emd = st.toggle("Use rolling-origin PyEMD features (needs EMD-signal)", True)
    b = freight_bundle(use_emd); n, bt = b["nxt"], b["bt"]; engine_banner(n["engine"])
    for x in n["notes"] + bt["notes"]: st.caption("Note: " + x)
    q = n["level_q"]; st.subheader(f"Forecast for the month after {n['origin']}")
    st.dataframe(pd.DataFrame({"Quantile": ["P10", "P50", "P90"], "BDI": q.round(0), "Change vs latest %": ((q / n["base"] - 1) * 100).round(1)}), hide_index=True)
    sp = st.radio("Evaluation split", ["test", "val"], horizontal=True); P = bt["preds"][sp]; m = bt["dates"][sp]
    lv = P["base"][:, None] * np.exp(P["Q"]); act = P["base"] * np.exp(P["actual"])
    fig = go.Figure(); fig.add_scatter(x=m, y=lv[:, 2], line=dict(width=0), showlegend=False); fig.add_scatter(x=m, y=lv[:, 0], fill="tonexty", fillcolor="rgba(14,116,144,.2)", line=dict(width=0), name="P10-P90")
    fig.add_scatter(x=m, y=lv[:, 1], name="P50 forecast", line=dict(color="#14B8A6")); fig.add_scatter(x=m, y=act, name="Actual next-month BDI", line=dict(color="#0B1F3A"))
    st.plotly_chart(style(fig.update_layout(title=f"Predicted vs actual ({sp} split, out-of-sample)")), use_container_width=True)
    M = pd.DataFrame(bt["metrics"][sp]).T.drop(columns=["engine"], errors="ignore"); st.subheader("Metrics (quantile model vs baselines)"); st.dataframe(M.round(3))
    qm = bt["metrics"][sp]["quantile_model"]; st.write(f"PICP **{qm['PICP']:.2f}** (target 0.80) | mean interval width **{qm['MIW_level']:,.0f}** BDI points | mean pinball **{qm['Pinball']:.3f}**")
    best = M["RMSE_logret"].idxmin(); st.info(f"Lowest RMSE on log returns in this split: **{best}**. Differences between models are small on {len(m)} months; no model improvement is claimed beyond what is shown here.")
    st.subheader("What drives the forecast"); st.caption(b["imp_label"])
    imp = b["imp"].sort_values("P50", ascending=False).head(10)[::-1]; fig = go.Figure()
    for col, color in zip(imp.columns, ["#94A3B8", "#14B8A6", "#0B1F3A"]): fig.add_bar(y=imp.index, x=imp[col], name=col, orientation="h", marker_color=color)
    st.plotly_chart(style(fig.update_layout(barmode="group"), 420), use_container_width=True)
    st.caption("Feature attributions describe how the model reacts to inputs, not why freight rates move.")
    out = pd.DataFrame({"month": m, "actual": act, "p10": lv[:, 0], "p50": lv[:, 1], "p90": lv[:, 2]})
    st.download_button("Download forecast backtest (CSV)", out.to_csv(index=False), "freight_backtest.csv")

import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
from pages._common import *
from services import policy as pol

def render():
    st.title("Policy Comparison - Value of Forecast"); b = freight_bundle(); engine_banner(b["nxt"]["engine"])
    c = st.columns(4); sp = c[0].selectbox("Split", ["test", "val"]); lam = c[1].slider("lambda", 0.0, 5.0, 0.5, 0.1); prem = c[2].slider("Period premium", 0.0, 0.2, 0.05, 0.01); fref = c[3].number_input("Reference freight USD/t at median BDI", 1.0, 100.0, 18.0)
    r = pol.run(b["bt"], sp, f_ref=fref, premium=prem, lam=lam, bdi_hist=b["d"].set_index("month")["bdi_close"]); st.warning(r["note"])
    m = r["mean_cost"]; T = pd.DataFrame({"Policy": ["Spot (always wait)", "Deterministic (P50)", "Probabilistic (P10/50/90 + CVaR)", "Oracle (perfect foresight)"], "Mean cost USD/t": [m["spot"], m["deterministic"], m["probabilistic"], m["oracle"]]})
    st.dataframe(T.round(3), hide_index=True); st.plotly_chart(style(go.Figure(go.Bar(x=T.Policy, y=T["Mean cost USD/t"], marker_color=["#94A3B8", "#0E7490", "#14B8A6", "#0B1F3A"])).update_layout(yaxis_range=[min(m.values()) * 0.9, max(m.values()) * 1.02]), 320), use_container_width=True)
    c = st.columns(4)
    with c[0]: kpi("VoF vs Spot", f"{r['VoF_vs_spot']:+.2f} $/t", f"capture {r['capture_vs_spot']:.0%}")
    with c[1]: kpi("VoF vs Deterministic", f"{r['VoF_vs_deterministic']:+.2f} $/t", f"capture {r['capture_vs_deterministic']:.0%}" if np.isfinite(r['capture_vs_deterministic']) else "n/a")
    with c[2]: kpi("Months", r["n"], sp)
    with c[3]: kpi("Oracle gap", f"{m['probabilistic']-m['oracle']:.2f} $/t", "remaining to perfect foresight")
    st.caption("VoF vs Spot mostly reflects having a period/charter-now option at all; the cleaner test of forecast value is VoF vs Deterministic. Capture ratios are unstable when the denominator is small. Results are for the BDI proxy under an illustrative freight mapping and are not operational savings. Compare the val and test splits before drawing conclusions.")
    st.session_state["policy"] = T; st.session_state["policy_r"] = r
    st.subheader("Forecast accuracy"); st.dataframe(pd.DataFrame(b["bt"]["metrics"][sp]).T.drop(columns=["engine"], errors="ignore").round(3))

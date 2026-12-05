import streamlit as st, pandas as pd
from pages._common import *
from services import reports as rp

def render():
    st.title("Reports & Export"); b = freight_bundle(); n = b["nxt"]; cm = commodity_bundle(); S = []
    S.append(("Freight forecast (BDI proxy)", f"Engine: {n['engine']}\nOrigin month {n['origin']}: latest {n['base']:,.0f}; P10 {n['level_q'][0]:,.0f} / P50 {n['level_q'][1]:,.0f} / P90 {n['level_q'][2]:,.0f}."))
    S.append(("Commodity forecasts (P10/P50/P90)", pd.DataFrame([dict(Commodity=v["name"], P10=v["forecast"]["level_q"][0], P50=v["forecast"]["level_q"][1], P90=v["forecast"]["level_q"][2]) for v in cm.values()])))
    S.append((f"Feature drivers - {b['imp_label']}", b["imp"].sort_values("P50", ascending=False).head(10).round(3).reset_index().rename(columns={"index": "feature"})))
    if "port_wait" in st.session_state: S.append(("Port waiting scenarios (SCENARIO, not predictions)", st.session_state["port_wait"].round(1)))
    o = st.session_state.get("opt")
    if o:
        t = o["top"]; S.append((f"Chartering recommendation - mode {o['mode']}", f"Solver: {o['solver']}. Best: {o['best'].origin} / {o['best'].contract} / {o['best'].vessel} / {o['best'].port}. Expected TLC ${o['best'].E_tlc:,.2f}/t, total ${o['total_cost']:,.0f}, CVaR ${o['best'].cvar:,.2f}/t, expected demurrage ${o['demurrage_total']:,.0f}.\n" + rec_expl(o)))
        S.append(("Top 3 strategies", pd.DataFrame({"Origin": t.origin, "Contract": t.contract, "Vessel": t.vessel, "Port": t.port, "E[TLC] $/t": t.E_tlc, "CVaR $/t": t.cvar, "Basis": t.prov})))
        S.append(("Landed cost breakdown (USD/t, expected)", pd.DataFrame([{**{"strategy": f"{r.origin}/{r.vessel}/{r.port}"}, **r.parts} for _, r in t.iterrows()])))
    else: st.info("Run Charter Optimization first to include recommendations.")
    S.append(("Model evaluation (test split)", pd.DataFrame(b["bt"]["metrics"]["test"]).T.drop(columns=["engine"], errors="ignore").round(3).reset_index().rename(columns={"index": "model"})))
    if "policy" in st.session_state: S.append(("Policy comparison (proxy backtest)", st.session_state["policy"].round(3)))
    pdf = rp.build_pdf(S); st.download_button("Download PDF report", pdf, "cargopilot_report.pdf", "application/pdf")
    if o:
        st.download_button("Download recommendations (CSV)", rp.to_csv(o["top"].drop(columns=["costs", "parts"])), "recommendations.csv")
        st.download_button("Download all evaluated strategies (CSV)", rp.to_csv(o["all"].drop(columns=["costs", "parts"])), "all_strategies.csv")
    st.download_button("Download model metrics (CSV)", rp.to_csv(pd.DataFrame(b["bt"]["metrics"]["test"]).T.drop(columns=["engine"], errors="ignore").reset_index()), "metrics.csv")

def rec_expl(o):
    from services import recommendation as r; return r.explain_top(o)

import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
import config
from pages._common import *
from services import recommendation as rec

def render():
    st.title("Charter Optimization"); st.caption("Two-stage stochastic CVaR-MILP: min E[TLC] + lambda x CVaR_alpha(TLC), freight scenarios from the P10/P50/P90 forecast.")
    b = freight_bundle(); n = b["nxt"]; px = dl.latest_prices()
    src = st.radio("Master data source", ["Demonstration pack (illustrative)", "My saved master data (Vessel Management)"], horizontal=True)
    m = rec.demo_master() if src.startswith("Demo") else rec.db_master()
    with st.form("inp"):
        c = st.columns(3); commodity = c[0].selectbox("Commodity", ["Thermal coal", "Iron ore"]); qty = c[1].number_input("Required quantity (t)", 10000, 2000000, 100000, 5000)
        window = c[2].number_input("Delivery window (days from now)", 10, 180, 60)
        origins = st.multiselect("Candidate origins", config.ORIGINS, ["Australia", "South Africa"]); ports = st.multiselect("Discharge ports", config.PORTS, config.PORTS)
        c = st.columns(3); lam = c[0].slider("Risk aversion (lambda)", 0.0, 5.0, 0.5, 0.1); alpha = c[1].select_slider("CVaR confidence level", [0.8, 0.9, 0.95], 0.9)
        bunker = c[2].number_input("Bunker price (USD/t; 0 if quotes are all-in)", 0.0, 2000.0, 550.0, 10.0)
        contracts = st.multiselect("Contract types", config.CONTRACTS, config.CONTRACTS); st.markdown("**Origin inputs** (FOB in USD/t; blank = origin excluded, never invented)")
        od = {}; fq = {}
        for o in origins:
            c = st.columns(3); dflt = px["coal_aus"] if o == "Australia" else px["coal_sa"] if o == "South Africa" and commodity == "Thermal coal" else None
            fob = c[0].number_input(f"{o} FOB", 0.0, 1000.0, float(dflt) if dflt else 0.0, 1.0, key="f" + o, help="Defaults to latest D4b monthly price for Australia / South Africa coal; others must be entered."); dist = c[1].number_input(f"{o} distance to ECI (nm)", 0, 20000, rec.DEMO_DISTANCE_NM[o], 100, key="d" + o, help="Demo distance; replace with lane data (D7).")
            od[o] = dict(fob=fob or None, distance_nm=dist)
            c[2].caption("Freight quotes: leave blank to use DEMO quotes")
        qt = st.expander("Freight quotes you hold (USD/t, hire basis)")
        with qt:
            for o in origins:
                cc = st.columns(4)
                for i, vc in enumerate(config.VESSEL_CLASSES):
                    x = cc[i].number_input(f"{o}/{vc}", 0.0, 200.0, 0.0, 0.5, key=f"q{o}{vc}")
                    if x > 0: fq[(o, vc)] = x
        ms = st.slider("Max sources (cargo may be split)", 1, 3, 1); ok = st.form_submit_button("Run optimization")
    if not ok: st.stop()
    pw = st.session_state.get("port_wait")
    wait = {p: ([float(pw[pw.Port == p].Low_days.iloc[0]), float(pw[pw.Port == p].Expected_days.iloc[0]), float(pw[pw.Port == p].High_days.iloc[0])] if pw is not None and p in set(pw.Port) else [1.0, 2.0, 4.0]) for p in ports}
    if pw is None: st.caption("Waiting days: default scenario (1/2/4 days). Open Port Congestion to set your own.")
    inp = dict(quantity_t=qty, commodity=commodity, origins=origins, origin_data=od, contracts=contracts, vessels=m["vessels"], ports={p: m["ports"][p] for p in ports if p in m["ports"]},
               freight_quotes=fq, bdi_now=n["base"], bdi_scenarios=list(n["level_q"]), wait_days=wait, bunker_price_usd_t=bunker, delivery_window_days=window, alpha=alpha,
               risk_lambda=lam, max_sources=ms, hedge_ratio=0.5)
    out = rec.recommend(inp)
    if not out["ok"]:
        st.error(out["reason"]); st.dataframe(pd.DataFrame(out["blocked"], columns=["Origin", "Vessel", "Port", "Contract", "Why excluded"]), hide_index=True); st.stop()
    st.session_state["opt"] = out; st.session_state["opt_inp"] = inp
    (st.warning if out["mode"] == "DEMONSTRATION" else st.success)(f"Mode: **{out['mode']}**. " + ("Uses illustrative vessel/port/quote values - do NOT treat as an operational recommendation." if out["mode"] == "DEMONSTRATION" else "All inputs carry official/user-verified provenance."))
    best = out["best"]; c = st.columns(4)
    with c[0]: kpi("Recommended", f"{best.origin}", f"{best.vessel} -> {best.port}")
    with c[1]: kpi("Contract", best.contract, "FFA = scenario analysis only" if "FFA" in best.contract else "")
    with c[2]: kpi("Expected TLC", f"${best.E_tlc:,.2f}/t", f"total ${out['total_cost']:,.0f}")
    with c[3]: kpi("Tail cost (CVaR)", f"${best.cvar:,.2f}/t", f"expected demurrage ${out['demurrage_total']:,.0f}")
    st.success(rec.explain_top(out)); st.caption(f"Solver: {out['solver']}. MILP objective {out['milp_objective']:.3f} $/t.")
    top = out["top"]; T = pd.DataFrame({"Rank": range(1, len(top) + 1), "Origin": top.origin, "Contract": top.contract, "Vessel": top.vessel, "Port": top.port, "Voyages": top.voyages,
                                         "Expected TLC $/t": top.E_tlc, "CVaR $/t": top.cvar, "Risk-adj. objective": top.obj, "Compat.": top.compat, "Basis": top.prov})
    st.dataframe(T.round(2), hide_index=True)
    fig = go.Figure()
    for k in ["fob", "freight", "bunker", "port_dues", "lightering", "demurrage"]: fig.add_bar(x=[f"#{i+1} {r.origin}/{r.vessel}/{r.port}" for i, r in top.reset_index(drop=True).iterrows()], y=[r.parts[k] for _, r in top.iterrows()], name=k.replace("_", " "))
    st.plotly_chart(style(fig.update_layout(barmode="stack", title="Expected landed cost breakdown (USD/t)")), use_container_width=True)
    with st.expander(f"Excluded combinations ({len(out['blocked'])})"): st.dataframe(pd.DataFrame(out["blocked"], columns=["Origin", "Vessel", "Port", "Contract", "Why excluded"]), hide_index=True)

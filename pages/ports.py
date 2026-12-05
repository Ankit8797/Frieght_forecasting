import streamlit as st, numpy as np, pandas as pd, plotly.graph_objects as go
import config
from pages._common import *
from models import port_waiting as pw

def render():
    st.title("Port Congestion"); st.warning("No historical waiting-time data ships with the dataset (only annual throughput). Figures below are **SCENARIO inputs you control**, not predictions, unless you upload IPA/AIS history and train the model.")
    ports = db.df("SELECT * FROM port WHERE port_name IN (%s)" % ",".join("?" * len(config.PORTS)), tuple(config.PORTS))
    c = st.columns(4); month = c[0].selectbox("Month", range(1, 13), index=6); cong = c[1].slider("Congestion factor", 0.5, 3.0, 1.0, 0.1)
    mm = c[2].slider("Monsoon multiplier (Jun-Sep)", 1.0, 3.0, 1.5, 0.1); cm = c[3].slider("Cyclone multiplier (Oct-Dec)", 1.0, 3.0, 1.3, 0.1)
    rows = []
    for p in config.PORTS:
        r = ports[ports.port_name == p].iloc[0]
        base = st.sidebar.number_input(f"Base wait days - {p}", 0.0, 30.0, pw.DEFAULT_SCENARIO[p], 0.5, key=f"w_{p}")
        s = pw.scenario_wait(base, month, cong, mm, cm); rate = None if pd.isna(r.demurrage_usd_day) else float(r.demurrage_usd_day)
        rows.append(dict(Port=p, Low_days=s["low"], Expected_days=s["mid"], High_days=s["high"], Demurrage_rate_usd_day=rate,
                         Expected_demurrage_usd=pw.demurrage(s["mid"], rate), Congestion_risk=pw.risk_label(s["mid"]), Basis="SCENARIO"))
    T = pd.DataFrame(rows); st.dataframe(T.round(1), hide_index=True)
    if T["Demurrage_rate_usd_day"].isna().any(): st.info("Demurrage rate is empty for some ports - enter it under Vessel Management to see USD exposure.")
    st.plotly_chart(style(go.Figure(go.Bar(x=T.Port, y=T.Expected_days, marker_color="#0E7490")).update_layout(title="Expected anchorage waiting days (scenario)"), 300), use_container_width=True)
    st.session_state["port_wait"] = T
    st.subheader("Train the waiting-time model on your own data")
    st.caption("CSV columns: port, month (YYYY-MM), wait_days, optional queue_vessels, dwt, turnaround_days. Chronological 80/20 split; RMSE reported per port (no MAPE: zero waits are valid). Published waiting-time models reach only R2 ~0.33 - expect noise.")
    up = st.file_uploader("Upload port history", type="csv")
    if up:
        try:
            df = pd.read_csv(up); need = {"port", "month", "wait_days"}
            if not need <= set(df.columns): st.error(f"Missing columns: {need - set(df.columns)}")
            else:
                r = pw.train(df); st.success(f"Engine: {r['engine']} | overall RMSE {r['rmse']:.2f} days on {r['n_test']} held-out rows"); st.json(r["rmse_by_port"])
        except Exception as e: st.error(f"Could not train: {e}")

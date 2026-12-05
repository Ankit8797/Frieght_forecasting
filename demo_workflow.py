"""Headless end-to-end demo (no Streamlit): forecast -> port scenario -> landed cost -> CVaR-MILP -> PDF report.  python demo_workflow.py"""
import numpy as np, pandas as pd
import config
from database import db
from services import data_loader as dl, recommendation as rec, reports as rp, policy as pol
from models import freight_forecast as ff, port_waiting as pw, explainability as ex

def main(out_pdf=config.EXPORTS / "demo_report.pdf"):
    db.init_db(); d = dl.load_d1(); f = dl.d1_features(); assert dl.check_no_leakage(d, f) == []
    n = ff.forecast_next(d, f); bt = ff.backtest(d, f); imp, lab = ex.explain(n["model"], n["X_train"])
    print("Engine:", n["engine"], "|", n["notes"]); print("BDI", n["origin"], n["base"], "-> P10/50/90", n["level_q"].round(0))
    m = rec.demo_master(); px = dl.latest_prices()
    wait = {p: [v for v in (lambda s: (s["low"], s["mid"], s["high"]))(pw.scenario_wait(pw.DEFAULT_SCENARIO[p], 11))] for p in config.PORTS}
    inp = dict(quantity_t=100000, commodity="thermal coal", origins=["Australia", "South Africa"], contracts=config.CONTRACTS,
               origin_data={"Australia": dict(fob=px["coal_aus"], distance_nm=5300), "South Africa": dict(fob=px["coal_sa"], distance_nm=4900)},
               vessels=m["vessels"], ports=m["ports"], freight_quotes={}, bdi_now=n["base"], bdi_scenarios=list(n["level_q"]), wait_days=wait,
               bunker_price_usd_t=550.0, delivery_window_days=60, alpha=0.9, risk_lambda=0.5, hedge_ratio=0.5)
    o = rec.recommend(inp); print("Mode:", o["mode"], "| solver:", o["solver"]); print(o["top"][["origin", "contract", "vessel", "port", "E_tlc", "cvar", "obj"]].round(2).to_string())
    print(rec.explain_top(o))
    r = pol.run(bt, "test", bdi_hist=d.set_index("month")["bdi_close"]); print("Policy mean cost:", {k: round(v, 2) for k, v in r["mean_cost"].items()})
    t = o["top"]; pdf = rp.build_pdf([("Forecast", f"{n['engine']}: P10/50/90 = {n['level_q'].round(0)}"), (f"Recommendation ({o['mode']})", rec.explain_top(o)),
                                      ("Top 3", t[["origin", "contract", "vessel", "port", "E_tlc", "cvar"]]), ("Policy comparison (proxy)", pd.DataFrame([r["mean_cost"]]).round(3))])
    config.EXPORTS.mkdir(exist_ok=True); open(out_pdf, "wb").write(pdf); print("PDF:", out_pdf, len(pdf), "bytes")

if __name__ == "__main__": main()

"""Builds the strategy set (origin x contract x vessel x port), runs the CVaR-MILP and ranks strategies.
DEMO_PACK holds ILLUSTRATIVE placeholders (value_provenance='DEMO_ASSUMPTION'); they are NOT official port/vessel data."""
import numpy as np, pandas as pd, json
import config
from optimization import constraints as cons, landed_cost as lc, cvar_optimizer as co
from database import db

VERIFIED = {"OFFICIAL", "USER_VERIFIED"}
DEMO_VESSELS = {  # class-typical, illustrative
    "Handysize": dict(dwt=35000, loa_m=180, beam_m=28, draft_m=10.0, cargo_capacity_t=33000, discharge_rate_tpd=12000, speed_knots=12.5, fuel_burn_laden_t_day=24, fuel_burn_port_t_day=4, hire_usd_day=None),
    "Supramax": dict(dwt=58000, loa_m=190, beam_m=32, draft_m=12.5, cargo_capacity_t=55000, discharge_rate_tpd=15000, speed_knots=12.5, fuel_burn_laden_t_day=28, fuel_burn_port_t_day=5, hire_usd_day=None),
    "Panamax": dict(dwt=75000, loa_m=225, beam_m=32.3, draft_m=14.0, cargo_capacity_t=72000, discharge_rate_tpd=20000, speed_knots=12.5, fuel_burn_laden_t_day=32, fuel_burn_port_t_day=5, hire_usd_day=None),
    "Capesize": dict(dwt=180000, loa_m=290, beam_m=45, draft_m=18.3, cargo_capacity_t=170000, discharge_rate_tpd=40000, speed_knots=12.5, fuel_burn_laden_t_day=45, fuel_burn_port_t_day=6, hire_usd_day=None)}
DEMO_PORTS = {  # illustrative placeholders - replace with Port Authority sheets
    "Paradip": dict(max_draft_m=14.5, max_loa_m=290, max_beam_m=50, discharge_rate_tpd=30000, port_dues_usd_per_t=1.0, demurrage_usd_day=20000, lightering_available=0, lightering_usd_per_t=None),
    "Visakhapatnam": dict(max_draft_m=13.5, max_loa_m=260, max_beam_m=45, discharge_rate_tpd=25000, port_dues_usd_per_t=1.0, demurrage_usd_day=20000, lightering_available=0, lightering_usd_per_t=None),
    "Haldia": dict(max_draft_m=9.0, max_loa_m=200, max_beam_m=32, discharge_rate_tpd=15000, port_dues_usd_per_t=1.2, demurrage_usd_day=18000, lightering_available=1, lightering_usd_per_t=4.0),
    "Dhamra": dict(max_draft_m=15.0, max_loa_m=290, max_beam_m=45, discharge_rate_tpd=25000, port_dues_usd_per_t=1.0, demurrage_usd_day=20000, lightering_available=0, lightering_usd_per_t=None)}
DEMO_DISTANCE_NM = {"Australia": 5300, "South Africa": 4900, "Indonesia": 2800, "Russia": 7200, "United States": 12500, "Mozambique": 4200}
DEMO_FREIGHT_BASE = {"Handysize": 1.25, "Supramax": 1.0, "Panamax": 0.85, "Capesize": 0.7}   # relative size discount
DEMO_FREIGHT_USD_T_SUPRAMAX_AUS = 18.0

def demo_master():
    return dict(vessels={k: dict(v, provenance="DEMO_ASSUMPTION") for k, v in DEMO_VESSELS.items()},
                ports={k: dict(v, provenance="DEMO_ASSUMPTION") for k, v in DEMO_PORTS.items()})

def db_master():
    v = db.df("SELECT * FROM vessel_class"); p = db.df("SELECT * FROM port")
    vs = {r.class_name: dict(r._asdict(), provenance=r.value_provenance) for r in v.itertuples()}
    ps = {r.port_name: dict(r._asdict(), provenance=r.value_provenance) for r in p.itertuples()}
    for r in vs.values():
        for k, x in list(r.items()):
            if isinstance(x, float) and np.isnan(x): r[k] = None
    for r in ps.values():
        for k, x in list(r.items()):
            if isinstance(x, float) and np.isnan(x): r[k] = None
    return dict(vessels=vs, ports=ps)

def default_freight_quote(origin, vclass, distance_nm):
    """DEMO quote (USD/t, hire basis) scaled by distance and vessel class - editable by the user."""
    return DEMO_FREIGHT_USD_T_SUPRAMAX_AUS * (distance_nm / 5300) ** 0.8 * DEMO_FREIGHT_BASE[vclass]

def build_strategies(p):
    """p: dict of inputs. Returns (DataFrame of strategies with scenario cost matrix, blocked list)."""
    probs = np.array(p.get("scenario_probs", config.SCENARIO_PROBS)); bdi_now = p["bdi_now"]; bdi_s = np.array(p["bdi_scenarios"])
    rows, blocked = [], []
    for o in p["origins"]:
        od = p["origin_data"][o]
        if od.get("fob") is None: blocked.append((o, "-", "-", "-", "no FOB price supplied")); continue
        for vc, v in p["vessels"].items():
            for pn, pt in p["ports"].items():
                st, why = cons.compatibility(v, pt)
                miss = [k for k in ("cargo_capacity_t", "speed_knots", "fuel_burn_laden_t_day", "fuel_burn_port_t_day", "discharge_rate_tpd") if v.get(k) is None] + \
                       [k for k in ("port_dues_usd_per_t", "demurrage_usd_day", "discharge_rate_tpd") if pt.get(k) is None]
                if st == "blocked" or miss:
                    blocked.append((o, vc, pn, "-", why if st == "blocked" else f"missing cost/ops data: {miss}")); continue
                quote = p["freight_quotes"].get((o, vc)) or default_freight_quote(o, vc, od["distance_nm"])
                quote_src = "user quote" if p["freight_quotes"].get((o, vc)) else "DEMO quote"
                wait = np.array(p["wait_days"][pn]) if isinstance(p["wait_days"], dict) else np.array(p["wait_days"])
                laden = od["distance_nm"] / (v["speed_knots"] * 24)
                if laden + wait[1] > p["delivery_window_days"]:
                    blocked.append((o, vc, pn, "-", f"transit {laden:.0f}d + wait exceeds {p['delivery_window_days']}d window")); continue
                f_spot = lc.scenario_freight(quote, bdi_now, bdi_s, p.get("beta", 1.0))
                f_fwd = quote * (bdi_s[1] / bdi_now) ** p.get("beta", 1.0)
                contracts = {"Spot": f_spot, "Period": np.full(len(probs), quote * (1 + p.get("period_premium", 0.05))),
                             "FFA hedge (scenario)": (1 - p.get("hedge_ratio", 0.5)) * f_spot + p.get("hedge_ratio", 0.5) * f_fwd + p.get("ffa_fee_frac", 0.01) * quote}
                for c in p["contracts"]:
                    comp = lc.tlc_components(fob=od["fob"], freight_s=contracts[c], vessel=v, port=pt, lane_nm=od["distance_nm"], wait_s=wait,
                                             bunker_price=p["bunker_price_usd_t"], lightering=(st == "lightering"), qty_t=p["quantity_t"])
                    t = lc.tlc(comp)
                    rows.append(dict(origin=o, contract=c, vessel=vc, port=pn, compat=st, voyages=comp["voyages"], quote_usd_t=quote, quote_src=quote_src,
                                     prov=("VERIFIED" if all(x["provenance"] in VERIFIED for x in (v, pt)) and quote_src == "user quote" else "DEMO"),
                                     costs=t, E_tlc=float(probs @ t), cvar=co.cvar(t, probs, p["alpha"]),
                                     obj=co.objective(t, probs, p["alpha"], p["risk_lambda"]),
                                     parts={k: float(probs @ comp[k]) for k in ("fob", "freight", "bunker", "port_dues", "lightering", "demurrage")}))
    return pd.DataFrame(rows), blocked

def recommend(p, save=True):
    probs = np.array(p.get("scenario_probs", config.SCENARIO_PROBS))
    strat, blocked = build_strategies(p)
    if strat.empty: return dict(ok=False, blocked=blocked, reason="No feasible strategy. Fill master data, FOB prices and delivery window.")
    C = np.vstack(strat["costs"].values)
    sol = co.solve(C, probs, p["alpha"], p["risk_lambda"], p.get("max_sources", 1), p.get("min_share", 0.2))
    orig = strat.copy()   # same row order as C
    best_row = orig.iloc[int(np.argmax(sol["shares"]))]
    strat = strat.sort_values("obj", kind="stable").reset_index(drop=True); top = strat.head(3)
    mode = "VERIFIED" if (strat["prov"] == "VERIFIED").all() else "DEMONSTRATION"
    Q = p["quantity_t"]
    out = dict(ok=True, mode=mode, solver=sol["solver"], milp_objective=sol["objective"], shares=sol["shares"], top=top, best=best_row, blocked=blocked,
               all=strat, qty=Q, total_cost=float(best_row["E_tlc"] * Q), demurrage_total=float(best_row["parts"]["demurrage"] * Q))
    if save:
        oid = db.execute("INSERT INTO optimisation_run(demand_tonnes,risk_lambda,alpha,mode,inputs_json,solver,created_at) VALUES(?,?,?,?,?,?,?)",
                         (Q, p["risk_lambda"], p["alpha"], mode, json.dumps({k: v for k, v in p.items() if k in ("commodity", "delivery_window_days", "bdi_now", "bunker_price_usd_t")}, default=str), sol["solver"], db.now()))
        for i, r in top.iterrows():
            db.execute("INSERT INTO recommendation(opt_id,rank,origin,contract_type,class_name,port_name,expected_tlc,cvar_tlc,objective,detail_json) VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (oid, i + 1, r.origin, r.contract, r.vessel, r.port, r.E_tlc, r.cvar, r.obj, json.dumps(r.parts)))
        out["opt_id"] = oid
    return out

def explain_top(out):
    t = out["top"]
    if len(t) < 2: return "Only one feasible strategy was found."
    a, b = t.iloc[0], t.iloc[1]
    d = {k: a.parts[k] - b.parts[k] for k in a.parts}; k = min(d, key=d.get)
    if abs(a.obj - b.obj) < 0.01:
        return (f"The top two options are effectively tied (${a.obj:,.2f}/t vs ${b.obj:,.2f}/t): {a.origin}/{a.vessel}/{a.port}/{a.contract} and {b.origin}/{b.vessel}/{b.port}/{b.contract}. "
                "They differ in inputs that are identical in the current master data, so choose on operational grounds (berth availability, relationship, port reliability).")
    return (f"{a.origin} / {a.vessel} / {a.port} / {a.contract} has the lowest risk-adjusted cost (${a.obj:,.2f}/t vs ${b.obj:,.2f}/t for #2). "
            f"Its largest advantage over #2 is in {k.replace('_',' ')} ({d[k]:+.2f} $/t); tail cost (CVaR) is ${a.cvar:,.2f}/t vs ${b.cvar:,.2f}/t.")

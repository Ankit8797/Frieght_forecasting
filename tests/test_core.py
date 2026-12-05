import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import numpy as np, pytest
from optimization import cvar_optimizer as co, constraints as cons, landed_cost as lc
from services import evaluation as ev, data_loader as dl, recommendation as rec

def test_cvar_known_values():
    c, p = [10, 20, 30], [0.5, 0.3, 0.2]
    assert co.cvar(c, p, 0.0) == pytest.approx(0.5 * 10 + 0.3 * 20 + 0.2 * 30)
    assert co.cvar(c, p, 0.8) == pytest.approx(30)          # worst 20% tail = the 30 scenario
    assert co.cvar(c, p, 0.9) >= co.cvar(c, p, 0.5)

def test_milp_matches_enumeration():
    rng = np.random.default_rng(0); C = rng.uniform(50, 150, (12, 3)); p = np.array([.3, .4, .3])
    for lam in (0, 0.5, 2):
        s = co.solve(C, p, 0.9, lam, 1)
        best = min(co.objective(C[i], p, 0.9, lam) for i in range(len(C)))
        assert s["objective"] == pytest.approx(best, rel=1e-6)
    assert co.solve(C, p, 0.9, 1.0, 2)["objective"] <= co.solve(C, p, 0.9, 1.0, 1)["objective"] + 1e-9

def test_compat_never_assumed():
    assert cons.compatibility({"draft_m": 10, "loa_m": 180, "beam_m": 28}, {"max_draft_m": None, "max_loa_m": 200, "max_beam_m": 40})[0] == "blocked"
    assert cons.compatibility({"draft_m": 14, "loa_m": 180, "beam_m": 28}, {"max_draft_m": 9, "max_loa_m": 200, "max_beam_m": 40, "lightering_available": 0})[0] == "blocked"
    assert cons.compatibility({"draft_m": 14, "loa_m": 180, "beam_m": 28}, {"max_draft_m": 9, "max_loa_m": 200, "max_beam_m": 40, "lightering_available": 1, "lightering_usd_per_t": 4})[0] == "lightering"

def test_metrics():
    assert ev.pinball([1], [0], 0.9) == pytest.approx(0.9) and ev.pinball([0], [1], 0.9) == pytest.approx(0.1)
    assert ev.picp([1, 5], [0, 0], [2, 2]) == 0.5
    assert (np.diff(ev.rearrange(np.array([[3., 1., 2.]])), axis=1) >= 0).all()

def test_no_leakage_in_feature_sets():
    d = dl.load_d1()
    assert dl.check_no_leakage(d, dl.d1_features()) == []
    assert dl.check_no_leakage(dl.load_d4c(), dl.d4c_features()) == []
    assert d.loc[d.split == "train", "month"].max() < d.loc[d.split == "val", "month"].min() < d.loc[d.split == "test", "month"].min()

def test_tlc_no_double_count():
    v = rec.DEMO_VESSELS["Supramax"]; pt = rec.DEMO_PORTS["Paradip"]
    c = lc.tlc_components(fob=100, freight_s=[18, 18, 18], vessel=v, port=pt, lane_nm=5300, wait_s=[0, 0, 0], bunker_price=0, lightering=False, qty_t=55000)
    assert lc.tlc(c)[0] == pytest.approx(100 + 18 + pt["port_dues_usd_per_t"])

def _inputs(**kw):
    m = rec.demo_master()
    p = dict(quantity_t=100000, commodity="thermal coal", origins=["Australia", "South Africa", "Indonesia"], contracts=["Spot", "Period", "FFA hedge (scenario)"],
             origin_data={"Australia": dict(fob=130, distance_nm=5300), "South Africa": dict(fob=95, distance_nm=4900), "Indonesia": dict(fob=None, distance_nm=2800)},
             vessels=m["vessels"], ports=m["ports"], freight_quotes={}, bdi_now=2546, bdi_scenarios=[1921, 2576, 3395], wait_days={k: [1, 2, 5] for k in m["ports"]},
             bunker_price_usd_t=550, delivery_window_days=60, alpha=0.9, risk_lambda=0.5, hedge_ratio=0.5)
    p.update(kw); return p

def test_recommendation_end_to_end_and_demo_label():
    out = rec.recommend(_inputs(), save=False)
    assert out["ok"] and out["mode"] == "DEMONSTRATION" and len(out["top"]) == 3
    assert out["top"].iloc[0].obj <= out["top"].iloc[1].obj
    assert out["milp_objective"] == pytest.approx(out["top"].iloc[0].obj, rel=1e-6)
    assert not any(b[0] == "Indonesia" and b[1] != "-" for b in out["blocked"])   # no FOB -> excluded, never invented
    assert out["all"]["origin"].isin(["Australia", "South Africa"]).all()

def test_shallow_port_blocks_big_vessels():
    out = rec.recommend(_inputs(), save=False)
    h = out["all"][out["all"].port == "Haldia"]
    assert not h.vessel.isin(["Panamax", "Capesize"]).any() or (h[h.vessel.isin(["Panamax", "Capesize"])].compat == "lightering").all()

def test_higher_risk_aversion_does_not_raise_cvar():
    lo = rec.recommend(_inputs(risk_lambda=0.0), save=False)["best"].cvar
    hi = rec.recommend(_inputs(risk_lambda=10.0), save=False)["best"].cvar
    assert hi <= lo + 1e-9

def test_master_data_validation_and_crud(tmp_path, monkeypatch=None):
    import config
    from database import db
    config.DB_PATH = tmp_path / "t.db"; db.init_db()
    assert db.upsert_port("TestPort", {"max_draft_m": -3}, "USER_VERIFIED")        # negative rejected
    assert db.upsert_vessel("V", {"dwt": 1000, "cargo_capacity_t": 2000}, "USER_VERIFIED")   # capacity > DWT rejected
    assert db.upsert_port("TestPort", {"max_draft_m": 10, "max_loa_m": 200, "max_beam_m": 30, "discharge_rate_tpd": 1e4}, "OFFICIAL") == []
    assert db.df("select validation_status s from port where port_name='TestPort'").s[0] == "valid"
    assert db.df("select validation_status s from port where port_name='Paradip'").s[0] == "incomplete"   # templates stay empty
    db.delete_port("TestPort"); assert db.df("select count(*) n from port where port_name='TestPort'").n[0] == 0

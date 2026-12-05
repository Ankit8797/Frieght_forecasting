"""SQLite schema (16 entities from the Capstone ER diagram + CRUD helpers + dataset loading)."""
import sqlite3, hashlib, datetime as dt
import pandas as pd
import config
from services import data_loader as dl

SCHEMA = """
CREATE TABLE IF NOT EXISTS user_account(user_id INTEGER PRIMARY KEY, full_name TEXT, email TEXT UNIQUE, role TEXT CHECK(role IN('Importer','Analyst','Administrator')), created_at TEXT);
CREATE TABLE IF NOT EXISTS dataset(dataset_id INTEGER PRIMARY KEY, code TEXT UNIQUE, file_name TEXT, frequency TEXT, date_from TEXT, date_to TEXT, row_count INTEGER, use_label TEXT, sha256 TEXT, validation_status TEXT, loaded_at TEXT);
CREATE TABLE IF NOT EXISTS freight_observation(obs_id INTEGER PRIMARY KEY, dataset_id INTEGER REFERENCES dataset, series_code TEXT, obs_date TEXT, frequency TEXT, close_value REAL, is_verified INTEGER, provenance TEXT, UNIQUE(series_code,obs_date,frequency));
CREATE TABLE IF NOT EXISTS commodity(commodity_id INTEGER PRIMARY KEY, code TEXT UNIQUE, name TEXT, unit TEXT, source TEXT);
CREATE TABLE IF NOT EXISTS commodity_price_monthly(price_id INTEGER PRIMARY KEY, commodity_id INTEGER REFERENCES commodity, month TEXT, price_usd REAL, is_estimate INTEGER, basis TEXT, available_from TEXT, UNIQUE(commodity_id,month));
CREATE TABLE IF NOT EXISTS port(port_id INTEGER PRIMARY KEY, port_name TEXT UNIQUE NOT NULL, state TEXT, max_draft_m REAL, max_loa_m REAL, max_beam_m REAL, discharge_rate_tpd REAL, port_dues_usd_per_t REAL, demurrage_usd_day REAL, lightering_available INTEGER DEFAULT 0, lightering_usd_per_t REAL, value_provenance TEXT, source_doc TEXT, validation_status TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS port_traffic_annual(traffic_id INTEGER PRIMARY KEY, port_id INTEGER REFERENCES port, fiscal_year TEXT, traffic_mmt REAL, earliest_safe_use_date TEXT, UNIQUE(port_id,fiscal_year));
CREATE TABLE IF NOT EXISTS vessel_class(class_id INTEGER PRIMARY KEY, class_name TEXT UNIQUE NOT NULL, dwt REAL, loa_m REAL, beam_m REAL, draft_m REAL, cargo_capacity_t REAL, discharge_rate_tpd REAL, speed_knots REAL, fuel_burn_laden_t_day REAL, fuel_burn_port_t_day REAL, hire_usd_day REAL, value_provenance TEXT, validation_status TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS lane(lane_id INTEGER PRIMARY KEY, origin_country TEXT, origin_port TEXT, dest_port TEXT, commodity TEXT, distance_nm REAL, value_provenance TEXT, UNIQUE(origin_country,origin_port,dest_port,commodity));
CREATE TABLE IF NOT EXISTS port_cost(cost_id INTEGER PRIMARY KEY, port_name TEXT, class_name TEXT, port_dues_usd REAL, demurrage_usd_day REAL, despatch_usd_day REAL, value_provenance TEXT);
CREATE TABLE IF NOT EXISTS model_run(run_id INTEGER PRIMARY KEY, dataset_code TEXT, model_name TEXT, target TEXT, horizon INTEGER, train_end TEXT, params_json TEXT, model_version TEXT, is_fallback INTEGER, created_at TEXT);
CREATE TABLE IF NOT EXISTS forecast(forecast_id INTEGER PRIMARY KEY, run_id INTEGER REFERENCES model_run, origin_date TEXT, target_date TEXT, p10 REAL, p50 REAL, p90 REAL, actual REAL);
CREATE TABLE IF NOT EXISTS evaluation_metric(metric_id INTEGER PRIMARY KEY, run_id INTEGER, metric_name TEXT, value REAL, split TEXT);
CREATE TABLE IF NOT EXISTS port_wait_forecast(pw_id INTEGER PRIMARY KEY, run_id INTEGER, port_name TEXT, target_date TEXT, expected_wait_days REAL, provenance TEXT);
CREATE TABLE IF NOT EXISTS optimisation_run(opt_id INTEGER PRIMARY KEY, demand_tonnes REAL, risk_lambda REAL, alpha REAL, mode TEXT, inputs_json TEXT, solver TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS recommendation(rec_id INTEGER PRIMARY KEY, opt_id INTEGER REFERENCES optimisation_run, rank INTEGER, origin TEXT, contract_type TEXT, class_name TEXT, port_name TEXT, expected_tlc REAL, cvar_tlc REAL, objective REAL, detail_json TEXT);
"""

def conn():
    c = sqlite3.connect(config.DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def init_db():
    with conn() as c:
        c.executescript(SCHEMA)
        n = c.execute("SELECT COUNT(*) FROM dataset").fetchone()[0]
    if n == 0:
        load_package()

def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()

def load_package():
    """Register every dataset file and load the reference series. Original values and flags are kept as-is."""
    meta = {"D1": ("D1_bdi_monthly_features.csv", "monthly", "month", "model-ready"), "D3a": ("D3a_proxy_daily_features.csv", "daily", "date", "experimental"),
            "D3b": ("D3b_proxy_weekly_features.csv", "weekly", "date", "experimental"), "D4c": ("D4c_commodity_monthly_features.csv", "monthly", "month", "model-ready"),
            "D1m": ("D1m_bdi_monthly_master.csv", "monthly", "month", "reference"), "D2": ("D2_bdi_daily_master.csv", "daily", None, "reference"),
            "D4b": ("D4b_commodity_focus_monthly.csv", "monthly", "month", "reference"), "D5a": ("D5a_port_annual_long.csv", "annual", "fiscal_year", "context only"),
            "D5b": ("D5b_port_annual_wide.csv", "annual", "fiscal_year", "context only"), "D4a": ("D4a_pinksheet_monthly_full.csv", "monthly", None, "reference")}
    with conn() as c:
        for code, (fn, fq, dc, use) in meta.items():
            p = config.DATASETS / fn
            df = pd.read_csv(p)
            col = dc or df.columns[0]
            c.execute("INSERT OR REPLACE INTO dataset(code,file_name,frequency,date_from,date_to,row_count,use_label,sha256,validation_status,loaded_at) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (code, fn, fq, str(df[col].iloc[0]), str(df[col].iloc[-1]), len(df), use, _sha(p), "loaded_unmodified", now()))
        ids = {r["code"]: r["dataset_id"] for r in c.execute("SELECT code,dataset_id FROM dataset")}
        m = pd.read_csv(config.DATASETS / "D1m_bdi_monthly_master.csv"); print_cols = list(m.columns)
        vcol = next((x for x in print_cols if "verified" in x), None); ccol = next(x for x in print_cols if "close" in x)
        for _, r in m.iterrows():
            c.execute("INSERT OR IGNORE INTO freight_observation(dataset_id,series_code,obs_date,frequency,close_value,is_verified,provenance) VALUES(?,?,?,?,?,?,?)",
                      (ids["D1m"], "BDI", str(r[print_cols[0]]), "monthly", None if pd.isna(r[ccol]) else float(r[ccol]),
                       1 if vcol is None or bool(r[vcol]) else 0, "D1m"))
        for code, name, unit, src in [("coal_aus", "Australian thermal coal", "USD/t", "World Bank Pink Sheet"), ("coal_sa", "South African thermal coal", "USD/t", "World Bank Pink Sheet"),
                                      ("iron_ore", "Iron ore (CFR spot)", "USD/dmtu", "World Bank Pink Sheet"), ("brent", "Brent crude", "USD/bbl", "World Bank / U.S. EIA")]:
            c.execute("INSERT OR IGNORE INTO commodity(code,name,unit,source) VALUES(?,?,?,?)", (code, name, unit, src))
        cid = {r["code"]: r["commodity_id"] for r in c.execute("SELECT code,commodity_id FROM commodity")}
        b = dl.load_d4b()
        cmap = {"coal_aus": "coal_australian_usd_mt", "coal_sa": "coal_south_african_usd_mt", "iron_ore": "iron_ore_cfr_spot_usd_dmtu", "brent": "crude_oil_brent_usd_bbl"}
        for _, r in b.iterrows():
            for k, col in cmap.items():
                est = int(bool(r["coal_south_african_is_estimate"])) if k == "coal_sa" else 0
                basis = r["coal_australian_basis"] if k == "coal_aus" else (r["iron_ore_price_basis"] if k == "iron_ore" else None)
                c.execute("INSERT OR IGNORE INTO commodity_price_monthly(commodity_id,month,price_usd,is_estimate,basis,available_from) VALUES(?,?,?,?,?,?)",
                          (cid[k], r["month"], None if pd.isna(r[col]) else float(r[col]), est, basis, r["available_from"]))
        # ports: names only; physical limits stay EMPTY (templates D6-D8) until the user enters official values
        for p in config.PORTS:
            c.execute("INSERT OR IGNORE INTO port(port_name,value_provenance,validation_status,updated_at) VALUES(?,?,?,?)", (p, "EMPTY_TEMPLATE", "incomplete", now()))
        for k in config.VESSEL_CLASSES:
            c.execute("INSERT OR IGNORE INTO vessel_class(class_name,value_provenance,validation_status,updated_at) VALUES(?,?,?,?)", (k, "EMPTY_TEMPLATE", "incomplete", now()))
        pid = {r["port_name"]: r["port_id"] for r in c.execute("SELECT port_name,port_id FROM port")}
        a = dl.load_d5a(); alias = {"Haldia Dock Complex": "Haldia"}
        for _, r in a.iterrows():
            nm = alias.get(r["port"], r["port"])
            if nm in pid:
                c.execute("INSERT OR IGNORE INTO port_traffic_annual(port_id,fiscal_year,traffic_mmt,earliest_safe_use_date) VALUES(?,?,?,?)",
                          (pid[nm], r["fiscal_year"], r["cargo_mmt"], r["earliest_safe_use_date"]))

def df(sql, params=()):
    with conn() as c:
        return pd.read_sql_query(sql, c, params=params)

def execute(sql, params=()):
    with conn() as c:
        cur = c.execute(sql, params)
        return cur.lastrowid

# ---- validated master-data CRUD -------------------------------------------------
PORT_FIELDS = ["max_draft_m", "max_loa_m", "max_beam_m", "discharge_rate_tpd", "port_dues_usd_per_t", "demurrage_usd_day", "lightering_usd_per_t"]
VESSEL_FIELDS = ["dwt", "loa_m", "beam_m", "draft_m", "cargo_capacity_t", "discharge_rate_tpd", "speed_knots", "fuel_burn_laden_t_day", "fuel_burn_port_t_day", "hire_usd_day"]

def validate_master(rec, fields):
    errs = []
    for f in fields:
        v = rec.get(f)
        if v is not None and (not isinstance(v, (int, float)) or v < 0):
            errs.append(f"{f} must be a non-negative number")
    if rec.get("max_draft_m") and rec["max_draft_m"] > 30: errs.append("max_draft_m > 30 m is implausible")
    if rec.get("draft_m") and rec["draft_m"] > 30: errs.append("draft_m > 30 m is implausible")
    if rec.get("cargo_capacity_t") and rec.get("dwt") and rec["cargo_capacity_t"] > rec["dwt"]: errs.append("cargo capacity cannot exceed DWT")
    return errs

def upsert_port(name, rec, provenance, source_doc=""):
    errs = validate_master(rec, PORT_FIELDS)
    if not name.strip(): errs.append("port name required")
    if errs: return errs
    complete = all(rec.get(f) is not None for f in ["max_draft_m", "max_loa_m", "max_beam_m", "discharge_rate_tpd"])
    cols = PORT_FIELDS + ["lightering_available"]
    vals = [rec.get(f) for f in PORT_FIELDS] + [int(bool(rec.get("lightering_available")))]
    with conn() as c:
        if c.execute("SELECT 1 FROM port WHERE port_name=?", (name,)).fetchone():
            c.execute(f"UPDATE port SET {','.join(k+'=?' for k in cols)},value_provenance=?,source_doc=?,validation_status=?,updated_at=? WHERE port_name=?",
                      vals + [provenance, source_doc, "valid" if complete else "incomplete", now(), name])
        else:
            c.execute(f"INSERT INTO port(port_name,{','.join(cols)},value_provenance,source_doc,validation_status,updated_at) VALUES(?,{','.join('?'*len(cols))},?,?,?,?)",
                      [name] + vals + [provenance, source_doc, "valid" if complete else "incomplete", now()])
    return []

def delete_port(name):
    execute("DELETE FROM port_traffic_annual WHERE port_id=(SELECT port_id FROM port WHERE port_name=?)", (name,))
    execute("DELETE FROM port WHERE port_name=?", (name,))

def upsert_vessel(name, rec, provenance):
    errs = validate_master(rec, VESSEL_FIELDS)
    if not name.strip(): errs.append("vessel class name required")
    if errs: return errs
    complete = all(rec.get(f) is not None for f in ["dwt", "loa_m", "beam_m", "draft_m", "cargo_capacity_t"])
    with conn() as c:
        if c.execute("SELECT 1 FROM vessel_class WHERE class_name=?", (name,)).fetchone():
            c.execute(f"UPDATE vessel_class SET {','.join(k+'=?' for k in VESSEL_FIELDS)},value_provenance=?,validation_status=?,updated_at=? WHERE class_name=?",
                      [rec.get(f) for f in VESSEL_FIELDS] + [provenance, "valid" if complete else "incomplete", now(), name])
        else:
            c.execute(f"INSERT INTO vessel_class(class_name,{','.join(VESSEL_FIELDS)},value_provenance,validation_status,updated_at) VALUES(?,{','.join('?'*len(VESSEL_FIELDS))},?,?,?)",
                      [name] + [rec.get(f) for f in VESSEL_FIELDS] + [provenance, "valid" if complete else "incomplete", now()])
    return []

def delete_vessel(name):
    execute("DELETE FROM vessel_class WHERE class_name=?", (name,))

def log_model_run(name, target, horizon, train_end, params, is_fallback, dataset="D1"):
    import json
    return execute("INSERT INTO model_run(dataset_code,model_name,target,horizon,train_end,params_json,model_version,is_fallback,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                   (dataset, name, target, horizon, train_end, json.dumps(params), config.MODEL_VERSION, int(is_fallback), now()))

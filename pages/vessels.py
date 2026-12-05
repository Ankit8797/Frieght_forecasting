import streamlit as st, pandas as pd
import config
from pages._common import *
from services import recommendation as rec

def _num(label, key, val=None):
    s = st.text_input(label, "" if val is None or pd.isna(val) else str(val), key=key)
    if s.strip() == "": return None
    try: return float(s)
    except ValueError: return -1.0

def render():
    st.title("Vessel & Port Management")
    st.info("Official port limits and vessel specs are not in the dataset (templates D6-D8 are empty). Enter values from Port Authority / vessel documents. A pairing is only treated as compatible when every relevant field is filled and within limits.")
    if st.button("Load DEMONSTRATION values (labelled DEMO_ASSUMPTION, illustrative - not official)"):
        m = rec.demo_master()
        for k, v in m["vessels"].items(): db.upsert_vessel(k, {x: y for x, y in v.items() if x != "provenance"}, "DEMO_ASSUMPTION")
        for k, v in m["ports"].items(): db.upsert_port(k, {x: y for x, y in v.items() if x != "provenance"}, "DEMO_ASSUMPTION", "illustrative placeholder")
        st.success("Demo values loaded. Replace them with official data before relying on any recommendation.")
    t1, t2 = st.tabs(["Ports", "Vessel classes"])
    with t1:
        P = db.df("SELECT * FROM port"); st.dataframe(P.drop(columns=["port_id"]), hide_index=True)
        names = P.port_name.tolist(); sel = st.selectbox("Edit / add port", ["(new)"] + names); r = P[P.port_name == sel].iloc[0] if sel != "(new)" else None
        g = lambda c: None if r is None else r[c]
        name = st.text_input("Port name", "" if r is None else sel)
        c = st.columns(4); v = {f: _num(f, "p_" + f + sel, g(f)) for f in db.PORT_FIELDS}
        v["lightering_available"] = st.checkbox("Lightering available", bool(g("lightering_available")) if r is not None and not pd.isna(g("lightering_available")) else False)
        prov = st.selectbox("Provenance", ["USER_VERIFIED", "OFFICIAL", "USER_ESTIMATE"]); src = st.text_input("Source document")
        c1, c2 = st.columns(2)
        if c1.button("Save port"):
            e = db.upsert_port(name, v, prov, src); st.error("; ".join(e)) if e else st.success("Saved")
        if c2.button("Delete port", disabled=sel == "(new)"): db.delete_port(sel); st.success("Deleted - refresh page")
    with t2:
        V = db.df("SELECT * FROM vessel_class"); st.dataframe(V.drop(columns=["class_id"]), hide_index=True)
        names = V.class_name.tolist(); sel = st.selectbox("Edit / add vessel class", ["(new)"] + names, key="vs"); r = V[V.class_name == sel].iloc[0] if sel != "(new)" else None
        name = st.text_input("Vessel name or class", "" if r is None else sel, key="vn"); v = {f: _num(f, "v_" + f + sel, None if r is None else r[f]) for f in db.VESSEL_FIELDS}
        prov = st.selectbox("Provenance", ["USER_VERIFIED", "OFFICIAL", "USER_ESTIMATE"], key="vp"); c1, c2 = st.columns(2)
        if c1.button("Save vessel"):
            e = db.upsert_vessel(name, v, prov); st.error("; ".join(e)) if e else st.success("Saved")
        if c2.button("Delete vessel", disabled=sel == "(new)"): db.delete_vessel(sel); st.success("Deleted - refresh page")

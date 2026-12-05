"""CargoPilot - run with:  streamlit run app.py"""
import streamlit as st
import config
from database import db

st.set_page_config(page_title="CargoPilot", page_icon="🚢", layout="wide")
db.init_db()
st.markdown(f"""<style>
[data-testid=stSidebar]{{background:{config.THEME['navy']};color:#F1F5F9}}
[data-testid=stSidebar] [data-testid=stMarkdownContainer] p,
[data-testid=stSidebar] [data-testid=stMarkdownContainer] li,
[data-testid=stSidebar] [data-testid=stCaptionContainer],
[data-testid=stSidebar] [data-testid=stCaptionContainer] *,
[data-testid=stSidebar] [data-testid=stWidgetLabel],
[data-testid=stSidebar] [data-testid=stWidgetLabel] *,
[data-testid=stSidebar] [data-testid=stRadio] label,
[data-testid=stSidebar] [data-testid=stRadio] label *,
[data-testid=stSidebar] h1,[data-testid=stSidebar] h2,[data-testid=stSidebar] h3{{color:#F1F5F9!important}}
[data-testid=stSidebar] input{{color:#F8FAFC!important;background:#132D52!important}}
.stApp{{background:{config.THEME['light']};color:{config.THEME['ink']}}}
[data-testid=stHeader]{{background:rgba(243,246,250,0.9);color:{config.THEME['ink']}}}
[data-testid=stHeader] button,[data-testid=stHeader] svg{{color:{config.THEME['ink']};fill:currentColor}}
h1,h2,h3,h4{{color:{config.THEME['navy']}!important}}
[data-testid=stMain] [data-testid=stMarkdownContainer] p,
[data-testid=stMain] [data-testid=stMarkdownContainer] li,
[data-testid=stMain] [data-testid=stWidgetLabel],
[data-testid=stMain] [data-testid=stWidgetLabel] *,
[data-testid=stMain] [data-testid=stRadio] label,
[data-testid=stMain] [data-testid=stRadio] label *,
[data-testid=stMain] [data-testid=stCheckbox] label,
[data-testid=stMain] [data-testid=stCheckbox] label *,
[data-testid=stMain] [data-testid=stToggle] label,
[data-testid=stMain] [data-testid=stToggle] label *,
[data-testid=stMain] [data-testid=stExpander] summary,
[data-testid=stMain] [data-testid=stExpander] summary *,
[data-testid=stMain] .stTabs [role="tab"]{{color:{config.THEME['ink']}!important}}
[data-testid=stMain] [data-testid=stCaptionContainer],
[data-testid=stMain] [data-testid=stCaptionContainer] *{{color:#334155!important}}
[data-testid=stMain] [data-testid=stAlert] [data-testid=stMarkdownContainer] p,
[data-testid=stMain] [data-testid=stAlert] [data-testid=stMarkdownContainer] li{{color:{config.THEME['ink']}!important}}
.kpi{{background:white;border-left:5px solid {config.THEME['teal']};border-radius:8px;padding:12px 14px;box-shadow:0 1px 3px rgba(15,23,42,.12);min-height:92px}}
.kl{{font-size:.78rem;color:#334155!important;font-weight:600}} .kv{{font-size:1.45rem;font-weight:700;color:{config.THEME['navy']}!important}} .ks{{font-size:.72rem;color:#334155!important}}
.badge{{padding:2px 8px;border-radius:10px;font-size:.75rem;font-weight:600;color:{config.THEME['ink']}}} .warn{{background:#FEF3C7;color:#92400E!important}} .ok{{background:#D1FAE5;color:#065F46!important}}
</style>""", unsafe_allow_html=True)
from pages import dashboard, forecasting, commodity, ports, vessels, optimization, evaluation, reports, data_mgmt
PAGES = {"Overview": dashboard.render, "Freight Forecasting": forecasting.render, "Commodity Intelligence": commodity.render, "Port Congestion": ports.render,
         "Vessel Management": vessels.render, "Charter Optimization": optimization.render, "Policy Comparison": evaluation.render, "Reports": reports.render,
         "Data Management": data_mgmt.render, "Settings": data_mgmt.render_settings}
st.sidebar.markdown("## 🚢 CargoPilot"); st.sidebar.caption("Predict Freight. Optimize Chartering. Reduce Landed Cost.")
page = st.sidebar.radio("Navigate", list(PAGES), label_visibility="collapsed")
try: PAGES[page]()
except Exception as e:
    st.error(f"Something went wrong on this page: {e}"); st.exception(e)

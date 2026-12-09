import streamlit as st

st.set_page_config(
    page_title="Observatorio SIDPOL",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui import inject_styles  # noqa: E402
from views import render_explanatory_page, render_exploratory_page  # noqa: E402

inject_styles()

nav_left, nav_right = st.columns([70, 30])
with nav_left:
    st.markdown(
        '<div style="color:#52647a;font-size:11px;padding-top:6px;font-weight:600">'
        "Observatorio SIDPOL · Análisis de Denuncias Policiales (2018–2026*)"
        "</div>",
        unsafe_allow_html=True,
    )
with nav_right:
    active_page = st.segmented_control(
        "Vista",
        ["Página 1 · Exploratorio", "Página 2 · Aclaratorio"],
        default="Página 1 · Exploratorio",
        label_visibility="collapsed",
        key="active_page",
    ) or "Página 1 · Exploratorio"

if active_page == "Página 1 · Exploratorio":
    render_exploratory_page()
else:
    render_explanatory_page()

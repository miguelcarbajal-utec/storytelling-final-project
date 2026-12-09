import streamlit as st

st.set_page_config(
    page_title="Observatorio SIDPOL",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui import inject_styles  # noqa: E402
from views import render_explanatory_page, render_exploratory_page  # noqa: E402

inject_styles()

pages = [
    st.Page(
        render_exploratory_page,
        title="Exploratorio",
        icon=":material/monitoring:",
        url_path="exploratorio",
        default=True,
    ),
    st.Page(
        render_explanatory_page,
        title="Aclaratorio",
        icon=":material/campaign:",
        url_path="aclaratorio",
    ),
]

st.navigation(pages, position="top").run()

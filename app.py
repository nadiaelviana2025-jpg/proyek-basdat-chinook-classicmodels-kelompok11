
import streamlit as st

st.set_page_config(
    page_title="Database Analytics Dashboard",
    page_icon="📈",
    layout="wide"
)

pg = st.navigation([
    st.Page(
        "overview.py",
        title="Overview",
        icon="📈",
        default=True
    ),
    st.Page(
        "pages/1_Chinook.py",
        title="Chinook",
        icon="🎧"
    ),
    st.Page(
        "pages/2_Classicmodels.py",
        title="Classicmodels",
        icon="🚘"
    ),
])

pg.run()
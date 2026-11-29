
from pathlib import Path
import streamlit as st


def apply_theme():
    css_path = Path(__file__).resolve().parent / "style.css"

    with open(css_path, "r", encoding="utf-8") as file:
        css = file.read()

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

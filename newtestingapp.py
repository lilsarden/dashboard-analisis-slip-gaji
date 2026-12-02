"""Titik masuk aplikasi: dua dashboard terpisah (Siklus Sains Data dan Deployment)."""
import streamlit as st

from deployment.dashboard import tampilkan as dashboard_deployment
from komponen.pengaturan import init_settings
from komponen.tema import inject_css
from siklus_sains_data.dashboard import tampilkan as dashboard_siklus


def main():
    st.set_page_config(page_title="Dashboard Slip Gaji | PT Faraka Triwira Borneo", page_icon="📊", layout="wide")
    if not hasattr(st, "navigation"):
        st.error("Aplikasi ini membutuhkan Streamlit versi 1.36 atau lebih baru. Jalankan: pip install -U streamlit")
        st.stop()
    inject_css()
    init_settings()
    navigasi = st.navigation([
        st.Page(dashboard_siklus, title="Siklus Sains Data", icon="📊", url_path="siklus-sains-data", default=True),
        st.Page(dashboard_deployment, title="Deployment", icon="🚀", url_path="deployment"),
    ])
    navigasi.run()


if __name__ == "__main__":
    main()

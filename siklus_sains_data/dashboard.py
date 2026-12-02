"""Dashboard Siklus Sains Data (Modul 1)."""
import streamlit as st

from komponen.alur_data import panel_unggah, siapkan_analisis
from komponen.tema import page_header, tampilkan_brand
from siklus_sains_data.data_preparation import page_preparation
from siklus_sains_data.data_understanding import page_validasi
from siklus_sains_data.decision_tree import page_decision_tree
from siklus_sains_data.eda import page_eda
from siklus_sains_data.hasil_akhir import page_report
from siklus_sains_data.kmeans import page_kmeans


MENU = [
    "Data Understanding",
    "Data Preparation",
    "Exploratory Data Analysis (EDA)",
    "Penentuan Jumlah Kelompok & K-Means Clustering",
    "Analisis dengan Decision Tree",
    "Visualisasi dan Evaluasi Hasil",
]


def tampilkan():
    """Dashboard Siklus Sains Data (Modul 1)."""
    tampilkan_brand()
    st.sidebar.caption("Modul 1 · Analisis dan Pengelompokan Data (1.1–1.6)")
    halaman = st.sidebar.radio("Menu", MENU, key="menu_siklus", label_visibility="collapsed")
    st.sidebar.divider()

    if halaman == MENU[0]:
        page_header("1.1 Data Understanding", "Unggah file Excel slip gaji dari mitra, lalu periksa kelengkapan dan validasi data mentahnya.")
        panel_unggah()

    ctx = siapkan_analisis(menu_unggah=halaman == MENU[0])
    if ctx is None:
        return
    st.sidebar.caption(f"Sumber: {ctx.file_name}")
    if halaman == MENU[0]:
        st.caption(f"Sheet yang dibaca otomatis: {ctx.sheet}")
        page_validasi(ctx.prep, ctx.full, ctx.res)
    elif halaman == MENU[1]:
        page_preparation(ctx.prep, ctx.full)
    elif halaman == MENU[2]:
        page_eda(ctx.full)
    elif halaman == MENU[3]:
        page_kmeans(ctx.prep, ctx.res, ctx.metrics, ctx.full)
    elif halaman == MENU[4]:
        page_decision_tree(ctx.res)
    else:
        page_report(ctx.prep, ctx.res, ctx.metrics, ctx.full, ctx.all_in_label)

"""Dashboard Deployment (Modul 2)."""
import streamlit as st

from deployment.fungsional import page_fungsional
from deployment.keakuratan import page_keakuratan
from deployment.proses_otomatis import page_proses_otomatis
from deployment.tampilan_hasil import page_tampilan_hasil
from deployment.unduh_laporan import page_unduh
from komponen.alur_data import panel_unggah, siapkan_analisis
from komponen.tema import page_header, tampilkan_brand


MENU = [
    "Fungsional",
    "Tampilan Hasil Pengelompokan",
    "Proses Pengelompokan Otomatis",
    "Keakuratan Hasil",
    "Kompatibilitas / Unduh Laporan",
]


def tampilkan():
    """Dashboard Deployment (Modul 2)."""
    tampilkan_brand()
    st.sidebar.caption("Modul 2 · Tampilan & Fitur Aplikasi (2.1–2.5)")
    halaman = st.sidebar.radio("Menu", MENU, key="menu_deployment", label_visibility="collapsed")
    st.sidebar.divider()

    if halaman == MENU[0]:
        page_header("2.1 Fungsional", "Menjalankan seluruh fitur utama aplikasi secara berurutan, dari input data sampai tampilan hasil.")
        panel_unggah()

    ctx = siapkan_analisis(menu_unggah=halaman == MENU[0])
    if ctx is None:
        return
    st.sidebar.caption(f"Sumber: {ctx.file_name}")
    if halaman == MENU[0]:
        page_fungsional(ctx.prep, ctx.res, ctx.full, ctx.metrics)
    elif halaman == MENU[1]:
        page_tampilan_hasil(ctx.prep, ctx.res, ctx.full)
    elif halaman == MENU[2]:
        page_proses_otomatis(ctx.prep, ctx.res, ctx.full, ctx.metrics)
    elif halaman == MENU[3]:
        page_keakuratan(ctx.prep, ctx.res, ctx.full)
    else:
        page_unduh(ctx.prep, ctx.res, ctx.metrics, ctx.full, ctx.all_in_label)

"""Halaman kompatibilitas dan unduh laporan."""
from datetime import datetime
from html import escape

import streamlit as st

from komponen.elemen import grid
from komponen.tema import css_komponen, kpi_card, page_header
from utils.pengolahan_data import CLUSTER_COLORS, WIDE
from utils.visualisasi import build_display_table, build_excel


def page_unduh(prep, res, metrics, full, all_in_label):
    css_komponen()
    page_header("2.5 Kompatibilitas / Unduh Laporan", "Mengunduh laporan hasil analisis (pengelompokan dan komponen pembeda) untuk ditindaklanjuti HR/manajemen.")
    excel_bytes = build_excel(prep, full, res, metrics, all_in_label)
    sheets = [
        ("Ringkasan", "Parameter dan ringkasan analisis", 7),
        ("Hasil_Cluster", "Kelompok tiap slip gaji", len(full)),
        ("Karakteristik_Cluster", "Rata-rata komponen tiap kelompok", len(res["profile"])),
        ("Komponen_Pembeda", "Tingkat kepentingan komponen pembeda", len(res["importance"])),
        ("Aturan_Decision_Tree", "Aturan percabangan Decision Tree", len(res["rules"])),
        ("Evaluasi_K", "Elbow dan Silhouette untuk tiap k", len(metrics)),
        ("Kualitas_Data", "Pemeriksaan kualitas data per komponen", len(prep.quality)),
    ]

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        kpi_card("Format Laporan", ".xlsx", "Dapat dibuka di Microsoft Excel")
    with c2:
        kpi_card("Jumlah Sheet", str(len(sheets)), "Ringkasan sampai kualitas data")
    with c3:
        kpi_card("Ukuran File", f"{len(excel_bytes) / 1024:,.0f} KB".replace(",", "."), "Perkiraan ukuran unduhan")
    with c4:
        kpi_card("Dibuat", datetime.now().strftime("%d/%m/%Y"), datetime.now().strftime("Pukul %H:%M"))

    st.write("")
    st.download_button(
        "Unduh Hasil Pengelompokan & Analisis (Excel)",
        data=excel_bytes,
        file_name="hasil_analisis_slip_gaji_faraka.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
    )

    st.markdown("### Isi Laporan")
    cards = []
    for i, (nama, isi, baris) in enumerate(sheets):
        cards.append(
            f"<div class='m2-card' style='--bar:{CLUSTER_COLORS[i % len(CLUSTER_COLORS)]}'>"
            f"<div class='m2-title'>{escape(nama)}</div><div class='m2-note'>{escape(isi)}</div>"
            f"<span class='m2-badge' style='color:#A8B7CC;border-color:#2B3A52'>{baris} baris</span></div>"
        )
    grid(cards, 230)

    with st.expander("Pratinjau sheet Hasil_Cluster (10 baris pertama)", expanded=False):
        st.dataframe(build_display_table(full, prep.status).head(10), hide_index=True, **WIDE)
    st.caption("Data masukan berupa file Excel slip gaji; laporan keluaran berupa file .xlsx.")

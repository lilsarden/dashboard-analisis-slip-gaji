"""Halaman proses pengelompokan otomatis."""
from html import escape

import pandas as pd
import streamlit as st

from komponen.elemen import gauge
from komponen.tema import css_komponen, kpi_card, page_header
from utils.pengolahan_data import NOT_ANALYZED, WIDE
from utils.visualisasi import interpret_silhouette


def page_proses_otomatis(prep, res, full, metrics):
    css_komponen()
    page_header("2.3 Proses Pengelompokan Otomatis", "K-Means Clustering dan Decision Tree berjalan otomatis setiap ada data slip gaji baru.")
    n_total = len(full)
    n_used = int(full["DIANALISIS"].sum())
    n_ok = int((full["CLUSTER"] != NOT_ANALYZED).sum())
    rate = n_ok / n_total if n_total else 0.0
    sil = res["silhouette"]

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        kpi_card("Slip Diproses", str(n_total), "Seluruh slip pada file")
    with c2:
        kpi_card("Berhasil Dikelompokkan", str(n_ok), f"{n_total - n_ok} slip dikeluarkan")
    with c3:
        kpi_card("Jumlah Kelompok", str(res["k"]), "Hasil K-Means")
    with c4:
        kpi_card("Kedalaman Pohon", str(res["depth"]), "Decision Tree")

    st.markdown("### Indikator Kinerja Proses")
    g1, g2, g3 = st.columns(3, gap="medium")
    with g1:
        st.plotly_chart(gauge(rate * 100, "Tingkat Keberhasilan", 100, suffix="%",
                               steps=[{"range": [0, 100], "color": "#17243A"}]), **WIDE)
    with g2:
        sil_val = 0.0 if pd.isna(sil) else float(min(max(sil, 0.0), 1.0))
        title = "Silhouette Score" if not pd.isna(sil) else "Silhouette Score (tidak dapat dihitung)"
        st.plotly_chart(gauge(sil_val, title, 1, decimals=3, steps=[
            {"range": [0, 0.25], "color": "#4B2530"},
            {"range": [0.25, 0.5], "color": "#4A3B12"},
            {"range": [0.5, 1], "color": "#124A3B"},
        ]), **WIDE)
    with g3:
        st.plotly_chart(gauge(res["accuracy"] * 100, "Akurasi Decision Tree", 100, suffix="%",
                               steps=[{"range": [0, 100], "color": "#17243A"}]), **WIDE)
    st.caption("Tingkat keberhasilan = persentase slip gaji yang berhasil masuk ke suatu kelompok. Slip yang dikeluarkan "
               "(ALL IN / nilai kosong, sesuai pengaturan pada tahap 1.2) tidak dihitung berhasil. "
               f"Silhouette Score: {interpret_silhouette(sil)}.")

    st.markdown("### Langkah yang Dijalankan Otomatis")
    sil_txt = "–" if pd.isna(sil) else f"{sil:.3f}"
    langkah = [
        ("Preprocessing", f"{n_used} dari {n_total} slip lolos pembersihan; 5 variabel pembayaran distandardisasi."),
        ("Penentuan Jumlah Kelompok", f"k = {res['k']} dengan Silhouette Score {sil_txt}."),
        ("K-Means Clustering", f"{n_ok} slip dikelompokkan ke dalam {res['k']} kelompok."),
        ("Decision Tree", f"Kedalaman maksimum {res['depth']}; akurasi terhadap label K-Means {res['accuracy']:.1%}."),
    ]
    items = "".join(f"<div class='m2-tl-item'><b>{escape(t)}</b><div>{escape(d)}</div></div>" for t, d in langkah)
    st.markdown(f"<div class='m2-tl'>{items}</div>", unsafe_allow_html=True)
    st.info("Untuk mencoba data slip gaji baru, unggah file Excel lain melalui menu 1.1 Data Understanding. "
            "Proses K-Means dan Decision Tree langsung dijalankan ulang tanpa langkah tambahan.")

"""Halaman analisis Decision Tree."""
from html import escape

import streamlit as st

from komponen.elemen import banner
from komponen.kelompok import aturan_daun, grafik_kepentingan, pembeda_pasangan, tampilkan_pohon
from komponen.pengaturan import settings_kedalaman_pohon
from komponen.tema import css_komponen, kpi_card, page_header
from utils.pengolahan_data import WIDE


def page_decision_tree(res):
    css_komponen()
    page_header("1.5 Analisis dengan Decision Tree",
                "Mencari komponen pembayaran yang paling membedakan satu kelompok dari kelompok lainnya.")
    settings_kedalaman_pohon()
    imp = res["importance"].sort_values("Kepentingan", ascending=False).reset_index(drop=True)
    bercabang = float(imp["Kepentingan"].sum()) > 0

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        kpi_card("Pembeda Utama", imp.iloc[0]["Komponen"] if bercabang else "–", "Komponen terpenting")
    with c2:
        kpi_card("Kesesuaian Pohon", f"{res['accuracy']:.1%}", "Terhadap kelompok dari K-Means")
    with c3:
        kpi_card("Kedalaman Pohon", str(res["depth"]), "Tingkat kerumitan aturan")

    st.markdown("### Label Kelompok sebagai Target")
    st.caption("Label kelompok hasil K-Means dipakai sebagai target analisis. Lima komponen pembayaran menjadi masukan pohon keputusan.")
    target = res["counts"].rename_axis("Label kelompok (target)").reset_index(name="Jumlah slip")
    st.dataframe(target, hide_index=True, **WIDE)
    st.success(f"Label kelompok terbaca sebagai acuan analisis: {len(target)} label untuk {int(target['Jumlah slip'].sum())} slip gaji.")

    st.markdown("### Penjelasan Sederhana")
    if bercabang:
        kalimat = (f"Kelompok yang satu berbeda dari kelompok lainnya terutama karena <b>{escape(imp.iloc[0]['Komponen'])}</b> "
                   f"({imp.iloc[0]['Kepentingan']:.0%} dari seluruh pemisahan).")
        if len(imp) > 1 and imp.iloc[1]["Kepentingan"] >= 0.10:
            kalimat += f" Faktor berikutnya adalah <b>{escape(imp.iloc[1]['Komponen'])}</b> ({imp.iloc[1]['Kepentingan']:.0%})."
        banner(kalimat)
        if len(res["cluster_order"]) >= 2:
            st.dataframe(pembeda_pasangan(res), hide_index=True, **WIDE)
            st.caption("Pembeda dipilih dari komponen dengan selisih rata-rata terbesar antara dua kelompok.")
        st.markdown("### Komponen Pembeda")
        st.plotly_chart(grafik_kepentingan(imp), **WIDE)
        st.caption("Cara membaca: makin panjang batang, makin besar pengaruh komponen itu dalam membedakan kelompok.")
    else:
        st.warning("Pohon belum bercabang karena hanya ada 1 kelompok. Naikkan jumlah kelompok pada tahap 1.4.")

    with st.expander("Lihat aturan dan pohon keputusan", expanded=False):
        st.markdown("**Aturan dalam bahasa sederhana**")
        st.dataframe(aturan_daun(res), hide_index=True, **WIDE)
        tampilkan_pohon(res)
        st.caption("Setiap kotak berisi satu aturan. Cabang kiri berlaku bila syarat terpenuhi, cabang kanan bila tidak.")

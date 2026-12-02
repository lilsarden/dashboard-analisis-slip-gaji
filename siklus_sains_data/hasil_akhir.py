"""Halaman visualisasi dan evaluasi hasil."""
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen.elemen import banner, grid, tabel_berwarna
from komponen.kelompok import grafik_kepentingan, kartu_kelompok_html
from komponen.tema import cluster_color_map, css_komponen, kpi_card, page_header, style_fig
from utils.pengolahan_data import FEATURES, LABELS, WIDE, fmt_value
from utils.visualisasi import build_conclusion, build_display_table, build_excel, interpret_silhouette


def page_report(prep, res, metrics, full, all_in_label):
    css_komponen()
    page_header("1.6 Visualisasi dan Evaluasi Hasil", "Ringkasan hasil pengelompokan, ciri tiap kelompok, dan komponen pembedanya dengan bahasa yang mudah dipahami.")
    n_total, n_used = len(full), int(full["DIANALISIS"].sum())
    imp = res["importance"].sort_values("Kepentingan", ascending=False).reset_index(drop=True)
    bercabang = float(imp["Kepentingan"].sum()) > 0
    sil = res["silhouette"]
    cmap = cluster_color_map(res["cluster_order"])

    st.markdown("### Langkah 1: Daftar hasil pengelompokan slip gaji")
    tabel = build_display_table(full, prep.status)
    keyword = st.text_input("Cari nama / jabatan", placeholder="Ketik nama atau jabatan...", key="cari_hasil_akhir")
    if keyword:
        tabel = tabel[tabel["Nama Karyawan"].str.contains(keyword, case=False, na=False) |
                      tabel["Jabatan"].astype(str).str.contains(keyword, case=False, na=False)]

    def warna_kelompok(v):
        c = cmap.get(v)
        return f"background-color:{c}40;color:#F1F5F9;font-weight:600" if c else ""

    st.dataframe(tabel_berwarna(tabel, ["Cluster"], warna_kelompok), hide_index=True, height=360, **WIDE)

    st.markdown("### Langkah 2: Ciri khas pembayaran tiap kelompok")
    ringkas = f"Sebanyak <b>{n_used} slip gaji</b> dikelompokkan menjadi <b>{res['k']} kelompok</b> berdasarkan kemiripan komponen pembayaran."
    if bercabang:
        ringkas += f" Komponen yang paling membedakan antar kelompok adalah <b>{escape(imp.iloc[0]['Komponen'])}</b>."
    banner(ringkas)
    grid(kartu_kelompok_html(res), 260)

    st.markdown("### Langkah 3: Komponen pembeda berdasarkan Decision Tree")
    if bercabang:
        st.plotly_chart(grafik_kepentingan(imp, 280), **WIDE)
    else:
        st.info("Komponen pembeda baru tampil bila terbentuk minimal 2 kelompok.")

    st.markdown("### Langkah 4: Grafik hasil akhir pengelompokan")
    pilih = st.selectbox("Pilih komponen yang ingin dibandingkan", [LABELS[f] for f in FEATURES], key="pilih_komponen_hasil")
    kode = next(f for f in FEATURES if LABELS[f] == pilih)
    nilai = [float(res["profile"].loc[n, kode]) for n in res["cluster_order"]]
    fig = go.Figure(go.Bar(x=res["cluster_order"], y=nilai, marker_color=[cmap[n] for n in res["cluster_order"]],
                           text=[fmt_value(kode, v) for v in nilai], textposition="outside"))
    fig.update_layout(title=f"Rata-rata {pilih} per Kelompok", xaxis_title="", yaxis_title="Rata-rata")
    st.plotly_chart(style_fig(fig, 320), **WIDE)
    st.caption("Cara membaca: tiap warna adalah satu kelompok. Batang yang lebih tinggi berarti rata-rata komponen itu lebih besar.")

    st.markdown("### Evaluasi Hasil")
    e1, e2, e3 = st.columns(3, gap="medium")
    with e1:
        kpi_card("Slip Dianalisis", str(n_used), f"dari {n_total} slip pada file")
    with e2:
        kpi_card("Skor Silhouette", "–" if pd.isna(sil) else f"{sil:.3f}", interpret_silhouette(sil))
    with e3:
        kpi_card("Kesesuaian Pohon", f"{res['accuracy']:.1%}", "Terhadap kelompok dari K-Means")

    st.markdown("### Kesimpulan")
    banner("<ul class='m2-list'>" + "".join(
        f"<li>{escape(line).replace('**', '')}</li>" for line in build_conclusion(res, n_total, n_used)) + "</ul>")

    st.markdown("### Unduh Hasil")
    st.download_button(
        "Unduh Hasil Pengelompokan & Analisis (Excel)",
        data=build_excel(prep, full, res, metrics, all_in_label),
        file_name="hasil_analisis_slip_gaji_faraka.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

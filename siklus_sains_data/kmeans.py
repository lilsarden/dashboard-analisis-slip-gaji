"""Halaman penentuan jumlah kelompok dan K-Means Clustering."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from komponen.alur_data import pilih_k_terbaik
from komponen.elemen import STATUS_OK, STATUS_WARN, banner, tabel_berwarna
from komponen.pengaturan import settings_jumlah_cluster
from komponen.tema import cluster_color_map, css_komponen, kpi_card, page_header, style_fig
from utils.pengolahan_data import NOT_ANALYZED, SKY, WIDE
from utils.visualisasi import build_display_table, format_profile, interpret_silhouette


def page_kmeans(prep, res, metrics, full):
    css_komponen()
    page_header("1.4 Penentuan Jumlah Kelompok & K-Means Clustering",
                "Menentukan jumlah kelompok yang paling sesuai (Elbow Method dan Silhouette Score), lalu mengelompokkan slip gaji yang polanya mirip.")
    best_k = pilih_k_terbaik(metrics)
    sil = res["silhouette"]
    n_ok = int((full["CLUSTER"] != NOT_ANALYZED).sum())
    cmap = cluster_color_map(res["cluster_order"])

    c1, c2, c3 = st.columns(3, gap="medium")
    with c1:
        kpi_card("Jumlah Kelompok", str(res["k"]), f"{n_ok} slip dikelompokkan")
    with c2:
        kpi_card("Rekomendasi Sistem", str(best_k), "Skor Silhouette tertinggi")
    with c3:
        kpi_card("Skor Silhouette", "–" if pd.isna(sil) else f"{sil:.3f}", interpret_silhouette(sil))

    st.markdown("### Langkah 1: Menentukan Jumlah Kelompok")
    banner(f"Berdasarkan evaluasi data, jumlah kelompok yang paling sesuai adalah <b>{best_k} kelompok</b>. Saat ini dipakai <b>{res['k']} kelompok</b>.")
    settings_jumlah_cluster(int(metrics["k"].max()), res["k"])
    warna = [STATUS_WARN if k == res["k"] else (STATUS_OK if k == best_k else "#38BDF8") for k in metrics["k"]]
    fig = go.Figure(go.Bar(x=[f"{k} kelompok" for k in metrics["k"]], y=metrics["Silhouette"], marker_color=warna,
                           text=metrics["Silhouette"].map(lambda v: "" if pd.isna(v) else f"{v:.2f}"), textposition="outside"))
    fig.update_layout(title="Skor Silhouette untuk Setiap Pilihan Jumlah Kelompok", yaxis_title="Skor Silhouette")
    st.plotly_chart(style_fig(fig, 300), **WIDE)
    st.caption("Cara membaca: makin tinggi batang, makin jelas slip terpisah menjadi kelompok. Hijau = rekomendasi sistem, kuning = yang sedang dipakai.")
    with st.expander("Lihat grafik Elbow (detail teknis)", expanded=False):
        fig = go.Figure(go.Scatter(x=metrics["k"], y=metrics["Inertia"], mode="lines+markers",
                                   line=dict(color=SKY, width=3), marker=dict(size=9, color=SKY)))
        fig.add_vline(x=res["k"], line_dash="dash", line_color=STATUS_WARN)
        fig.update_layout(title="Elbow Method", xaxis_title="Jumlah kelompok (k)", yaxis_title="Inertia", xaxis=dict(dtick=1))
        st.plotly_chart(style_fig(fig, 300), **WIDE)
        st.caption("Pilih jumlah kelompok saat penurunan garis mulai melandai (menyerupai siku).")

    st.markdown("### Langkah 2 dan 3: Hasil Pengelompokan dan Label Kelompok")
    g1, g2 = st.columns([2, 3], gap="large")
    with g1:
        df_counts = res["counts"].reset_index()
        df_counts.columns = ["Cluster", "Jumlah Slip"]
        fig = px.pie(df_counts, names="Cluster", values="Jumlah Slip", hole=0.5, color="Cluster",
                     category_orders={"Cluster": res["cluster_order"]}, color_discrete_map=cmap)
        fig.update_traces(textinfo="percent+value", textposition="inside")
        fig.update_layout(title="Jumlah Slip di Tiap Kelompok", legend=dict(orientation="h", y=-0.1))
        st.plotly_chart(style_fig(fig, 320), **WIDE)
    with g2:
        prof = format_profile(res["profile"])
        prof.insert(0, "Jumlah Slip", res["counts"].astype(int).astype(str))
        st.markdown("**Rata-rata tiap kelompok**")
        st.dataframe(prof.reset_index().rename(columns={"CLUSTER": "Kelompok"}), hide_index=True, **WIDE)
    with st.expander("Lihat kelompok tiap slip gaji", expanded=False):
        tampil = build_display_table(full, prep.status)
        kolom = ["Nama Karyawan", "Jabatan", "Cluster"]

        def warna_kelompok(v):
            c = cmap.get(v)
            return f"background-color:{c}40;color:#F1F5F9;font-weight:600" if c else ""

        st.dataframe(tabel_berwarna(tampil[kolom], ["Cluster"], warna_kelompok), hide_index=True, height=360, **WIDE)
    n_out = len(full) - n_ok
    if n_out > 0:
        st.info(f"{n_out} slip tidak ikut pengelompokan (ALL IN / nilai kosong sesuai pengaturan pada tahap 1.2).")

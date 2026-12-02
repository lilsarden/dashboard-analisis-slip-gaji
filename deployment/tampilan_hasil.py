"""Halaman tampilan hasil pengelompokan."""
from html import escape

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from komponen.elemen import grid, tabel_berwarna
from komponen.kelompok import ciri_kelompok
from komponen.tema import cluster_color_map, css_komponen, page_header, style_fig
from utils.pengolahan_data import FEATURES, LABELS, WIDE, fmt_value
from utils.visualisasi import build_display_table


def page_tampilan_hasil(prep, res, full):
    css_komponen()
    page_header("2.2 Tampilan Hasil Pengelompokan", "Melihat slip gaji termasuk kelompok mana, beserta ciri khas tiap kelompok dengan bahasa sederhana.")
    cmap = cluster_color_map(res["cluster_order"])
    counts, profile = res["counts"], res["profile"]
    total = int(counts.sum())

    st.markdown("### Ciri Khas Tiap Kelompok")
    cards = []
    for name in res["cluster_order"]:
        n = int(counts[name])
        items = "".join(f"<li>{escape(t)}</li>" for t in ciri_kelompok(res, name))
        stats = "".join(
            f"<div class='m2-stat'><b>{escape(fmt_value(f, profile.loc[name, f]))}</b><span>{escape(lbl)}</span></div>"
            for f, lbl in [("UPAH_HARI", "Upah/hari"), ("JML_HARI", "Hari kerja"), ("LEMBUR_JAM", "Jam lembur"), ("KASBON", "Kasbon")]
        )
        cards.append(
            f"<div class='m2-card' style='--bar:{cmap[name]}'><div class='m2-sub'>{escape(name)}</div>"
            f"<div class='m2-big'>{n} slip <span class='m2-sub'>· {n / total:.0%}</span></div>"
            f"<ul class='m2-list'>{items}</ul><div class='m2-stats'>{stats}</div></div>"
        )
    grid(cards, 260)

    st.markdown("### Gambaran Kelompok")
    g1, g2 = st.columns(2, gap="large")
    with g1:
        df_counts = counts.reset_index()
        df_counts.columns = ["Kelompok", "Jumlah Slip"]
        fig = px.pie(df_counts, names="Kelompok", values="Jumlah Slip", hole=0.55, color="Kelompok",
                     category_orders={"Kelompok": res["cluster_order"]}, color_discrete_map=cmap)
        fig.update_traces(textinfo="percent+value", textposition="inside")
        fig.update_layout(title="Proporsi Slip per Kelompok", legend=dict(orientation="h", y=-0.08))
        st.plotly_chart(style_fig(fig, 380), **WIDE)
    with g2:
        cats = [LABELS[f] for f in FEATURES]
        z = res["z"].fillna(0)
        fig = go.Figure()
        for name in res["cluster_order"]:
            vals = [float(z.loc[name, f]) for f in FEATURES]
            fig.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=cats + cats[:1], name=name, fill="toself",
                                          opacity=0.6, line=dict(color=cmap[name], width=2)))
        fig.update_layout(
            template="plotly_dark", height=380, paper_bgcolor="#111C2F", title="Profil Komponen per Kelompok",
            font=dict(family="Inter, sans-serif", color="#DCE6F3"), margin=dict(l=40, r=40, t=60, b=40),
            polar=dict(bgcolor="#111C2F",
                       radialaxis=dict(visible=True, gridcolor="#2B3A52", linecolor="#2B3A52", tickfont=dict(size=10, color="#A8B7CC")),
                       angularaxis=dict(gridcolor="#2B3A52", linecolor="#2B3A52")),
            legend=dict(orientation="h", y=-0.08),
        )
        st.plotly_chart(fig, **WIDE)
    st.caption("Grafik profil memakai skor relatif terhadap rata-rata seluruh slip: makin jauh ke luar, makin tinggi dibanding rata-rata. "
               "Titik di tengah berarti mendekati rata-rata.")

    st.markdown("### Slip Gaji per Kelompok")
    display = build_display_table(full, prep.status)
    f1, f2 = st.columns([2, 1])
    keyword = f1.text_input("Cari nama / jabatan", placeholder="Ketik nama atau jabatan...", key="cari_hasil_kelompok")
    chosen = f2.multiselect("Filter kelompok", sorted(display["Cluster"].unique()), key="filter_hasil_kelompok")
    if keyword:
        mask = display["Nama Karyawan"].str.contains(keyword, case=False, na=False) | \
               display["Jabatan"].astype(str).str.contains(keyword, case=False, na=False)
        display = display[mask]
    if chosen:
        display = display[display["Cluster"].isin(chosen)]

    def warna_kelompok(v):
        c = cmap.get(v)
        return f"background-color:{c}40;color:#F1F5F9;font-weight:600" if c else ""

    st.dataframe(tabel_berwarna(display, ["Cluster"], warna_kelompok), hide_index=True, height=420, **WIDE)

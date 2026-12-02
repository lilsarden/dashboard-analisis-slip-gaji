"""Halaman Exploratory Data Analysis."""
from html import escape

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from komponen.elemen import STATUS_WARN, banner
from komponen.tema import css_komponen, page_header, style_fig
from utils.pengolahan_data import SKY, WIDE, fmt_rp


def page_eda(full):
    css_komponen()
    page_header("1.3 Exploratory Data Analysis (EDA)", "Melihat gambaran awal pola pembayaran gaji karyawan sebelum slip dikelompokkan.")
    n = len(full)
    temuan = []
    st.markdown("### Langkah 1: Membuka menu Exploratory Data Analysis (EDA)")
    st.success(f"Data slip gaji sudah dirapikan pada tahap Data Preparation dan siap dilihat polanya ({n} slip).")
    st.markdown("### Langkah 2: Melihat grafik sebaran total gaji")
    if "TOTAL_GAJI" in full.columns and full["TOTAL_GAJI"].notna().any():
        tg = full["TOTAL_GAJI"].dropna().astype(float)
        jumlah, batas = np.histogram(tg, bins=int(min(8, max(1, tg.nunique()))))
        tengah = (batas[:-1] + batas[1:]) / 2
        lebar = float(batas[1] - batas[0])
        puncak = int(np.argmax(jumlah))
        warna = [STATUS_WARN if i == puncak else SKY for i in range(len(jumlah))]
        fig = go.Figure(go.Bar(x=tengah, y=jumlah, width=lebar * 0.92, marker_color=warna, text=jumlah, textposition="outside"))
        fig.update_layout(title="Berapa Banyak Slip pada Tiap Rentang Total Gaji", xaxis_title="Total gaji (Rp)",
                          yaxis_title="Jumlah slip", xaxis_tickformat=",")
        st.plotly_chart(style_fig(fig, 340), **WIDE)
        rentang = f"{fmt_rp(batas[puncak])} sampai {fmt_rp(batas[puncak + 1])}"
        st.markdown(f"Rentang gaji yang paling banyak diterima karyawan: **{rentang}** "
                    f"({int(jumlah[puncak])} slip, {jumlah[puncak] / len(tg):.0%} dari seluruh slip).")
        st.caption("Cara membaca: batang yang paling tinggi (berwarna kuning) adalah rentang gaji yang paling banyak diterima karyawan.")
        temuan.append(f"Total gaji per slip berkisar {fmt_rp(tg.min())} sampai {fmt_rp(tg.max())}, dengan rata-rata {fmt_rp(tg.mean())}.")
        temuan.append(f"Rentang gaji yang paling banyak diterima karyawan adalah {rentang} ({int(jumlah[puncak])} slip).")
    else:
        st.warning("Data total gaji tidak ditemukan, sehingga grafik sebaran tidak dapat ditampilkan.")
    st.markdown("### Langkah 3: Melihat grafik pola lembur dan kasbon")
    lembur = full["LEMBUR_JAM"].dropna()
    n_lembur_data, ada_lembur = len(lembur), int((lembur > 0).sum())
    ada_kasbon = int((full["KASBON"].fillna(0) > 0).sum())
    pola = [("Memiliki lembur", ada_lembur, n_lembur_data), ("Memiliki kasbon", ada_kasbon, n)]
    persen = [(a / b * 100) if b else 0 for _, a, b in pola]
    fig = go.Figure(go.Bar(x=persen, y=[p[0] for p in pola], orientation="h", marker_color=SKY,
                           text=[f"{a} dari {b} slip ({pc:.0f}%)" for (_, a, b), pc in zip(pola, persen)], textposition="outside"))
    fig.update_layout(title="Berapa Persen Karyawan yang Memiliki Lembur dan Kasbon", xaxis_title="Persentase karyawan (%)",
                      xaxis=dict(range=[0, 130]), yaxis=dict(autorange="reversed"))
    st.plotly_chart(style_fig(fig, 260), **WIDE)
    st.caption("Cara membaca: makin panjang batang, makin banyak karyawan yang memiliki lembur atau kasbon.")
    if n_lembur_data < n:
        st.caption(f"{n - n_lembur_data} slip tidak dihitung pada lembur karena jam lemburnya bertanda ALL IN atau kosong.")
    temuan.append(f"{ada_lembur} dari {n_lembur_data} slip ({persen[0]:.0f}%) memiliki jam lembur.")
    temuan.append(f"{ada_kasbon} dari {n} slip ({persen[1]:.0f}%) memiliki kasbon.")
    st.markdown("### Langkah 4: Membaca temuan awal dari data")
    banner("<ul class='m2-list'>" + "".join(f"<li>{escape(t)}</li>" for t in temuan) + "</ul>")

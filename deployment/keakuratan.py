"""Halaman keakuratan hasil."""
from html import escape

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from komponen.elemen import STATUS_BAD, STATUS_MUTED, STATUS_OK, STATUS_WARN, grid, tabel_berwarna, warna_status
from komponen.tema import css_komponen, kpi_card, page_header, style_fig
from utils.pengolahan_data import SKY, WIDE, fmt_rp


def page_keakuratan(prep, res, full):
    css_komponen()
    page_header("2.4 Keakuratan Hasil", "Membandingkan hasil aplikasi dengan pengecekan manual pada sampel data.")
    kesimpulan = []
    st.markdown("### Pengecekan 1: Kelompok Dihitung Ulang")
    st.write("Setiap slip dihitung ulang jaraknya ke pusat tiap kelompok (data distandardisasi), "
             "lalu dicocokkan dengan kelompok yang diberikan aplikasi.")
    X = prep.X
    Z = ((X - X.mean()) / X.std(ddof=0).replace(0, np.nan)).fillna(0)
    labels = res["labels"].reindex(Z.index)
    centers = Z.groupby(labels).mean()
    dist = pd.DataFrame({c: ((Z - centers.loc[c]) ** 2).sum(axis=1) for c in centers.index})
    nearest = dist.idxmin(axis=1)
    cocok = nearest == labels

    k1, k2 = st.columns(2, gap="medium")
    with k1:
        kpi_card("Slip Sesuai", f"{int(cocok.sum())} dari {len(cocok)}", "Kelompok aplikasi = kelompok hitung ulang")
    with k2:
        kpi_card("Tingkat Kesesuaian", f"{cocok.mean():.1%}", "Pada seluruh slip yang dianalisis")

    left, right = st.columns([1, 1], gap="large")
    with left:
        order = res["cluster_order"]
        ct = pd.crosstab(labels.rename("Kelompok aplikasi"), nearest.rename("Kelompok hitung ulang"))
        ct = ct.reindex(index=order, columns=order, fill_value=0)
        fig = px.imshow(ct, text_auto=True, aspect="auto",
                        color_continuous_scale=[[0, "#111C2F"], [1, "#2DD4BF"]],
                        labels=dict(x="Kelompok hitung ulang", y="Kelompok aplikasi", color="Jumlah slip"))
        fig.update_layout(title="Kecocokan Kelompok (Aplikasi vs Hitung Ulang)")
        st.plotly_chart(style_fig(fig, 340), **WIDE)
    with right:
        sample = pd.DataFrame({
            "Nama Karyawan": prep.data.loc[Z.index, "NAMA"],
            "Kelompok Aplikasi": labels,
            "Kelompok Hitung Ulang": nearest,
            "Hasil": np.where(cocok, "Sesuai", "Berbeda"),
        })
        st.caption("Contoh 10 slip pertama:")
        st.dataframe(tabel_berwarna(sample.head(10), ["Hasil"], warna_status), hide_index=True, height=340, **WIDE)
    kesimpulan.append(("Pengelompokan", bool(cocok.all()),
                       f"{int(cocok.sum())} dari {len(cocok)} slip cocok dengan perhitungan ulang"))
    st.markdown("### Pengecekan 2: Perhitungan Gaji pada Sampel Slip")
    need = ["JML_HARI", "UPAH_HARI", "LEMBUR_JAM", "UPAH_LEMBUR_JAM", "TOTAL_GAJI", "KASBON", "SISA_GAJI"]
    if not all(c in full.columns for c in need):
        st.info("Kolom total gaji, kasbon, atau sisa gaji tidak lengkap, sehingga pengecekan ini dilewati.")
    else:
        st.write("Total gaji dihitung ulang dari hari kerja x upah harian + jam lembur x upah lembur, "
                 "lalu sisa gaji dari total gaji dikurangi kasbon. Hasilnya dibandingkan dengan nilai pada file.")
        chk = full[["NAMA"] + need].copy()
        total_hitung = chk["JML_HARI"] * chk["UPAH_HARI"] + chk["LEMBUR_JAM"] * chk["UPAH_LEMBUR_JAM"]
        sisa_hitung = chk["TOTAL_GAJI"] - chk["KASBON"].fillna(0)

        def verdict(hitung, asli):
            return np.where(hitung.isna() | asli.isna(), "Tidak dapat dicek",
                            np.where((hitung - asli).abs() <= 1, "Sesuai", "Berbeda"))

        st_total = verdict(total_hitung, chk["TOTAL_GAJI"])
        st_sisa = verdict(sisa_hitung, chk["SISA_GAJI"])

        h1, h2 = st.columns(2, gap="large")
        with h1:
            fig = go.Figure()
            for status, color in [("Sesuai", STATUS_OK), ("Berbeda", STATUS_BAD), ("Tidak dapat dicek", STATUS_MUTED)]:
                vals = [int((st_total == status).sum()), int((st_sisa == status).sum())]
                fig.add_trace(go.Bar(y=["Total gaji", "Sisa gaji"], x=vals, name=status, orientation="h",
                                     marker_color=color, text=vals, textposition="inside"))
            fig.update_layout(barmode="stack", title="Hasil Pengecekan Perhitungan Gaji", xaxis_title="Jumlah slip",
                              legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(style_fig(fig, 340), **WIDE)
        with h2:
            both = total_hitung.notna() & chk["TOTAL_GAJI"].notna()
            fig = go.Figure()
            if both.any():
                x, y = total_hitung[both], chk["TOTAL_GAJI"][both]
                lo, hi = float(min(x.min(), y.min())), float(max(x.max(), y.max()))
                fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="Sama persis",
                                         line=dict(dash="dash", color=STATUS_MUTED)))
                fig.add_trace(go.Scatter(x=x, y=y, mode="markers", name="Slip", text=chk.loc[both, "NAMA"],
                                         marker=dict(size=9, color=SKY, line=dict(width=1, color="white"))))
            fig.update_layout(title="Total Gaji: Hitung Ulang vs File", xaxis_title="Hitung ulang (Rp)",
                              yaxis_title="Pada file (Rp)", xaxis_tickformat=",", yaxis_tickformat=",",
                              legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(style_fig(fig, 340), **WIDE)

        out = pd.DataFrame({
            "Nama Karyawan": chk["NAMA"],
            "Total Gaji (file)": [fmt_rp(v) for v in chk["TOTAL_GAJI"]],
            "Total Gaji (hitung ulang)": [fmt_rp(v) for v in total_hitung],
            "Status Total": st_total,
            "Sisa Gaji (file)": [fmt_rp(v) for v in chk["SISA_GAJI"]],
            "Sisa Gaji (hitung ulang)": [fmt_rp(v) for v in sisa_hitung],
            "Status Sisa": st_sisa,
        })
        n_cek = int((st_total != "Tidak dapat dicek").sum())
        n_ok = int((st_total == "Sesuai").sum())
        n_beda = int((st_total == "Berbeda").sum() + (st_sisa == "Berbeda").sum())
        st.markdown(f"Total gaji yang dapat dicek: **{n_cek}** slip, sesuai: **{n_ok}** slip.")
        st.caption("Contoh 10 slip pertama:")
        st.dataframe(tabel_berwarna(out.head(10), ["Status Total", "Status Sisa"], warna_status),
                     hide_index=True, **WIDE)
        st.caption("Selisih sampai Rp 1 dianggap sesuai. Slip dengan nilai ALL IN atau kosong pada komponen lembur ditandai 'Tidak dapat dicek'.")
        kesimpulan.append(("Perhitungan gaji", n_beda == 0,
                           f"{n_ok} dari {n_cek} slip yang dapat dicek sesuai perhitungan ulang"))

    st.markdown("### Kesimpulan Keakuratan")
    cards = []
    for name, ok, note in kesimpulan:
        color = STATUS_OK if ok else STATUS_WARN
        badge = "✓ Sesuai" if ok else "! Perlu dicek"
        cards.append(
            f"<div class='m2-card' style='--bar:{color}'><div class='m2-title'>{escape(name)}</div>"
            f"<div class='m2-note'>{escape(note)}</div>"
            f"<span class='m2-badge' style='color:{color};border-color:{color}'>{badge}</span></div>"
        )
    grid(cards, 260)

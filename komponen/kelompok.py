"""Penjelasan kelompok dan Decision Tree yang dipakai lebih dari satu halaman."""
from html import escape

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen.tema import cluster_color_map, style_fig
from utils.pemodelan import draw_tree
from utils.pengolahan_data import FEATURES, LABELS, SKY, fmt_value


def ciri_kelompok(res, name):
    z, prof = res["z"], res["profile"]
    picks = [f for f in z.loc[name].abs().sort_values(ascending=False).index[:2] if abs(z.loc[name, f]) >= 0.3]
    out = []
    for f in picks:
        arah = "di atas" if z.loc[name, f] > 0 else "di bawah"
        out.append(f"{LABELS[f]} {arah} rata-rata ({fmt_value(f, prof.loc[name, f])})")
    return out or ["Seluruh komponen mendekati rata-rata keseluruhan"]


def kartu_kelompok_html(res):
    cmap = cluster_color_map(res["cluster_order"])
    counts, profile = res["counts"], res["profile"]
    total = int(counts.sum())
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
    return cards


def pembeda_pasangan(res):
    z, prof, order = res["z"].fillna(0), res["profile"], res["cluster_order"]
    rows = []
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            f = (z.loc[a] - z.loc[b]).abs().idxmax()
            rows.append({
                "Pasangan Kelompok": f"{a} vs {b}",
                "Penjelasan": f"{a} berbeda dari {b} terutama karena {LABELS[f].lower()}.",
                "Perbandingan": f"{a}: {fmt_value(f, prof.loc[a, f])}  |  {b}: {fmt_value(f, prof.loc[b, f])}",
            })
    return pd.DataFrame(rows)


def aturan_daun(res):
    """Aturan Decision Tree dalam kalimat sederhana (satu baris per daun)."""
    t, classes = res["tree"].tree_, list(res["tree"].classes_)
    rows = []

    def walk(node, conds):
        if t.children_left[node] == t.children_right[node]:
            rows.append({
                "Jika": " dan ".join(conds) if conds else "Semua slip",
                "Maka Termasuk": classes[int(np.argmax(t.value[node]))],
                "Jumlah Slip": int(t.n_node_samples[node]),
            })
            return
        code = FEATURES[t.feature[node]]
        thr = fmt_value(code, t.threshold[node])
        walk(t.children_left[node], conds + [f"{LABELS[code]} ≤ {thr}"])
        walk(t.children_right[node], conds + [f"{LABELS[code]} > {thr}"])

    walk(0, [])
    return pd.DataFrame(rows)


def tampilkan_pohon(res):
    fig = draw_tree(res)
    try:
        for ann in fig.axes[0].texts:
            ap = getattr(ann, "arrow_patch", None)
            if ap is not None:
                ap.set_edgecolor("#CBD5E1")
    except Exception:
        pass
    st.pyplot(fig)
    plt.close(fig)


def grafik_kepentingan(imp, tinggi=300):
    imp_asc = imp.sort_values("Kepentingan", ascending=True)
    warna = ["#64748B"] * len(imp_asc)
    warna[-1] = SKY
    fig = go.Figure(go.Bar(x=imp_asc["Kepentingan"], y=imp_asc["Komponen"], orientation="h", marker_color=warna,
                           text=imp_asc["Kepentingan"].map(lambda v: f"{v:.0%}"), textposition="outside"))
    fig.update_layout(title="Komponen yang Paling Membedakan Kelompok", xaxis_tickformat=".0%", xaxis_title="Seberapa besar pengaruhnya")
    return style_fig(fig, tinggi)

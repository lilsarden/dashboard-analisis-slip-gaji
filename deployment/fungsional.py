"""Halaman Fungsional."""
from html import escape

import streamlit as st

from komponen.elemen import STATUS_OK, STATUS_WARN, grid
from komponen.tema import css_komponen, kpi_card


def page_fungsional(prep, res, full, metrics):
    css_komponen()
    n_total = len(full)
    n_used = int(full["DIANALISIS"].sum())
    n_group = int(res["labels"].nunique())
    tree_split = float(res["importance"]["Kepentingan"].sum()) > 0

    steps = [
        ("Input Data", n_total > 0,
         f"{n_total} slip gaji terbaca dari file Excel", "Data belum terbaca"),
        ("Preprocessing", n_used > 0,
         f"{n_used} slip siap dianalisis dan sudah distandardisasi", "Tidak ada slip yang dapat dianalisis"),
        ("K-Means Clustering", n_group >= 2,
         f"{n_group} kelompok terbentuk (k = {res['k']})", "Baru 1 kelompok. Naikkan jumlah cluster (k) pada tahap 1.4"),
        ("Decision Tree", tree_split,
         f"Pohon bercabang, akurasi {res['accuracy']:.1%}", "Pohon belum bercabang karena hanya ada 1 kelompok"),
        ("Tampilan Hasil", (not res["profile"].empty) and (not metrics.empty),
         "Karakteristik kelompok dan grafik evaluasi tersedia", "Hasil belum tersedia"),
    ]
    n_ok = sum(1 for s in steps if s[1])

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        kpi_card("Tahap Berjalan", f"{n_ok} / {len(steps)}", "Fitur utama aplikasi")
    with c2:
        kpi_card("Slip Dianalisis", str(n_used), f"dari {n_total} slip pada file")
    with c3:
        kpi_card("Jumlah Kelompok", str(n_group), f"k = {res['k']}")
    with c4:
        kpi_card("Akurasi Decision Tree", f"{res['accuracy']:.1%}", "Terhadap label K-Means")

    st.markdown("### Alur Pemrosesan")
    cards = []
    for i, (name, ok, good, bad) in enumerate(steps, start=1):
        color = STATUS_OK if ok else STATUS_WARN
        badge = "✓ Berjalan" if ok else "! Perlu perhatian"
        cards.append(
            f"<div class='m2-card' style='--bar:{color}'><div class='m2-no'>{i}</div>"
            f"<div class='m2-title'>{escape(name)}</div><div class='m2-note'>{escape(good if ok else bad)}</div>"
            f"<span class='m2-badge' style='color:{color};border-color:{color}'>{badge}</span></div>"
        )
    grid(cards, 190)

    if n_ok == len(steps):
        st.success("Semua fitur utama (input data, proses pengelompokan, tampilan hasil) berjalan tanpa error.")
    else:
        st.warning("Ada tahap yang perlu diperhatikan. Lihat keterangan pada kartu tahap yang bertanda kuning.")

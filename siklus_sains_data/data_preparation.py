"""Halaman Data Preparation."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from komponen.elemen import STATUS_BAD, STATUS_MUTED, STATUS_OK, STATUS_WARN, chips
from komponen.pemeriksaan import cek_perhitungan_gaji
from komponen.pengaturan import settings_penanganan_data
from komponen.tema import css_komponen, page_header, style_fig
from utils.pengolahan_data import FEATURES, LABELS, WIDE, fmt_value


def page_preparation(prep, full):
    css_komponen()
    page_header("1.2 Data Preparation", "Menyiapkan data slip gaji agar bersih dan siap diolah untuk proses pengelompokan.")
    qi = prep.quality.set_index("Komponen")
    X = prep.X
    nama_f = [LABELS[f] for f in FEATURES]
    dup_n = int(st.session_state.get("dup_dihapus", 0))
    fmt_cnt = st.session_state.get("format_diperbaiki", {})
    Z = ((X - X.mean()) / X.std(ddof=0).replace(0, np.nan)).fillna(0)
    sisa_kosong = int(X.isna().sum().sum())
    ganda_sisa = int(full.duplicated(subset=["NAMA"]).sum())

    st.markdown("### Langkah 1: Memilih 5 komponen utama slip gaji")
    st.caption("Lima komponen pembayaran berikut dipakai untuk mengelompokkan slip gaji.")
    st.markdown(f"<div class='m2-card' style='--bar:{STATUS_OK}'>{chips(nama_f, STATUS_OK)}</div>", unsafe_allow_html=True)
    st.success("Kelima komponen utama slip gaji terpilih dan siap diproses.")

    st.markdown("### Langkah 2: Mengecek data kosong, ganda, atau salah format angka")
    st.caption("Setiap variabel diperiksa. Batang hijau berarti data terisi dengan benar, warna lain berarti ada masalah yang perlu dibersihkan.")
    seri = [("Terisi dengan benar", STATUS_OK), ("Format tidak sesuai (mis. teks \"Rp 150.000\")", STATUS_WARN),
            ("Kosong", STATUS_MUTED), ("Tidak valid (bukan angka)", STATUS_BAD), ("ALL IN", "#A78BFA")]

    def hitung(f):
        r = qi.loc[LABELS[f]]
        fm = int(fmt_cnt.get(f, 0))
        return [int(r["Valid (angka)"]) - fm, fm, int(r["Kosong"]), int(r["Nonnumerik lain"]), int(r["ALL IN"])]

    data2 = {f: hitung(f) for f in FEATURES}
    fig = go.Figure()
    for i, (nama, warna) in enumerate(seri):
        fig.add_trace(go.Bar(y=nama_f, x=[data2[f][i] for f in FEATURES], name=nama, orientation="h", marker_color=warna))
    fig.update_layout(barmode="stack", title="Kondisi Data pada Setiap Variabel", xaxis_title="Jumlah slip",
                      yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=-0.35))
    st.plotly_chart(style_fig(fig, 340), **WIDE)
    masalah = {f: sum(data2[f][1:]) for f in FEATURES}
    n_format = sum(data2[f][1] for f in FEATURES)
    n_kosong = sum(data2[f][2] for f in FEATURES)
    n_invalid = sum(data2[f][3] for f in FEATURES)
    n_all_in = sum(data2[f][4] for f in FEATURES)
    if sum(masalah.values()) or dup_n:
        st.warning(f"Seluruh data bermasalah berhasil ditemukan: {n_kosong} kosong, {n_invalid} tidak valid, "
                   f"{n_all_in} bertanda ALL IN, {n_format} salah format, dan {dup_n} data ganda (nama yang sama).")
    else:
        st.success("Seluruh data sudah diperiksa dan tidak ditemukan data kosong, ganda, maupun salah format.")

        st.markdown("### Langkah 3: Memperbaiki atau menghapus baris data yang tidak lengkap")
    st.caption("Pilih cara menangani data yang bermasalah: diperbaiki (diisi nilai pengganti) atau dihapus (slip tidak ikut analisis).")
    settings_penanganan_data()
    n_kasbon = data2["KASBON"][2]
    n_blank = n_kosong + n_invalid - n_kasbon
    st.dataframe(pd.DataFrame([
        {"Masalah": "Nilai ALL IN", "Jumlah data": n_all_in, "Cara membersihkan": st.session_state["cfg_all_in"]},
        {"Masalah": "Data kosong / tidak valid (selain kasbon)", "Jumlah data": n_blank, "Cara membersihkan": st.session_state["cfg_blank"]},
        {"Masalah": "Kasbon kosong", "Jumlah data": n_kasbon,
         "Cara membersihkan": "Dianggap 0 (tidak ada kasbon)" if st.session_state["cfg_kasbon"] else "Mengikuti pilihan data kosong"},
        {"Masalah": "Format tidak sesuai", "Jumlah data": n_format, "Cara membersihkan": "Diubah otomatis menjadi angka"},
        {"Masalah": "Data ganda", "Jumlah data": dup_n, "Cara membersihkan": "Dihapus, data pertama dipertahankan"},
    ]), hide_index=True, **WIDE)

    n_total = len(full)
    n_out = n_total - int(full["DIANALISIS"].sum())
    st.markdown(f"**Dampak pilihan saat ini:** {n_total - n_out} dari {n_total} slip dipakai untuk analisis, "
                f"{n_out} slip dihapus ({n_out / n_total:.0%}).")
    if n_total and n_out / n_total >= 0.2:
        st.warning("Cukup banyak slip yang dihapus dari analisis. Jika kolom yang kosong sebenarnya berarti \"tidak ada\" "
                   "(misalnya tidak lembur), konfirmasikan maknanya kepada mitra sebelum memilih cara pembersihan.")
    if n_out:
        with st.expander("Lihat slip yang dihapus dan alasannya", expanded=False):
            st.dataframe(full.loc[~full["DIANALISIS"], ["NAMA", "CATATAN_DATA"]].rename(
                columns={"NAMA": "Nama Karyawan", "CATATAN_DATA": "Alasan"}), hide_index=True, **WIDE)
    with st.expander("Panduan memilih cara pembersihan", expanded=False):
        st.markdown(
            "- **Nilai ALL IN** (lembur sudah termasuk gaji): *Keluarkan* berarti slip tidak ikut analisis. "
            "*Isi dengan 0* berarti lembur dianggap 0 karena sudah termasuk gaji. "
            "*Isi dengan median* memakai nilai tengah kolom, kurang cocok untuk ALL IN.\n"
            "- **Data kosong / tidak valid**: *Isi dengan median* memakai nilai tengah kolom dan slip tetap dipakai. "
            "*Keluarkan baris* membuang slip tersebut.\n"
            "- **Kasbon kosong**: bila dicentang, kosong dianggap tidak ada kasbon (0).\n"
            "- Bila ragu, coba beberapa pilihan dan bandingkan jumlah slip yang dihapus di atas.")
    if sisa_kosong == 0 and ganda_sisa == 0:
        st.success("Data slip gaji sudah bersih dan rapi tanpa ada baris yang rusak.")
    else:
        st.warning("Data belum sepenuhnya bersih. Ubah pilihan pembersihan di atas.")

        st.markdown("### Langkah 4: Melakukan pengecekan kembali setelah proses pembersihan")
    st.markdown(
        "**Cara membaca hasil pengecekan:**\n\n"
        "1. Grafik membandingkan jumlah data bermasalah **sebelum** (kuning) dan **sesudah** (hijau) dibersihkan.\n"
        "2. Angka di atas batang adalah jumlahnya. Angka **0** pada batang hijau berarti data sudah bersih.\n"
        "3. Tabel di bawah grafik menjelaskan **penyebab turunnya angka**: diperbaiki (diisi nilai pengganti) "
        "atau dihapus (slip tidak ikut analisis).\n"
        "4. Bagian terakhir mencocokkan angka gaji pada file dengan hasil hitung ulang.")
    label4 = nama_f + ["Data ganda"]
    sebelum = [masalah[f] for f in FEATURES] + [dup_n]
    sesudah = [int(X[f].isna().sum()) for f in FEATURES] + [ganda_sisa]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=label4, y=sebelum, name="Sebelum dibersihkan", marker_color=STATUS_WARN,
                         text=sebelum, textposition="outside"))
    fig.add_trace(go.Bar(x=label4, y=sesudah, name="Sesudah dibersihkan", marker_color=STATUS_OK,
                         text=sesudah, textposition="outside"))
    fig.update_layout(barmode="group", title="Jumlah Data Bermasalah: Sebelum dan Sesudah Dibersihkan",
                      yaxis_title="Jumlah data bermasalah", legend=dict(orientation="h", y=-0.3))
    st.plotly_chart(style_fig(fig, 340), **WIDE)

    sel_masalah = prep.status
    penyebab = []
    for f in FEATURES:
        bermasalah = sel_masalah[f] != "ok"
        diisi = int((bermasalah & full["DIANALISIS"]).sum())
        dihapus = int((bermasalah & ~full["DIANALISIS"]).sum())
        format_ok = int(fmt_cnt.get(f, 0))
        penyebab.append({"Variabel": LABELS[f], "Ditemukan": diisi + dihapus + format_ok,
                         "Diperbaiki (diisi nilai pengganti)": diisi, "Dihapus (slip tidak ikut analisis)": dihapus,
                         "Format diperbaiki": format_ok, "Tersisa": int(X[f].isna().sum())})
    penyebab.append({"Variabel": "Data ganda", "Ditemukan": dup_n, "Diperbaiki (diisi nilai pengganti)": 0,
                     "Dihapus (slip tidak ikut analisis)": dup_n, "Format diperbaiki": 0, "Tersisa": ganda_sisa})
    tabel_penyebab = pd.DataFrame(penyebab)
    st.markdown("**Penyebab turunnya data bermasalah:**")
    st.dataframe(tabel_penyebab, hide_index=True, **WIDE)
    terbesar = tabel_penyebab.iloc[tabel_penyebab["Ditemukan"].idxmax()]
    if terbesar["Ditemukan"] > 0:
        st.caption(f"Contoh: {terbesar['Variabel']} turun dari {int(terbesar['Ditemukan'])} menjadi {int(terbesar['Tersisa'])} karena "
                   f"{int(terbesar['Diperbaiki (diisi nilai pengganti)'])} data diperbaiki (diisi nilai pengganti), "
                   f"{int(terbesar['Dihapus (slip tidak ikut analisis)'])} data dihapus bersama slipnya, dan "
                   f"{int(terbesar['Format diperbaiki'])} data diperbaiki formatnya.")
    if sum(sesudah) == 0:
        st.success("Setelah dibersihkan, tidak ada lagi data kosong, tidak valid, maupun ganda.")
    else:
        st.warning(f"Masih ada {sum(sesudah)} data bermasalah. Ubah pilihan pembersihan pada Langkah 3.")

    st.markdown("**Pencocokan angka gaji dengan rincian pada file:**")
    st.caption("Setiap angka gaji dihitung ulang dari komponennya. Selisih sampai Rp 1 dianggap sesuai.")
    hasil_cek = cek_perhitungan_gaji(full)
    if hasil_cek is None:
        st.info("Kolom rincian gaji tidak lengkap, sehingga pencocokan angka dilewati.")
    else:
        ringkasan_cek, selisih_cek = hasil_cek
        st.dataframe(ringkasan_cek, hide_index=True, **WIDE)
        if selisih_cek.empty:
            st.success("Seluruh angka pada tabel gaji dipastikan akurat dan sesuai rincian perusahaan.")
        else:
            st.warning(f"{selisih_cek['Nama Karyawan'].nunique()} slip memiliki angka yang berbeda dari hasil hitung ulang. "
                       "Lihat rincian selisih di bawah, lalu cocokkan dengan rincian perusahaan.")
            with st.expander("Lihat rincian selisih", expanded=True):
                st.dataframe(selisih_cek, hide_index=True, **WIDE)

    st.markdown("### Langkah 5: Melakukan penyesuaian skala angka (standardisasi)")
    st.caption("Variabel memiliki satuan berbeda (rupiah, hari, jam), sehingga skalanya disamakan agar adil. "
               "Setelah itu, nilai di atas rata-rata menjadi positif dan di bawah rata-rata menjadi negatif.")
    idx = X.index[0]

    def nol(v):
        return f"{round(float(v), 2) + 0.0:.2f}".replace(".", ",")

    st.markdown(f"**Contoh pada slip {prep.data.loc[idx, 'NAMA']}:**")
    st.dataframe(pd.DataFrame({
        "Variabel": nama_f,
        "Nilai asli": [fmt_value(f, X.loc[idx, f]) for f in FEATURES],
        "Setelah disamakan skalanya": [nol(Z.loc[idx, f]) for f in FEATURES],
    }), hide_index=True, **WIDE)
    std_ok = all(abs(float(Z[f].std(ddof=0)) - 1) < 1e-6 or float(Z[f].std(ddof=0)) == 0 for f in FEATURES)
    mean_ok = all(abs(float(Z[f].mean())) < 1e-6 for f in FEATURES)
    if std_ok and mean_ok:
        st.success("Seluruh komponen pembayaran sudah memiliki bobot perbandingan yang seimbang "
                   "(rata-rata 0 dan simpangan baku 1) untuk proses pengelompokan otomatis.")
    else:
        st.warning("Skala komponen pembayaran belum seimbang. Periksa pilihan pembersihan pada Langkah 3.")

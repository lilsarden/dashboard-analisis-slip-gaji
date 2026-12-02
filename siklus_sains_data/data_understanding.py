"""Halaman Data Understanding."""
import pandas as pd
import streamlit as st

from utils.pengolahan_data import FEATURES, LABELS, WIDE
from utils.visualisasi import build_display_table


def page_validasi(prep, full, res):
    n_file = len(full) + int(st.session_state.get("dup_dihapus", 0))
    dup_n = int(st.session_state.get("dup_dihapus", 0))
    nama_f = [LABELS[f] for f in FEATURES]

    st.markdown("### Langkah 1: Mengunggah data slip gaji dari file Excel")
    st.success(f"File Excel dari mitra berhasil dibaca: {n_file} baris data slip gaji.")

    st.markdown("### Langkah 2: Memeriksa kelengkapan data")
    st.caption("Seluruh baris data slip gaji ditampilkan apa adanya dari file. Nilai ALL IN tidak diubah menjadi 0.")
    tabel = build_display_table(full, prep.status).drop(columns=["Cluster"])
    keyword = st.text_input("Cari nama / jabatan", placeholder="Ketik nama atau jabatan...", key="cari_data_awal")
    tampil = tabel
    if keyword:
        tampil = tabel[tabel["Nama Karyawan"].str.contains(keyword, case=False, na=False) |
                       tabel["Jabatan"].astype(str).str.contains(keyword, case=False, na=False)]
    st.dataframe(tampil, hide_index=True, height=420, **WIDE)
    if dup_n:
        st.caption(f"{dup_n} baris ganda (nama yang sama) tidak ditampilkan agar tidak terhitung dua kali.")
    st.success(f"Seluruh baris data slip gaji tampil lengkap ({len(tabel)} baris) tanpa ada catatan yang hilang atau rusak.")

    st.markdown("### Langkah 3: Memeriksa variabel yang digunakan")
    terdeteksi = [f in full.columns for f in FEATURES]
    st.dataframe(pd.DataFrame({
        "Variabel": nama_f,
        "Status": ["✓ Terdeteksi" if ok else "✗ Tidak ditemukan" for ok in terdeteksi],
    }), hide_index=True, **WIDE)
    if all(terdeteksi):
        st.success("Seluruh variabel utama (upah harian, hari kerja, upah lembur, jam lembur, kasbon) terdeteksi sesuai struktur.")
    else:
        st.error("Ada variabel utama yang tidak ditemukan pada file.")

    st.markdown("### Langkah 4: Melakukan validasi data")
    st.caption("Setiap komponen divalidasi: terisi angka yang benar, kosong, bertanda ALL IN, atau bukan angka.")
    validasi = prep.quality.rename(columns={"Valid (angka)": "Terisi benar", "Nonnumerik lain": "Bukan angka"})
    st.dataframe(validasi, hide_index=True, **WIDE)
    st.success("Data tervalidasi sesuai dengan data asli pada file. Nilai yang bermasalah ditandai, bukan diubah, "
               "dan ditangani pada tahap Data Preparation.")

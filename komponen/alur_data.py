"""Alur data: unggah file, pembersihan, K-Means, dan Decision Tree."""
from dataclasses import dataclass
from pathlib import Path

from sklearn.preprocessing import StandardScaler
import pandas as pd
import streamlit as st

from komponen.pengaturan import settings_penanganan_data
from komponen.tema import page_header
from utils.pemodelan import evaluate_k, run_analysis
from utils.pengolahan_data import ALL_IN_OPTIONS, BLANK_OPTIONS, DEFAULT_FILE, DEFAULT_SHEET, FEATURES, LABELS, NOT_ANALYZED, NUMERIC_COLS, list_sheets, load_excel, parse_number, prepare_data


def _simpan_file_unggahan():
    f = st.session_state.get("w_upload")
    st.session_state["file_bytes"] = None if f is None else f.getvalue()
    st.session_state["file_name"] = None if f is None else f.name


def panel_unggah():
    """Kotak unggah file Excel, ditampilkan pada menu 1.1 Data Understanding."""
    st.file_uploader("Unggah file Excel slip gaji", type=["xlsx", "xlsm", "xls"],
                     key="w_upload", on_change=_simpan_file_unggahan)
    if st.session_state.get("file_name"):
        st.caption(f"File yang sedang dianalisis: {st.session_state['file_name']}")
    elif Path(DEFAULT_FILE).exists():
        st.caption(f"Memakai file lokal: {DEFAULT_FILE}")


def get_excel_source():
    """File dari menu 1.1 (disimpan di session_state); jika belum ada, pakai DEFAULT_FILE bila ada."""
    if st.session_state.get("file_bytes") is not None:
        return st.session_state["file_bytes"], st.session_state["file_name"]
    if Path(DEFAULT_FILE).exists():
        return Path(DEFAULT_FILE).read_bytes(), DEFAULT_FILE
    return None


def pilih_sheet(file_bytes, sheets):
    """Sheet dipilih otomatis: DEFAULT_SHEET bila kolomnya lengkap, lalu sheet pertama yang kolomnya lengkap."""
    urutan = ([DEFAULT_SHEET] if DEFAULT_SHEET in sheets else []) + [x for x in sheets if x != DEFAULT_SHEET]
    for nama in urutan:
        try:
            df, _ = load_excel(file_bytes, nama)
        except Exception:
            continue
        if "NAMA" in df.columns and all(f in df.columns for f in FEATURES):
            return nama
    return urutan[0]


def pilih_k_terbaik(metrics):
    sil = metrics["Silhouette"]
    return int(metrics.loc[sil.idxmax(), "k"]) if sil.notna().any() else int(metrics["k"].min())


@dataclass
class KonteksAnalisis:
    """Hasil olahan data yang dipakai bersama oleh kedua dashboard."""
    prep: object
    full: pd.DataFrame
    res: dict
    metrics: pd.DataFrame
    all_in_label: str
    file_name: str
    sheet: str


FORMAT_FILE = (
    "Format yang dibaca: file Excel (sheet dipilih otomatis) dengan kolom NAMA KARYAWAN, JABATAN, UPAH / GAJI (HARI), "
    "UPAH / GAJI LEMBUR / JAM, JML HARI, LEMBUR (JAM), JML UPAH/GAJI, JML UPAH/GAJI LEMBUR, TOTAL GAJI, KASBON, SISA GAJI."
)


def siapkan_analisis(menu_unggah):
    """Membaca file, membersihkan data, lalu menjalankan K-Means dan Decision Tree.

    Mengembalikan KonteksAnalisis, atau None bila data belum siap (pesan sudah ditampilkan).
    """
    sumber = get_excel_source()
    if sumber is None:
        if not menu_unggah:
            page_header("Belum Ada Data", "Unggah file Excel slip gaji terlebih dahulu pada menu Data Understanding "
                                          "(Siklus Sains Data) atau menu Fungsional (Deployment).")
        st.info(FORMAT_FILE)
        return None
    file_bytes, file_name = sumber

    try:
        sheet = pilih_sheet(file_bytes, list_sheets(file_bytes))
        df_raw, found_headers = load_excel(file_bytes, sheet)
    except Exception as exc:
        st.error(f"File tidak dapat dibaca: {exc}. Unggah file yang sesuai pada menu Data Understanding atau Fungsional.")
        return None

    kurang = [LABELS[f] for f in FEATURES if f not in df_raw.columns]
    if "NAMA" not in df_raw.columns or kurang:
        st.error("Kolom yang dibutuhkan belum lengkap pada file ini. Unggah file yang sesuai pada menu Data Understanding atau Fungsional.")
        st.write("Kolom tidak ditemukan:", ", ".join(kurang) if kurang else "NAMA KARYAWAN")
        st.write("Header yang terbaca:", ", ".join(found_headers))
        return None

    n_sebelum = len(df_raw)
    st.session_state["dup_nama"] = df_raw.loc[df_raw.duplicated(subset=["NAMA"], keep="first"), "NAMA"].tolist()
    df_raw = df_raw.drop_duplicates(subset=["NAMA"], keep="first").copy()
    st.session_state["dup_dihapus"] = n_sebelum - len(df_raw)
    st.session_state["format_diperbaiki"] = {
        c: sum(1 for v in df_raw[c] if isinstance(v, str) and parse_number(v)[1] == "ok")
        for c in NUMERIC_COLS if c in df_raw.columns}

    all_in_label = st.session_state["cfg_all_in"]
    prep = prepare_data(df_raw, ALL_IN_OPTIONS[all_in_label], st.session_state["cfg_kasbon"],
                        BLANK_OPTIONS[st.session_state["cfg_blank"]])
    n_used = len(prep.X)
    if n_used < 4:
        st.error(f"Hanya {n_used} baris yang dapat dianalisis. Minimal 4 baris diperlukan. "
                 "Coba ubah pengaturan penanganan data di bawah ini.")
        settings_penanganan_data()
        return None

    X_scaled = StandardScaler().fit_transform(prep.X)
    k_max = min(3, n_used - 1)
    metrics = evaluate_k(X_scaled, k_max)
    k_pilihan = st.session_state["cfg_k"]
    k = pilih_k_terbaik(metrics) if k_pilihan is None else max(2, min(k_pilihan, k_max))
    res = run_analysis(prep, X_scaled, k, st.session_state["cfg_depth"])
    full = prep.data.copy()
    full["CLUSTER"] = res["labels"].reindex(full.index).fillna(NOT_ANALYZED)
    return KonteksAnalisis(prep, full, res, metrics, all_in_label, file_name, sheet)

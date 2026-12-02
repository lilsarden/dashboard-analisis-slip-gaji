import io
import re
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

# =============================================================================
# 1. KONSTANTA
# =============================================================================
DEFAULT_SHEET = "MASTER"
DEFAULT_FILE = "slip_gaji.xlsx"   # dipakai otomatis jika ada & belum ada file diunggah
RANDOM_STATE = 42
NOT_ANALYZED = "Tidak dianalisis"


# Warna tema: Midnight Navy + Soft White + Muted Teal
NAVY, ROYAL, SKY, SLATE = "#111827", "#0F766E", "#5EEAD4", "#64748B"

CLUSTER_COLORS = [
    "#0F766E", "#2563EB", "#D97706", "#7C3AED", "#0891B2",
    "#DB2777", "#65A30D", "#EA580C", "#475569", "#64748B"
]

CLUSTER_LIGHT = [
    "#CCFBF1", "#DBEAFE", "#FEF3C7", "#EDE9FE", "#CFFAFE",
    "#FCE7F3", "#ECFCCB", "#FFEDD5", "#E2E8F0", "#F1F5F9"
]

# Kolom Excel -> nama kode internal (kunci = huruf besar tanpa spasi/simbol)
COLUMN_KEYS = {
    "NAMAKARYAWAN": "NAMA",
    "JABATAN": "JABATAN",
    "UPAHGAJIHARI": "UPAH_HARI",
    "UPAHGAJILEMBURJAM": "UPAH_LEMBUR_JAM",
    "JMLHARI": "JML_HARI",
    "LEMBURJAM": "LEMBUR_JAM",
    "JMLUPAHGAJI": "JML_UPAH",
    "JMLUPAHGAJILEMBUR": "JML_LEMBUR",
    "TOTALGAJI": "TOTAL_GAJI",
    "KASBON": "KASBON",
    "SISAGAJI": "SISA_GAJI",
}
# Kolom nomor rekening / bank TIDAK dipetakan sehingga otomatis tidak ikut dibaca.

LABELS = {
    "NAMA": "Nama Karyawan",
    "JABATAN": "Jabatan",
    "UPAH_HARI": "Upah/Gaji per Hari",
    "JML_HARI": "Jumlah Hari Kerja",
    "UPAH_LEMBUR_JAM": "Upah Lembur per Jam",
    "LEMBUR_JAM": "Jumlah Jam Lembur",
    "JML_UPAH": "Jumlah Upah/Gaji",
    "JML_LEMBUR": "Jumlah Upah Lembur",
    "TOTAL_GAJI": "Total Gaji",
    "KASBON": "Kasbon",
    "SISA_GAJI": "Sisa Gaji",
}
FEATURES = ["UPAH_HARI", "JML_HARI", "UPAH_LEMBUR_JAM", "LEMBUR_JAM", "KASBON"]
LEMBUR_COLS = ["UPAH_LEMBUR_JAM", "LEMBUR_JAM"]
NUMERIC_COLS = FEATURES + ["JML_UPAH", "JML_LEMBUR", "TOTAL_GAJI", "SISA_GAJI"]
RUPIAH_COLS = {"UPAH_HARI", "UPAH_LEMBUR_JAM", "KASBON", "JML_UPAH", "JML_LEMBUR", "TOTAL_GAJI", "SISA_GAJI"}

ALL_IN_OPTIONS = {
    "Keluarkan dari clustering (disarankan)": "exclude",
    "Isi dengan median kolom": "median",
    "Isi dengan 0 (lembur dianggap sudah termasuk gaji)": "zero",
}
BLANK_OPTIONS = {
    "Isi dengan median kolom": "median",
    "Keluarkan baris dari clustering": "exclude",
}
PAGES = ["1. Data Slip Gaji & Ringkasan", "2. K-Means & Decision Tree", "3. Hasil Analisis & Laporan"]

# Kompatibilitas versi Streamlit (parameter lebar elemen)
try:
    _NEW_ST = tuple(int(x) for x in st.__version__.split(".")[:2]) >= (1, 50)
except ValueError:
    _NEW_ST = True
WIDE = {"width": "stretch"} if _NEW_ST else {"use_container_width": True}

# =============================================================================
# 2. FORMAT ANGKA
# =============================================================================
def fmt_rp(v):
    if pd.isna(v):
        return "–"
    return "Rp " + f"{v:,.0f}".replace(",", ".")


def fmt_qty(v):
    if pd.isna(v):
        return "–"
    return f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def fmt_value(col, v):
    return fmt_rp(v) if col in RUPIAH_COLS else fmt_qty(v)

# =============================================================================
# 3. MEMBACA FILE EXCEL
# =============================================================================
def make_key(value):
    """Ubah teks header menjadi kunci: huruf besar tanpa spasi/simbol."""
    return re.sub(r"[^A-Z0-9]", "", str(value).upper())


@st.cache_data(show_spinner=False)
def list_sheets(file_bytes):
    return pd.ExcelFile(io.BytesIO(file_bytes)).sheet_names


@st.cache_data(show_spinner="Membaca file Excel...")
def load_excel(file_bytes, sheet_name):
    """Baca sheet, temukan baris header otomatis, ambil hanya kolom yang dibutuhkan."""
    raw = pd.read_excel(io.BytesIO(file_bytes), sheet_name=sheet_name, header=None, dtype=object)

    header_row = 0
    for i in range(min(len(raw), 30)):
        if "NAMAKARYAWAN" in [make_key(v) for v in raw.iloc[i].tolist()]:
            header_row = i
            break

    keys = [make_key(v) for v in raw.iloc[header_row].tolist()]
    body = raw.iloc[header_row + 1:].reset_index(drop=True)

    picked = {}
    for pos, key in enumerate(keys):
        code = COLUMN_KEYS.get(key)
        if code and code not in picked:
            picked[code] = body.iloc[:, pos]
    df = pd.DataFrame(picked)

    found_headers = [str(v) for v in raw.iloc[header_row].tolist() if pd.notna(v)]
    if "NAMA" not in df.columns:
        return df, found_headers
    if "JABATAN" not in df.columns:
        df["JABATAN"] = "-"

    # Buang baris kosong dan baris ringkasan (TOTAL / JUMLAH)
    name = df["NAMA"].astype(str).str.strip()
    is_blank = df["NAMA"].isna() | name.isin(["", "nan", "None"])
    is_summary = name.map(make_key).str.startswith(("TOTAL", "JUMLAH"))
    df = df[~is_blank & ~is_summary].copy()
    df["NAMA"] = df["NAMA"].astype(str).str.strip()
    return df.reset_index(drop=True), found_headers

# =============================================================================
# 4. PEMBERSIHAN DATA (termasuk penanganan "ALL IN")
# =============================================================================
ALL_IN_PATTERN = re.compile(r"all\s*-?\s*in", re.IGNORECASE)


def parse_number(value):
    """
    Ubah satu sel menjadi (angka, status).
    status: 'ok' | 'kosong' | 'all_in' | 'nonnumerik'
    """
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return np.nan, "kosong"
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value), "ok"

    text = str(value).strip()
    if text in ("", "-", "–", "nan", "None", "NaN"):
        return np.nan, "kosong"
    if ALL_IN_PATTERN.search(text):
        return np.nan, "all_in"

    cleaned = re.sub(r"(?i)rp\.?|\s", "", text)
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):      # format Indonesia: 1.234,50
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:                                            # format Inggris: 1,234.50
            cleaned = cleaned.replace(",", "")
    elif "." in cleaned and re.fullmatch(r"-?\d{1,3}(\.\d{3})+", cleaned):
        cleaned = cleaned.replace(".", "")               # 150.000 -> 150000
    elif "," in cleaned and re.fullmatch(r"-?\d{1,3}(,\d{3})+", cleaned):
        cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        cleaned = cleaned.replace(",", ".")              # 2,5 -> 2.5
    try:
        return float(cleaned), "ok"
    except ValueError:
        return np.nan, "nonnumerik"


@dataclass
class Prepared:
    data: pd.DataFrame      # semua baris, kolom numerik sudah dikonversi
    status: pd.DataFrame    # status tiap sel: ok / kosong / all_in / nonnumerik
    X: pd.DataFrame         # fitur siap analisis (hanya baris yang dianalisis)
    included: pd.Series     # True jika baris ikut clustering
    quality: pd.DataFrame   # ringkasan kualitas data per kolom


def prepare_data(df_raw, all_in_mode, kasbon_blank_zero, blank_mode):
    data = df_raw.copy().reset_index(drop=True)
    num_cols = [c for c in NUMERIC_COLS if c in data.columns]

    # --- Langkah 1: konversi ke angka + catat status tiap sel -----------------
    status = pd.DataFrame(index=data.index)
    for col in num_cols:
        parsed = [parse_number(v) for v in data[col]]
        data[col] = [p[0] for p in parsed]
        status[col] = [p[1] for p in parsed]

    quality = pd.DataFrame([{
        "Komponen": LABELS[c],
        "Valid (angka)": int((status[c] == "ok").sum()),
        "Kosong": int((status[c] == "kosong").sum()),
        "ALL IN": int((status[c] == "all_in").sum()),
        "Nonnumerik lain": int((status[c] == "nonnumerik").sum()),
    } for c in num_cols])

    # --- Langkah 2: tandai baris & sel "ALL IN" --------------------------------
    row_all_in = (status[FEATURES] == "all_in").any(axis=1)
    data["ALL_IN"] = row_all_in

    all_in_cells = pd.DataFrame(False, index=data.index, columns=FEATURES)
    for col in FEATURES:
        cell = status[col].eq("all_in")
        # Pada baris ALL IN, kolom lembur yang kosong ikut diperlakukan sebagai ALL IN
        if col in LEMBUR_COLS:
            cell = cell | (row_all_in & status[col].eq("kosong"))
        all_in_cells[col] = cell

    X = data[FEATURES].astype(float).copy()
    included = pd.Series(True, index=data.index)
    notes = [[] for _ in range(len(data))]

    # --- Langkah 3: kasbon kosong (opsional dianggap 0) ------------------------
    if kasbon_blank_zero:
        kas_blank = status["KASBON"].eq("kosong")
        X.loc[kas_blank, "KASBON"] = 0.0
        for i in data.index[kas_blank]:
            notes[i].append("Kasbon kosong dianggap 0")

    # --- Langkah 4: perlakuan ALL IN sesuai pilihan pengguna -------------------
    medians = X.where(~all_in_cells).median()
    for col in FEATURES:
        idx = data.index[all_in_cells[col]]
        if len(idx) == 0:
            continue
        if all_in_mode == "zero":
            X.loc[idx, col] = 0.0
        elif all_in_mode == "median":
            X.loc[idx, col] = medians[col]

    ai_rows = data.index[all_in_cells.any(axis=1)]
    for i in ai_rows:
        if all_in_mode == "exclude":
            notes[i].append("ALL IN: dikeluarkan dari clustering")
        elif all_in_mode == "median":
            notes[i].append("ALL IN: komponen lembur diisi median")
        else:
            notes[i].append("ALL IN: komponen lembur diisi 0")
    if all_in_mode == "exclude":
        included.loc[ai_rows] = False

    # --- Langkah 5: sisa nilai kosong / nonnumerik pada baris yang dianalisis --
    missing = X.isna() & included.to_numpy()[:, None]
    if blank_mode == "median":
        med = X[included].median()
        for col in FEATURES:
            idx = data.index[missing[col]]
            X.loc[idx, col] = med[col]
            for i in idx:
                notes[i].append(f"{LABELS[col]} kosong/nonnumerik diisi median")
    still_missing = X.isna().any(axis=1) & included
    for i in data.index[still_missing]:
        notes[i].append("Nilai kosong/nonnumerik: dikeluarkan dari clustering")
    included &= ~X.isna().any(axis=1)

    data["DIANALISIS"] = included
    data["CATATAN_DATA"] = ["; ".join(n) for n in notes]
    return Prepared(data=data, status=status, X=X.loc[included].copy(), included=included, quality=quality)


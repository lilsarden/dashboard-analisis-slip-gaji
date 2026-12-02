"""Pemeriksaan angka gaji terhadap hasil hitung ulang."""
import pandas as pd

from utils.pengolahan_data import fmt_rp


def cek_perhitungan_gaji(full):
    """Hitung ulang rincian gaji dari komponennya lalu bandingkan dengan nilai pada file.

    Mengembalikan (ringkasan, selisih), atau None bila kolom rincian tidak lengkap.
    """
    kolom = ["JML_HARI", "UPAH_HARI", "LEMBUR_JAM", "UPAH_LEMBUR_JAM", "JML_UPAH", "JML_LEMBUR",
             "TOTAL_GAJI", "KASBON", "SISA_GAJI"]
    if not all(c in full.columns for c in kolom):
        return None
    kasbon = full["KASBON"].fillna(0)
    aturan = [
        ("Jumlah upah = hari kerja × upah per hari", full["JML_UPAH"], full["JML_HARI"] * full["UPAH_HARI"]),
        ("Jumlah upah lembur = jam lembur × upah lembur per jam", full["JML_LEMBUR"], full["LEMBUR_JAM"] * full["UPAH_LEMBUR_JAM"]),
        ("Total gaji = jumlah upah + jumlah upah lembur", full["TOTAL_GAJI"], full["JML_UPAH"] + full["JML_LEMBUR"]),
        ("Sisa gaji = total gaji − kasbon", full["SISA_GAJI"], full["TOTAL_GAJI"] - kasbon),
    ]
    ringkasan, rincian = [], []
    for nama, asli, hitung in aturan:
        tidak_cek = asli.isna() | hitung.isna()
        beda = ~tidak_cek & ((asli - hitung).abs() > 1)
        ringkasan.append({
            "Pemeriksaan": nama,
            "Dicek": int((~tidak_cek).sum()),
            "Sesuai": int((~tidak_cek & ~beda).sum()),
            "Berbeda": int(beda.sum()),
            "Tidak dapat dicek": int(tidak_cek.sum()),
        })
        for i in full.index[beda]:
            rincian.append({
                "Nama Karyawan": full.at[i, "NAMA"],
                "Pemeriksaan": nama,
                "Nilai pada file": fmt_rp(asli[i]),
                "Hasil hitung ulang": fmt_rp(hitung[i]),
                "Selisih": fmt_rp(asli[i] - hitung[i]),
            })
    kolom_rincian = ["Nama Karyawan", "Pemeriksaan", "Nilai pada file", "Hasil hitung ulang", "Selisih"]
    return pd.DataFrame(ringkasan), pd.DataFrame(rincian, columns=kolom_rincian)
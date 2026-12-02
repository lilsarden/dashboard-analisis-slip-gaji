import io
import numpy as np
import pandas as pd
import streamlit as st

from utils.pengolahan_data import *
from utils.pemodelan import *

# =============================================================================
# 7. TABEL TAMPILAN & EXPORT
# =============================================================================
def build_display_table(full, status):
    """Tabel rapi untuk layar. Sel 'ALL IN' ditampilkan apa adanya, bukan 0."""
    out = pd.DataFrame({"Nama Karyawan": full["NAMA"], "Jabatan": full["JABATAN"]})
    for col in NUMERIC_COLS:
        if col in full.columns:
            out[LABELS[col]] = [
                "ALL IN" if s == "all_in" else fmt_value(col, v) for v, s in zip(full[col], status[col])
            ]
    out["Cluster"] = full["CLUSTER"]
    return out


def format_profile(df, extra_cols=()):
    out = df.copy()
    for col in out.columns:
        out[col] = [fmt_value(col, v) for v in out[col]]
    return out.rename(columns=LABELS)


def interpret_silhouette(s):
    if pd.isna(s):
        return "tidak dapat dihitung"
    if s >= 0.5:
        return "kuat (cluster terpisah jelas)"
    if s >= 0.25:
        return "cukup (cluster terbentuk, ada sedikit tumpang tindih)"
    return "lemah (cluster saling berdekatan)"


def build_conclusion(res, n_total, n_analyzed):
    z, profile, counts = res["z"], res["profile"], res["counts"]
    top = res["importance"].iloc[0]
    lines = [
        f"K-Means membentuk **{res['k']} cluster** dari **{n_analyzed}** slip gaji yang dianalisis "
        f"(total data: {n_total}). Silhouette Score **{res['silhouette']:.3f}** → struktur cluster {interpret_silhouette(res['silhouette'])}.",
        f"Decision Tree (kedalaman maksimum {res['depth']}) dapat mereproduksi label K-Means dengan akurasi "
        f"**{res['accuracy']:.1%}**. Komponen pembeda paling berpengaruh adalah **{top['Komponen']}** "
        f"({top['Kepentingan']:.1%} dari total kepentingan).",
    ]
    for name in res["cluster_order"]:
        picks = [f for f in z.loc[name].abs().sort_values(ascending=False).index[:2] if abs(z.loc[name, f]) >= 0.3]
        if picks:
            parts = [
                f"{LABELS[f].lower()} {'di atas' if z.loc[name, f] > 0 else 'di bawah'} rata-rata keseluruhan "
                f"(rata-rata cluster {fmt_value(f, profile.loc[name, f])})" for f in picks
            ]
            desc = "; ".join(parts)
        else:
            desc = "seluruh komponen mendekati rata-rata keseluruhan"
        lines.append(f"**{name}** ({int(counts[name])} slip): {desc}.")
    n_out = n_total - n_analyzed
    if n_out > 0:
        lines.append(f"**{n_out} slip** tidak ikut clustering (ALL IN / nilai kosong sesuai pengaturan pada tahap 1.2 Data Preparation); tetap tampil di tabel data.")
    return lines


def build_excel(prep, full, res, metrics, all_in_mode_label):
    # Hasil cluster: tampilkan 'ALL IN' pada sel asli agar tidak tertukar dengan nol
    export = full[["NAMA", "JABATAN"] + [c for c in NUMERIC_COLS if c in full.columns]].astype(object).copy()
    for col in export.columns:
        if col in prep.status.columns:
            export.loc[prep.status[col] == "all_in", col] = "ALL IN"
    export["ALL IN"] = np.where(full["ALL_IN"], "Ya", "Tidak")
    export["Ikut Clustering"] = np.where(full["DIANALISIS"], "Ya", "Tidak")
    export["Cluster"] = full["CLUSTER"]
    export["Catatan Data"] = full["CATATAN_DATA"]
    export = export.rename(columns=LABELS)

    profile = res["profile"].copy()
    extra = [c for c in ["JML_UPAH", "JML_LEMBUR", "TOTAL_GAJI", "SISA_GAJI"] if c in full.columns]
    if extra:
        profile = profile.join(full.groupby("CLUSTER")[extra].mean())
    profile.insert(0, "Jumlah Slip", res["counts"])
    profile = profile.rename(columns=LABELS).round(2).reset_index()

    summary = pd.DataFrame({
        "Parameter": ["Total data slip gaji", "Slip yang dianalisis", "Jumlah cluster (k)", "Silhouette Score",
                      "Kedalaman Decision Tree", "Akurasi Decision Tree terhadap label K-Means", "Penanganan ALL IN"],
        "Nilai": [len(full), int(full["DIANALISIS"].sum()), res["k"], round(res["silhouette"], 4),
                  res["depth"], round(res["accuracy"], 4), all_in_mode_label],
    })
    importance = res["importance"].drop(columns="Kode").round(4)

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Ringkasan", index=False)
        export.to_excel(writer, sheet_name="Hasil_Cluster", index=False)
        profile.to_excel(writer, sheet_name="Karakteristik_Cluster", index=False)
        importance.to_excel(writer, sheet_name="Komponen_Pembeda", index=False)
        res["rules"].to_excel(writer, sheet_name="Aturan_Decision_Tree", index=False)
        metrics.round(4).to_excel(writer, sheet_name="Evaluasi_K", index=False)
        prep.quality.to_excel(writer, sheet_name="Kualitas_Data", index=False)

        from openpyxl.styles import Font, PatternFill
        for ws in writer.book.worksheets:
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill("solid", fgColor="1E3A8A")
            for column in ws.columns:
                width = max(len(str(c.value)) if c.value is not None else 0 for c in column[:200]) + 2
                ws.column_dimensions[column[0].column_letter].width = min(width, 45)
            ws.freeze_panes = "A2"
    return buf.getvalue()


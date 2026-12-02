"""Pengaturan yang dipilih pengguna dan disimpan di session_state."""
import streamlit as st

from utils.pengolahan_data import ALL_IN_OPTIONS, BLANK_OPTIONS


SETTING_DEFAULTS = {
    "cfg_all_in": list(ALL_IN_OPTIONS)[0],
    "cfg_blank": list(BLANK_OPTIONS)[0],
    "cfg_kasbon": True,
    "cfg_k": None,   # None = ikuti k rekomendasi (Silhouette tertinggi)
    "cfg_depth": 2,
    "file_bytes": None,   # file Excel yang diunggah pengguna
    "file_name": None,
}


def init_settings():
    for key, val in SETTING_DEFAULTS.items():
        st.session_state.setdefault(key, val)


def _simpan_setelan(cfg_key, widget_key):
    st.session_state[cfg_key] = st.session_state[widget_key]


def settings_penanganan_data():
    """Dipakai di tahap 1.2 Data Preparation."""
    st.markdown("#### Pengaturan Penanganan Data")
    ai_opts, bl_opts = list(ALL_IN_OPTIONS), list(BLANK_OPTIONS)
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.radio("Nilai “ALL IN”", ai_opts, index=ai_opts.index(st.session_state["cfg_all_in"]),
                 key="w_all_in", on_change=_simpan_setelan, args=("cfg_all_in", "w_all_in"),
                 help="ALL IN = lembur sudah termasuk gaji. Tidak otomatis dianggap 0.")
    with c2:
        st.radio("Nilai kosong / nonnumerik lain", bl_opts, index=bl_opts.index(st.session_state["cfg_blank"]),
                 key="w_blank", on_change=_simpan_setelan, args=("cfg_blank", "w_blank"))
    st.checkbox("Kasbon kosong = tidak ada kasbon (0)", value=st.session_state["cfg_kasbon"],
                key="w_kasbon", on_change=_simpan_setelan, args=("cfg_kasbon", "w_kasbon"))


def settings_jumlah_cluster(k_max, k_aktif):
    """Dipakai di tahap 1.4 Penentuan Jumlah Kelompok & K-Means Clustering."""
    st.slider("Jumlah cluster (k)", 2, k_max, int(k_aktif),
              key="w_k", on_change=_simpan_setelan, args=("cfg_k", "w_k"))


def settings_kedalaman_pohon():
    """Dipakai di tahap 1.5 Analisis dengan Decision Tree."""
    st.slider("Kedalaman Decision Tree", 2, 4, st.session_state["cfg_depth"],
              key="w_depth", on_change=_simpan_setelan, args=("cfg_depth", "w_depth"))

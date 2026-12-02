"""Elemen visual yang dipakai ulang pada banyak halaman."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

from utils.pengolahan_data import SKY


STATUS_OK, STATUS_WARN, STATUS_BAD, STATUS_MUTED = "#34D399", "#FBBF24", "#F87171", "#94A3B8"


def grid(cards, min_width=200):
    st.markdown(f"<div class='m2-grid' style='--minw:{min_width}px'>{''.join(cards)}</div>", unsafe_allow_html=True)


def gauge(value, title, vmax, suffix="", decimals=1, steps=None):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value,
        number={"suffix": suffix, "valueformat": f".{decimals}f", "font": {"size": 34, "color": "#F8FAFC"}},
        title={"text": title, "font": {"size": 14, "color": "#A8B7CC"}},
        gauge={"axis": {"range": [0, vmax], "tickcolor": "#64748B", "tickfont": {"color": "#A8B7CC"}},
               "bar": {"color": SKY, "thickness": 0.28}, "bgcolor": "#17243A", "borderwidth": 0,
               "steps": steps or []},
    ))
    fig.update_layout(height=250, margin=dict(l=25, r=25, t=60, b=10), paper_bgcolor="#111C2F",
                      font=dict(family="Inter, sans-serif", color="#DCE6F3"))
    return fig


def warna_status(v):
    return {"Sesuai": f"background-color:{STATUS_OK}33;color:#F1F5F9;font-weight:600",
            "Berbeda": f"background-color:{STATUS_BAD}33;color:#F1F5F9;font-weight:600",
            "Tidak dapat dicek": f"background-color:{STATUS_MUTED}33;color:#F1F5F9"}.get(v, "")


def tabel_berwarna(df, kolom, fungsi_warna):
    """Tabel dengan sel berwarna; kembali ke tabel biasa bila Styler tidak tersedia."""
    try:
        sty = df.style
        sty = sty.map(fungsi_warna, subset=kolom) if hasattr(sty, "map") else sty.applymap(fungsi_warna, subset=kolom)
        return sty
    except Exception:
        return df


def chips(items, color="#5EEAD4"):
    return "".join(f"<span class='m2-chip' style='border-color:{color};color:{color}'>{escape(i)}</span>" for i in items)


def banner(html_isi, color="#5EEAD4"):
    st.markdown(f"<div class='m2-banner' style='--bar:{color}'>{html_isi}</div>", unsafe_allow_html=True)

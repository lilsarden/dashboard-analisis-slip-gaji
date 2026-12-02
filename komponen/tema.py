"""Tema tampilan dan komponen dasar dashboard."""
import streamlit as st

from utils.pengolahan_data import CLUSTER_COLORS, NOT_ANALYZED


def inject_css():
    """Tema gelap Midnight Navy dengan kontras tinggi dan teks yang mudah dibaca."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            color-scheme: dark;
            --bg: #0B1120;
            --panel: #111C2F;
            --panel-2: #17243A;
            --border: #2B3A52;
            --text: #E5EDF7;
            --muted: #A8B7CC;
            --accent: #5EEAD4;
            --accent-strong: #2DD4BF;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', sans-serif;
        }
        .stApp {
            background: var(--bg) !important;
            color: var(--text) !important;
        }
        [data-testid="stAppViewContainer"] {
            background: var(--bg) !important;
        }
        [data-testid="stHeader"] {
            background: rgba(11, 17, 32, 0.96) !important;
        }
        [data-testid="stToolbar"], [data-testid="stDecoration"] {
            background: transparent !important;
        }

        /* Teks utama */
        p, li, label, .stMarkdown, .stCaption, [data-testid="stMetricLabel"],
        [data-testid="stMetricValue"], [data-testid="stMetricDelta"] {
            color: var(--text) !important;
        }
        h1, h2, h3, h4, h5 {
            color: #F1F5F9 !important;
            font-weight: 700;
            letter-spacing: -0.01em;
        }
        h3 { margin-top: 1.6rem; }
        .stCaption, small {
            color: var(--muted) !important;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: #0F1A2B !important;
            border-right: 1px solid var(--border);
        }
        section[data-testid="stSidebar"] > div {
            background: #0F1A2B !important;
        }
        section[data-testid="stSidebar"] * {
            color: var(--text);
        }
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: var(--muted) !important;
        }
        .brand {
            padding: .4rem 0 1.2rem 0;
            border-bottom: 1px solid var(--border);
            margin-bottom: 1.2rem;
        }
        .brand b {
            color: #F1F5F9 !important;
            font-size: 1.1rem;
        }
        .brand span {
            color: #A8B7CC !important;
            font-size: .8rem;
        }

        /* Input, select, uploader, dan area interaktif */
        [data-baseweb="input"], [data-baseweb="textarea"],
        [data-baseweb="select"] > div, [data-testid="stNumberInput"] input {
            background: #17243A !important;
            color: #F1F5F9 !important;
            border-color: #3B4D68 !important;
        }
        input, textarea {
            color: #F1F5F9 !important;
        }
        [data-testid="stFileUploader"] section {
            background: #111C2F !important;
            border: 1px dashed #49617F !important;
            border-radius: 12px;
        }
        [data-testid="stFileUploader"] small,
        [data-testid="stFileUploader"] span {
            color: #D5E1F0 !important;
        }
        [role="radiogroup"] label, [data-testid="stCheckbox"] label {
            color: var(--text) !important;
        }
        button[kind="secondary"], .stDownloadButton button {
            background: #1D334B !important;
            color: #EAF2FC !important;
            border: 1px solid #49617F !important;
            border-radius: 9px !important;
        }
        button[kind="primary"] {
            background: #0F766E !important;
            color: #FFFFFF !important;
            border: 1px solid #2DD4BF !important;
        }

        /* Kartu ringkasan / KPI */
        .kpi-card {
            background: linear-gradient(145deg, #16243A, #111C2F);
            border: 1px solid #2B3A52;
            border-radius: 15px;
            padding: 1.1rem 1.2rem;
            min-height: 118px;
            box-shadow: 0 8px 24px rgba(0, 0, 0, .16);
        }
        .kpi-label {
            color: #A8B7CC !important;
            font-size: .88rem;
            font-weight: 600;
            margin-bottom: .45rem;
        }
        .kpi-value {
            color: #F8FAFC !important;
            font-size: 1.65rem;
            line-height: 1.3;
            font-weight: 700;
            overflow-wrap: anywhere;
        }
        .kpi-note {
            color: #A8B7CC !important;
            font-size: .78rem;
            margin-top: .45rem;
        }
        .page-title {
            color: #F8FAFC !important;
            font-size: 2rem;
            line-height: 1.25;
            font-weight: 700;
            letter-spacing: -0.03em;
            margin: .2rem 0 .45rem 0;
        }
        .page-sub {
            color: #A8B7CC !important;
            font-size: 1rem;
            margin-bottom: 1.4rem;
        }
        .info-box {
            background: #132B3C !important;
            border: 1px solid #256579 !important;
            border-radius: 12px;
            padding: 1rem 1.3rem;
        }
        .info-box * {
            color: #D8F3F5 !important;
            font-weight: 500;
        }
        div[data-testid="stAlert"] {
            background: #17283B !important;
            border: 1px solid #35516F !important;
            border-radius: 12px;
        }
        div[data-testid="stAlert"] * {
            color: #E5EDF7 !important;
        }

        /* Tabel */
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--border);
            border-radius: 10px;
            overflow: hidden;
        }

        hr {
            border-color: var(--border) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, subtitle):
    st.markdown(f"<div class='page-title'>{title}</div><div class='page-sub'>{subtitle}</div>", unsafe_allow_html=True)


def kpi_card(label, value, note=""):
    st.markdown(
        f"<div class='kpi-card'><div class='kpi-label'>{label}</div>"
        f"<div class='kpi-value'>{value}</div><div class='kpi-note'>{note}</div></div>",
        unsafe_allow_html=True,
    )


def style_fig(fig, height=380):
    fig.update_layout(
        template="plotly_dark", height=height, font=dict(family="Inter, sans-serif", color="#DCE6F3"),
        margin=dict(l=20, r=20, t=50, b=20), plot_bgcolor="#111C2F", paper_bgcolor="#111C2F",
        title_font=dict(size=16, color="#F1F5F9"), legend_title_text="",
        xaxis=dict(gridcolor="#2B3A52", zerolinecolor="#40516B"),
        yaxis=dict(gridcolor="#2B3A52", zerolinecolor="#40516B"),
    )
    return fig


def cluster_color_map(cluster_order):
    cmap = {name: CLUSTER_COLORS[i % len(CLUSTER_COLORS)] for i, name in enumerate(cluster_order)}
    cmap[NOT_ANALYZED] = "#CBD5E1"
    return cmap


def tampilkan_brand():
    st.sidebar.markdown(
        "<div class='brand'><b>PT Faraka Triwira Borneo</b><br><span>Dashboard Admin · Analisis Slip Gaji</span></div>",
        unsafe_allow_html=True,
    )



def css_komponen():
    """Gaya tambahan khusus halaman Modul 2 (kartu, lencana, timeline)."""
    st.markdown(
        """<style>
        .m2-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(var(--minw,200px),1fr));gap:12px;margin:.4rem 0 1.1rem 0;}
        .m2-card{background:linear-gradient(145deg,#16243A,#111C2F);border:1px solid #2B3A52;border-radius:14px;
                 padding:1rem 1.1rem 1rem 1.3rem;position:relative;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,.16);}
        .m2-card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:5px;background:var(--bar,#5EEAD4);}
        .m2-no{width:26px;height:26px;border-radius:50%;background:var(--bar,#5EEAD4);color:#0B1120 !important;
               font-weight:700;font-size:.85rem;display:flex;align-items:center;justify-content:center;margin-bottom:.55rem;}
        .m2-title{color:#F1F5F9 !important;font-weight:700;font-size:1rem;line-height:1.3;margin-bottom:.25rem;}
        .m2-note{color:#A8B7CC !important;font-size:.82rem;line-height:1.45;margin-bottom:.6rem;}
        .m2-badge{display:inline-block;border:1px solid;border-radius:999px;padding:.1rem .6rem;font-size:.74rem;font-weight:600;}
        .m2-big{color:#F8FAFC !important;font-size:1.55rem;font-weight:700;line-height:1.2;}
        .m2-sub{color:#A8B7CC !important;font-size:.8rem;}
        .m2-list{margin:.5rem 0 .2rem 0;padding-left:1.05rem;color:#DCE6F3 !important;font-size:.86rem;line-height:1.5;}
        .m2-list li{color:#DCE6F3 !important;}
        .m2-stats{display:flex;gap:.9rem;flex-wrap:wrap;margin-top:.6rem;padding-top:.6rem;border-top:1px solid #2B3A52;}
        .m2-stat b{display:block;color:#F1F5F9 !important;font-size:.9rem;}
        .m2-stat span{color:#A8B7CC !important;font-size:.72rem;}
        .m2-chip{display:inline-block;border:1px solid;border-radius:999px;padding:.2rem .75rem;margin:.15rem .35rem .15rem 0;font-size:.82rem;font-weight:600;}
        .m2-banner{border:1px solid #2B3A52;border-left:5px solid var(--bar,#5EEAD4);background:#111C2F;border-radius:12px;
                   padding:.9rem 1.2rem;margin:.5rem 0 1rem 0;color:#F1F5F9 !important;font-size:.98rem;line-height:1.55;}
        .m2-banner b{color:#F8FAFC !important;}
        .m2-banner .m2-list{margin:.1rem 0;}
        .m2-tl{border-left:2px solid #2B3A52;margin:.4rem 0 1rem .6rem;padding-left:1.2rem;}
        .m2-tl-item{position:relative;margin-bottom:1rem;}
        .m2-tl-item::before{content:"";position:absolute;left:-1.62rem;top:.3rem;width:12px;height:12px;border-radius:50%;
                            background:#5EEAD4;border:2px solid #0B1120;}
        .m2-tl-item b{color:#F1F5F9 !important;}
        .m2-tl-item div{color:#A8B7CC !important;font-size:.85rem;}
        </style>""",
        unsafe_allow_html=True,
    )

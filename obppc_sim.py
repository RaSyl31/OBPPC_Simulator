import base64
from html import escape as html_escape
import io
from pathlib import Path
import re

import plotly.graph_objects as go
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Simulateur OBPPC",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# STYLE CSS — Fidèle au modèle épuré (sans bordures vert fluo)
# =============================================================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-main: #061A1A;
            --bg-sidebar: #0A1416;
            --bg-card: rgba(12, 34, 33, 0.72);
            --border-subtle: rgba(142, 182, 155, 0.18);
            --text-light: #F3F7F5;
            --text-muted: #9CB4AA;
            --accent-mint: #5EEAD4;
            --accent-green: #34D399;
            --accent-amber: #FBBF24;
            --accent-red: #F87171;
            --accent-conc: #C084FC;
        }

        .stApp,
        .stApp p,
        .stApp div,
        .stApp label,
        h1, h2, h3, h4, h5, h6 {
            color: var(--text-light);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .stApp {
            background: radial-gradient(circle at 80% 10%, rgba(20, 184, 166, 0.10) 0%, transparent 45%),
                        linear-gradient(180deg, #051616 0%, #071E1E 50%, #051717 100%);
        }

        [data-testid="stSidebar"] {
            background-color: var(--bg-sidebar) !important;
            border-right: 1px solid var(--border-subtle);
        }

        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        .stNumberInput input,
        .stTextInput input,
        .stTextArea textarea {
            background-color: #111F21 !important;
            color: var(--text-light) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: 6px !important;
        }

        [data-baseweb="tag"] {
            background-color: #173432 !important;
            border: 1px solid rgba(94, 234, 212, 0.30) !important;
            border-radius: 4px !important;
        }

        [data-baseweb="tag"] span {
            color: #E2F1EC !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background-color: rgba(17, 31, 33, 0.85) !important;
            border: 1px dashed rgba(142, 182, 155, 0.35) !important;
            border-radius: 8px !important;
            color: var(--text-light) !important;
        }

        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] span,
        [data-testid="stFileUploaderDropzone"] div {
            color: var(--text-muted) !important;
        }

        [data-testid="stFileUploaderDropzone"] button {
            background-color: #173432 !important;
            color: #FFFFFF !important;
            border: 1px solid var(--border-subtle) !important;
        }

        [data-testid="stMainBlockContainer"],
        .main .block-container {
            padding-top: 1.2rem !important;
            max-width: 100%;
        }

        [data-testid="stHeader"] {
            background: transparent !important;
            height: 2rem !important;
        }

        .sop-hero {
            background: linear-gradient(120deg, #072222 0%, #092B2A 60%, #0B3533 100%);
            border: 1px solid var(--border-subtle);
            border-radius: 14px;
            padding: 1.6rem 2.2rem;
            margin-bottom: 1.2rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1.5rem;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
        }

        .sop-hero-content { flex: 1; }

        .sop-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--accent-mint) !important;
            background: rgba(94, 234, 212, 0.10);
            border: 1px solid rgba(94, 234, 212, 0.28);
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.65rem;
        }

        .sop-hero-title {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 2.2rem;
            font-weight: 800;
            line-height: 1.1;
            color: #FFFFFF !important;
            margin: 0 0 0.4rem 0;
            letter-spacing: 0.01em;
            text-transform: uppercase;
        }

        .sop-hero-sub {
            color: var(--text-muted) !important;
            font-size: 0.92rem;
            font-weight: 400;
            margin: 0;
        }

        @keyframes starLogoBlink {
            0%, 100% {
                opacity: 1;
                transform: scale(1);
                filter: drop-shadow(0 0 12px rgba(206, 36, 36, 0.72));
            }
            50% {
                opacity: 0.35;
                transform: scale(1.06);
                filter: drop-shadow(0 0 2px rgba(206, 36, 36, 0.15));
            }
        }

        .star-hero-logo {
            height: 120px;
            width: auto;
            object-fit: contain;
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
            flex-shrink: 0;
            animation: starLogoBlink 1.3s ease-in-out infinite;
            will-change: opacity, transform, filter;
        }

        .kpi-band {
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 0.7rem;
            margin: 0.6rem 0 1.2rem 0;
        }

        .kpi-tile {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-radius: 10px;
            padding: 0.9rem 1.1rem;
        }

        .kpi-tile .lab {
            font-size: 0.68rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.06em;
            font-weight: 600;
        }

        .kpi-tile .val {
            font-size: 1.4rem;
            color: #FFFFFF;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
            margin-top: 4px;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 0.4rem;
            background-color: transparent;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 1rem;
        }

        .stTabs [data-baseweb="tab"] {
            color: var(--text-muted) !important;
            font-weight: 600;
            font-size: 0.85rem;
            padding: 0.45rem 0.9rem;
        }

        .stTabs [aria-selected="true"] {
            color: var(--accent-mint) !important;
            border-bottom: 2px solid var(--accent-mint) !important;
        }

        .obppc-wrap {
            width: 100%;
            overflow-x: auto;
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
            margin-top: 0.4rem;
            margin-bottom: 0.8rem;
        }

        .obppc-wrap .obppc {
            border: none;
            border-radius: 0;
        }

        .obppc, .tarif-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.82rem;
            background-color: #0B1718;
            color: var(--text-light);
            border: 1px solid var(--border-subtle);
            border-radius: 8px;
            overflow: hidden;
        }

        .obppc th, .tarif-table thead th {
            background-color: #162324 !important;
            color: #B4C9C1 !important;
            padding: 9px 10px;
            font-size: 0.68rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border: none !important;
            border-bottom: 1px solid rgba(142, 182, 155, 0.25) !important;
            font-weight: 600;
            text-align: center;
            white-space: nowrap;
        }

        .obppc th.left { text-align: left; }
        .obppc th.right { text-align: right; }
        .obppc th.group-2026 { background-color: #132A29 !important; color: #5EEAD4 !important; }
        .obppc th.group-2027 { background-color: #182E26 !important; color: #6EE7B7 !important; }
        .obppc th.group-comment { background-color: #162324 !important; color: #B4C9C1 !important; }

        .obppc td, .tarif-table td {
            border: none !important;
            border-bottom: 1px solid rgba(142, 182, 155, 0.12) !important;
            padding: 8px 10px;
            text-align: right;
            color: #E8F0ED;
            background-color: #0B1718;
            font-variant-numeric: tabular-nums;
            vertical-align: middle;
        }

        .obppc tbody tr:nth-child(even) td,
        .tarif-table tbody tr:nth-child(even) td {
            background-color: #0F1F20;
        }

        .obppc tbody tr.ref-row td,
        .obppc tbody tr.ref-row:nth-child(even) td {
            background-color: rgba(251, 191, 36, 0.22) !important;
            border-top: 1px solid rgba(251, 191, 36, 0.55) !important;
            border-bottom: 1px solid rgba(251, 191, 36, 0.55) !important;
        }

        .obppc tbody tr.ref-row:hover td {
            background-color: rgba(251, 191, 36, 0.30) !important;
        }

        .ref-badge {
            display: inline-block;
            background: rgba(251, 191, 36, 0.25);
            border: 1px solid rgba(251, 191, 36, 0.65);
            color: #FDE68A;
            font-size: 0.62rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            border-radius: 3px;
            padding: 0 5px;
            margin-left: 6px;
            vertical-align: middle;
        }

        @keyframes refFingerBounce {
            0%, 100% {
                transform: translateX(0px);
            }
            50% {
                transform: translateX(6px);
            }
        }

        .ref-finger {
            display: inline-block;
            font-size: 1.05rem;
            line-height: 1;
            margin-right: 6px;
            vertical-align: middle;
            animation: refFingerBounce 0.85s ease-in-out infinite;
            filter: drop-shadow(0 0 6px rgba(251, 191, 36, 0.75));
            will-change: transform;
        }

        .obppc tr:hover td,
        .tarif-table tr:hover td {
            background-color: #162D2E !important;
        }

        .obppc td.left { text-align: left; }
        .obppc td.center { text-align: center; }
        .obppc td.bold { font-weight: 700; }
        .obppc td.muted { color: var(--text-muted) !important; }
        .obppc td.nowrap { white-space: nowrap; }
        .obppc td.mint { color: var(--accent-mint) !important; font-weight: 600; }
        .obppc td.amber { color: var(--accent-amber) !important; font-weight: 600; }
        .obppc td.conc { color: var(--accent-conc) !important; font-weight: 600; }

        .obppc td.sku-cell {
            text-align: left !important;
            white-space: normal !important;
            min-width: 320px;
            line-height: 1.55;
        }

        .sku-pill {
            display: inline-block;
            background: rgba(94, 234, 212, 0.08);
            border: 1px solid rgba(94, 234, 212, 0.22);
            color: #E2F1EC;
            border-radius: 4px;
            padding: 1px 6px;
            margin: 2px 4px 2px 0;
            font-size: 0.72rem;
            font-weight: 500;
            white-space: nowrap;
        }

        .sku-pill-conc {
            display: inline-block;
            background: rgba(192, 132, 252, 0.12);
            border: 1px solid rgba(192, 132, 252, 0.35);
            color: #F3E8FF;
            border-radius: 4px;
            padding: 1px 6px;
            margin: 2px 4px 2px 0;
            font-size: 0.72rem;
            font-weight: 500;
            white-space: nowrap;
        }

        .occ-badge {
            display: inline-block;
            border-radius: 4px;
            padding: 2px 7px;
            font-size: 0.71rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            white-space: nowrap;
        }
        .occ-ss { background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.35); color: #7DD3FC; }
        .occ-cu { background: rgba(251, 191, 36, 0.14); border: 1px solid rgba(251, 191, 36, 0.38); color: #FDE68A; }
        .occ-ic { background: rgba(52, 211, 153, 0.14); border: 1px solid rgba(52, 211, 153, 0.35); color: #6EE7B7; }
        .occ-fc { background: rgba(192, 132, 252, 0.14); border: 1px solid rgba(192, 132, 252, 0.38); color: #E9D5FF; }

        .ch-pill {
            display: inline-block;
            background: rgba(94, 234, 212, 0.08);
            border: 1px solid rgba(94, 234, 212, 0.25);
            color: #D7F5EF;
            border-radius: 999px;
            padding: 1px 8px;
            margin: 2px 4px 2px 0;
            font-size: 0.71rem;
            font-weight: 500;
            white-space: nowrap;
        }

        .pos-badge {
            display: inline-block;
            border-radius: 4px;
            padding: 2px 8px;
            font-size: 0.71rem;
            font-weight: 700;
            letter-spacing: 0.03em;
            white-space: nowrap;
        }
        .pos-premium { background: rgba(251, 191, 36, 0.16); border: 1px solid rgba(251, 191, 36, 0.48); color: #FDE68A; }
        .pos-mainstream { background: rgba(94, 234, 212, 0.12); border: 1px solid rgba(94, 234, 212, 0.36); color: #99F6E4; }
        .pos-access { background: rgba(96, 165, 250, 0.14); border: 1px solid rgba(96, 165, 250, 0.40); color: #BFDBFE; }

        .sku-thumb {
            display: inline-block;
            height: 76px;
            width: auto;
            max-width: 58px;
            object-fit: contain;
            background: transparent;
            border: none;
            padding: 0;
            vertical-align: middle;
            filter: drop-shadow(0 3px 8px rgba(0, 0, 0, 0.45));
            transition: transform 0.18s ease;
        }

        .sku-thumb:hover {
            transform: scale(1.65);
            z-index: 20;
            position: relative;
        }

        .obppc tfoot td {
            background-color: #132A29 !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border-top: 1px solid rgba(94, 234, 212, 0.35) !important;
            border-bottom: none !important;
        }

        .brand-star { color: var(--accent-mint) !important; font-weight: 700; }
        .brand-comp { color: #FFFFFF; font-weight: 700; }

        .brand-logo {
            display: inline-block;
            width: 22px; height: 22px;
            border-radius: 4px;
            margin-right: 7px;
            vertical-align: middle;
            object-fit: contain;
            background: #FFFFFF;
            padding: 1px;
        }

        .brand-logo-fallback {
            display: inline-flex; align-items: center; justify-content: center;
            width: 22px; height: 22px; border-radius: 4px;
            font-size: 0.62rem; font-weight: 800; color: #fff;
            margin-right: 7px; vertical-align: middle;
            text-transform: uppercase;
        }

        .role-dot {
            display: inline-block; width: 7px; height: 7px;
            border-radius: 50%; margin-right: 6px; vertical-align: middle;
        }

        .ok { color: var(--accent-green) !important; font-weight: 700; }
        .ko { color: var(--accent-red) !important; font-weight: 700; }

        .pap-info {
            background: var(--bg-card);
            border: 1px solid var(--border-subtle);
            border-left: 3px solid var(--accent-mint);
            border-radius: 8px;
            padding: 10px 14px;
            margin: 8px 0 14px 0;
            font-size: 0.82rem;
            color: var(--text-muted);
        }

        .tarif-table thead th .sub { color: var(--accent-mint); font-weight: 700; }
        .tarif-table .brand-cell { text-align: left; font-weight: 700; min-width: 130px; }
        .tarif-table .price-cell { text-align: center; line-height: 1.4; }
        .tarif-table .old-price { color: #7C928D; text-decoration: line-through; font-size: 0.78rem; }
        .tarif-table .new-price { color: var(--accent-green); font-weight: 700; font-size: 0.88rem; }
        .tarif-table .same-price { color: #E8F0ED; font-weight: 600; font-size: 0.82rem; }
        .tarif-table .empty { color: #2D4040; }

        .tarif-cell-wrap {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }

        .tarif-sku-img {
            height: 52px;
            width: auto;
            max-width: 36px;
            object-fit: contain;
            background: transparent;
            border: none;
            padding: 0;
            filter: drop-shadow(0 2px 6px rgba(0, 0, 0, 0.45));
            transition: transform 0.18s ease;
        }

        .tarif-sku-img:hover {
            transform: scale(1.75);
            z-index: 20;
            position: relative;
        }

        .tarif-price-stack {
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            line-height: 1.25;
        }

        .stDownloadButton > button {
            background-color: #173432 !important;
            color: var(--accent-mint) !important;
            border: 1px solid rgba(94, 234, 212, 0.35) !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# MAPPING MARQUE → FICHIER LOGO
# =============================================================================
LOGO_FILES = {
    'Beaufort': 'beaufort.png', 'Gold': 'gold.png', 'THB': 'thb.png', 'Queen': 'queen.png',
    'Fresh': 'fresh.png', 'COCA': 'coca.png', 'WOCO': 'woco.png', 'FANTA': 'fanta.png',
    'CAPRICE': 'caprice.png', 'TONIC': 'tonic.png', 'Cristal': 'cristal.png', 'RANOVISY': 'ranovisy.png',
    'VISY GASY': 'visy_gasy.png', 'Eau vive': 'eau_vive.png', 'Cristalline': 'cristalline.png',
    'OLYMPIKO': 'olympiko.png', 'NATUR EAU': 'natur_eau.png', 'Red Bull': 'red_bull.png',
    'Monster': 'monster.png', 'FOSA': 'fosa.png', 'XXL': 'xxl.png', 'DYNAMIC': 'dynamic.png',
    'BOOST VITALITY': 'boost_vitality.png',
}

BRAND_LOGOS = {
    'Beaufort': {'color': '#c9a227', 'init': 'B'}, 'Gold': {'color': '#d4a017', 'init': 'G'},
    'THB': {'color': '#0e7490', 'init': 'T'}, 'Queen': {'color': '#9d174d', 'init': 'Q'},
    'Fresh': {'color': '#16a34a', 'init': 'F'}, 'COCA': {'color': '#dc2626', 'init': 'C'},
    'WOCO': {'color': '#7c3aed', 'init': 'W'}, 'FANTA': {'color': '#ea580c', 'init': 'F'},
    'CAPRICE': {'color': '#db2777', 'init': 'C'}, 'TONIC': {'color': '#0891b2', 'init': 'T'},
    'Cristal': {'color': '#0284c7', 'init': 'C'}, 'RANOVISY': {'color': '#2563eb', 'init': 'R'},
    'VISY GASY': {'color': '#059669', 'init': 'V'}, 'Eau vive': {'color': '#0ea5e9', 'init': 'E'},
    'Cristalline': {'color': '#38bdf8', 'init': 'C'}, 'OLYMPIKO': {'color': '#1d4ed8', 'init': 'O'},
    'NATUR EAU': {'color': '#65a30d', 'init': 'N'}, 'Red Bull': {'color': '#1e3a8a', 'init': 'RB'},
    'Monster': {'color': '#166534', 'init': 'M'}, 'FOSA': {'color': '#b91c1c', 'init': 'F'},
    'XXL': {'color': '#7c2d12', 'init': 'X'}, 'DYNAMIC': {'color': '#a21caf', 'init': 'D'},
    'BOOST VITALITY': {'color': '#ca8a04', 'init': 'B'},
    'Booster': {'color': '#f59e0b', 'init': 'Bo'},
    'Racines': {'color': '#0f766e', 'init': 'R'},
}

DEFAULT_LOGO = {'color': '#64748b', 'init': '?'}
LOGOS_DIR = Path(__file__).resolve().parent / "logos"


@st.cache_data(show_spinner=False)
def _load_logo_b64(filename: str):
    if not filename:
        return None
    path = LOGOS_DIR / filename
    if not path.exists():
        return None
    try:
        return base64.b64encode(path.read_bytes()).decode()
    except Exception:
        return None


@st.cache_data(show_spinner=False)
def _load_star_logo_b64():
    base = Path(__file__).resolve().parent
    for candidate in (base / "STAR.png", base / "logos" / "STAR.png", base / "logos" / "star.png"):
        if candidate.exists():
            try:
                return base64.b64encode(candidate.read_bytes()).decode()
            except Exception:
                return None
    return None


def star_logo_img_html(css_class="star-hero-logo"):
    b64 = _load_star_logo_b64()
    if b64:
        return f'<img class="{css_class}" src="data:image/png;base64,{b64}" alt="Logo STAR" />'
    return f'<div class="{css_class}" style="display:flex;align-items:center;justify-content:center;color:#CE2424;font-weight:800;font-size:1.35rem;letter-spacing:0.08em;">STAR</div>'


def brand_logo_html(marque):
    filename = LOGO_FILES.get(marque)
    b64 = _load_logo_b64(filename) if filename else None
    if b64:
        return f'<img class="brand-logo" src="data:image/png;base64,{b64}" alt="{marque}" />'
    info = BRAND_LOGOS.get(marque, DEFAULT_LOGO)
    return f'<span class="brand-logo-fallback" style="background:{info["color"]};">{info["init"]}</span>'


SKU_IMAGE_FILES = {
    'Beaufort 33 CL CAN': 'Beaufort 33 CL CAN.png',
    'Beaufort 33CL VER': 'Beaufort 33CL VER.png',
    'Booster Appel-Mix 50CL VER': 'Booster Appel-Mix 50CL VER.png',
    'Booster Tornado 50CL VER VER': 'Booster Tornado 50CL VER VER.png',
    'Caprice Ananas 100 cl VER': 'Caprice Ananas 100 cl VER.png',
    'Caprice Ananas 150 cl PET': 'Caprice Ananas 150 cl PET.png',
    'Caprice Ananas 30 cl VER': 'Caprice Ananas 30 cl VER.png',
    'Caprice Bonbon Anglais 100 cl VER': 'Caprice Bonbon Anglais 100 cl VER.png',
    'Caprice Bonbon Anglais 150 cl PET': 'Caprice Bonbon Anglais 150 cl PET.png',
    'Caprice Bonbon Anglais 30 cl VER': 'Caprice Bonbon Anglais 30 cl VER.png',
    'Caprice Bonbon Anglais 33 cl CAN': 'Caprice Bonbon Anglais 33 cl CAN.jpg',
    'Caprice Bonbon Anglais 35 cl PET': 'Caprice Bonbon Anglais 35 cl PET.jpg',
    'Caprice Bonbon Anglais 50 cl PET': 'Caprice Bonbon Anglais 50 cl PET.png',
    'Caprice Citron 100 cl VER': 'Caprice Citron 100 cl VER.png',
    'Caprice Citron 150 cl PET': 'Caprice Citron 150 cl PET.png',
    'Caprice Citron 30 cl VER': 'Caprice Citron 30 cl VER.png',
    'Caprice Citron 50 cl PET': 'Caprice Citron 50 cl PET.png',
    'Caprice Grenadine 100 cl VER': 'Caprice Grenadine 100 cl VER.png',
    'Caprice Grenadine 150 cl PET': 'Caprice Grenadine 150 cl PET.png',
    'Caprice Grenadine 30 cl VER': 'Caprice Grenadine 30 cl VER.png',
    'Caprice Grenadine 33 cl CAN': 'Caprice Grenadine 33 cl CAN.jpg',
    'Caprice Grenadine 35 cl PET': 'Caprice Grenadine 35 cl PET.jpg',
    'Caprice Grenadine 50 cl PET': 'Caprice Grenadine 50 cl PET.png',
    'Caprice Orange 100 cl VER': 'Caprice Orange 100 cl VER.png',
    'Caprice Orange 150 cl PET': 'Caprice Orange 150 cl PET.png',
    'Caprice Orange 30 cl VER': 'Caprice Orange 30 cl VER.png',
    'Caprice Orange 33 cl CAN': 'Caprice Orange 33 cl CAN.jpg',
    'Caprice Orange 35 cl PET': 'Caprice Orange 35 cl PET.jpg',
    'Caprice Orange 50 cl PET': 'Caprice Orange 50 cl PET.png',
    'Cristal 100 cl VER': 'Cristal 100 cl VER.jpg',
    'Cristal 150 cl PET': 'Cristal 150 cl PET.jpg',
    'Cristal 30 cl VER': 'Cristal 30 cl VER.jpg',
    'Cristal 50 cl VER': 'Cristal 50 cl VER.jpg',
    'Cristalline 100 cl PET': 'Cristalline 100 cl PET.jpg',
    'Cristalline 200 cl PET': 'Cristalline 200 cl PET.jpg',
    'Eau vive 150 cl PET': 'Eau vive 150 cl PET.jpg',
    'Eau vive 50 cl PET': 'Eau vive 50 cl PET.jpg',
    'Eau vive 50 cl VER': 'Eau vive 50 cl VER.png',
    'FOSA 50 cl CAN': 'FOSA 50 cl CAN.png',
    'FRESH 33 cl CAN': 'FRESH 33 cl CAN.png',
    'Gold 8 50 cl CAN': 'Gold 8 50 cl CAN.png',
    'Gold 8 50 cl VER': 'Gold 8 50 cl VER.png',
    'Gold Blanche 33cl VER': 'Gold Blanche 33cl VER.png',
    'Gold Blanche 50 cl CAN': 'Gold Blanche 50 cl CAN.png',
    'Gold Blanche 50 cl VER': 'Gold Blanche 50 cl VER.png',
    'Gold Blonde 50 cl CAN': 'Gold Blonde 50 cl CAN.png',
    'Gold Blonde 50 cl VER': 'Gold Blonde 50 cl VER.png',
    'Gold Blonde 65 cl VER': 'Gold Blonde 65 cl VER.png',
    'Queen s 65 cl VER': 'Queen s 65 cl VER.png',
    'THB Fresh 33 cl VER': 'THB Fresh 33 cl VER.png',
    'THB Fresh 65 cl VER': 'THB Fresh 65 cl VER.png',
    'THB Pilsener 33 cl VER': 'THB Pilsener 33 cl VER.png',
    'THB Pilsener 50 cl CAN': 'THB Pilsener 50 cl CAN.png',
    'THB Pilsener 65 cl VER': 'THB Pilsener 65 cl VER.png',
    'Tonic 100 cl VER': 'Tonic 100 cl VER.png',
    'Tonic 30 cl VER': 'Tonic 30 cl VER.png',
    'World Cola 100cl VER': 'World Cola 100cl VER.png',
    'World Cola 150cl PET': 'World Cola 150cl PET.png',
    'World Cola 30cl VER': 'World Cola 30cl VER.png',
    'World Cola 33 cl CAN': 'World Cola 33 cl CAN.png',
    'World Cola 35cl PET': 'World Cola 35cl PET.jpg',
    'World Cola 50cl PET': 'World Cola 50cl PET.png',
    'XXL 30cl VER': 'XXL 30cl VER.png',
    'XXL 33 cl CAN': 'XXL 33 cl CAN.png',
    'XXL 35cl PET': 'XXL 35cl PET.png',
}


@st.cache_data(show_spinner=False)
def _load_sku_img_b64(sku_name: str):
    base = Path(__file__).resolve().parent
    search_dirs = (base, base / "skus", base / "images", base / "logos")
    mapped = SKU_IMAGE_FILES.get(sku_name)
    candidates = [mapped] if mapped else [f"{sku_name}.png", f"{sku_name}.jpg", f"{sku_name}.jpeg", f"{sku_name}.webp"]
    for d in search_dirs:
        if not d.exists():
            continue
        for fname in candidates:
            if not fname:
                continue
            p = d / fname
            if p.exists():
                try:
                    ext = p.suffix.lower().lstrip(".")
                    mime = "jpeg" if ext in ("jpg", "jpeg") else ("webp" if ext == "webp" else "png")
                    b64 = base64.b64encode(p.read_bytes()).decode()
                    return b64, mime
                except Exception:
                    return None, None
    return None, None


def sku_img_html(sku_name: str, marque: str = ""):
    b64, mime = _load_sku_img_b64(sku_name)
    if b64:
        return f'<img class="sku-thumb" src="data:image/{mime};base64,{b64}" alt="{html_escape(sku_name)}" title="{html_escape(sku_name)}" />'
    return '<span class="muted" style="font-size:0.75rem;" title="Image article absente">—</span>'


def _tarif_sku_img_html(marque: str, format_str: str, vol: float, emb: str):
    # 1. Correspondance exacte (BI, EAUX)
    b64, mime = _load_sku_img_b64(format_str)
    if b64:
        return f'<img class="tarif-sku-img" src="data:image/{mime};base64,{b64}" alt="{html_escape(format_str)}" title="{html_escape(format_str)}" />'
    # 2. Correspondance souple (BG, ENERGY : ex. WOCO + PET 35 -> World Cola 35cl PET)
    brand_aliases = {
        'WOCO': ['WORLD COLA', 'WOCO'],
        'CAPRICE': ['CAPRICE ORANGE', 'CAPRICE BONBON ANGLAIS', 'CAPRICE GRENADINE', 'CAPRICE CITRON', 'CAPRICE ANANAS', 'CAPRICE'],
        'TONIC': ['TONIC'],
        'XXL': ['XXL'],
        'FOSA': ['FOSA'],
        'FRESH': ['THB FRESH', 'FRESH'],
        'THB': ['THB PILSENER', 'THB'],
        'GOLD': ['GOLD BLONDE', 'GOLD BLANCHE', 'GOLD 8', 'GOLD'],
        'BEAUFORT': ['BEAUFORT'],
        'QUEEN': ['QUEEN'],
        'CRISTAL': ['CRISTAL'],
        'CRISTALLINE': ['CRISTALLINE'],
        'EAU VIVE': ['EAU VIVE'],
    }
    aliases = brand_aliases.get(str(marque).upper().strip(), [str(marque).upper().strip()])
    emb_target = 'VERRE' if emb in ('VER', 'VC', 'VERRE') else emb
    for alias in aliases:
        alias_norm = _normalize(alias)
        for sku_k in SKU_IMAGE_FILES:
            sku_norm = _normalize(sku_k)
            if alias_norm not in sku_norm:
                continue
            v_k = _extract_volume_l(sku_k)
            if v_k is None or abs(v_k - float(vol)) > 0.03:
                continue
            emb_k = _detect_emballage(sku_k)
            if emb_k == emb_target:
                b64, mime = _load_sku_img_b64(sku_k)
                if b64:
                    return f'<img class="tarif-sku-img" src="data:image/{mime};base64,{b64}" alt="{html_escape(sku_k)}" title="{html_escape(sku_k)}" />'
    return ''


# =============================================================================
# DONNÉES — BI / BG / EAUX / ENERGY (PRIX CONSERVÉS INTÉGRALEMENT)
# =============================================================================
DATA_BI = [
    {'marque': 'Beaufort', 'role': 'Frequency (Cœur de gamme)', 'format': 'Beaufort 33CL VER', 'vol': 0.33, 'pvf': 4000, 'prop_pvf': 4500, 'pva': 2900, 'pv_ds': 3500, 'pvc': 4500, 'commentaire': 'OLD 4000 → NEW 4500 (01/12/2026)'},
    {'marque': 'Beaufort', 'role': 'Upscale (Super-Premium Niche)', 'format': 'Beaufort 33 CL CAN', 'vol': 0.33, 'pvf': 5000, 'prop_pvf': 5600, 'pva': 3800, 'pv_ds': 4600, 'pvc': 5600, 'commentaire': 'OLD 5000 → NEW 5600 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Entry (Entrée de gamme)', 'format': 'Gold Blanche 33cl VER', 'vol': 0.33, 'pvf': 3500, 'prop_pvf': 3500, 'pva': 2580, 'pv_ds': 3100, 'pvc': 3500, 'commentaire': 'OLD 3500 → NEW 3500'},
    {'marque': 'Gold', 'role': 'Entry (Entrée de gamme)', 'format': 'Gold 8 50 cl VER', 'vol': 0.50, 'pvf': 4500, 'prop_pvf': 4900, 'pva': 3200, 'pv_ds': 3900, 'pvc': 4900, 'commentaire': 'OLD 4500 → NEW 4900 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Frequency (Cœur de gamme)', 'format': 'Gold Blanche 50 cl VER', 'vol': 0.50, 'pvf': 4500, 'prop_pvf': 4900, 'pva': 3200, 'pv_ds': 3900, 'pvc': 4900, 'commentaire': 'OLD 4500 → NEW 4900 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Frequency (Cœur de gamme)', 'format': 'Gold Blonde 50 cl VER', 'vol': 0.50, 'pvf': 4500, 'prop_pvf': 4900, 'pva': 3200, 'pv_ds': 3900, 'pvc': 4900, 'commentaire': 'OLD 4500 → NEW 4900 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Frequency (Cœur de gamme)', 'format': 'Gold Blonde 65 cl VER', 'vol': 0.65, 'pvf': 5000, 'prop_pvf': 5300, 'pva': 3600, 'pv_ds': 4320, 'pvc': 5300, 'commentaire': 'OLD 5000 → NEW 5300 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Upscale (Premium)', 'format': 'Gold 8 50 cl CAN', 'vol': 0.50, 'pvf': 6000, 'prop_pvf': 6400, 'pva': 4500, 'pv_ds': 5400, 'pvc': 6400, 'commentaire': 'OLD 6000 → NEW 6400 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Upscale (Premium)', 'format': 'Gold Blanche 50 cl CAN', 'vol': 0.50, 'pvf': 6000, 'prop_pvf': 6400, 'pva': 4500, 'pv_ds': 5400, 'pvc': 6400, 'commentaire': 'OLD 6000 → NEW 6400 (01/12/2026)'},
    {'marque': 'Gold', 'role': 'Upscale (Premium)', 'format': 'Gold Blonde 50 cl CAN', 'vol': 0.50, 'pvf': 6000, 'prop_pvf': 6400, 'pva': 4500, 'pv_ds': 5400, 'pvc': 6400, 'commentaire': 'OLD 6000 → NEW 6400 (01/12/2026)'},
    {'marque': 'THB', 'role': 'Entry (Entrée de gamme)', 'format': 'THB Pilsener 33 cl VER', 'vol': 0.33, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 1900, 'pv_ds': 2280, 'pvc': 2500, 'commentaire': 'OLD 2500 → NEW 2500'},
    {'marque': 'THB', 'role': 'Frequency (Cœur de gamme)', 'format': 'THB Pilsener 65 cl VER', 'vol': 0.65, 'pvf': 4500, 'prop_pvf': 4700, 'pva': 3250, 'pv_ds': 3900, 'pvc': 4700, 'commentaire': 'OLD 4500 → NEW 4700 (01/12/2026)'},
    {'marque': 'THB', 'role': 'Upscale (Premium)', 'format': 'THB Pilsener 50 cl CAN', 'vol': 0.50, 'pvf': 5000, 'prop_pvf': 5400, 'pva': 3800, 'pv_ds': 4560, 'pvc': 5400, 'commentaire': 'OLD 5000 → NEW 5400 (01/12/2026)'},
    {'marque': 'Queen', 'role': 'Entry (Entrée de gamme)', 'format': 'Queen s 65 cl VER', 'vol': 0.65, 'pvf': 4000, 'prop_pvf': 4300, 'pva': 3000, 'pv_ds': 3600, 'pvc': 4300, 'commentaire': 'OLD 4000 → NEW 4300 (01/12/2026)'},
    {'marque': 'Fresh', 'role': 'Entry (Entrée de gamme)', 'format': 'THB Fresh 33 cl VER', 'vol': 0.33, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 1900, 'pv_ds': 2280, 'pvc': 2500, 'commentaire': 'OLD 2500 → NEW 2500'},
    {'marque': 'Fresh', 'role': 'Frequency (Cœur de gamme)', 'format': 'THB Fresh 65 cl VER', 'vol': 0.65, 'pvf': 4000, 'prop_pvf': 4300, 'pva': 3000, 'pv_ds': 3600, 'pvc': 4300, 'commentaire': 'OLD 4000 → NEW 4300 (01/12/2026)'},
    {'marque': 'Fresh', 'role': 'Upscale (Premium)', 'format': 'FRESH 33 cl CAN', 'vol': 0.33, 'pvf': 3500, 'prop_pvf': 3500, 'pva': 2650, 'pv_ds': 3200, 'pvc': 3500, 'commentaire': 'OLD 3500 → NEW 3500'},
]

DATA_BG = [
    {'marque': 'COCA', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 35 (N°1 vente en col)', 'vol': 0.35, 'pvf': 1500, 'prop_pvf': 1500, 'pva': 1380, 'pv_ds': 1380, 'pvc': 1500, 'commentaire': ''},
    {'marque': 'COCA', 'role': 'Frequency (Cœur de gamme)', 'format': 'PET 50', 'vol': 0.50, 'pvf': 2000, 'prop_pvf': 2000, 'pva': 0, 'pv_ds': 0, 'pvc': 2000, 'commentaire': ''},
    {'marque': 'COCA', 'role': 'Upscale (Premium)', 'format': 'CAN 33', 'vol': 0.33, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 0, 'pv_ds': 0, 'pvc': 2500, 'commentaire': ''},
    {'marque': 'COCA', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 150', 'vol': 1.50, 'pvf': 5000, 'prop_pvf': 5000, 'pva': 4480, 'pv_ds': 4480, 'pvc': 5000, 'commentaire': ''},
    {'marque': 'WOCO', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 35', 'vol': 0.35, 'pvf': 1500, 'prop_pvf': 1500, 'pva': 1080, 'pv_ds': 1300, 'pvc': 1500, 'commentaire': 'OLD 1500 → NEW 1500'},
    {'marque': 'WOCO', 'role': 'Frequency (Cœur de gamme)', 'format': 'PET 50', 'vol': 0.50, 'pvf': 2000, 'prop_pvf': 2000, 'pva': 1465, 'pv_ds': 1758, 'pvc': 2000, 'commentaire': 'OLD 2000 → NEW 2000'},
    {'marque': 'WOCO', 'role': 'Upscale (Premium)', 'format': 'CAN 33', 'vol': 0.33, 'pvf': 2500, 'prop_pvf': 2700, 'pva': 1850, 'pv_ds': 2220, 'pvc': 2700, 'commentaire': 'OLD 2500 → NEW 2700 (01/12/2026)'},
    {'marque': 'WOCO', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 30', 'vol': 0.30, 'pvf': 1200, 'prop_pvf': 1200, 'pva': 875, 'pv_ds': 1050, 'pvc': 1200, 'commentaire': 'OLD 1200 → NEW 1200'},
    {'marque': 'WOCO', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 150', 'vol': 1.50, 'pvf': 5000, 'prop_pvf': 5000, 'pva': 3650, 'pv_ds': 4380, 'pvc': 5000, 'commentaire': 'OLD 5000 → NEW 5000'},
    {'marque': 'WOCO', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 100', 'vol': 1.00, 'pvf': 3000, 'prop_pvf': 3000, 'pva': 2180, 'pv_ds': 2616, 'pvc': 3000, 'commentaire': 'OLD 3000 → NEW 3000'},
    {'marque': 'FANTA', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 35 (N°1 vente en col)', 'vol': 0.35, 'pvf': 1500, 'prop_pvf': 1500, 'pva': 1370, 'pv_ds': 1370, 'pvc': 1500, 'commentaire': ''},
    {'marque': 'FANTA', 'role': 'Frequency (Cœur de gamme)', 'format': 'PET 50', 'vol': 0.50, 'pvf': 2000, 'prop_pvf': 2000, 'pva': 0, 'pv_ds': 0, 'pvc': 2000, 'commentaire': ''},
    {'marque': 'FANTA', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 150', 'vol': 1.50, 'pvf': 5000, 'prop_pvf': 5000, 'pva': 4410, 'pv_ds': 4410, 'pvc': 5000, 'commentaire': ''},
    {'marque': 'CAPRICE', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 35', 'vol': 0.35, 'pvf': 1500, 'prop_pvf': 1500, 'pva': 1080, 'pv_ds': 1300, 'pvc': 1500, 'commentaire': 'OLD 1500 → NEW 1500'},
    {'marque': 'CAPRICE', 'role': 'Frequency (Cœur de gamme)', 'format': 'PET 50', 'vol': 0.50, 'pvf': 2000, 'prop_pvf': 2000, 'pva': 1465, 'pv_ds': 1758, 'pvc': 2000, 'commentaire': 'OLD 2000 → NEW 2000'},
    {'marque': 'CAPRICE', 'role': 'Upscale (Premium)', 'format': 'CAN 33', 'vol': 0.33, 'pvf': 2500, 'prop_pvf': 2700, 'pva': 1850, 'pv_ds': 2220, 'pvc': 2700, 'commentaire': 'OLD 2500 → NEW 2700 (01/12/2026)'},
    {'marque': 'CAPRICE', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 30', 'vol': 0.30, 'pvf': 1200, 'prop_pvf': 1200, 'pva': 875, 'pv_ds': 1050, 'pvc': 1200, 'commentaire': 'OLD 1200 → NEW 1200'},
    {'marque': 'CAPRICE', 'role': 'Entry (Entrée de gamme)', 'format': 'PET 150', 'vol': 1.50, 'pvf': 5000, 'prop_pvf': 5000, 'pva': 3650, 'pv_ds': 4380, 'pvc': 5000, 'commentaire': 'OLD 5000 → NEW 5000'},
    {'marque': 'CAPRICE', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 100', 'vol': 1.00, 'pvf': 3000, 'prop_pvf': 3000, 'pva': 2180, 'pv_ds': 2616, 'pvc': 3000, 'commentaire': 'OLD 3000 → NEW 3000'},
    {'marque': 'TONIC', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 30', 'vol': 0.30, 'pvf': 1200, 'prop_pvf': 2000, 'pva': 875, 'pv_ds': 1050, 'pvc': 2000, 'commentaire': 'OLD 1200 → NEW 2000 (01/12/2026)'},
    {'marque': 'TONIC', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 100', 'vol': 1.00, 'pvf': 3000, 'prop_pvf': 3600, 'pva': 2180, 'pv_ds': 2616, 'pvc': 3600, 'commentaire': 'OLD 3000 → NEW 3600 (01/12/2026)'},
]

DATA_EAUX = [
    {'marque': 'Cristal', 'role': 'Entry (Entrée de gamme)', 'format': 'Cristal 30 cl VER', 'vol': 0.30, 'pvf': 1500, 'prop_pvf': 2100, 'pva': 1130, 'pv_ds': 1350, 'pvc': 2100, 'commentaire': 'OLD 1500 → NEW 2100 (01/12/2026)'},
    {'marque': 'Cristal', 'role': 'Frequency (Cœur de gamme)', 'format': 'Cristal 50 cl VER', 'vol': 0.50, 'pvf': 2200, 'prop_pvf': 3200, 'pva': 1600, 'pv_ds': 1752, 'pvc': 3200, 'commentaire': 'OLD 2200 → NEW 3200 (01/12/2026)'},
    {'marque': 'Cristal', 'role': 'Upscale (Premium)', 'format': 'Cristal 100 cl VER', 'vol': 1.00, 'pvf': 3800, 'prop_pvf': 5200, 'pva': 2750, 'pv_ds': 3270, 'pvc': 5200, 'commentaire': 'OLD 3800 → NEW 5200 (01/12/2026)'},
    {'marque': 'Cristal', 'role': 'Frequency (Cœur de gamme)', 'format': 'Cristal 150 cl PET', 'vol': 1.50, 'pvf': 5500, 'prop_pvf': 6700, 'pva': 4265, 'pv_ds': 5080, 'pvc': 6700, 'commentaire': 'OLD 5500 → NEW 6700 (01/12/2026)'},
    {'marque': 'RANOVISY', 'role': 'Entry (Entrée de gamme)', 'format': 'RANOVISY 33 PET', 'vol': 0.33, 'pvf': 1000, 'prop_pvf': 1000, 'pva': 570, 'pv_ds': 700, 'pvc': 1000, 'commentaire': ''},
    {'marque': 'RANOVISY', 'role': 'Frequency (Cœur de gamme)', 'format': 'RANOVISY 50 CL PET', 'vol': 0.50, 'pvf': 2300, 'prop_pvf': 2300, 'pva': 1800, 'pv_ds': 2000, 'pvc': 2300, 'commentaire': ''},
    {'marque': 'RANOVISY', 'role': 'Upsize (Grand format)', 'format': 'RANOVISY 75 PET', 'vol': 0.75, 'pvf': 1800, 'prop_pvf': 1800, 'pva': 1260, 'pv_ds': 1700, 'pvc': 1800, 'commentaire': ''},
    {'marque': 'VISY GASY', 'role': 'Entry (Entrée de gamme)', 'format': 'VISY GASY 60 PET', 'vol': 0.60, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 1920, 'pv_ds': 2000, 'pvc': 2500, 'commentaire': ''},
    {'marque': 'VISY GASY', 'role': 'Entry (Entrée de gamme)', 'format': 'VISY GASY 100 PET', 'vol': 1.00, 'pvf': 3000, 'prop_pvf': 3000, 'pva': 2640, 'pv_ds': 2750, 'pvc': 3000, 'commentaire': ''},
    {'marque': 'Eau vive', 'role': 'Entry (Entrée de gamme)', 'format': 'Eau vive 50 cl PET', 'vol': 0.50, 'pvf': 1600, 'prop_pvf': 1600, 'pva': 1235, 'pv_ds': 1492, 'pvc': 1600, 'commentaire': 'OLD 1600 → NEW 1600'},
    {'marque': 'Eau vive', 'role': 'Frequency (Cœur de gamme)', 'format': 'Eau vive 150 cl PET', 'vol': 1.50, 'pvf': 3300, 'prop_pvf': 3300, 'pva': 2465, 'pv_ds': 2979, 'pvc': 3300, 'commentaire': 'OLD 3300 → NEW 3300'},
    {'marque': 'Eau vive', 'role': 'Frequency (Cœur de gamme)', 'format': 'Eau vive 50 cl VER', 'vol': 0.50, 'pvf': 2200, 'prop_pvf': 3200, 'pva': 1600, 'pv_ds': 1950, 'pvc': 3200, 'commentaire': 'OLD 2200 → NEW 3200 (01/12/2026)'},
    {'marque': 'Cristalline', 'role': 'Frequency (Cœur de gamme)', 'format': 'Cristalline 100 cl PET', 'vol': 1.00, 'pvf': 2100, 'prop_pvf': 2300, 'pva': 1550, 'pv_ds': 1876, 'pvc': 2300, 'commentaire': 'OLD 2100 → NEW 2300 (01/12/2026)'},
    {'marque': 'Cristalline', 'role': 'Upsize (Grand format)', 'format': 'Cristalline 200 cl PET', 'vol': 2.00, 'pvf': 3600, 'prop_pvf': 3900, 'pva': 2680, 'pv_ds': 3240, 'pvc': 3900, 'commentaire': 'OLD 3600 → NEW 3900 (01/12/2026)'},
    {'marque': 'OLYMPIKO', 'role': 'Entry (Entrée de gamme)', 'format': 'OLYMPIKO 50', 'vol': 0.50, 'pvf': 1200, 'prop_pvf': 1200, 'pva': 0, 'pv_ds': 1090, 'pvc': 1200, 'commentaire': ''},
    {'marque': 'OLYMPIKO', 'role': 'Frequency (Cœur de gamme)', 'format': 'OLYMPIKO 100', 'vol': 1.00, 'pvf': 1900, 'prop_pvf': 1900, 'pva': 1050, 'pv_ds': 1300, 'pvc': 1900, 'commentaire': ''},
    {'marque': 'OLYMPIKO', 'role': 'Upsize (Grand format)', 'format': 'OLYMPIKO 150', 'vol': 1.50, 'pvf': 2400, 'prop_pvf': 2400, 'pva': 1800, 'pv_ds': 2000, 'pvc': 2400, 'commentaire': ''},
    {'marque': 'NATUR EAU', 'role': 'Entry (Entrée de gamme)', 'format': 'NATUR EAU 50', 'vol': 0.50, 'pvf': 1300, 'prop_pvf': 1300, 'pva': 1040, 'pv_ds': 1208, 'pvc': 1300, 'commentaire': ''},
    {'marque': 'NATUR EAU', 'role': 'Frequency (Cœur de gamme)', 'format': 'NATUR EAU 100', 'vol': 1.00, 'pvf': 1800, 'prop_pvf': 1800, 'pva': 1380, 'pv_ds': 1625, 'pvc': 1800, 'commentaire': ''},
    {'marque': 'NATUR EAU', 'role': 'Upsize (Grand format)', 'format': 'NATUR EAU 150', 'vol': 1.50, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 1850, 'pv_ds': 2250, 'pvc': 2500, 'commentaire': ''},
]

DATA_ENERGY = [
    {'marque': 'Red Bull', 'role': 'Upscale (Premium)', 'format': 'CAN 25', 'vol': 0.25, 'pvf': 9900, 'prop_pvf': 9900, 'pva': 0, 'pv_ds': 0, 'pvc': 9900, 'commentaire': 'Exclusivement moderne trade'},
    {'marque': 'Monster', 'role': 'Upscale (Premium)', 'format': 'CAN 50', 'vol': 0.50, 'pvf': 9900, 'prop_pvf': 9900, 'pva': 0, 'pv_ds': 0, 'pvc': 9900, 'commentaire': 'Exclusivement moderne trade'},
    {'marque': 'FOSA', 'role': 'Upscale (Premium)', 'format': 'CAN 50', 'vol': 0.50, 'pvf': 5000, 'prop_pvf': 5500, 'pva': 3830, 'pv_ds': 4596, 'pvc': 5500, 'commentaire': 'OLD 5000 → NEW 5500 (01/12/2026)'},
    {'marque': 'XXL', 'role': 'Entry (Entrée de gamme)', 'format': 'VC 30', 'vol': 0.30, 'pvf': 2500, 'prop_pvf': 2500, 'pva': 1750, 'pv_ds': 2100, 'pvc': 2500, 'commentaire': 'OLD 2500 → NEW 2500'},
    {'marque': 'XXL', 'role': 'Frequency (Cœur de gamme)', 'format': 'PET 35', 'vol': 0.35, 'pvf': 3500, 'prop_pvf': 3500, 'pva': 2600, 'pv_ds': 3120, 'pvc': 3500, 'commentaire': 'OLD 3500 → NEW 3500'},
    {'marque': 'XXL', 'role': 'Upscale (Premium)', 'format': 'CAN 33', 'vol': 0.33, 'pvf': 4000, 'prop_pvf': 4000, 'pva': 3000, 'pv_ds': 3600, 'pvc': 4000, 'commentaire': 'OLD 4000 → NEW 4000'},
    {'marque': 'DYNAMIC', 'role': 'Upscale (Premium)', 'format': 'CAN 25', 'vol': 0.25, 'pvf': 3500, 'prop_pvf': 3500, 'pva': 3000, 'pv_ds': 3000, 'pvc': 3500, 'commentaire': ''},
    {'marque': 'BOOST VITALITY', 'role': 'Upscale (Premium)', 'format': 'CAN 33', 'vol': 0.33, 'pvf': 4000, 'prop_pvf': 4000, 'pva': 3335, 'pv_ds': 3335, 'pvc': 4000, 'commentaire': ''},
]

DATA_SKU_INFO = [
    {'sku': 'Beaufort 33CL VER', 'marque': 'Beaufort', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, GMS'},
    {'sku': 'Beaufort 33 CL CAN', 'marque': 'Beaufort', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Station service'},
    {'sku': 'Booster Appel-Mix 50CL VER', 'marque': 'Booster', 'segment': 'Alcomix', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Booster Tornado 50CL VER VER', 'marque': 'Booster', 'segment': 'Alcomix', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Caprice Ananas 100 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Caprice Ananas 150 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Ananas 30 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'Caprice Bonbon Anglais 100 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Caprice Bonbon Anglais 150 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Bonbon Anglais 30 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'Caprice Bonbon Anglais 35 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Bonbon Anglais 50 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Grenadine 100 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Caprice Grenadine 150 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Grenadine 30 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'Caprice Grenadine 33 cl CAN', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Grenadine 35 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Grenadine 50 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Orange 100 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Caprice Orange 150 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Orange 30 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'Caprice Orange 33 cl CAN', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Orange 35 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Orange 50 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Cristal 100 cl VER', 'marque': 'Cristal', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Gargotte, GMS'},
    {'sku': 'Cristal 150 cl PET', 'marque': 'Cristal', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Cristal 30 cl VER', 'marque': 'Cristal', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Gargotte, GMS'},
    {'sku': 'Cristal 50 cl VER', 'marque': 'Cristal', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Gargotte, GMS'},
    {'sku': 'Cristalline 100 cl PET', 'marque': 'Cristalline', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Cristalline 200 cl PET', 'marque': 'Cristalline', 'segment': 'EAUX', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Eau vive 150 cl PET', 'marque': 'Eau vive', 'segment': 'EAUX', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Premium', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Eau vive 50 cl PET', 'marque': 'Eau vive', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Eau vive 50 cl VER', 'marque': 'Eau vive', 'segment': 'EAUX', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'FOSA 50 cl CAN', 'marque': 'FOSA', 'segment': 'ENERGY', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'FRESH 33 cl CAN', 'marque': 'Fresh', 'segment': 'BI', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Access', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'Gold 8 50 cl CAN', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Station service'},
    {'sku': 'Gold 8 50 cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Gold Blanche 33cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Gold Blanche 50 cl CAN', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Station service'},
    {'sku': 'Gold Blanche 50 cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Gold Blonde 33 cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Gold Blonde 50 cl CAN', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Station service'},
    {'sku': 'Gold Blonde 50 cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'Gold Blonde 65 cl VER', 'marque': 'Gold', 'segment': 'BI', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte, GMS'},
    {'sku': 'Queen s 65 cl VER', 'marque': 'Queen', 'segment': 'BI', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Access', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'THB Fresh 33 cl VER', 'marque': 'Fresh', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Access', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'THB Fresh 65 cl VER', 'marque': 'Fresh', 'segment': 'BI', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Access', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'THB Pilsener 33 cl VER', 'marque': 'THB', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte'},
    {'sku': 'THB Pilsener 50 cl CAN', 'marque': 'THB', 'segment': 'BI', 'occasion': 'SS (Single serve)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'THB Pilsener 65 cl VER', 'marque': 'THB', 'segment': 'BI', 'occasion': 'CU (Convivial Units)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, GMS'},
    {'sku': 'Tonic 100 cl VER', 'marque': 'TONIC', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Tonic 30 cl VER', 'marque': 'TONIC', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'World Cola 100cl VER', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'World Cola 100cl WOCO VER', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'World Cola 30cl VER', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'World Cola 30cl WOCO VER', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'World Cola 33 cl CAN', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'World Cola 35cl PET', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'World Cola 50cl PET', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'XXL 30cl BOB VER', 'marque': 'XXL', 'segment': 'ENERGY', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'XXL 30cl VER', 'marque': 'XXL', 'segment': 'ENERGY', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'XXL 33 cl CAN', 'marque': 'XXL', 'segment': 'ENERGY', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epi-bar, Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'XXL 35cl PET', 'marque': 'XXL', 'segment': 'ENERGY', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Premium', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
    {'sku': 'World Cola 150cl PET', 'marque': 'WOCO', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Citron 100 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS'},
    {'sku': 'Caprice Citron 150 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'FC (Family/Future Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Station service'},
    {'sku': 'Caprice Citron 30 cl VER', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epi-bar, Epicerie, Gargotte, Kiosque'},
    {'sku': 'Caprice Citron 50 cl PET', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, Gargotte, GMS, Kiosque, Station service'},
    {'sku': 'Caprice Bonbon Anglais 33 cl CAN', 'marque': 'CAPRICE', 'segment': 'BG', 'occasion': 'IC (Individual/Immediat Consumption)', 'positionnement': 'Mainstream', 'channel': 'Epicerie, GMS, Kiosque, Station service'},
]

CATEGORIES = {
    'BI': {
        'label': 'BI — Bière', 'data': DATA_BI,
        'ref_pvf': 4500, 'ref_pl': 4500 / 0.65,
        'ref_pvf_new': 4700, 'ref_pl_new': 4700 / 0.65,
        'ref_marque': 'THB', 'ref_format': 'THB Pilsener 65 cl VER',
        'ref_label_pvf': 'THB Pilsener 65 cl VER', 'ref_label_pl': 'THB Pilsener 65 cl VER',
        'star_brands': None, 'has_competitors': False,
    },
    'BG': {
        'label': 'BG — Boissons Gazeuses', 'data': DATA_BG,
        'ref_pvf': 2000, 'ref_pl': 2000 / 0.50,
        'ref_pvf_new': 2000, 'ref_pl_new': 2000 / 0.50,
        'ref_marque': 'CAPRICE', 'ref_format': 'PET 50',
        'ref_label_pvf': 'CAPRICE PET 50 cl', 'ref_label_pl': 'CAPRICE PET 50 cl',
        'star_brands': {'WOCO', 'CAPRICE', 'TONIC'}, 'has_competitors': True,
    },
    'EAUX': {
        'label': 'EAUX — Eaux', 'data': DATA_EAUX,
        'ref_pvf': 2100, 'ref_pl': 2100 / 1.00,
        'ref_pvf_new': 2300, 'ref_pl_new': 2300 / 1.00,
        'ref_marque': 'Cristalline', 'ref_format': 'Cristalline 100 cl PET',
        'ref_label_pvf': 'Cristalline 100 cl PET', 'ref_label_pl': 'Cristalline 100 cl PET',
        'star_brands': {'Cristal', 'Cristalline', 'Eau vive'}, 'has_competitors': True,
    },
    'ENERGY': {
        'label': 'ENERGY — Boissons Énergisantes', 'data': DATA_ENERGY,
        'ref_pvf': 3500, 'ref_pl': 3500 / 0.35,
        'ref_pvf_new': 3500, 'ref_pl_new': 3500 / 0.35,
        'ref_marque': 'XXL', 'ref_format': 'PET 35',
        'ref_label_pvf': 'XXL PET 35 cl', 'ref_label_pl': 'XXL PET 35 cl',
        'star_brands': {'XXL', 'FOSA', 'BOOST VITALITY'}, 'has_competitors': True,
    },
}

ROLE_COLORS = {
    'Entry (Entrée de gamme)': '#58a6ff',
    'Frequency (Cœur de gamme)': '#34D399',
    'Upsize (Grand format)': '#d29922',
    'Upscale (Premium)': '#bc8cff',
    'Upscale (Super-Premium Niche)': '#a855f7',
}

ROLE_TARGET = {
    'Entry': '101–110',
    'Frequency': '100',
    'Upsize': '90–99',
    'Upscale': '≥ 111',
}


def role_simple(r):
    if r.startswith('Upscale'): return 'Upscale'
    if r.startswith('Entry'): return 'Entry'
    if r.startswith('Frequency'): return 'Frequency'
    if r.startswith('Upsize'): return 'Upsize'
    return 'Autre'


def status_from_idx(idx, role):
    if pd.isna(idx): return '—'
    if role == 'Entry': return 'OK' if 101 <= idx <= 110 else 'KO'
    if role == 'Frequency': return 'OK' if idx == 100 else 'KO'
    if role == 'Upsize': return 'OK' if 90 <= idx <= 99 else 'KO'
    if role == 'Upscale': return 'OK' if idx >= 111 else 'KO'
    return '—'


def recommandation_from_idx(idx, role, vol, ref_pl_new):
    if pd.isna(idx) or pd.isna(vol) or vol <= 0 or pd.isna(ref_pl_new) or ref_pl_new <= 0:
        return '—'
    if status_from_idx(idx, role) == 'OK':
        return 'Conforme'
    import math

    def _idx_of(price):
        return int(round((price / vol) / ref_pl_new * 100))

    def _exact_range(low_idx, high_idx):
        # Cherche d'abord les multiples de 100 Ar, puis 50 Ar, puis 1 Ar
        # garantissant que round((P/vol)/ref_pl_new * 100) tombe exactement dans [low_idx, high_idx].
        p_lo_raw = max(0, int(math.floor(ref_pl_new * ((low_idx - 0.5) / 100.0) * vol)))
        p_hi_raw = int(math.ceil(ref_pl_new * ((high_idx + 0.5) / 100.0) * vol))
        for step in (100, 50, 1):
            start = int(math.ceil(p_lo_raw / step) * step)
            end = int(math.floor(p_hi_raw / step) * step)
            valid = [p for p in range(start, end + 1, step) if low_idx <= _idx_of(p) <= high_idx]
            if valid:
                p_min, p_max = valid[0], valid[-1]
                return f"{fmt(p_min)} Ar" if p_min == p_max else f"{fmt(p_min)}–{fmt(p_max)} Ar"
        p_exact = round(ref_pl_new * ((low_idx + high_idx) / 200.0) * vol)
        return f"{fmt(p_exact)} Ar"

    if role == 'Entry':
        direction = '↑ Hausser' if idx < 101 else '↓ Baisser'
        return f"{direction} à {_exact_range(101, 110)} (cible 101–110 vs RÉF)"
    if role == 'Frequency':
        direction = '↑ Hausser' if idx < 100 else '↓ Baisser'
        p_exact = round(ref_pl_new * vol)
        # Préfère un multiple de 100 Ar ou 50 Ar s'il donne exactement l'index 100 vs RÉF
        for step in (100, 50):
            cand = int(round(p_exact / step) * step)
            if _idx_of(cand) == 100:
                p_exact = cand
                break
        return f"{direction} à {fmt(p_exact)} Ar (cible 100 vs RÉF)"
    if role == 'Upsize':
        direction = '↑ Hausser' if idx < 90 else '↓ Baisser'
        return f"{direction} à {_exact_range(90, 99)} (cible 90–99 vs RÉF)"
    if role == 'Upscale':
        p_start = int(math.floor(ref_pl_new * (110.5 / 100.0) * vol))
        for step in (100, 50, 1):
            cand = int(math.ceil(p_start / step) * step)
            while _idx_of(cand) < 111:
                cand += step
            return f"↑ Hausser à ≥ {fmt(cand)} Ar (cible ≥ 111 vs RÉF)"
    return '—'


def fmt(v):
    if pd.isna(v): return '—'
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if v.is_integer():
        v = int(v)
    return f"{v:,.0f}".replace(',', ' ')


def safe_pct(v, d=0):
    try:
        f = float(v)
        if pd.isna(f):
            return '—'
        return f"{f*100:.{d}f}%"
    except (TypeError, ValueError):
        return '—'


def safe_signed_pct(series, d=1):
    s = pd.to_numeric(series, errors='coerce').dropna()
    if s.empty:
        return '—'
    return f"{s.mean()*100:+.{d}f}%"


def safe_mean_pct(series, d=1):
    s = pd.to_numeric(series, errors='coerce').dropna()
    if s.empty:
        return '—'
    return f"{s.mean()*100:.{d}f}%"


def brand_name_html(marque, star_brands):
    logo = brand_logo_html(marque)
    name = f'<span class="brand-star">{marque}</span>' if (star_brands is None or marque in star_brands) else f'<span class="brand-comp">{marque}</span>'
    return f'{logo}{name}'


def _detect_emballage(format_str):
    f = str(format_str).upper()
    if 'FUT' in f: return 'FUT'
    if 'PET' in f: return 'PET'
    if 'CAN' in f: return 'CAN'
    if 'VER' in f or 'VERRE' in f: return 'VERRE'
    if 'VC' in f: return 'VERRE'
    return None


def _normalize(s):
    s = str(s).upper().strip()
    s = s.replace(' ', '').replace("'", '').replace('’', '').replace('-', '').replace('_', '')
    accents = {
        'É': 'E', 'È': 'E', 'Ê': 'E', 'Ë': 'E',
        'À': 'A', 'Â': 'A', 'Ä': 'A',
        'Î': 'I', 'Ï': 'I',
        'Ô': 'O', 'Ö': 'O',
        'Ù': 'U', 'Û': 'U', 'Ü': 'U',
        'Ç': 'C',
    }
    for k, v in accents.items():
        s = s.replace(k, v)
    return s


def _parse_yoy_series(series):
    s = (
        series.astype(str)
        .str.replace('%', '', regex=False)
        .str.replace('\u00a0', '', regex=False)
        .str.replace(' ', '', regex=False)
        .str.replace(',', '.', regex=False)
        .str.strip()
    )
    yoy_num = pd.to_numeric(s, errors='coerce').replace([np.inf, -np.inf], np.nan)
    non_null = yoy_num.dropna()
    if not non_null.empty and non_null.abs().quantile(0.9) <= 1.5:
        yoy_num = yoy_num * 100.0
    yoy_num = yoy_num.where((yoy_num >= -100.0) & (yoy_num <= 1000.0), np.nan)
    return yoy_num


def _find_intersections(x_vals, y1, y2):
    crossings = []
    if len(x_vals) < 2:
        return crossings
    for i in range(len(x_vals) - 1):
        x0, x1 = float(x_vals[i]), float(x_vals[i + 1])
        if x1 <= x0:
            continue
        d0 = float(y1[i] - y2[i])
        d1 = float(y1[i + 1] - y2[i + 1])
        if d0 == 0.0:
            crossings.append((x0, float(y1[i])))
        elif (d0 < 0.0 and d1 > 0.0) or (d0 > 0.0 and d1 < 0.0):
            t = abs(d0) / (abs(d0) + abs(d1))
            xc = x0 + t * (x1 - x0)
            yc = float(y1[i]) + t * float(y1[i + 1] - y1[i])
            crossings.append((xc, yc))
    return crossings


def compute(df, cfg, df_ref_source=None):
    d = df.copy()
    d['pvc'] = d['prop_pvf']
    vol_safe = d['vol'].replace(0, pd.NA)
    pvf_safe = d['pvf'].replace(0, pd.NA)
    d['p_litre'] = d['pvf'] / vol_safe
    d['prop_p_litre'] = d['prop_pvf'] / vol_safe
    ref_pvf = cfg['ref_pvf']
    ref_pl = cfg['ref_pl']
    ref_pl_new = cfg.get('ref_pl_new', ref_pl)

    # Cherche le SKU de référence actif (d'abord dans df affiché/édité, sinon dans la source complète de la catégorie)
    ref_match = d[(d['marque'] == cfg.get('ref_marque')) & (d['format'] == cfg.get('ref_format'))]
    if ref_match.empty and df_ref_source is not None:
        src_match = df_ref_source[(df_ref_source['marque'] == cfg.get('ref_marque')) & (df_ref_source['format'] == cfg.get('ref_format'))]
        if not src_match.empty:
            r0 = src_match.iloc[0]
            v0 = float(r0['vol']) if r0['vol'] else 0.0
            if v0 > 0:
                ref_pvf = float(r0['pvf']) if pd.notna(r0['pvf']) and float(r0['pvf']) > 0 else ref_pvf
                ref_pl = float(r0['pvf']) / v0 if pd.notna(r0['pvf']) and float(r0['pvf']) > 0 else ref_pl
                ref_pl_new = float(r0['prop_pvf']) / v0 if pd.notna(r0['prop_pvf']) and float(r0['prop_pvf']) > 0 else ref_pl_new
    elif not ref_match.empty:
        ref_val_pvf = pd.to_numeric(ref_match.iloc[0]['pvf'], errors='coerce')
        ref_val_pl = pd.to_numeric(ref_match.iloc[0]['p_litre'], errors='coerce')
        ref_val_new = pd.to_numeric(ref_match.iloc[0]['prop_p_litre'], errors='coerce')
        if pd.notna(ref_val_pvf) and ref_val_pvf > 0:
            ref_pvf = float(ref_val_pvf)
        if pd.notna(ref_val_pl) and ref_val_pl > 0:
            ref_pl = float(ref_val_pl)
        if pd.notna(ref_val_new) and ref_val_new > 0:
            ref_pl_new = float(ref_val_new)
    d['idx_pvf'] = (d['pvf'] / ref_pvf * 100).round(0).astype('Int64')
    d['idx_pl'] = (d['p_litre'] / ref_pl * 100).round(0).astype('Int64')
    d['idx_pl_prop'] = (d['prop_p_litre'] / ref_pl_new * 100).round(0).astype('Int64')
    d['marge_ds'] = d['pv_ds'] - d['pva']
    d['marge_ds_pct'] = d['marge_ds'] / d['pva'].replace(0, pd.NA)
    d['marge_pdv'] = d['pvc'] - d['pv_ds']
    d['marge_pdv_pct'] = d['marge_pdv'] / d['pv_ds'].replace(0, pd.NA)
    d['hausse'] = d['prop_pvf'] - d['pvf']
    d['hausse_pct'] = d['hausse'] / pvf_safe
    d['pva_2027'] = d['pva'] + d['hausse']
    d['pv_ds_2027'] = d['pv_ds'] + d['hausse']
    d['marge_ds_2027'] = d['pv_ds_2027'] - d['pva_2027']
    d['marge_ds_2027_pct'] = d['marge_ds_2027'] / d['pva_2027'].replace(0, pd.NA)
    d['pvc_2027'] = d['prop_pvf']
    d['marge_pdv_2027'] = d['pvc_2027'] - d['pv_ds_2027']
    d['marge_pdv_2027_pct'] = d['marge_pdv_2027'] / d['pv_ds_2027'].replace(0, pd.NA)
    d['role_simple'] = d['role'].apply(role_simple)
    d['statut'] = d.apply(lambda r: status_from_idx(r['idx_pl'], r['role_simple']), axis=1)
    d['statut_new'] = d.apply(lambda r: status_from_idx(r['idx_pl_prop'], r['role_simple']), axis=1)
    d['recommandation_new'] = d.apply(
        lambda r: recommandation_from_idx(r['idx_pl_prop'], r['role_simple'], r['vol'], ref_pl_new), axis=1
    )
    d['type'] = 'STAR' if cfg['star_brands'] is None else d['marque'].apply(lambda m: 'STAR' if m in cfg['star_brands'] else 'Concurrent')
    return d


@st.cache_data(show_spinner=False)
def _build_catalog_lookup():
    rows = []
    for seg_key, seg_cfg in CATEGORIES.items():
        for item in seg_cfg['data']:
            rows.append({
                'Segment': seg_key,
                'Marque': item['marque'],
                'Format': item['format'],
                'Vol': float(item['vol']),
                'Emb': _detect_emballage(item['format']),
                'PVC': float(item['prop_pvf']),
            })
    return pd.DataFrame(rows)


def _build_brand_patterns():
    patterns = [
        ('BOOST VITALITY', 'BOOST VITALITY'), ('BOOSTER', 'Booster'), ('BOOST', 'BOOST VITALITY'),
        ('WORLD COLA', 'WOCO'), ('WOCO', 'WOCO'), ('COCA COLA', 'COCA'), ('COCA', 'COCA'),
        ('THB FRESH', 'Fresh'), ('FRESH', 'Fresh'), ('CRISTALLINE', 'Cristalline'), ('CRISTAL', 'Cristal'),
        ('RANO VISY', 'RANOVISY'), ('RANOVISY', 'RANOVISY'), ('VISY GASY', 'VISY GASY'),
        ('EAU VIVE', 'Eau vive'), ("NATUR'EAU", 'NATUR EAU'), ('NATUR EAU', 'NATUR EAU'),
        ('QUEENS', 'Queen'), ('QUEEN', 'Queen'), ('BEAUFORT', 'Beaufort'), ('GOLD', 'Gold'),
        ('THB', 'THB'), ('FANTA', 'FANTA'), ('CAPRICE', 'CAPRICE'), ('TONIC', 'TONIC'),
        ('OLYMPIKO', 'OLYMPIKO'), ('RED BULL', 'Red Bull'), ('MONSTER', 'Monster'),
        ('FOSA', 'FOSA'), ('XXL', 'XXL'), ('DYNAMIC', 'DYNAMIC'),
    ]
    return sorted(patterns, key=lambda x: len(_normalize(x[0])), reverse=True)


def _extract_volume_l(article_str):
    match = re.search(r'(\d+(?:[.,]\d+)?)\s*(CL|L)\b', str(article_str).upper())
    if not match:
        return None
    val = float(match.group(1).replace(',', '.'))
    return val / 100.0 if match.group(2) == 'CL' else val


def _find_col_index(headers_lower, candidates, exclude=None):
    exclude = set(exclude or [])
    for kw in candidates:
        for i, h in enumerate(headers_lower):
            if i not in exclude and kw in h:
                return i
    return None


@st.cache_data(show_spinner=False)
def _parse_volume_sku_bytes(file_bytes: bytes, filename: str, sheet_name=None, source_label: str = "STAR"):
    bio = io.BytesIO(file_bytes)
    is_csv = filename.lower().endswith('.csv')
    raw = pd.read_csv(bio, header=None) if is_csv else pd.read_excel(bio, sheet_name=sheet_name, header=None)

    header_row = None
    for idx in range(min(10, len(raw))):
        vals = [str(v).strip().lower() for v in raw.iloc[idx].tolist()]
        # Prise en charge de 'reference' / 'ref' (export concurrents type data - obppc conc.xlsx)
        has_art = any(
            k in v
            for v in vals
            for k in ('articles', 'article', 'reference', 'sku', 'libelle', 'produit', 'format')
        )
        has_vol = any(
            k in v
            for v in vals
            for k in ('vente', 'hl', 'col', 'volume', 'vol', 'total')
        )
        if has_art and has_vol:
            header_row = idx
            break

    if header_row is not None:
        headers = [str(v).strip() for v in raw.iloc[header_row].tolist()]
        headers_l = [h.lower() for h in headers]

        art_idx = _find_col_index(
            headers_l,
            ['articles', 'article', 'reference', 'sku', 'libelle', 'produit', 'format'],
        )
        art_idx = 0 if art_idx is None else art_idx

        # Priorise la colonne de ventes (ex. 'TOTAL VENTES' année 2026 avant colonne 'Total')
        vol_idx = _find_col_index(
            headers_l,
            ['total ventes', 'vente', 'col', 'hl', 'volume', 'vol', 'total'],
            exclude={art_idx},
        )
        vol_idx = (1 if len(headers) > 1 else 0) if vol_idx is None else vol_idx

        yoy_idx = _find_col_index(
            headers_l,
            ['evol vente cols direct vs a-1', 'vs a-1', 'evol', 'yoy'],
            exclude={art_idx, vol_idx},
        )
        pvc_col_idx = _find_col_index(
            headers_l,
            ['pvc', 'prix', 'price', 'tarif'],
            exclude={art_idx, vol_idx, yoy_idx},
        )

        selected_cols = [art_idx, vol_idx]
        col_names = ['Article', 'Volume_col']
        if yoy_idx is not None:
            selected_cols.append(yoy_idx)
            col_names.append('YoY_raw')
        if pvc_col_idx is not None:
            selected_cols.append(pvc_col_idx)
            col_names.append('PVC_file')

        df_sku = raw.iloc[header_row + 1:, selected_cols].copy()
        df_sku.columns = col_names
        df_sku['Article'] = df_sku['Article'].astype(str).str.strip()
        df_sku['Volume_col'] = pd.to_numeric(df_sku['Volume_col'], errors='coerce')
        df_sku = df_sku.dropna(subset=['Volume_col'])
        df_sku['YoY_pct_file'] = _parse_yoy_series(df_sku['YoY_raw']) if (source_label == 'STAR' and 'YoY_raw' in df_sku.columns) else np.nan

        art_norm = df_sku['Article'].apply(_normalize)
        mask_noise = (
            (df_sku['Article'] == '')
            | art_norm.isin({'NAN', 'TOTAL', 'TOTALGENERAL'})
            | art_norm.str.startswith('FILTRESAPPLIQUES')
        )
        df_sku = df_sku[~mask_noise].reset_index(drop=True)

        catalog = _build_catalog_lookup()
        brand_patterns = _build_brand_patterns()
        segments, marques, pvcs = [], [], []
        for idx_r, art in enumerate(df_sku['Article']):
            norm_art = _normalize(art)
            vol_l = _extract_volume_l(art)
            emb_art = _detect_emballage(art)
            matched_brand = next((canonical for pat, canonical in brand_patterns if _normalize(pat) in norm_art), None)
            matched_seg, matched_pvc = 'AUTRE', None
            if matched_brand is not None:
                sub_cat = catalog[catalog['Marque'] == matched_brand]
                if not sub_cat.empty:
                    matched_seg = sub_cat.iloc[0]['Segment']
                    if vol_l is not None:
                        vol_matches = sub_cat[(sub_cat['Vol'] - vol_l).abs() < 0.03]
                        if not vol_matches.empty:
                            if emb_art is not None:
                                emb_matches = vol_matches[vol_matches['Emb'] == emb_art]
                                if not emb_matches.empty:
                                    matched_pvc = float(emb_matches.iloc[0]['PVC'])
                            if matched_pvc is None:
                                matched_pvc = float(vol_matches.iloc[0]['PVC'])
            else:
                matched_brand = 'Autre'
            if matched_pvc is None and 'PVC_file' in df_sku.columns:
                p_file = pd.to_numeric(df_sku.iloc[idx_r]['PVC_file'], errors='coerce')
                if pd.notna(p_file) and p_file > 0:
                    matched_pvc = float(p_file)
            segments.append(matched_seg)
            marques.append(matched_brand)
            pvcs.append(matched_pvc)

        df_sku['Segment'] = segments
        df_sku['Marque'] = marques
        df_sku['PVC'] = pvcs
        df_sku['Valeur_CA'] = df_sku['PVC'] * df_sku['Volume_col']
        df_sku['Source'] = source_label
        return df_sku, True

    bio.seek(0)
    df_fallback = pd.read_csv(bio) if is_csv else pd.read_excel(bio, sheet_name=sheet_name)
    return df_fallback, False


def _prepare_uploaded_volume_df(uploaded_file, source_label: str, key_prefix: str):
    """Charge et normalise un fichier Excel/CSV (STAR ou Concurrent) en retournant (df_matched, df_unmatched)."""
    if uploaded_file is None:
        return pd.DataFrame(), pd.DataFrame()

    file_bytes = uploaded_file.getvalue()
    sheet_choice = None
    if not uploaded_file.name.lower().endswith(".csv"):
        xls_vol = pd.ExcelFile(io.BytesIO(file_bytes))
        if len(xls_vol.sheet_names) == 1:
            sheet_choice = xls_vol.sheet_names[0]
        else:
            sheet_choice = st.selectbox(
                f"Feuille Excel ({source_label})",
                xls_vol.sheet_names,
                key=f"{key_prefix}_sheet_select",
            )

    df_parsed, is_auto = _parse_volume_sku_bytes(
        file_bytes, uploaded_file.name, sheet_name=sheet_choice, source_label=source_label
    )

    if is_auto:
        df_matched = df_parsed.dropna(subset=["PVC", "Volume_col"]).copy()
        df_unmatched = df_parsed[df_parsed["PVC"].isna() & df_parsed["Volume_col"].notna()].copy()
        df_matched["Valeur_CA"] = df_matched["PVC"] * df_matched["Volume_col"]
        return df_matched, df_unmatched

    # Fallback manuel si les entêtes ne sont pas reconnus automatiquement
    st.warning(f"Format non reconnu automatiquement pour **{source_label}**. Sélectionnez les colonnes :")
    cols = list(df_parsed.columns)
    c1, c2, c3, c4, c5 = st.columns(5)
    col_seg = c1.selectbox("Segment", cols, index=0, key=f"{key_prefix}_map_seg")
    col_marque = c2.selectbox("Marque", cols, index=0, key=f"{key_prefix}_map_marque")
    col_pvc = c3.selectbox("PVC", cols, index=0, key=f"{key_prefix}_map_pvc")
    col_vol = c4.selectbox("Volume", cols, index=0, key=f"{key_prefix}_map_vol")
    col_yoy = c5.selectbox("Evol vente cols direct vs A-1", ["(Aucune)"] + cols, index=0, key=f"{key_prefix}_map_yoy")
    df_manual = pd.DataFrame({
        "Segment": df_parsed[col_seg].astype(str).str.strip(),
        "Marque": df_parsed[col_marque].astype(str).str.strip(),
        "Article": df_parsed[col_marque].astype(str).str.strip(),
        "PVC": pd.to_numeric(df_parsed[col_pvc], errors="coerce"),
        "Volume_col": pd.to_numeric(df_parsed[col_vol], errors="coerce"),
        "YoY_pct_file": _parse_yoy_series(df_parsed[col_yoy]) if (source_label == "STAR" and col_yoy != "(Aucune)") else np.nan,
        "Source": source_label,
    })
    df_matched = df_manual.dropna(subset=["PVC", "Volume_col"]).copy()
    df_unmatched = df_manual[df_manual["PVC"].isna() & df_manual["Volume_col"].notna()].copy()
    df_matched["Valeur_CA"] = df_matched["PVC"] * df_matched["Volume_col"]
    return df_matched, df_unmatched


if 'pap_max_data' not in st.session_state:
    st.session_state.pap_max_data = {}
if 'commentaires' not in st.session_state:
    st.session_state.commentaires = {}
if 'role_overrides' not in st.session_state:
    st.session_state.role_overrides = {}
if 'channel_overrides' not in st.session_state:
    st.session_state.channel_overrides = {}
if 'pos_overrides' not in st.session_state:
    st.session_state.pos_overrides = {}
if 'occ_overrides' not in st.session_state:
    st.session_state.occ_overrides = {}

# =============================================================================
# SIDEBAR
# =============================================================================
with st.sidebar:
    st.markdown("### Simulateur OBPPC")
    st.caption("Occasion · Brand · Package · Price · Channel")
    st.markdown("---")
    cat_key = st.selectbox("Catégorie", options=list(CATEGORIES.keys()), format_func=lambda k: CATEGORIES[k]['label'])
    cfg = dict(CATEGORIES[cat_key])
    df_raw = pd.DataFrame(cfg['data'])
    df_raw['role'] = df_raw.apply(
        lambda r: st.session_state.role_overrides.get((r['marque'], r['format']), r['role']), axis=1
    )

    # Sélection dynamique du SKU de référence (Index 100)
    ref_options = [f"{r['marque']} — {r['format']}" for _, r in df_raw.iterrows()]
    ref_lookup = {f"{r['marque']} — {r['format']}": (r['marque'], r['format']) for _, r in df_raw.iterrows()}
    default_ref_opt = f"{cfg['ref_marque']} — {cfg['ref_format']}"
    default_ref_idx = ref_options.index(default_ref_opt) if default_ref_opt in ref_options else 0
    selected_ref_opt = st.selectbox(
        "SKU de référence (Index 100)",
        options=ref_options,
        index=default_ref_idx,
        key=f"ref_sku_select_{cat_key}",
        help="Tous les Index P/L (OLD & NEW) et les recommandations sont recalculés par rapport à ce SKU.",
    )
    sel_ref_marque, sel_ref_format = ref_lookup[selected_ref_opt]
    cfg['ref_marque'] = sel_ref_marque
    cfg['ref_format'] = sel_ref_format
    cfg['ref_label_pvf'] = sel_ref_format
    cfg['ref_label_pl'] = sel_ref_format

    marques = st.multiselect("Marques", options=sorted(df_raw['marque'].unique()), default=sorted(df_raw['marque'].unique()))
    roles = st.multiselect("Rôles OBPPC", options=list(df_raw['role'].unique()), default=list(df_raw['role'].unique()))
    st.markdown("---")
    if st.button("Réinitialiser", width="stretch"):
        for k in list(st.session_state.keys()):
            if k.startswith(('prop_editor', 'pap_editor', 'comment_editor', 'prix_index_editor', 'ref_sku_select_', 'channel_info_editor')) or k in (
                'commentaires', 'pap_max_data', 'role_overrides', 'channel_overrides', 'pos_overrides', 'occ_overrides', 'ca_cumul_dir_select_v2', 'sku_price_search',
                'vol_filter_source', 'show_conc_curve',
            ):
                del st.session_state[k]
        st.rerun()
    st.markdown("---")
    st.markdown("##### Cibles index P/L")
    for r, target in ROLE_TARGET.items():
        ck = [k for k in ROLE_COLORS if k.startswith(r)]
        color = ROLE_COLORS[ck[0]] if ck else '#64748b'
        st.markdown(f"<div style='font-size:0.72rem; color:#E6F2EC; margin-bottom:3px;'><span class='role-dot' style='background:{color};'></span><b>{r}</b> — {target}</div>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(
        f"<div style='font-size:0.68rem; color:#9CB4AA; line-height:1.6;'>"
        f"<b style='color:#5EEAD4;'>Références d'index</b><br>"
        f"• Index <b>OLD & NEW PVC</b> : {cfg['ref_label_pvf']}<br>"
        f"• Index <b>P/L (OLD & NEW)</b> : {cfg['ref_label_pl']}"
        f"</div>",
        unsafe_allow_html=True,
    )

# =============================================================================
# HEADER & FILTRAGE
# =============================================================================
st.markdown(
    f"""
    <div class="sop-hero">
        <div class="sop-hero-content">
            <div class="sop-eyebrow">● OBPPC BY PERF_CO ●</div>
            <h1 class="sop-hero-title">SIMULATEUR OBPPC</h1>
            <p class="sop-hero-sub">Occasion–Brand–Pack–Price–Channel · OLD PVC → NEW PVC</p>
        </div>
        {star_logo_img_html("star-hero-logo")}
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(f"Catégorie active : **{cfg['label']}** · Index OLD & NEW PVC → {cfg['ref_label_pvf']} · Index P/L → {cfg['ref_label_pl']}")

df = df_raw[df_raw['marque'].isin(marques) & df_raw['role'].isin(roles)].reset_index(drop=True)
if df.empty:
    st.warning("Aucune référence à afficher avec ces filtres.")
    st.stop()

# =============================================================================
# SECTION PAP
# =============================================================================
st.markdown("### PAP — Prix d'Achat Produit")
st.markdown(
    '<div class="pap-info">'
    '<b style="color:#5EEAD4;">💡 Logique PAP</b><br>'
    '• <b>PAP min</b> = <b>NEW PVC</b> (01/12/2026)<br>'
    '• <b>PAP max</b> = colonne <code>Prix de vente</code> du fichier <b>CR PANEL</b> (feuille <code>Saisie</code>), agrégée par SKU.'
    '</div>',
    unsafe_allow_html=True,
)

MAPPING_MARQUE = {
    'WOCO': 'WORLD COLA', 'COCA': 'COCA COLA', 'FANTA': 'FANTA', 'CAPRICE': 'CAPRICE',
    'TONIC': 'TONIC', 'CRISTAL': 'CRISTAL', 'CRISTALLINE': 'CRISTALLINE', 'EAU VIVE': 'EAU VIVE',
    'RANOVISY': 'RANO VISY', 'VISY GASY': 'VISY GASY', 'OLYMPIKO': 'OLYMPIKO', 'NATUR EAU': "NATUR'EAU",
    'BEAUFORT': 'BEAUFORT', 'GOLD': 'GOLD', 'THB': 'THB', 'QUEEN': 'QUEENS', 'FRESH': 'FRESH',
    'XXL': 'XXL', 'FOSA': 'FOSA', 'BOOST VITALITY': 'BOOST', 'DYNAMIC': 'DYNAMIC',
    'RED BULL': 'RED BULL', 'MONSTER': 'MONSTER',
}

pap_tab1, pap_tab2 = st.tabs(["📥 Importer CR PANEL (Excel)", "✏️ Saisie manuelle"])
with pap_tab1:
    uploaded = st.file_uploader("Charger le fichier CR PANEL (Excel)", type=['xlsx', 'xls'])
    if uploaded is not None:
        try:
            df_cr = pd.read_excel(uploaded, sheet_name='Saisie')
            required_cols = ['Nom Produit', 'Format (en cl)', 'Emballage', 'Prix de vente']
            missing = [c for c in required_cols if c not in df_cr.columns]
            if missing:
                st.error(f"Colonnes manquantes dans la feuille 'Saisie' : {missing}")
            else:
                df_cr = df_cr[required_cols].copy()
                df_cr.columns = ['nom_produit', 'format_cl', 'emballage', 'prix_vente']
                df_cr['nom_produit'] = df_cr['nom_produit'].astype(str).str.upper().str.strip()
                df_cr['emballage'] = df_cr['emballage'].astype(str).str.upper().str.strip()
                df_cr['format_cl'] = pd.to_numeric(df_cr['format_cl'], errors='coerce')
                df_cr['prix_vente'] = pd.to_numeric(df_cr['prix_vente'], errors='coerce')
                df_cr = df_cr.dropna(subset=['format_cl', 'prix_vente'])
                df_cr['nom_norm'] = df_cr['nom_produit'].apply(_normalize)
                pap_max_dict, non_trouves = {}, []
                for _, row in df.iterrows():
                    marque_obppc = str(row['marque']).upper().strip()
                    format_obppc = row['format']
                    vol_cl = round(float(row['vol']) * 100)
                    emb_obppc = _detect_emballage(format_obppc)
                    nom_cr_norm = _normalize(MAPPING_MARQUE.get(marque_obppc, marque_obppc))
                    mask = df_cr['nom_norm'].str.contains(re.escape(nom_cr_norm), case=False, na=False) & (df_cr['format_cl'] == vol_cl)
                    if emb_obppc:
                        mask &= (df_cr['emballage'] == emb_obppc)
                    match = df_cr[mask]
                    if not match.empty:
                        pap_max_dict[(row['marque'], format_obppc)] = float(match['prix_vente'].max())
                    else:
                        non_trouves.append(f"{row['marque']} | {format_obppc}")
                st.session_state.pap_max_data = pap_max_dict
                st.success(f"✅ {len(pap_max_dict)} PAP max trouvés dans le CR PANEL.") if pap_max_dict else st.warning("Aucun PAP max trouvé.")
                if non_trouves:
                    with st.expander(f"⚠️ {len(non_trouves)} SKU sans correspondance"):
                        for s in non_trouves:
                            st.text(s)
        except Exception as e:
            st.error(f"Erreur de lecture du fichier Excel : {e}")

with pap_tab2:
    role_options = list(ROLE_COLORS.keys())
    pap_edit_df = pd.DataFrame([{
        'marque': row['marque'], 'format': row['format'], 'role': row['role'],
        'pvc': row['prop_pvf'],
        'pap_min': row['prop_pvf'],
        'pap_max': int(st.session_state.pap_max_data.get((row['marque'], row['format']), 0) or 0),
    } for _, row in df.iterrows()])
    pap_edited = st.data_editor(
        pap_edit_df,
        column_config={
            'marque': st.column_config.TextColumn("Marque", disabled=True, width=100),
            'format': st.column_config.TextColumn("Format", disabled=True, width=220),
            'role': st.column_config.SelectboxColumn("Rôle", options=role_options, required=True, width=210),
            'pvc': st.column_config.NumberColumn("NEW PVC", disabled=True, format="%d", width=100),
            'pap_min': st.column_config.NumberColumn("PAP min (=NEW PVC)", disabled=True, format="%d", width=130),
            'pap_max': st.column_config.NumberColumn("PAP max (Ar)", min_value=0, step=50, format="%d", width=130),
        },
        hide_index=True, width="stretch", num_rows="fixed",
        height=min(400, 80 + 36 * len(pap_edit_df)), key=f"pap_editor_{cat_key}",
    )
    _role_changed = False
    for _, r in pap_edited.iterrows():
        _sku_key = (r['marque'], r['format'])
        st.session_state.pap_max_data[_sku_key] = float(r['pap_max'])
        _prev_role = st.session_state.role_overrides.get(_sku_key, df.loc[(df['marque'] == r['marque']) & (df['format'] == r['format']), 'role'].iloc[0])
        if r['role'] != _prev_role:
            st.session_state.role_overrides[_sku_key] = r['role']
            _role_changed = True
    if _role_changed:
        st.rerun()

# =============================================================================
# ÉDITEUR PRIX & CALCUL
# =============================================================================
with st.expander("✏️ Éditer les prix", expanded=False):
    editable = df[['marque', 'format', 'pvf', 'prop_pvf', 'pva', 'pv_ds', 'pvc']].copy()
    edited = st.data_editor(
        editable,
        column_config={
            'marque': st.column_config.TextColumn("Marque", disabled=True, width=100),
            'format': st.column_config.TextColumn("Format", disabled=True, width=220),
            'pvf': st.column_config.NumberColumn("OLD PVC", disabled=True, format="%d", width=110),
            'prop_pvf': st.column_config.NumberColumn("NEW PVC", min_value=0, step=100, format="%d", width=110),
            'pva': st.column_config.NumberColumn("PVA HT", min_value=0, step=10, format="%d", width=90),
            'pv_ds': st.column_config.NumberColumn("PV DS HT", min_value=0, step=10, format="%d", width=90),
            'pvc': st.column_config.NumberColumn("PVC (=NEW)", disabled=True, format="%d", width=95),
        },
        hide_index=True, width="stretch", num_rows="fixed",
        height=min(500, 80 + 36 * len(editable)), key=f"prop_editor_{cat_key}",
    )
    for col in ['role', 'vol', 'commentaire']:
        edited[col] = df[col].reset_index(drop=True).values
    edited['role'] = edited.apply(
        lambda r: st.session_state.role_overrides.get((r['marque'], r['format']), r['role']), axis=1
    )

d = compute(edited, cfg, df_ref_source=df_raw)
d['pap_min'] = d['pvc']
d['pap_max'] = d.apply(lambda r: st.session_state.pap_max_data.get((r['marque'], r['format']), 0), axis=1)
d['marge_pdv_pap_max'] = d['pap_max'] - d['pvc']
d['marge_pdv_pap_max_pct'] = d['marge_pdv_pap_max'] / d['pvc'].replace(0, pd.NA)
d['commentaire'] = d.apply(lambda r: st.session_state.commentaires.get((r['marque'], r['format']), r.get('commentaire', '')), axis=1)
# Tri automatique par prix au litre NEW PVC (P/L) du plus élevé au moins élevé
d = d.sort_values(by=['prop_p_litre', 'marque', 'format'], ascending=[False, True, True], na_position='last').reset_index(drop=True)

# =============================================================================
# KPI & VUE D'ENSEMBLE (OLD PVC & NEW PVC REGROUPÉS + INDEX P/L NEW PVC)
# =============================================================================
n_ok_old = int((d['statut'] == 'OK').sum())
n_ok_new = int((d['statut_new'] == 'OK').sum())
n_total = len(d)
taux_new = n_ok_new / n_total * 100 if n_total else 0
n_pap = int((d['pap_max'] > 0).sum())
hausse_moy_txt = safe_signed_pct(d['hausse_pct'])

if cfg['has_competitors']:
    n_star = int((d['type'] == 'STAR').sum())
    n_comp = int((d['type'] == 'Concurrent').sum())
    kpi_html = f"""
    <div class="kpi-band">
        <div class="kpi-tile"><div class="lab">SKU STAR</div><div class="val">{n_star}</div></div>
        <div class="kpi-tile"><div class="lab">SKU Concurrents</div><div class="val">{n_comp}</div></div>
        <div class="kpi-tile"><div class="lab">Conformes NEW PVC</div><div class="val" style="color:{'#34D399' if taux_new>=70 else '#d29922' if taux_new>=40 else '#F87171'};">{n_ok_new}/{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Hausse moyenne</div><div class="val">{hausse_moy_txt}</div></div>
        <div class="kpi-tile"><div class="lab">PAP renseignés</div><div class="val">{n_pap}/{n_total}</div></div>
    </div>
    """
else:
    kpi_html = f"""
    <div class="kpi-band">
        <div class="kpi-tile"><div class="lab">Références</div><div class="val">{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Conformes OLD / NEW</div><div class="val" style="color:{'#34D399' if taux_new>=70 else '#d29922' if taux_new>=40 else '#F87171'};">{n_ok_old} → {n_ok_new}/{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Hausse moyenne</div><div class="val">{hausse_moy_txt}</div></div>
        <div class="kpi-tile"><div class="lab">Marge DS moy.</div><div class="val">{safe_mean_pct(d['marge_ds_pct'])}</div></div>
        <div class="kpi-tile"><div class="lab">PAP renseignés</div><div class="val">{n_pap}/{n_total}</div></div>
    </div>
    """
st.markdown(kpi_html, unsafe_allow_html=True)

st.markdown("### Vue d'ensemble")
html = [
    '<div class="obppc-wrap"><table class="obppc"><thead>',
    '<tr>',
    '<th class="left" rowspan="2">Marque</th>',
    '<th class="left" rowspan="2">Rôle</th>',
    '<th class="left" rowspan="2">Format</th>',
    '<th rowspan="2">Vol (L)</th>',
    '<th class="group-2026" colspan="3">OLD PVC</th>',
    '<th class="group-2027" colspan="3">NEW PVC</th>',
    '<th rowspan="2">Hausse</th>',
    '<th class="left" rowspan="2">Recommandation (NEW PVC)</th>',
    '<th rowspan="2">PAP min</th>',
    '<th rowspan="2">PAP max</th>',
    '<th rowspan="2">Marge PDV/PAP max</th>',
    '</tr>',
    '<tr>',
    '<th>Prix</th><th>P/L</th><th>Index P/L</th>',
    '<th>Prix</th><th>P/L</th><th>Index P/L</th>',
    '</tr>',
    '</thead><tbody>',
]
for _, row in d.iterrows():
    color = ROLE_COLORS.get(row['role'], '#64748b')
    statut_old_cls = 'ok' if row['statut'] == 'OK' else 'ko'
    statut_new_cls = 'ok' if row['statut_new'] == 'OK' else 'ko'
    hp_val = row['hausse_pct']
    if pd.notna(hp_val):
        hp = float(hp_val) * 100
        hausse_color = '#34D399' if hp > 0 else '#9CB4AA' if hp == 0 else '#F87171'
        hausse_txt = f"{fmt(row['hausse'])} ({hp:+.1f}%)"
    else:
        hausse_color, hausse_txt = '#9CB4AA', '—'
    pap_max_txt = fmt(row['pap_max']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
    marge_pap = safe_pct(row['marge_pdv_pap_max_pct']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
    is_ref_row = (row["marque"] == cfg.get("ref_marque") and row["format"] == cfg.get("ref_format"))
    tr_open = '<tr class="ref-row">' if is_ref_row else '<tr>'
    ref_finger = '<span class="ref-finger" title="SKU de référence (Index 100)">👉</span>' if is_ref_row else ''
    ref_badge = '<span class="ref-badge">RÉF</span>' if is_ref_row else ''
    html.append(
        f'{tr_open}'
        f'<td class="left bold nowrap">{ref_finger}{brand_name_html(row["marque"], cfg["star_brands"])}{ref_badge}</td>'
        f'<td class="left nowrap"><span class="role-dot" style="background:{color};"></span>{row["role"]}</td>'
        f'<td class="left nowrap">{row["format"]}</td>'
        f'<td class="center nowrap">{row["vol"]:.2f}</td>'
        f'<td class="bold nowrap">{fmt(row["pvf"])}</td>'
        f'<td class="nowrap">{fmt(row["p_litre"])}</td>'
        f'<td class="{statut_old_cls} nowrap">{fmt(row["idx_pl"])} ●</td>'
        f'<td class="bold nowrap">{fmt(row["prop_pvf"])}</td>'
        f'<td class="nowrap">{fmt(row["prop_p_litre"])}</td>'
        f'<td class="{statut_new_cls} nowrap">{fmt(row["idx_pl_prop"])} ●</td>'
        f'<td class="nowrap" style="color:{hausse_color};">{hausse_txt}</td>'
        f'<td class="left nowrap" style="color:{"#34D399" if row["recommandation_new"] == "Conforme" else "#FBBF24" if row["recommandation_new"] != "—" else "#9CB4AA"};font-size:0.78rem;">{"✓ Conforme" if row["recommandation_new"] == "Conforme" else row["recommandation_new"]}</td>'
        f'<td class="nowrap">{fmt(row["pap_min"])}</td>'
        f'<td class="nowrap">{pap_max_txt}</td>'
        f'<td class="muted nowrap">{marge_pap}</td>'
        '</tr>'
    )
html.append('</tbody></table></div>')
st.markdown(''.join(html), unsafe_allow_html=True)

# =============================================================================
# DÉTAILS EN ONGLETS
# =============================================================================
st.markdown("### Détails par SKU")
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Prix & Index", "Marges OLD PVC", "Marges NEW PVC", "📊 Tarifs OLD / NEW PVC", "📈 Graphe Volume / Prix", "📋 Infos SKU",
])

with tab1:
    html = [
        '<div class="obppc-wrap"><table class="obppc"><thead>',
        '<tr><th class="left" rowspan="2">Marque</th><th class="left" rowspan="2">Format</th>',
        '<th class="group-2026" colspan="4">OLD PVC</th><th class="group-2027" colspan="4">NEW PVC</th>',
        '<th class="group-comment" rowspan="2">Commentaire</th></tr>',
        '<tr><th>OLD PVC</th><th>P/L</th><th>Idx PVC</th><th>Idx P/L</th>',
        '<th>NEW PVC</th><th>P/L</th><th>Idx P/L</th><th>Hausse</th></tr></thead><tbody>',
    ]
    for _, row in d.iterrows():
        statut_old_cls = 'ok' if row['statut'] == 'OK' else 'ko'
        statut_new_cls = 'ok' if row['statut_new'] == 'OK' else 'ko'
        hp_txt = safe_pct(row['hausse_pct'], 1)
        if pd.notna(row['hausse_pct']) and float(row['hausse_pct']) > 0:
            hp_txt = f"+{hp_txt}"
        is_ref_row = (row["marque"] == cfg.get("ref_marque") and row["format"] == cfg.get("ref_format"))
        tr_open = '<tr class="ref-row">' if is_ref_row else '<tr>'
        ref_finger = '<span class="ref-finger" title="SKU de référence (Index 100)">👉</span>' if is_ref_row else ''
        ref_badge = '<span class="ref-badge">RÉF</span>' if is_ref_row else ''
        html.append(
            f'{tr_open}'
            f'<td class="left bold nowrap">{ref_finger}{brand_name_html(row["marque"], cfg["star_brands"])}{ref_badge}</td>'
            f'<td class="left nowrap">{row["format"]}</td><td>{fmt(row["pvf"])}</td><td>{fmt(row["p_litre"])}</td>'
            f'<td class="muted">{fmt(row["idx_pvf"])}</td><td class="{statut_old_cls}">{fmt(row["idx_pl"])}</td>'
            f'<td>{fmt(row["prop_pvf"])}</td><td>{fmt(row["prop_p_litre"])}</td>'
            f'<td class="{statut_new_cls}">{fmt(row["idx_pl_prop"])}</td><td>{hp_txt}</td>'
            f'<td class="left muted">{row["commentaire"]}</td></tr>'
        )
    html.append('</tbody></table></div>')
    st.markdown(''.join(html), unsafe_allow_html=True)

    comment_df = pd.DataFrame([{
        'Marque': row['marque'], 'Format': row['format'],
        'Commentaire': st.session_state.commentaires.get((row['marque'], row['format']), row.get('commentaire', '')),
    } for _, row in d.iterrows()])
    edited_comments = st.data_editor(
        comment_df,
        column_config={
            'Marque': st.column_config.TextColumn("Marque", disabled=True, width=120),
            'Format': st.column_config.TextColumn("Format", disabled=True, width=280),
            'Commentaire': st.column_config.TextColumn("Commentaire", width=650),
        },
        hide_index=True, width="stretch", num_rows="fixed",
        height=min(500, 80 + 36 * len(comment_df)), key=f"comment_editor_{cat_key}",
    )
    for _, r in edited_comments.iterrows():
        st.session_state.commentaires[(r['Marque'], r['Format'])] = r['Commentaire']

with tab2:
    html = ['<div class="obppc-wrap"><table class="obppc"><thead><tr><th class="left">Marque</th><th class="left">Format</th><th>PVA</th><th>PV DS</th><th>Marge DS</th><th>Taux DS</th><th>PVC (OLD)</th><th>PAP min</th><th>PAP max</th><th>Marge PDV/PAP max</th></tr></thead><tbody>']
    for _, row in d.iterrows():
        pap_max_txt = fmt(row['pap_max']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
        marge_pap = safe_pct(row['marge_pdv_pap_max_pct']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
        is_ref_row = (row["marque"] == cfg.get("ref_marque") and row["format"] == cfg.get("ref_format"))
        tr_open = '<tr class="ref-row">' if is_ref_row else '<tr>'
        ref_finger = '<span class="ref-finger" title="SKU de référence (Index 100)">👉</span>' if is_ref_row else ''
        ref_badge = '<span class="ref-badge">RÉF</span>' if is_ref_row else ''
        html.append(f'{tr_open}<td class="left bold">{ref_finger}{brand_name_html(row["marque"], cfg["star_brands"])}{ref_badge}</td><td class="left">{row["format"]}</td><td>{fmt(row["pva"])}</td><td>{fmt(row["pv_ds"])}</td><td>{fmt(row["marge_ds"])}</td><td class="muted">{safe_pct(row["marge_ds_pct"])}</td><td>{fmt(row["pvf"])}</td><td>{fmt(row["pap_min"])}</td><td>{pap_max_txt}</td><td class="muted">{marge_pap}</td></tr>')
    html.append('</tbody></table></div>')
    st.markdown(''.join(html), unsafe_allow_html=True)

with tab3:
    html = ['<div class="obppc-wrap"><table class="obppc"><thead><tr><th class="left">Marque</th><th class="left">Format</th><th>PVA NEW</th><th>DS NEW</th><th>Marge NEW</th><th>Taux DS</th><th>NEW PVC</th><th>Marge PDV NEW</th><th>Taux PDV NEW</th></tr></thead><tbody>']
    for _, row in d.iterrows():
        is_ref_row = (row["marque"] == cfg.get("ref_marque") and row["format"] == cfg.get("ref_format"))
        tr_open = '<tr class="ref-row">' if is_ref_row else '<tr>'
        ref_finger = '<span class="ref-finger" title="SKU de référence (Index 100)">👉</span>' if is_ref_row else ''
        ref_badge = '<span class="ref-badge">RÉF</span>' if is_ref_row else ''
        html.append(f'{tr_open}<td class="left bold">{ref_finger}{brand_name_html(row["marque"], cfg["star_brands"])}{ref_badge}</td><td class="left">{row["format"]}</td><td>{fmt(row["pva_2027"])}</td><td>{fmt(row["pv_ds_2027"])}</td><td>{fmt(row["marge_ds_2027"])}</td><td class="muted">{safe_pct(row["marge_ds_2027_pct"])}</td><td>{fmt(row["pvc_2027"])}</td><td>{fmt(row["marge_pdv_2027"])}</td><td class="muted">{safe_pct(row["marge_pdv_2027_pct"])}</td></tr>')
    html.append('</tbody></table></div>')
    st.markdown(''.join(html), unsafe_allow_html=True)

with tab4:
    _pos_rank_map = {'premium': 0, 'mainstream': 1, 'access': 2}
    _brand_pos_rank = {}
    for _rec in DATA_SKU_INFO:
        _b_name = _rec['marque']
        _p_val = str(st.session_state.pos_overrides.get(_rec['sku'], _rec.get('positionnement', ''))).lower().strip()
        _rk = _pos_rank_map.get(_p_val, 1)
        if _b_name not in _brand_pos_rank or _rk < _brand_pos_rank[_b_name]:
            _brand_pos_rank[_b_name] = _rk
    brands_in_cat = sorted(
        df['marque'].unique(),
        key=lambda b: (_brand_pos_rank.get(b, 1), b),
    )
    def _emb_of(fmt_str):
        f = str(fmt_str).upper()
        if 'FUT' in f: return 'FUT'
        if 'CAN' in f: return 'CAN'
        if 'VC' in f: return 'VC'
        if 'PET' in f: return 'PET'
        if 'VER' in f or 'VERRE' in f: return 'VER'
        return '?'
    col_pairs = sorted({(round(float(r['vol']), 2), _emb_of(r['format'])) for _, r in df.iterrows()}, key=lambda x: (-x[0], x[1]))
    html = ['<div class="obppc-wrap"><table class="tarif-table"><thead><tr><th class="corner">en Ariary</th>']
    for vol, emb in col_pairs:
        label = f"{int(vol)}L" if vol >= 1 else f"{int(round(vol * 100))}cl"
        html.append(f'<th>{label}<br><span class="sub">{emb}</span></th>')
    html.append('</tr></thead><tbody>')
    for brand in brands_in_cat:
        html.append('<tr>')
        logo_html = brand_logo_html(brand)
        name_color = '#5EEAD4' if (cfg['star_brands'] is not None and brand in cfg['star_brands']) else '#FFFFFF'
        html.append(f'<td class="brand-cell">{logo_html}<span style="color:{name_color}; font-weight:700;">{brand}</span></td>')
        for vol, emb in col_pairs:
            match = df[(df['marque'] == brand) & (df['vol'].round(2) == vol) & (df['format'].apply(_emb_of) == emb)]
            if match.empty:
                cell = '<span class="empty">—</span>'
            else:
                m_row = match.iloc[0]
                pvf, prop_pvf = int(m_row['pvf']), int(m_row['prop_pvf'])
                pvf_txt, prop_txt = f"{pvf:,}".replace(',', ' '), f"{prop_pvf:,}".replace(',', ' ')
                price_inner = (
                    f'<div class="same-price">{pvf_txt}</div>'
                    if pvf == prop_pvf
                    else f'<div class="old-price">{pvf_txt}</div><div class="new-price">{prop_txt}</div>'
                )
                img_tag = _tarif_sku_img_html(brand, str(m_row['format']), float(m_row['vol']), emb)
                cell = (
                    f'<div class="tarif-cell-wrap">{img_tag}<div class="tarif-price-stack">{price_inner}</div></div>'
                    if img_tag
                    else price_inner
                )
            html.append(f'<td class="price-cell">{cell}</td>')
        html.append('</tr>')
    html.append('</tbody></table></div>')
    st.markdown(''.join(html), unsafe_allow_html=True)

with tab5:
    st.markdown("##### 📈 Cumul STAR & Concurrents — Graphe en escalier Volume (col) & Valeur CA (Ar)")
    st.caption(
        "Chargez vos volumes **STAR** et/ou **Concurrents** (les prix PVC du catalogue OBPPC sont conservés). "
        "Moyenne par même prix (PVC) de **Evol vente cols direct vs A-1** · Intersection Volume / CA mise en évidence · Sens cumul CA par défaut : **Droite → Gauche**"
    )

    up_col1, up_col2 = st.columns(2)
    with up_col1:
        vol_file = st.file_uploader(
            "Charger le fichier Volume / SKU — STAR",
            type=["xlsx", "xls", "csv"],
            key="vol_sku_uploader",
        )
    with up_col2:
        conc_file = st.file_uploader(
            "Charger le fichier Volume Concurrents (Excel / CSV)",
            type=["xlsx", "xls", "csv"],
            key="vol_conc_uploader",
        )

    df_star_m, df_star_u = _prepare_uploaded_volume_df(vol_file, "STAR", "vol_star")
    df_conc_m, df_conc_u = _prepare_uploaded_volume_df(conc_file, "Concurrent", "vol_conc")

    # Résumé du matching concurrents (transparence sur les SKU sans prix dans le catalogue)
    if conc_file is not None:
        tot_conc_vol = df_conc_m["Volume_col"].sum() + df_conc_u["Volume_col"].sum()
        part_matched = (df_conc_m["Volume_col"].sum() / tot_conc_vol * 100.0) if tot_conc_vol > 0 else 0.0
        if not df_conc_m.empty:
            st.success(
                f"✅ **Concurrents chargés** : {len(df_conc_m)} SKU rattachés à un prix OBPPC "
                f"({fmt(df_conc_m['Volume_col'].sum())} col, **{part_matched:.1f}%** du volume concurrent)."
            )
        else:
            st.warning("Aucun SKU concurrent n'a pu être rattaché à un prix du catalogue OBPPC.")

        if not df_conc_u.empty:
            with st.expander(
                f"⚠️ {len(df_conc_u)} SKU concurrents sans prix OBPPC associé "
                f"({fmt(df_conc_u['Volume_col'].sum())} col — non tracés)",
                expanded=False,
            ):
                st.dataframe(
                    df_conc_u[["Article", "Marque", "Segment", "Volume_col"]]
                    .sort_values("Volume_col", ascending=False)
                    .rename(columns={"Article": "Référence", "Volume_col": "Volume"}),
                    width="stretch",
                    hide_index=True,
                )

    if vol_file is not None and not df_star_u.empty:
        with st.expander(
            f"⚠️ {len(df_star_u)} SKU STAR sans prix OBPPC associé "
            f"({fmt(df_star_u['Volume_col'].sum())} col — non tracés)",
            expanded=False,
        ):
            st.dataframe(
                df_star_u[["Article", "Marque", "Segment", "Volume_col"]]
                .sort_values("Volume_col", ascending=False)
                .rename(columns={"Article": "Référence", "Volume_col": "Volume"}),
                width="stretch",
                hide_index=True,
            )

    frames_to_concat = [x for x in (df_star_m, df_conc_m) if not x.empty]
    df_v = pd.concat(frames_to_concat, ignore_index=True) if frames_to_concat else pd.DataFrame()

    if not df_v.empty:
        avail_sources = sorted(df_v["Source"].unique())
        f0, f1, f2, f3, f4 = st.columns(5)
        sel_sources = f0.multiselect("Source", avail_sources, default=avail_sources, key="vol_filter_source")
        df_src = df_v[df_v["Source"].isin(sel_sources)]

        avail_segs = sorted(df_src["Segment"].unique())
        sel_segs = f1.multiselect("Segment", avail_segs, default=avail_segs, key="vol_filter_seg")
        df_seg = df_src[df_src["Segment"].isin(sel_segs)]

        avail_brands = sorted(df_seg["Marque"].unique())
        sel_brands = f2.multiselect("Marque", avail_brands, default=avail_brands, key="vol_filter_brand")

        ca_cumul_mode = f3.selectbox("Mode cumul CA", ["Pourcentage (%)", "Valeur CA (Ar)"], key="ca_cumul_mode_select")
        ca_cumul_dir = f4.selectbox(
            "Sens cumul CA",
            ["Droite → Gauche", "Gauche → Droite"],
            index=0,
            key="ca_cumul_dir_select_v2",
        )

        c_opt1, c_opt2, c_opt3, c_opt4, c_opt5 = st.columns([1.2, 1.0, 1.0, 1.2, 1.5])
        show_vol_labels = c_opt1.checkbox("Étiquettes Volume", value=True, key="show_vol_labels")
        show_ca_labels = c_opt2.checkbox("Étiquettes CA", value=True, key="show_ca_labels")
        show_yoy = c_opt3.checkbox("YoY STAR", value=True, key="show_yoy_labels")
        highlight_cross = c_opt4.checkbox("Intersection", value=True, key="highlight_cross")
        graph_view_mode = c_opt5.selectbox(
            "Vue graphe",
            ["Marché combiné (STAR + Conc.)", "STAR vs Concurrence (séparés)"],
            index=0,
            key="graph_view_mode",
            label_visibility="collapsed",
        )

        df_plot = df_seg[df_seg["Marque"].isin(sel_brands)].copy()
        if not df_plot.empty:
            def _join_skus_with_source(sub_df):
                seen = {}
                for _, r_item in sub_df.iterrows():
                    art_txt = str(r_item["Article"]).strip()
                    if art_txt:
                        src_txt = str(r_item["Source"])
                        seen[(art_txt, src_txt)] = True
                return seen

            def _aggregate_by_pvc(sub_df):
                groups = []
                for pvc_val, grp in sub_df.groupby("PVC"):
                    vol_star = grp.loc[grp["Source"] == "STAR", "Volume_col"].sum()
                    vol_conc = grp.loc[grp["Source"] == "Concurrent", "Volume_col"].sum()
                    sku_pairs = sorted(_join_skus_with_source(grp).keys())
                    groups.append({
                        "PVC": float(pvc_val),
                        "Nb_SKU": grp["Article"].nunique(),
                        "Volume_STAR": float(vol_star),
                        "Volume_Conc": float(vol_conc),
                        "Volume_col": float(grp["Volume_col"].sum()),
                        "Valeur_CA": float(grp["Valeur_CA"].sum()),
                        "YoY_moy_pct": grp.loc[grp["Source"] == "STAR", "YoY_pct_file"].mean(),
                        "SKU_Pairs": sku_pairs,
                        "SKUs": " | ".join(
                            f"{a} [CONC]" if s == "Concurrent" else a for a, s in sku_pairs
                        ),
                    })
                agg_df = pd.DataFrame(groups).sort_values("PVC", ascending=True).reset_index(drop=True)
                t_vol = agg_df["Volume_col"].sum()
                t_val = agg_df["Valeur_CA"].sum()
                agg_df["Vol_pct"] = agg_df["Volume_col"] / t_vol * 100.0 if t_vol > 0 else 0.0
                agg_df["Cumul_Vol_pct"] = agg_df["Vol_pct"].cumsum()
                c_ca = (
                    agg_df["Valeur_CA"].cumsum()
                    if ca_cumul_dir == "Gauche → Droite"
                    else agg_df["Valeur_CA"].iloc[::-1].cumsum().iloc[::-1]
                )
                agg_df["Cumul_CA"] = (
                    c_ca / t_val * 100.0
                    if (ca_cumul_mode == "Pourcentage (%)" and t_val > 0)
                    else c_ca
                )
                return agg_df

            def _fmt_yoy_clean(v):
                return "—" if pd.isna(v) else f"{v:+.1f}%"

            def _fmt_ca_short(v):
                if ca_cumul_mode == "Pourcentage (%)":
                    return f"{v:.1f}%"
                if abs(v) >= 1e9:
                    return f"{v/1e9:.2f} Md Ar"
                if abs(v) >= 1e6:
                    return f"{v/1e6:.1f} M Ar"
                return f"{fmt(v)} Ar"

            y2_label = "Cumul CA (%)" if ca_cumul_mode == "Pourcentage (%)" else "Cumul CA (Ar)"
            agg_plot = _aggregate_by_pvc(df_plot)

            fig = go.Figure()
            axis_bounds = {"y1_max": 110.0, "y2_max": 110.0 if ca_cumul_mode == "Pourcentage (%)" else 1.0}
            inter_msgs = []

            def _add_source_traces(agg_src, label_prefix, vol_color, fill_rgba, ca_color, ca_dash, cross_color, ann_ay, show_split=False):
                x_vals = agg_src["PVC"].to_numpy(dtype=float)
                y_vol = agg_src["Cumul_Vol_pct"].to_numpy(dtype=float)
                y_ca = agg_src["Cumul_CA"].to_numpy(dtype=float)
                cross_pts = _find_intersections(x_vals, y_vol, y_ca) if ca_cumul_mode == "Pourcentage (%)" else []

                axis_bounds["y1_max"] = max(axis_bounds["y1_max"], float(np.max(y_vol)) * 1.12)
                if ca_cumul_mode == "Pourcentage (%)":
                    axis_bounds["y2_max"] = max(axis_bounds["y2_max"], float(np.max(y_ca)) * 1.12)
                else:
                    axis_bounds["y2_max"] = max(axis_bounds["y2_max"], float(np.max(y_ca)) * 1.14)

                hover_vol_custom = np.column_stack([
                    agg_src["Volume_col"].apply(fmt).to_numpy(),
                    agg_src["Volume_STAR"].apply(fmt).to_numpy(),
                    agg_src["Volume_Conc"].apply(fmt).to_numpy(),
                    agg_src["Vol_pct"].apply(lambda v: f"{v:.1f}%").to_numpy(),
                    agg_src["Nb_SKU"].astype(int).astype(str).to_numpy(),
                    agg_src["YoY_moy_pct"].apply(_fmt_yoy_clean).to_numpy(),
                ])

                vol_text = None
                vol_pos = "top center"
                vol_mode = "lines+markers"
                if show_vol_labels:
                    vol_text = [
                        f"{y_vol[i]:.1f}%"
                        + (
                            f" (YoY STAR {_fmt_yoy_clean(agg_src['YoY_moy_pct'].iloc[i])})"
                            if (show_yoy and label_prefix != "Concurrence" and pd.notna(agg_src['YoY_moy_pct'].iloc[i]))
                            else ""
                        )
                        for i in range(len(x_vals))
                    ]
                    vol_pos = [
                        "bottom center" if (i % 2 == 1 and y_vol[i] > 10.0) else "top center"
                        for i in range(len(x_vals))
                    ]
                    vol_mode = "lines+markers+text"

                split_line = "<br>• STAR : %{customdata[1]} col  |  • Conc. : %{customdata[2]} col" if show_split else ""
                fig.add_trace(
                    go.Scatter(
                        x=x_vals,
                        y=y_vol,
                        name=f"Cumul Volume {label_prefix} (%)",
                        mode=vol_mode,
                        line=dict(color=vol_color, width=2.8, shape="hv"),
                        fill="tozeroy" if fill_rgba else None,
                        fillcolor=fill_rgba if fill_rgba else None,
                        marker=dict(size=6, color=vol_color, line=dict(width=1, color="#0B1718")),
                        text=vol_text,
                        textposition=vol_pos,
                        textfont=dict(size=9.5, color=vol_color),
                        cliponaxis=False,
                        customdata=hover_vol_custom,
                        hovertemplate=(
                            f"<b>{label_prefix} — Volume</b><br>"
                            "Cumul : <b>%{y:.1f}%</b><br>"
                            "Vol à ce prix : %{customdata[0]} col (Part : %{customdata[3]})"
                            f"{split_line}<br>"
                            "Nb SKU : %{customdata[4]}"
                            + ("<br>YoY moy. STAR : %{customdata[5]}" if (show_yoy and label_prefix != "Concurrence") else "")
                            + "<extra></extra>"
                        ),
                        yaxis="y1",
                    )
                )

                ca_text = None
                ca_pos = "bottom center"
                ca_mode = "lines+markers"
                if show_ca_labels:
                    ca_text = [_fmt_ca_short(y_ca[i]) for i in range(len(x_vals))]
                    ca_pos = [
                        "top center" if (i % 2 == 1 and (ca_cumul_mode != "Pourcentage (%)" or y_ca[i] < 92.0)) else "bottom center"
                        for i in range(len(x_vals))
                    ]
                    ca_mode = "lines+markers+text"

                hover_ca_custom = np.column_stack([
                    agg_src["Valeur_CA"].apply(fmt).to_numpy(),
                    [_fmt_ca_short(v) for v in y_ca],
                ])
                fig.add_trace(
                    go.Scatter(
                        x=x_vals,
                        y=y_ca,
                        name=f"Cumul CA {label_prefix}",
                        mode=ca_mode,
                        line=dict(color=ca_color, width=2.4, dash=ca_dash, shape="hv"),
                        marker=dict(size=5.5, color=ca_color, line=dict(width=1, color="#0B1718")),
                        text=ca_text,
                        textposition=ca_pos,
                        textfont=dict(size=9.5, color=ca_color),
                        cliponaxis=False,
                        customdata=hover_ca_custom,
                        hovertemplate=(
                            f"<b>{label_prefix} — CA</b><br>"
                            f"{y2_label} : <b>%{{customdata[1]}}</b><br>"
                            "CA à ce prix : %{customdata[0]} Ar<extra></extra>"
                        ),
                        yaxis="y2",
                    )
                )

                if highlight_cross and cross_pts:
                    fig.add_trace(
                        go.Scatter(
                            x=[c[0] for c in cross_pts],
                            y=[c[1] for c in cross_pts],
                            name=f"Intersection {label_prefix}",
                            mode="markers",
                            marker=dict(
                                size=14,
                                color=cross_color,
                                symbol="circle",
                                line=dict(color="#FFFFFF", width=2.2),
                            ),
                            hovertemplate=(
                                f"<b>Intersection {label_prefix}</b><br>"
                                "PVC : <b>%{x:,.0f} Ar</b><br>"
                                "Niveau : <b>%{y:.1f}%</b><extra></extra>"
                            ),
                            yaxis="y1",
                        )
                    )
                    for idx_c, (xc, yc) in enumerate(cross_pts):
                        fig.add_vline(
                            x=xc,
                            line_width=1.5,
                            line_dash="dot",
                            line_color=cross_color,
                            opacity=0.85,
                        )
                        fig.add_annotation(
                            x=xc,
                            y=yc,
                            text=f"<b>{label_prefix} · {int(round(xc)):,} Ar ({yc:.1f}%)</b>".replace(",", " "),
                            showarrow=True,
                            arrowhead=2,
                            arrowsize=1.0,
                            arrowwidth=1.5,
                            arrowcolor=cross_color,
                            ax=-52 if label_prefix == "Concurrence" else 48,
                            ay=ann_ay if idx_c % 2 == 0 else -ann_ay,
                            font=dict(color="#FFFFFF", size=11.5, family="Plus Jakarta Sans, sans-serif"),
                            bgcolor="rgba(25, 16, 28, 0.92)" if label_prefix == "Concurrence" else "rgba(59, 13, 20, 0.92)",
                            bordercolor=cross_color,
                            borderwidth=1.3,
                            borderpad=5,
                        )
                return cross_pts

            if graph_view_mode == "Marché combiné (STAR + Conc.)":
                if sel_sources == ["STAR"]:
                    lbl = "STAR"
                elif sel_sources == ["Concurrent"]:
                    lbl = "Concurrence"
                else:
                    lbl = "Marché (STAR + Conc.)"

                crossings_mkt = _add_source_traces(
                    agg_plot,
                    label_prefix=lbl,
                    vol_color="#5EEAD4",
                    fill_rgba="rgba(94, 234, 212, 0.12)",
                    ca_color="#FBBF24",
                    ca_dash="dash",
                    cross_color="#FF4D4D",
                    ann_ay=-38,
                    show_split=("STAR" in sel_sources and "Concurrent" in sel_sources),
                )
                if crossings_mkt:
                    rm = " | ".join(f"**{int(round(xc)):,} Ar** (~{yc:.1f}%)".replace(",", " ") for xc, yc in crossings_mkt)
                    inter_msgs.append(f"**{lbl}** : {rm}")
            else:
                df_plot_star = df_plot[df_plot["Source"] == "STAR"].copy()
                df_plot_conc = df_plot[df_plot["Source"] == "Concurrent"].copy()
                if not df_plot_star.empty:
                    crossings_star = _add_source_traces(
                        _aggregate_by_pvc(df_plot_star),
                        label_prefix="STAR",
                        vol_color="#5EEAD4",
                        fill_rgba="rgba(94, 234, 212, 0.10)",
                        ca_color="#FBBF24",
                        ca_dash="dash",
                        cross_color="#FF4D4D",
                        ann_ay=-40,
                    )
                    if crossings_star:
                        rs = " | ".join(f"**{int(round(xc)):,} Ar** (~{yc:.1f}%)".replace(",", " ") for xc, yc in crossings_star)
                        inter_msgs.append(f"**STAR** : {rs}")
                if not df_plot_conc.empty:
                    crossings_conc = _add_source_traces(
                        _aggregate_by_pvc(df_plot_conc),
                        label_prefix="Concurrence",
                        vol_color="#C084FC",
                        fill_rgba=None,
                        ca_color="#FB7185",
                        ca_dash="dot",
                        cross_color="#E879F9",
                        ann_ay=42,
                    )
                    if crossings_conc:
                        rc = " | ".join(f"**{int(round(xc)):,} Ar** (~{yc:.1f}%)".replace(",", " ") for xc, yc in crossings_conc)
                        inter_msgs.append(f"**Concurrence** : {rc}")

            fig.update_layout(
                template="plotly_dark",
                height=560,
                paper_bgcolor="#0B1718",
                plot_bgcolor="#0B1718",
                font=dict(family="Plus Jakarta Sans, -apple-system, sans-serif", color="#E8F0ED", size=12),
                hovermode="x unified",
                hoverlabel=dict(bgcolor="#111F21", bordercolor="#2D4040", font=dict(color="#F3F7F5", size=12)),
                separators=", ",
                margin=dict(l=64, r=68, t=92, b=62),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.03,
                    xanchor="center",
                    x=0.5,
                    bgcolor="rgba(17, 31, 33, 0.9)",
                    bordercolor="rgba(142, 182, 155, 0.25)",
                    borderwidth=1,
                    font=dict(size=11.5, color="#E8F0ED"),
                ),
                xaxis=dict(
                    title=dict(text="PVC (Ar)", font=dict(color="#E8F0ED", size=13)),
                    tickformat=",.0f",
                    gridcolor="rgba(156, 180, 170, 0.14)",
                    linecolor="rgba(142, 182, 155, 0.30)",
                    zeroline=False,
                    tickfont=dict(color="#E8F0ED"),
                ),
                yaxis=dict(
                    title=dict(text="Cumul Volume (% col)", font=dict(color="#5EEAD4", size=13)),
                    tickfont=dict(color="#5EEAD4"),
                    range=[0, axis_bounds["y1_max"]],
                    ticksuffix="%",
                    gridcolor="rgba(156, 180, 170, 0.14)",
                    linecolor="rgba(94, 234, 212, 0.35)",
                    zeroline=False,
                ),
                yaxis2=dict(
                    title=dict(text=y2_label, font=dict(color="#FBBF24", size=13)),
                    tickfont=dict(color="#FBBF24"),
                    overlaying="y",
                    side="right",
                    range=[0, axis_bounds["y2_max"]],
                    ticksuffix="%" if ca_cumul_mode == "Pourcentage (%)" else "",
                    tickformat=",.0f" if ca_cumul_mode != "Pourcentage (%)" else "",
                    showgrid=False,
                    linecolor="rgba(251, 191, 36, 0.35)",
                    zeroline=False,
                ),
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "displaylogo": False,
                    "scrollZoom": False,
                    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
                    "toImageButtonOptions": {"format": "png", "filename": "graphe_obppc_marche", "scale": 2},
                },
            )

            if inter_msgs:
                st.info("🎯 Intersection détectée — " + "  ·  ".join(inter_msgs))

            st.markdown("##### 📦 SKU rattachés par prix (PVC)")
            sku_search = st.text_input(
                "Filtrer les SKU / prix",
                placeholder="Ex. 4500, Beaufort, COCA, CONC...",
                key="sku_price_search",
            ).strip().lower()

            if sku_search:
                def _match_row(row_item):
                    pvc_str = f"{int(row_item['PVC']):,} Ar".replace(",", " ").lower()
                    pvc_raw = str(int(row_item["PVC"]))
                    skus_str = str(row_item["SKUs"]).lower()
                    return (sku_search in pvc_str) or (sku_search in pvc_raw) or (sku_search in skus_str)

                agg_tbl = agg_plot[agg_plot.apply(_match_row, axis=1)].copy()
            else:
                agg_tbl = agg_plot.copy()

            if agg_tbl.empty:
                st.info("Aucun prix ou SKU ne correspond au filtre.")
            else:
                show_split_cols = ("STAR" in sel_sources and "Concurrent" in sel_sources)
                tbl_html = [
                    '<div class="obppc-wrap"><table class="obppc"><thead><tr>',
                    '<th class="right">PVC (Ar)</th>',
                    '<th>Nb SKU</th>',
                ]
                if show_split_cols:
                    tbl_html.append('<th class="right">Vol STAR</th><th class="right">Vol Conc.</th>')
                tbl_html.extend([
                    '<th class="right">Volume Total</th>',
                    '<th class="right">Part Vol</th>',
                    '<th class="right">Cumul Vol</th>',
                    '<th class="right">Valeur CA (Ar)</th>',
                    f'<th class="right">{html_escape(y2_label)}</th>',
                    '<th class="right">YoY moy. STAR</th>',
                    '<th class="left">SKU rattachés</th>',
                    '</tr></thead><tbody>',
                ])
                for _, r_sku in agg_tbl.iterrows():
                    pvc_txt = f"{int(r_sku['PVC']):,} Ar".replace(",", " ")
                    cumul_ca_txt = (
                        f"{r_sku['Cumul_CA']:.1f}%"
                        if ca_cumul_mode == "Pourcentage (%)"
                        else fmt(r_sku["Cumul_CA"])
                    )
                    yoy_v = r_sku["YoY_moy_pct"]
                    if pd.isna(yoy_v):
                        yoy_cell = '<span class="muted">—</span>'
                    elif yoy_v > 0:
                        yoy_cell = f'<span class="ok">{yoy_v:+.1f}%</span>'
                    elif yoy_v < 0:
                        yoy_cell = f'<span class="ko">{yoy_v:+.1f}%</span>'
                    else:
                        yoy_cell = '<span class="muted">0.0%</span>'

                    sku_pills_list = []
                    for art_name, src_name in r_sku["SKU_Pairs"]:
                        if src_name == "Concurrent":
                            sku_pills_list.append(f'<span class="sku-pill-conc">{html_escape(art_name)} · CONC</span>')
                        else:
                            sku_pills_list.append(f'<span class="sku-pill">{html_escape(art_name)}</span>')
                    sku_pills = "".join(sku_pills_list) if sku_pills_list else '<span class="muted">—</span>'

                    split_tds = (
                        f'<td class="mint nowrap">{fmt(r_sku["Volume_STAR"])}</td>'
                        f'<td class="conc nowrap">{fmt(r_sku["Volume_Conc"])}</td>'
                        if show_split_cols else ""
                    )
                    tbl_html.append(
                        '<tr>'
                        f'<td class="bold nowrap">{pvc_txt}</td>'
                        f'<td class="center nowrap">{int(r_sku["Nb_SKU"])}</td>'
                        f'{split_tds}'
                        f'<td class="nowrap">{fmt(r_sku["Volume_col"])}</td>'
                        f'<td class="muted nowrap">{r_sku["Vol_pct"]:.1f}%</td>'
                        f'<td class="mint nowrap">{r_sku["Cumul_Vol_pct"]:.1f}%</td>'
                        f'<td class="nowrap">{fmt(r_sku["Valeur_CA"])}</td>'
                        f'<td class="amber nowrap">{cumul_ca_txt}</td>'
                        f'<td class="nowrap">{yoy_cell}</td>'
                        f'<td class="sku-cell">{sku_pills}</td>'
                        '</tr>'
                    )

                split_tfoot = (
                    f'<td class="nowrap">{fmt(agg_tbl["Volume_STAR"].sum())}</td>'
                    f'<td class="nowrap">{fmt(agg_tbl["Volume_Conc"].sum())}</td>'
                    if show_split_cols else ""
                )
                tbl_html.append(
                    '</tbody><tfoot><tr>'
                    f'<td class="nowrap">Total ({len(agg_tbl)} prix)</td>'
                    f'<td class="center nowrap">{int(agg_tbl["Nb_SKU"].sum())}</td>'
                    f'{split_tfoot}'
                    f'<td class="nowrap">{fmt(agg_tbl["Volume_col"].sum())}</td>'
                    f'<td class="nowrap">{agg_tbl["Vol_pct"].sum():.1f}%</td>'
                    '<td class="nowrap">—</td>'
                    f'<td class="nowrap">{fmt(agg_tbl["Valeur_CA"].sum())}</td>'
                    '<td class="nowrap">—</td>'
                    '<td class="nowrap">—</td>'
                    f'<td class="left">{int(agg_tbl["Nb_SKU"].sum())} SKU affichés</td>'
                    '</tr></tfoot></table></div>'
                )
                st.markdown("".join(tbl_html), unsafe_allow_html=True)

            with st.expander("📋 Vue tableur triable / téléchargeable", expanded=False):
                export_cols = [
                    "PVC", "Nb_SKU", "Volume_STAR", "Volume_Conc", "Volume_col",
                    "Vol_pct", "Cumul_Vol_pct", "Valeur_CA", "Cumul_CA", "YoY_moy_pct", "SKUs",
                ]
                st.dataframe(
                    agg_tbl[export_cols].rename(columns={
                        "PVC": "PVC (Ar)",
                        "Nb_SKU": "Nb SKU",
                        "Volume_STAR": "Volume STAR",
                        "Volume_Conc": "Volume Concurrents",
                        "Volume_col": "Volume Total (col)",
                        "Valeur_CA": "Valeur CA (Ar)",
                        "YoY_moy_pct": "YoY moy. STAR (%)",
                        "Vol_pct": "Part Vol (%)",
                        "Cumul_Vol_pct": "Cumul Vol (%)",
                        "Cumul_CA": y2_label,
                        "SKUs": "SKU rattachés",
                    }),
                    width="stretch",
                    hide_index=True,
                )

with tab6:
    st.markdown("##### 📋 Informations SKU — Occasion, Positionnement & Channel")
    st.caption(
        "Données issues du fichier **Occasion & Channel (1).xlsx** (69 SKU STAR). "
        "Les photos bouteilles/canettes de chaque article sont chargées directement depuis la racine de votre dépôt GitHub (zoom au survol)."
    )

    sku_info_upload = st.file_uploader(
        "Mettre à jour depuis un fichier Occasion & Channel (.xlsx)",
        type=["xlsx", "xls"],
        key="sku_info_uploader",
    )

    def _infer_brand_info(sku_txt):
        su = str(sku_txt).upper()
        if "BEAUFORT" in su: return "Beaufort"
        if "GOLD" in su: return "Gold"
        if "THB FRESH" in su or "FRESH 33 CL CAN" in su or "BOTA FRESH" in su: return "Fresh"
        if "THB" in su: return "THB"
        if "QUEEN" in su: return "Queen"
        if "BOOSTER" in su: return "Booster"
        if "RACINES" in su: return "Racines"
        if "CAPRICE" in su: return "CAPRICE"
        if "WORLD COLA" in su or "WOCO" in su: return "WOCO"
        if "TONIC" in su: return "TONIC"
        if "CRISTALLINE" in su: return "Cristalline"
        if "CRISTAL" in su: return "Cristal"
        if "EAU VIVE" in su: return "Eau vive"
        if "FOSA" in su: return "FOSA"
        if "XXL" in su: return "XXL"
        return "Autre"

    def _infer_seg_info(marque_txt, sku_txt):
        su = str(sku_txt).upper()
        if marque_txt == "Booster" or "BOOSTER" in su: return "Alcomix"
        if marque_txt in ("Beaufort", "Gold", "THB", "Queen", "Fresh", "Racines"): return "BI"
        if marque_txt in ("CAPRICE", "WOCO", "TONIC"): return "BG"
        if marque_txt in ("Cristal", "Cristalline", "Eau vive"): return "EAUX"
        if marque_txt in ("XXL", "FOSA"): return "ENERGY"
        return "BI"

    if sku_info_upload is not None:
        try:
            df_up_info = pd.read_excel(sku_info_upload)
            req_info = ["SKU", "Occasion", "Channel"]
            if all(c in df_up_info.columns for c in req_info):
                cols_take = ["SKU", "Occasion", "Channel"] + (["Positionnement"] if "Positionnement" in df_up_info.columns else [])
                df_info_base = df_up_info[cols_take].dropna(subset=["SKU"]).copy()
                df_info_base["sku"] = df_info_base["SKU"].astype(str).str.strip()
                df_info_base["occasion"] = df_info_base["Occasion"].fillna("").astype(str).str.strip()
                df_info_base["positionnement"] = (
                    df_info_base["Positionnement"].fillna("—").astype(str).str.strip()
                    if "Positionnement" in df_info_base.columns
                    else "—"
                )
                df_info_base["channel"] = df_info_base["Channel"].fillna("").astype(str).str.strip()
                df_info_base["marque"] = df_info_base["sku"].apply(_infer_brand_info)
                df_info_base["segment"] = df_info_base.apply(lambda r: _infer_seg_info(r["marque"], r["sku"]), axis=1)
                df_info_base = df_info_base[~df_info_base["sku"].str.lower().str.startswith("note :")].reset_index(drop=True)
            else:
                st.warning("Colonnes attendues : SKU, Occasion, Positionnement, Channel. Données intégrées conservées.")
                df_info_base = pd.DataFrame(DATA_SKU_INFO)
        except Exception as e_info:
            st.error(f"Erreur de lecture : {e_info}")
            df_info_base = pd.DataFrame(DATA_SKU_INFO)
    else:
        df_info_base = pd.DataFrame(DATA_SKU_INFO)

    # Garantit Marque = Booster et Segment = Alcomix pour tous les BOOSTER
    _is_booster = df_info_base["sku"].str.upper().str.contains("BOOSTER", na=False)
    df_info_base.loc[_is_booster, "marque"] = "Booster"
    df_info_base.loc[_is_booster, "segment"] = "Alcomix"

    # Application des modifications utilisateur (session_state)
    df_info_base["positionnement"] = df_info_base.apply(
        lambda r: st.session_state.pos_overrides.get(r["sku"], r["positionnement"]), axis=1
    )
    df_info_base["occasion"] = df_info_base.apply(
        lambda r: st.session_state.occ_overrides.get(r["sku"], r["occasion"]), axis=1
    )
    df_info_base["channel"] = df_info_base.apply(
        lambda r: st.session_state.channel_overrides.get(r["sku"], r["channel"]), axis=1
    )
    df_info_base["emballage"] = df_info_base["sku"].apply(lambda s: _detect_emballage(s) or "—")

    # Lookup Prix (NEW PVC) : d'abord depuis le catalogue complet, puis surchargé par les prix édités en live
    _cat_df_pvc = _build_catalog_lookup()
    _live_pvc_by_key = {}
    for _, _rc in _cat_df_pvc.iterrows():
        _live_pvc_by_key[(_normalize(_rc["Marque"]), round(float(_rc["Vol"]), 2), _rc["Emb"])] = float(_rc["PVC"])
        _live_pvc_by_key[(_normalize(_rc["Format"]), 0.0, None)] = float(_rc["PVC"])
    for _, _rd in d.iterrows():
        _emb_d = _detect_emballage(str(_rd["format"]))
        _live_pvc_by_key[(_normalize(_rd["marque"]), round(float(_rd["vol"]), 2), _emb_d)] = float(_rd["prop_pvf"])
        _live_pvc_by_key[(_normalize(_rd["format"]), 0.0, None)] = float(_rd["prop_pvf"])

    def _lookup_new_pvc(sku_txt, marque_txt):
        exact = _live_pvc_by_key.get((_normalize(sku_txt), 0.0, None))
        if exact is not None:
            return exact
        v_s = _extract_volume_l(sku_txt)
        e_s = _detect_emballage(sku_txt)
        if v_s is not None:
            val = _live_pvc_by_key.get((_normalize(marque_txt), round(float(v_s), 2), e_s))
            if val is not None:
                return val
            for (m_k, v_k, e_k), p_val in _live_pvc_by_key.items():
                if m_k == _normalize(marque_txt) and v_k > 0 and abs(v_k - float(v_s)) < 0.03 and (e_k == e_s or e_s is None):
                    return p_val
        return np.nan

    df_info_base["new_pvc"] = df_info_base.apply(lambda r: _lookup_new_pvc(r["sku"], r["marque"]), axis=1)

    all_channels = sorted({
        c.strip()
        for ch_str in df_info_base["channel"].dropna()
        for c in str(ch_str).split(",")
        if c.strip()
    })

    fi1, fi2, fi3, fi4, fi5 = st.columns([0.9, 1.1, 1.3, 1.3, 1.3])
    sel_seg_info = fi1.multiselect(
        "Segment",
        options=sorted(df_info_base["segment"].unique()),
        default=sorted(df_info_base["segment"].unique()),
        key="info_filter_seg",
    )
    sel_pos_info = fi2.multiselect(
        "Positionnement",
        options=sorted(df_info_base["positionnement"].unique()),
        default=sorted(df_info_base["positionnement"].unique()),
        key="info_filter_pos",
    )
    sel_occ_info = fi3.multiselect(
        "Occasion",
        options=sorted(df_info_base["occasion"].unique()),
        default=sorted(df_info_base["occasion"].unique()),
        key="info_filter_occ",
    )
    sel_ch_info = fi4.multiselect(
        "Channel",
        options=all_channels,
        default=[],
        placeholder="Tous les channels",
        key="info_filter_ch",
    )
    info_search = fi5.text_input(
        "Rechercher un SKU",
        placeholder="Ex. THB, Booster, PET...",
        key="info_search_sku",
    ).strip().lower()

    df_info_f = df_info_base[
        df_info_base["segment"].isin(sel_seg_info)
        & df_info_base["positionnement"].isin(sel_pos_info)
        & df_info_base["occasion"].isin(sel_occ_info)
    ].copy()
    if sel_ch_info:
        df_info_f = df_info_f[
            df_info_f["channel"].apply(
                lambda s: any(ch in [x.strip() for x in str(s).split(",")] for ch in sel_ch_info)
            )
        ]
    if info_search:
        df_info_f = df_info_f[
            df_info_f["sku"].str.lower().str.contains(info_search, na=False)
            | df_info_f["marque"].str.lower().str.contains(info_search, na=False)
            | df_info_f["segment"].str.lower().str.contains(info_search, na=False)
            | df_info_f["positionnement"].str.lower().str.contains(info_search, na=False)
            | df_info_f["channel"].str.lower().str.contains(info_search, na=False)
        ]

    # Éditeur placé AVANT le grand tableau (3 dernières colonnes modifiables)
    pos_options = ["Premium", "Mainstream", "Access"]
    occ_options = [
        "SS (Single serve)",
        "CU (Convivial Units)",
        "IC (Individual/Immediat Consumption)",
        "FC (Family/Future Consumption)",
    ]
    with st.expander("✏️ Modifier Positionnement, Occasion & Channel", expanded=False):
        edit_df_info = df_info_f[["marque", "sku", "segment", "positionnement", "occasion", "channel"]].rename(
            columns={
                "marque": "Marque",
                "sku": "SKU",
                "segment": "Segment",
                "positionnement": "Positionnement",
                "occasion": "Occasion",
                "channel": "Channel",
            }
        ).reset_index(drop=True)
        # Inclut d'éventuelles valeurs existantes hors liste standard
        for pv in edit_df_info["Positionnement"].dropna().unique():
            if pv not in pos_options and str(pv).strip():
                pos_options.append(str(pv))
        for ov in edit_df_info["Occasion"].dropna().unique():
            if ov not in occ_options and str(ov).strip():
                occ_options.append(str(ov))

        edited_info = st.data_editor(
            edit_df_info,
            column_config={
                "Marque": st.column_config.TextColumn("Marque", disabled=True, width=120),
                "SKU": st.column_config.TextColumn("SKU", disabled=True, width=230),
                "Segment": st.column_config.TextColumn("Segment", disabled=True, width=95),
                "Positionnement": st.column_config.SelectboxColumn("Positionnement", options=pos_options, required=True, width=140),
                "Occasion": st.column_config.SelectboxColumn("Occasion", options=occ_options, required=True, width=240),
                "Channel": st.column_config.TextColumn("Channel (séparés par ,)", width=340),
            },
            hide_index=True,
            width="stretch",
            num_rows="fixed",
            height=min(480, 80 + 36 * len(edit_df_info)),
            key="channel_info_editor",
        )
        _info_changed = False
        for _, r_ce in edited_info.iterrows():
            _sku_k = str(r_ce["SKU"])
            _row_orig = edit_df_info.loc[edit_df_info["SKU"] == _sku_k].iloc[0]
            _new_pos = str(r_ce["Positionnement"] or "").strip()
            _new_occ = str(r_ce["Occasion"] or "").strip()
            _new_ch = str(r_ce["Channel"] or "").strip()
            if _new_pos != str(_row_orig["Positionnement"] or "").strip():
                st.session_state.pos_overrides[_sku_k] = _new_pos
                _info_changed = True
            if _new_occ != str(_row_orig["Occasion"] or "").strip():
                st.session_state.occ_overrides[_sku_k] = _new_occ
                _info_changed = True
            if _new_ch != str(_row_orig["Channel"] or "").strip():
                st.session_state.channel_overrides[_sku_k] = _new_ch
                _info_changed = True
        if _info_changed:
            st.rerun()

        buf_info = io.BytesIO()
        export_info_df = df_info_base[["sku", "marque", "segment", "occasion", "positionnement", "channel"]].rename(
            columns={
                "sku": "SKU",
                "marque": "Marque",
                "segment": "Segment",
                "occasion": "Occasion",
                "positionnement": "Positionnement",
                "channel": "Channel",
            }
        )
        with pd.ExcelWriter(buf_info, engine="openpyxl") as writer:
            export_info_df.to_excel(writer, sheet_name="Feuil1", index=False)
        st.download_button(
            "📥 Exporter Infos SKU modifiées (Excel)",
            data=buf_info.getvalue(),
            file_name="Occasion_Channel_Mis_A_Jour.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="download_sku_info_xlsx",
            width="stretch",
        )

    n_prem = int((df_info_f["positionnement"].str.lower() == "premium").sum())
    n_main = int((df_info_f["positionnement"].str.lower() == "mainstream").sum())
    n_acc = int((df_info_f["positionnement"].str.lower() == "access").sum())
    st.markdown(
        f"""
        <div class="kpi-band" style="grid-template-columns: repeat(4, 1fr);">
            <div class="kpi-tile"><div class="lab">SKU affichés</div><div class="val">{len(df_info_f)}</div></div>
            <div class="kpi-tile"><div class="lab">Premium</div><div class="val" style="color:#FDE68A;">{n_prem}</div></div>
            <div class="kpi-tile"><div class="lab">Mainstream</div><div class="val" style="color:#99F6E4;">{n_main}</div></div>
            <div class="kpi-tile"><div class="lab">Access</div><div class="val" style="color:#BFDBFE;">{n_acc}</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if df_info_f.empty:
        st.info("Aucun SKU ne correspond à ces filtres.")
    else:
        info_html = [
            '<div class="obppc-wrap"><table class="obppc"><thead><tr>',
            '<th>Photo</th>',
            '<th class="left">Marque</th>',
            '<th class="left">SKU</th>',
            '<th>Segment</th>',
            '<th>Emballage</th>',
            '<th class="right">Prix (NEW PVC)</th>',
            '<th>Positionnement</th>',
            '<th class="left">Occasion</th>',
            '<th class="left">Channel</th>',
            '</tr></thead><tbody>',
        ]
        for _, r_i in df_info_f.iterrows():
            occ_val = str(r_i["occasion"])
            if occ_val.startswith("SS"):
                occ_cls = "occ-ss"
            elif occ_val.startswith("CU"):
                occ_cls = "occ-cu"
            elif occ_val.startswith("IC"):
                occ_cls = "occ-ic"
            elif occ_val.startswith("FC"):
                occ_cls = "occ-fc"
            else:
                occ_cls = "occ-ss"

            pos_val = str(r_i["positionnement"])
            pos_l = pos_val.lower()
            if pos_l == "premium":
                pos_cls = "pos-premium"
            elif pos_l == "mainstream":
                pos_cls = "pos-mainstream"
            elif pos_l == "access":
                pos_cls = "pos-access"
            else:
                pos_cls = "pos-mainstream"

            ch_list = [x.strip() for x in str(r_i["channel"]).split(",") if x.strip()]
            ch_pills = "".join(f'<span class="ch-pill">{html_escape(ch)}</span>' for ch in ch_list) if ch_list else '<span class="muted">—</span>'

            pvc_val_i = r_i['new_pvc']
            pvc_cell_txt = f'{fmt(pvc_val_i)} Ar' if pd.notna(pvc_val_i) else '<span class="muted">—</span>'
            info_html.append(
                '<tr>'
                f'<td class="center nowrap">{sku_img_html(r_i["sku"], r_i["marque"])}</td>'
                f'<td class="left bold nowrap">{brand_logo_html(r_i["marque"])}<span class="brand-star">{html_escape(r_i["marque"])}</span></td>'
                f'<td class="left nowrap">{html_escape(r_i["sku"])}</td>'
                f'<td class="center nowrap muted">{html_escape(r_i["segment"])}</td>'
                f'<td class="center nowrap muted">{html_escape(r_i["emballage"])}</td>'
                f'<td class="bold nowrap">{pvc_cell_txt}</td>'
                f'<td class="center nowrap"><span class="pos-badge {pos_cls}">{html_escape(pos_val)}</span></td>'
                f'<td class="left nowrap"><span class="occ-badge {occ_cls}">{html_escape(occ_val)}</span></td>'
                f'<td class="left" style="white-space:normal;min-width:260px;">{ch_pills}</td>'
                '</tr>'
            )
        info_html.append('</tbody></table></div>')
        st.markdown("".join(info_html), unsafe_allow_html=True)


# =============================================================================
# EXPORT
# =============================================================================
st.markdown("---")
export_df = d[['marque', 'type', 'role', 'format', 'vol', 'pvf', 'p_litre', 'idx_pvf', 'idx_pl', 'prop_pvf', 'prop_p_litre', 'idx_pl_prop', 'hausse', 'hausse_pct', 'pva', 'pv_ds', 'marge_ds', 'marge_ds_pct', 'pvc', 'pap_min', 'pap_max', 'marge_pdv_pap_max', 'marge_pdv_pap_max_pct', 'statut', 'statut_new', 'commentaire']].copy()
c_exp1, c_exp2 = st.columns(2)
with c_exp1:
    st.download_button("📥 Exporter CSV", data=export_df.to_csv(index=False, sep=';').encode('utf-8-sig'), file_name=f"OBPPC_{cat_key}_NEW_PVC.csv", mime="text/csv", width="stretch")
with c_exp2:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as writer:
        export_df.to_excel(writer, sheet_name=f"OBPPC_{cat_key}", index=False)
    st.download_button("📥 Exporter Excel", data=buf.getvalue(), file_name=f"OBPPC_{cat_key}_NEW_PVC.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", width="stretch")

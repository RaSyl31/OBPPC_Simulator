import base64
import io
from pathlib import Path
import re

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import matplotlib.ticker as mticker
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
            --accent-red: #F87171;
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

        .star-hero-logo {
            height: 82px;
            width: auto;
            object-fit: contain;
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
            flex-shrink: 0;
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
        }

        .obppc th.left { text-align: left; }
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
        }

        .obppc tbody tr:nth-child(even) td,
        .tarif-table tbody tr:nth-child(even) td {
            background-color: #0F1F20;
        }

        .obppc tr:hover td,
        .tarif-table tr:hover td {
            background-color: #162D2E !important;
        }

        .obppc td.left { text-align: left; }
        .obppc td.center { text-align: center; }
        .obppc td.bold { font-weight: 700; }
        .obppc td.muted { color: var(--text-muted) !important; }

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

        .tag {
            display: inline-block; padding: 2px 6px; border-radius: 4px;
            font-size: 0.60rem; font-weight: 700; letter-spacing: 0.06em;
            text-transform: uppercase;
        }

        .tag-star { background: #CE2424; color: #fff; }
        .tag-comp { background: #2D3E40; color: #E6F2EC; }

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


# =============================================================================
# DONNÉES — BI / BG / EAUX / ENERGY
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

CATEGORIES = {
    'BI': {'label': 'BI — Bière', 'data': DATA_BI, 'ref_pvf': 4500, 'ref_pl': 4500 / 0.65, 'ref_label_pvf': 'THB Pilsener 65 cl VER', 'ref_label_pl': 'THB Pilsener 65 cl VER', 'star_brands': None, 'has_competitors': False},
    'BG': {'label': 'BG — Boissons Gazeuses', 'data': DATA_BG, 'ref_pvf': 2000, 'ref_pl': 2000 / 0.50, 'ref_label_pvf': 'CAPRICE PET 50 cl', 'ref_label_pl': 'CAPRICE PET 50 cl', 'star_brands': {'WOCO', 'CAPRICE', 'TONIC'}, 'has_competitors': True},
    'EAUX': {'label': 'EAUX — Eaux', 'data': DATA_EAUX, 'ref_pvf': 2100, 'ref_pl': 2100 / 1.00, 'ref_label_pvf': 'Cristalline 100 cl PET', 'ref_label_pl': 'Cristalline 100 cl PET', 'star_brands': {'Cristal', 'Cristalline', 'Eau vive'}, 'has_competitors': True},
    'ENERGY': {'label': 'ENERGY — Boissons Énergisantes', 'data': DATA_ENERGY, 'ref_pvf': 3500, 'ref_pl': 3500 / 0.35, 'ref_label_pvf': 'XXL PET 35 cl', 'ref_label_pl': 'XXL PET 35 cl', 'star_brands': {'XXL', 'FOSA', 'BOOST VITALITY'}, 'has_competitors': True},
}

ROLE_COLORS = {
    'Entry (Entrée de gamme)': '#58a6ff', 'Frequency (Cœur de gamme)': '#34D399',
    'Upsize (Grand format)': '#d29922', 'Upscale (Premium)': '#bc8cff',
    'Upscale (Super-Premium Niche)': '#a855f7',
}
ROLE_TARGET = {'Entry': '101–110', 'Frequency': '100', 'Upsize': '90–99', 'Upscale': '≥ 111'}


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


def fmt(v):
    if pd.isna(v): return '—'
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if v.is_integer():
        v = int(v)
    return f"{v:,.0f}".replace(',', ' ')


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
    accents = {'É': 'E', 'È': 'E', 'Ê': 'E', 'Ë': 'E', 'À': 'A', 'Â': 'A', 'Ä': 'A', 'Î': 'I', 'Ï': 'I', 'Ô': 'O', 'Ö': 'O', 'Ù': 'U', 'Û': 'U', 'Ü': 'U', 'Ç': 'C'}
    for k, v in accents.items():
        s = s.replace(k, v)
    return s


def _parse_yoy_series(series):
    """Reprend exactement la colonne 'Evol vente cols direct vs A-1' (décimal 0.223 -> 22.3% ou %)."""
    s = (
        series.astype(str)
        .str.replace('%', '', regex=False)
        .str.replace('\u00a0', '', regex=False)
        .str.replace(' ', '', regex=False)
        .str.replace(',', '.', regex=False)
        .str.strip()
    )
    yoy_num = pd.to_numeric(s, errors='coerce')
    non_null = yoy_num.dropna()
    if not non_null.empty and non_null.abs().max() <= 1.5:
        yoy_num = yoy_num * 100.0
    # Garde-fou contre d'éventuelles valeurs aberrantes hors [-500%, +5000%]
    yoy_num = yoy_num.where((yoy_num >= -500.0) & (yoy_num <= 5000.0))
    return yoy_num


def compute(df, cfg):
    d = df.copy()
    d['pvc'] = d['prop_pvf']
    vol_safe = d['vol'].replace(0, pd.NA)
    pvf_safe = d['pvf'].replace(0, pd.NA)
    d['p_litre'] = d['pvf'] / vol_safe
    d['prop_p_litre'] = d['prop_pvf'] / vol_safe
    d['idx_pvf'] = (d['pvf'] / cfg['ref_pvf'] * 100).round(0).astype('Int64')
    d['idx_pl'] = (d['p_litre'] / cfg['ref_pl'] * 100).round(0).astype('Int64')
    d['idx_pl_prop'] = (d['prop_p_litre'] / cfg['ref_pl'] * 100).round(0).astype('Int64')
    d['hausse'] = d['prop_pvf'] - d['pvf']
    d['hausse_pct'] = d['hausse'] / pvf_safe
    d['role_simple'] = d['role'].apply(role_simple)
    d['statut'] = d.apply(lambda r: status_from_idx(r['idx_pl'], r['role_simple']), axis=1)
    return d


@st.cache_data(show_spinner=False)
def _build_catalog_lookup():
    rows = []
    for seg_key, seg_cfg in CATEGORIES.items():
        for item in seg_cfg['data']:
            rows.append({
                'Segment': seg_key, 'Marque': item['marque'], 'Format': item['format'],
                'Vol': float(item['vol']), 'Emb': _detect_emballage(item['format']),
                'PVC': float(item['prop_pvf']),
            })
    return pd.DataFrame(rows)


def _build_brand_patterns():
    patterns = [
        ('BOOST VITALITY', 'BOOST VITALITY'), ('BOOSTER', 'BOOST VITALITY'), ('BOOST', 'BOOST VITALITY'),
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


def _parse_volume_sku_file(uploaded_file, sheet_name=None):
    uploaded_file.seek(0)
    is_csv = uploaded_file.name.lower().endswith('.csv')
    raw = pd.read_csv(uploaded_file, header=None) if is_csv else pd.read_excel(uploaded_file, sheet_name=sheet_name, header=None)

    header_row = None
    for idx in range(min(10, len(raw))):
        vals = [str(v).strip().lower() for v in raw.iloc[idx].tolist()]
        has_art = any(k in v for v in vals for k in ('articles', 'article', 'sku', 'libelle', 'produit', 'format'))
        has_vol = any(k in v for v in vals for k in ('vente', 'hl', 'col', 'volume', 'vol', 'total'))
        if has_art and has_vol:
            header_row = idx
            break

    if header_row is not None:
        headers = [str(v).strip() for v in raw.iloc[header_row].tolist()]
        headers_l = [h.lower() for h in headers]

        art_idx = _find_col_index(headers_l, ['articles', 'article', 'sku', 'libelle', 'produit'])
        art_idx = 0 if art_idx is None else art_idx

        vol_idx = _find_col_index(headers_l, ['vente', 'col', 'hl', 'volume', 'vol', 'total'], exclude={art_idx})
        vol_idx = (1 if len(headers) > 1 else 0) if vol_idx is None else vol_idx

        yoy_idx = _find_col_index(headers_l, ['evol vente cols direct vs a-1', 'vs a-1', 'evol'], exclude={art_idx, vol_idx})
        pvc_col_idx = _find_col_index(headers_l, ['pvc', 'prix', 'price', 'tarif'], exclude={art_idx, vol_idx, yoy_idx})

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
        df_sku['YoY_pct_file'] = _parse_yoy_series(df_sku['YoY_raw']) if 'YoY_raw' in df_sku.columns else np.nan

        art_norm = df_sku['Article'].apply(_normalize)
        mask_noise = (df_sku['Article'] == '') | art_norm.isin({'NAN', 'TOTAL', 'TOTALGENERAL'}) | art_norm.str.startswith('FILTRESAPPLIQUES')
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
        return df_sku, True

    uploaded_file.seek(0)
    return (pd.read_csv(uploaded_file) if is_csv else pd.read_excel(uploaded_file, sheet_name=sheet_name)), False


# =============================================================================
# SIDEBAR & HEADER
# =============================================================================
with st.sidebar:
    st.markdown("### Simulateur OBPPC")
    cat_key = st.selectbox("Catégorie", options=list(CATEGORIES.keys()), format_func=lambda k: CATEGORIES[k]['label'])
    cfg = CATEGORIES[cat_key]
    df_raw = pd.DataFrame(cfg['data'])
    marques = st.multiselect("Marques", options=sorted(df_raw['marque'].unique()), default=sorted(df_raw['marque'].unique()))
    roles = st.multiselect("Rôles OBPPC", options=list(df_raw['role'].unique()), default=list(df_raw['role'].unique()))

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

df = df_raw[df_raw['marque'].isin(marques) & df_raw['role'].isin(roles)].reset_index(drop=True)
if df.empty:
    st.warning("Aucune référence à afficher avec ces filtres.")
    st.stop()

_, _, _, _, tab5 = st.tabs(["Prix & Index", "Marges OLD PVC", "Marges NEW PVC", "Tarifs", "📈 Graphe Volume / Prix"])

with tab5:
    st.markdown("##### 📈 Cumul Star — Graphe en escalier Volume (col) & Valeur CA (Ar)")
    st.caption("YoY = moyenne simple de **Evol vente cols direct vs A-1** pour les mêmes prix · Croisement Volume / CA mis en évidence")
    vol_file = st.file_uploader(
        "Charger le fichier Volume / SKU (ex. data - 2026-12-21T165602.223.xlsx)",
        type=["xlsx", "xls", "csv"],
        key="vol_sku_uploader",
    )
    if vol_file is not None:
        sheet_choice = None
        if not vol_file.name.lower().endswith(".csv"):
            vol_file.seek(0)
            xls_vol = pd.ExcelFile(vol_file)
            sheet_choice = xls_vol.sheet_names[0] if len(xls_vol.sheet_names) == 1 else st.selectbox("Feuille Excel", xls_vol.sheet_names, key="vol_sheet_select")

        df_parsed, is_star_export = _parse_volume_sku_file(vol_file, sheet_name=sheet_choice)
        if is_star_export:
            df_v = df_parsed.dropna(subset=["PVC", "Volume_col"]).copy()
            df_v["Valeur_CA"] = df_v["PVC"] * df_v["Volume_col"]
        else:
            cols = list(df_parsed.columns)
            c1, c2, c3, c4, c5 = st.columns(5)
            col_seg = c1.selectbox("Segment", cols, index=0)
            col_marque = c2.selectbox("Marque", cols, index=0)
            col_pvc = c3.selectbox("PVC", cols, index=0)
            col_vol = c4.selectbox("Volume", cols, index=0)
            col_yoy = c5.selectbox("Evol vente cols direct vs A-1", ["(Aucune)"] + cols, index=0)
            df_v = pd.DataFrame({
                "Segment": df_parsed[col_seg].astype(str).str.strip(),
                "Marque": df_parsed[col_marque].astype(str).str.strip(),
                "Article": df_parsed[col_marque].astype(str).str.strip(),
                "PVC": pd.to_numeric(df_parsed[col_pvc], errors="coerce"),
                "Volume_col": pd.to_numeric(df_parsed[col_vol], errors="coerce"),
                "YoY_pct_file": _parse_yoy_series(df_parsed[col_yoy]) if col_yoy != "(Aucune)" else np.nan,
            }).dropna(subset=["PVC", "Volume_col"])
            df_v["Valeur_CA"] = df_v["PVC"] * df_v["Volume_col"]

        if not df_v.empty:
            f1, f2, f3, f4 = st.columns(4)
            sel_segs = f1.multiselect("Segment", sorted(df_v["Segment"].unique()), default=sorted(df_v["Segment"].unique()), key="vol_filter_seg")
            df_seg = df_v[df_v["Segment"].isin(sel_segs)]
            sel_brands = f2.multiselect("Marque", sorted(df_seg["Marque"].unique()), default=sorted(df_seg["Marque"].unique()), key="vol_filter_brand")
            ca_cumul_mode = f3.selectbox("Mode cumul CA", ["Pourcentage (%)", "Valeur CA (Ar)"], key="ca_cumul_mode_select")
            ca_cumul_dir = f4.selectbox("Sens cumul CA", ["Gauche → Droite", "Droite → Gauche"], key="ca_cumul_dir_select")

            c_opt1, c_opt2, c_opt3, c_opt4 = st.columns(4)
            show_vol_labels = c_opt1.checkbox("Étiquettes Volume", value=True, key="show_vol_labels")
            show_ca_labels = c_opt2.checkbox("Étiquettes CA", value=True, key="show_ca_labels")
            show_yoy = c_opt3.checkbox("Afficher YoY moyen", value=True, key="show_yoy_labels")
            highlight_cross = c_opt4.checkbox("Mettre en évidence le croisement", value=True, key="highlight_cross")

            df_plot = df_seg[df_seg["Marque"].isin(sel_brands)].copy()
            if not df_plot.empty:
                # Moyenne simple de "Evol vente cols direct vs A-1" pour les mêmes prix (PVC)
                agg_plot = (
                    df_plot.groupby("PVC", as_index=False)
                    .agg(
                        Volume_col=("Volume_col", "sum"),
                        Valeur_CA=("Valeur_CA", "sum"),
                        YoY_moy_pct=("YoY_pct_file", "mean"),
                    )
                    .sort_values("PVC", ascending=True)
                    .reset_index(drop=True)
                )
                total_vol = agg_plot["Volume_col"].sum()
                total_val = agg_plot["Valeur_CA"].sum()
                agg_plot["Vol_pct"] = agg_plot["Volume_col"] / total_vol * 100.0
                agg_plot["Cumul_Vol_pct"] = agg_plot["Vol_pct"].cumsum()

                cumul_ca_val = agg_plot["Valeur_CA"].cumsum() if ca_cumul_dir == "Gauche → Droite" else agg_plot["Valeur_CA"].iloc[::-1].cumsum().iloc[::-1]
                if ca_cumul_mode == "Pourcentage (%)":
                    agg_plot["Cumul_CA"] = cumul_ca_val / total_val * 100.0 if total_val > 0 else 0.0
                    y2_label = "Cumul CA (%)"
                else:
                    agg_plot["Cumul_CA"] = cumul_ca_val
                    y2_label = "Cumul CA (Ar)"

                plt.style.use("dark_background")
                fig, ax1 = plt.subplots(figsize=(13.6, 6.4))
                fig.patch.set_facecolor("#0B1718")
                ax1.set_facecolor("#0B1718")

                x_vals = agg_plot["PVC"].to_numpy(dtype=float)
                y_vol = agg_plot["Cumul_Vol_pct"].to_numpy(dtype=float)
                y_ca = agg_plot["Cumul_CA"].to_numpy(dtype=float)

                step_line = ax1.step(x_vals, y_vol, where="post", color="#5EEAD4", linewidth=2.4, label="Cumul Volume (% col)")
                ax1.fill_between(x_vals, y_vol, step="post", color="#5EEAD4", alpha=0.14)
                ax1.set_xlabel("PVC (Ar)", color="#E8F0ED")
                ax1.set_ylabel("Cumul Volume (% col)", color="#5EEAD4")
                ax1.tick_params(axis="y", colors="#5EEAD4")
                ax1.tick_params(axis="x", colors="#E8F0ED")
                ax1.grid(axis="y", linestyle="--", alpha=0.2, color="#9CB4AA")
                ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", " ")))

                ax2 = ax1.twinx()
                ca_line = ax2.step(x_vals, y_ca, where="post", color="#FBBF24", linewidth=2.2, linestyle="--", label=f"{y2_label} ({ca_cumul_dir})")
                ax2.set_ylabel(y2_label, color="#FBBF24")
                ax2.tick_params(axis="y", colors="#FBBF24")

                crossings = []
                if ca_cumul_mode == "Pourcentage (%)" and len(x_vals) > 1:
                    for i in range(len(x_vals) - 1):
                        d0 = y_vol[i] - y_ca[i]
                        d1 = y_vol[i + 1] - y_ca[i + 1]
                        if d0 == 0:
                            crossings.append((x_vals[i], y_vol[i]))
                        elif (d0 < 0 and d1 > 0) or (d0 > 0 and d1 < 0):
                            crossings.append((x_vals[i + 1], 0.5 * (y_vol[i + 1] + y_ca[i + 1])))

                def _fmt_yoy(v):
                    return "—" if pd.isna(v) else f"{v:+.1f}%"

                step_stride = max(1, len(x_vals) // 10)
                if show_vol_labels:
                    for i in range(len(x_vals)):
                        if i not in (0, len(x_vals) - 1) and (i % step_stride != 0):
                            continue
                        xv, yv, yoy_v = x_vals[i], y_vol[i], agg_plot["YoY_moy_pct"].iloc[i]
                        txt = f"{int(xv):,} Ar · {yv:.0f}%" + (f" · YoY {_fmt_yoy(yoy_v)}" if show_yoy else "")
                        dy = -18 if (i % 2 == 1 or yv > 90) else 14
                        ax1.annotate(
                            txt.replace(",", " "),
                            xy=(xv, yv), xytext=(0, dy), textcoords="offset points",
                            ha="center", fontsize=7.2, color="#5EEAD4",
                            bbox=dict(boxstyle="round,pad=0.2", fc="#0B1718", ec="#5EEAD4", lw=0.5, alpha=0.92),
                        )

                if show_ca_labels:
                    ca_max = max(float(np.max(np.abs(y_ca))), 1.0)
                    for i in range(len(x_vals)):
                        if i not in (0, len(x_vals) - 1) and (i % step_stride != 0):
                            continue
                        xv, yc, yoy_v = x_vals[i], y_ca[i], agg_plot["YoY_moy_pct"].iloc[i]
                        val_txt = f"{yc:.0f}%" if ca_cumul_mode == "Pourcentage (%)" else (f"{yc/1e6:.1f}M" if abs(yc) >= 1e6 else f"{yc/1e3:.0f}k")
                        txt = f"{int(xv):,} Ar · {val_txt}" + (f" · YoY {_fmt_yoy(yoy_v)}" if show_yoy else "")
                        dy = -26 if (i % 2 == 0 or yc / ca_max > 0.88) else 22
                        ax2.annotate(
                            txt.replace(",", " "),
                            xy=(xv, yc), xytext=(0, dy), textcoords="offset points",
                            ha="center", fontsize=7.2, color="#FBBF24",
                            bbox=dict(boxstyle="round,pad=0.2", fc="#0B1718", ec="#FBBF24", lw=0.5, alpha=0.92),
                        )

                if highlight_cross and crossings:
                    for idx_c, (xc, yc) in enumerate(crossings):
                        ax1.axvline(xc, color="#FF4D4D", linestyle=":", linewidth=1.6, alpha=0.9)
                        ax1.scatter([xc], [yc], s=180, facecolors="none", edgecolors="#FF4D4D", linewidths=2.2, zorder=7)
                        ax1.scatter([xc], [yc], s=48, color="#FF4D4D", zorder=8)
                        ax1.annotate(
                            f"Croisement · {int(xc):,} Ar ({yc:.0f}%)".replace(",", " "),
                            xy=(xc, yc), xytext=(14, 14 if idx_c % 2 == 0 else -20),
                            textcoords="offset points", ha="left", va="center",
                            fontsize=8.2, fontweight="bold", color="#FFFFFF",
                            arrowprops=dict(arrowstyle="->", color="#FF4D4D", lw=1.4),
                            bbox=dict(boxstyle="round,pad=0.32", fc="#2A0E12", ec="#FF4D4D", lw=1.2),
                            zorder=9,
                        )

                ax1.set_ylim(0, max(118, float(np.max(y_vol)) * 1.18))
                if ca_cumul_mode == "Pourcentage (%)":
                    ax2.set_ylim(0, max(118, float(np.max(y_ca)) * 1.18))

                lines = step_line + ca_line
                labels = [l.get_label() for l in lines]
                if highlight_cross and crossings:
                    lines.append(Line2D([0], [0], marker="o", color="none", markerfacecolor="#FF4D4D", markeredgecolor="#FFFFFF", markersize=7))
                    labels.append("Croisement Volume / CA")
                ax1.legend(lines, labels, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3 if (highlight_cross and crossings) else 2, frameon=True, facecolor="#111F21", edgecolor="#2D4040")
                fig.tight_layout()
                st.pyplot(fig, width="stretch")
                plt.close(fig)

                st.dataframe(
                    agg_plot.rename(columns={
                        "PVC": "PVC (Ar)",
                        "Volume_col": "Volume (col)",
                        "Valeur_CA": "Valeur CA (Ar)",
                        "YoY_moy_pct": "YoY moyen (Evol vente cols direct vs A-1 %)",
                        "Vol_pct": "Part Vol (%)",
                        "Cumul_Vol_pct": "Cumul Vol (%)",
                        "Cumul_CA": y2_label,
                    }),
                    width="stretch",
                    hide_index=True,
                )

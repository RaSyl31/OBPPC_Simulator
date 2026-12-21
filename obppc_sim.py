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

        /* HERO BANNER */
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

        /* KPI TILES */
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

        /* ONGLETS */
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

        /* TABLEAUX OBPPC & TARIFS */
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
    'Beaufort':       'beaufort.png',
    'Gold':           'gold.png',
    'THB':            'thb.png',
    'Queen':          'queen.png',
    'Fresh':          'fresh.png',
    'COCA':           'coca.png',
    'WOCO':           'woco.png',
    'FANTA':          'fanta.png',
    'CAPRICE':        'caprice.png',
    'TONIC':          'tonic.png',
    'Cristal':        'cristal.png',
    'RANOVISY':       'ranovisy.png',
    'VISY GASY':      'visy_gasy.png',
    'Eau vive':       'eau_vive.png',
    'Cristalline':    'cristalline.png',
    'OLYMPIKO':       'olympiko.png',
    'NATUR EAU':      'natur_eau.png',
    'Red Bull':       'red_bull.png',
    'Monster':        'monster.png',
    'FOSA':           'fosa.png',
    'XXL':            'xxl.png',
    'DYNAMIC':        'dynamic.png',
    'BOOST VITALITY': 'boost_vitality.png',
}

BRAND_LOGOS = {
    'Beaufort':       {'color': '#c9a227', 'init': 'B'},
    'Gold':           {'color': '#d4a017', 'init': 'G'},
    'THB':            {'color': '#0e7490', 'init': 'T'},
    'Queen':          {'color': '#9d174d', 'init': 'Q'},
    'Fresh':          {'color': '#16a34a', 'init': 'F'},
    'COCA':           {'color': '#dc2626', 'init': 'C'},
    'WOCO':           {'color': '#7c3aed', 'init': 'W'},
    'FANTA':          {'color': '#ea580c', 'init': 'F'},
    'CAPRICE':        {'color': '#db2777', 'init': 'C'},
    'TONIC':          {'color': '#0891b2', 'init': 'T'},
    'Cristal':        {'color': '#0284c7', 'init': 'C'},
    'RANOVISY':       {'color': '#2563eb', 'init': 'R'},
    'VISY GASY':      {'color': '#059669', 'init': 'V'},
    'Eau vive':       {'color': '#0ea5e9', 'init': 'E'},
    'Cristalline':    {'color': '#38bdf8', 'init': 'C'},
    'OLYMPIKO':       {'color': '#1d4ed8', 'init': 'O'},
    'NATUR EAU':      {'color': '#65a30d', 'init': 'N'},
    'Red Bull':       {'color': '#1e3a8a', 'init': 'RB'},
    'Monster':        {'color': '#166534', 'init': 'M'},
    'FOSA':           {'color': '#b91c1c', 'init': 'F'},
    'XXL':            {'color': '#7c2d12', 'init': 'X'},
    'DYNAMIC':        {'color': '#a21caf', 'init': 'D'},
    'BOOST VITALITY': {'color': '#ca8a04', 'init': 'B'},
}

DEFAULT_LOGO = {'color': '#64748b', 'init': '?'}

# =============================================================================
# CHARGEMENT DES LOGOS (Marques + Logo STAR)
# =============================================================================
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
    return (
        f'<div class="{css_class}" style="display:flex;align-items:center;justify-content:center;'
        f'color:#CE2424;font-weight:800;font-size:1.35rem;letter-spacing:0.08em;">STAR</div>'
    )


def brand_logo_html(marque):
    filename = LOGO_FILES.get(marque)
    b64 = _load_logo_b64(filename) if filename else None
    if b64:
        return (
            f'<img class="brand-logo" '
            f'src="data:image/png;base64,{b64}" '
            f'alt="{marque}" />'
        )
    info = BRAND_LOGOS.get(marque, DEFAULT_LOGO)
    return (
        f'<span class="brand-logo-fallback" '
        f'style="background:{info["color"]};">{info["init"]}</span>'
    )


# =============================================================================
# DONNÉES — BI / BG / EAUX / ENERGY
# Convention : pvf = OLD PVC · prop_pvf = pvc = NEW PVC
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

# =============================================================================
# CONFIGURATION PAR CATÉGORIE
# =============================================================================
CATEGORIES = {
    'BI': {
        'label': 'BI — Bière',
        'data': DATA_BI,
        'ref_pvf': 4500,
        'ref_pl': 4500 / 0.65,
        'ref_label_pvf': 'THB Pilsener 65 cl VER',
        'ref_label_pl': 'THB Pilsener 65 cl VER',
        'star_brands': None,
        'has_competitors': False,
    },
    'BG': {
        'label': 'BG — Boissons Gazeuses',
        'data': DATA_BG,
        'ref_pvf': 2000,
        'ref_pl': 2000 / 0.50,
        'ref_label_pvf': 'CAPRICE PET 50 cl',
        'ref_label_pl': 'CAPRICE PET 50 cl',
        'star_brands': {'WOCO', 'CAPRICE', 'TONIC'},
        'has_competitors': True,
    },
    'EAUX': {
        'label': 'EAUX — Eaux',
        'data': DATA_EAUX,
        'ref_pvf': 2100,
        'ref_pl': 2100 / 1.00,
        'ref_label_pvf': 'Cristalline 100 cl PET',
        'ref_label_pl': 'Cristalline 100 cl PET',
        'star_brands': {'Cristal', 'Cristalline', 'Eau vive'},
        'has_competitors': True,
    },
    'ENERGY': {
        'label': 'ENERGY — Boissons Énergisantes',
        'data': DATA_ENERGY,
        'ref_pvf': 3500,
        'ref_pl': 3500 / 0.35,
        'ref_label_pvf': 'XXL PET 35 cl',
        'ref_label_pl': 'XXL PET 35 cl',
        'star_brands': {'XXL', 'FOSA', 'BOOST VITALITY'},
        'has_competitors': True,
    },
}

# =============================================================================
# HELPERS
# =============================================================================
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
    if r.startswith('Upscale'):   return 'Upscale'
    if r.startswith('Entry'):     return 'Entry'
    if r.startswith('Frequency'): return 'Frequency'
    if r.startswith('Upsize'):    return 'Upsize'
    return 'Autre'


def status_from_idx(idx, role):
    if pd.isna(idx):          return '—'
    if role == 'Entry':       return 'OK' if 101 <= idx <= 110 else 'KO'
    if role == 'Frequency':   return 'OK' if idx == 100 else 'KO'
    if role == 'Upsize':      return 'OK' if 90 <= idx <= 99 else 'KO'
    if role == 'Upscale':     return 'OK' if idx >= 111 else 'KO'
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
    if star_brands is None or marque in star_brands:
        name = f'<span class="brand-star">{marque}</span>'
    else:
        name = f'<span class="brand-comp">{marque}</span>'
    return f'{logo}{name}'


def brand_tag(marque, star_brands):
    if star_brands is None or marque in star_brands:
        return '<span class="tag tag-star">STAR</span>'
    return '<span class="tag tag-comp">CONCUR</span>'


def _detect_emballage(format_str):
    f = str(format_str).upper()
    if 'FUT' in f: return 'FUT'
    if 'PET' in f: return 'PET'
    if 'CAN' in f: return 'CAN'
    if 'VER' in f or 'VERRE' in f: return 'VERRE'
    if 'VC' in f:  return 'VERRE'
    return None


def _normalize(s):
    s = str(s).upper().strip()
    s = (s.replace(' ', '')
          .replace("'", '')
          .replace('’', '')
          .replace('-', '')
          .replace('_', ''))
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
    yoy_num = pd.to_numeric(s, errors='coerce')
    non_null = yoy_num.dropna()
    if not non_null.empty and non_null.abs().max() <= 1.5:
        yoy_num = yoy_num * 100.0
    return yoy_num


# =============================================================================
# CALCUL
# =============================================================================
def compute(df, cfg):
    d = df.copy()
    d['pvc'] = d['prop_pvf']
    vol_safe = d['vol'].replace(0, pd.NA)
    pvf_safe = d['pvf'].replace(0, pd.NA)
    d['p_litre'] = d['pvf'] / vol_safe
    d['prop_p_litre'] = d['prop_pvf'] / vol_safe
    ref_pvf = cfg['ref_pvf']
    ref_pl = cfg['ref_pl']
    d['idx_pvf'] = (d['pvf'] / ref_pvf * 100).round(0).astype('Int64')
    d['idx_pl'] = (d['p_litre'] / ref_pl * 100).round(0).astype('Int64')
    d['idx_pl_prop'] = (d['prop_p_litre'] / ref_pl * 100).round(0).astype('Int64')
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
    if cfg['star_brands'] is None:
        d['type'] = 'STAR'
    else:
        d['type'] = d['marque'].apply(lambda m: 'STAR' if m in cfg['star_brands'] else 'Concurrent')
    return d


# =============================================================================
# CATALOGUE GLOBAL POUR ENRICHIR LE FICHIER VOLUME/SKU
# =============================================================================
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
                'norm_fmt': _normalize(item['format']),
            })
    return pd.DataFrame(rows)


def _build_brand_patterns():
    patterns = [
        ('BOOST VITALITY', 'BOOST VITALITY'),
        ('BOOSTER', 'BOOST VITALITY'),
        ('BOOST', 'BOOST VITALITY'),
        ('WORLD COLA', 'WOCO'),
        ('WOCO', 'WOCO'),
        ('COCA COLA', 'COCA'),
        ('COCA', 'COCA'),
        ('THB FRESH', 'Fresh'),
        ('FRESH', 'Fresh'),
        ('CRISTALLINE', 'Cristalline'),
        ('CRISTAL', 'Cristal'),
        ('RANO VISY', 'RANOVISY'),
        ('RANOVISY', 'RANOVISY'),
        ('VISY GASY', 'VISY GASY'),
        ('EAU VIVE', 'Eau vive'),
        ("NATUR'EAU", 'NATUR EAU'),
        ('NATUR EAU', 'NATUR EAU'),
        ('QUEENS', 'Queen'),
        ('QUEEN', 'Queen'),
        ('BEAUFORT', 'Beaufort'),
        ('GOLD', 'Gold'),
        ('THB', 'THB'),
        ('FANTA', 'FANTA'),
        ('CAPRICE', 'CAPRICE'),
        ('TONIC', 'TONIC'),
        ('OLYMPIKO', 'OLYMPIKO'),
        ('RED BULL', 'Red Bull'),
        ('MONSTER', 'Monster'),
        ('FOSA', 'FOSA'),
        ('XXL', 'XXL'),
        ('DYNAMIC', 'DYNAMIC'),
    ]
    return sorted(patterns, key=lambda x: len(_normalize(x[0])), reverse=True)


def _extract_volume_l(article_str):
    match = re.search(r'(\d+(?:[.,]\d+)?)\s*(CL|L)\b', str(article_str).upper())
    if not match:
        return None
    val = float(match.group(1).replace(',', '.'))
    unit = match.group(2)
    return val / 100.0 if unit == 'CL' else val


def _find_col_index(headers_lower, candidates, exclude=None):
    exclude = set(exclude or [])
    for kw in candidates:
        for i, h in enumerate(headers_lower):
            if i in exclude:
                continue
            if kw in h:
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

        a1_idx = _find_col_index(headers_l, ['a-1', 'n-1', '2025', 'prec', 'precedent', 'py', 'ly'], exclude={art_idx, vol_idx})
        yoy_idx = _find_col_index(
            headers_l,
            ['yoy', 'evo', 'evol', 'var', 'croissance', 'vs a-1', 'vs n-1'],
            exclude={art_idx, vol_idx, a1_idx} if a1_idx is not None else {art_idx, vol_idx},
        )
        pvc_col_idx = _find_col_index(headers_l, ['pvc', 'prix', 'price', 'tarif'], exclude={art_idx, vol_idx, a1_idx, yoy_idx})

        selected_cols = [art_idx, vol_idx]
        col_names = ['Article', 'Volume_col']
        if a1_idx is not None:
            selected_cols.append(a1_idx)
            col_names.append('Volume_A1')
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

        df_sku['Volume_A1'] = pd.to_numeric(df_sku['Volume_A1'], errors='coerce') if 'Volume_A1' in df_sku.columns else np.nan
        df_sku['YoY_pct_file'] = _parse_yoy_series(df_sku['YoY_raw']) if 'YoY_raw' in df_sku.columns else np.nan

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
        return df_sku, True

    uploaded_file.seek(0)
    return (pd.read_csv(uploaded_file) if is_csv else pd.read_excel(uploaded_file, sheet_name=sheet_name)), False


# =============================================================================
# SESSION STATE INIT
# =============================================================================
if 'pap_max_data' not in st.session_state:
    st.session_state.pap_max_data = {}
if 'commentaires' not in st.session_state:
    st.session_state.commentaires = {}

# =============================================================================
# SIDEBAR
# =============================================================================
with st.sidebar:
    st.markdown("### Simulateur OBPPC")
    st.caption("Occasion · Brand · Package · Price · Channel")
    st.markdown("---")
    cat_key = st.selectbox(
        "Catégorie",
        options=list(CATEGORIES.keys()),
        format_func=lambda k: CATEGORIES[k]['label'],
    )
    cfg = CATEGORIES[cat_key]
    df_raw = pd.DataFrame(cfg['data'])
    marques = st.multiselect(
        "Marques",
        options=sorted(df_raw['marque'].unique()),
        default=sorted(df_raw['marque'].unique()),
    )
    roles = st.multiselect(
        "Rôles OBPPC",
        options=list(df_raw['role'].unique()),
        default=list(df_raw['role'].unique()),
    )
    st.markdown("---")
    if st.button("Réinitialiser", width="stretch"):
        for k in list(st.session_state.keys()):
            if (
                k.startswith('prop_editor')
                or k.startswith('pap_editor')
                or k.startswith('comment_editor')
                or k.startswith('prix_index_editor')
                or k in ('commentaires', 'pap_max_data')
            ):
                del st.session_state[k]
        st.rerun()
    st.markdown("---")
    st.markdown("##### Cibles index P/L")
    for r, target in ROLE_TARGET.items():
        ck = [k for k in ROLE_COLORS if k.startswith(r)]
        color = ROLE_COLORS[ck[0]] if ck else '#64748b'
        st.markdown(
            f"<div style='font-size:0.72rem; color:#E6F2EC; margin-bottom:3px;'>"
            f"<span class='role-dot' style='background:{color};'></span>"
            f"<b>{r}</b> — {target}</div>",
            unsafe_allow_html=True,
        )
    st.markdown("---")
    st.markdown(
        f"<div style='font-size:0.68rem; color:#9CB4AA; line-height:1.6;'>"
        f"<b style='color:#5EEAD4;'>Références d'index</b><br>"
        f"• Index <b>OLD PVC</b> : {cfg['ref_label_pvf']}<br>"
        f"• Index <b>P/L</b> : {cfg['ref_label_pl']}"
        f"</div>",
        unsafe_allow_html=True,
    )

# =============================================================================
# HEADER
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
st.caption(
    f"Catégorie active : **{cfg['label']}** · "
    f"Index OLD PVC → {cfg['ref_label_pvf']} · "
    f"Index P/L → {cfg['ref_label_pl']}"
)

# =============================================================================
# FILTRAGE
# =============================================================================
df = df_raw[
    df_raw['marque'].isin(marques) & df_raw['role'].isin(roles)
].reset_index(drop=True)

if df.empty:
    st.warning("Aucune référence à afficher avec ces filtres.")
    st.stop()

# =============================================================================
# SECTION PAP — Import CR PANEL (Excel) / Saisie manuelle
# =============================================================================
st.markdown("### PAP — Prix d'Achat Produit")
st.markdown(
    '<div class="pap-info">'
    '<b style="color:#5EEAD4;">💡 Logique PAP</b><br>'
    '• <b>PAP min</b> = <b>NEW PVC</b> (01/12/2026)<br>'
    '• <b>PAP max</b> = colonne <code>Prix de vente</code> du fichier '
    '<b>CR PANEL</b> (feuille <code>Saisie</code>), agrégée par SKU.'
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
    uploaded = st.file_uploader(
        "Charger le fichier CR PANEL (Excel)",
        type=['xlsx', 'xls'],
        help="Feuille 'Saisie' avec colonnes : Nom Produit, Format (en cl), Emballage, Prix de vente",
    )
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
                    mask = (
                        df_cr['nom_norm'].str.contains(re.escape(nom_cr_norm), case=False, na=False)
                        & (df_cr['format_cl'] == vol_cl)
                    )
                    if emb_obppc:
                        mask &= (df_cr['emballage'] == emb_obppc)
                    match = df_cr[mask]
                    if not match.empty:
                        pap_max_dict[(row['marque'], format_obppc)] = float(match['prix_vente'].max())
                    else:
                        non_trouves.append(f"{row['marque']} | {format_obppc}")
                st.session_state.pap_max_data = pap_max_dict
                if pap_max_dict:
                    st.success(f"✅ {len(pap_max_dict)} PAP max trouvés dans le CR PANEL.")
                else:
                    st.warning("Aucun PAP max trouvé. Vérifie les correspondances.")
                if non_trouves:
                    with st.expander(f"⚠️ {len(non_trouves)} SKU sans correspondance"):
                        for s in non_trouves:
                            st.text(s)
        except Exception as e:
            st.error(f"Erreur de lecture du fichier Excel : {e}")

with pap_tab2:
    st.caption("Saisissez les PAP max directement. Le PAP min est égal au NEW PVC.")
    pap_edit_rows = [{
        'marque': row['marque'],
        'format': row['format'],
        'pvc': row['prop_pvf'],
        'pap_min': row['prop_pvf'],
        'pap_max': int(st.session_state.pap_max_data.get((row['marque'], row['format']), 0) or 0),
    } for _, row in df.iterrows()]
    pap_edit_df = pd.DataFrame(pap_edit_rows)
    pap_edited = st.data_editor(
        pap_edit_df,
        column_config={
            'marque': st.column_config.TextColumn("Marque", disabled=True, width=100),
            'format': st.column_config.TextColumn("Format", disabled=True, width=220),
            'pvc': st.column_config.NumberColumn("NEW PVC", disabled=True, format="%d", width=100),
            'pap_min': st.column_config.NumberColumn("PAP min (=NEW PVC)", disabled=True, format="%d", width=130),
            'pap_max': st.column_config.NumberColumn("PAP max (Ar)", min_value=0, step=50, format="%d", width=130),
        },
        hide_index=True,
        width="stretch",
        num_rows="fixed",
        height=min(400, 80 + 36 * len(pap_edit_df)),
        key=f"pap_editor_{cat_key}",
    )
    for _, r in pap_edited.iterrows():
        st.session_state.pap_max_data[(r['marque'], r['format'])] = float(r['pap_max'])

# =============================================================================
# ÉDITEUR PRIX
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
            'pvc': st.column_config.NumberColumn("PVC (NEW)", min_value=0, step=10, format="%d", width=90),
        },
        hide_index=True,
        width="stretch",
        num_rows="fixed",
        height=min(500, 80 + 36 * len(editable)),
        key=f"prop_editor_{cat_key}",
    )
    for col in ['role', 'vol', 'commentaire']:
        edited[col] = df[col].reset_index(drop=True).values

d = compute(edited, cfg)
d['pap_min'] = d['pvc']
d['pap_max'] = d.apply(lambda r: st.session_state.pap_max_data.get((r['marque'], r['format']), 0), axis=1)
d['marge_pdv_pap_min'] = d['pap_min'] - d['pvc']
d['marge_pdv_pap_min_pct'] = d['marge_pdv_pap_min'] / d['pvc'].replace(0, pd.NA)
d['marge_pdv_pap_max'] = d['pap_max'] - d['pvc']
d['marge_pdv_pap_max_pct'] = d['marge_pdv_pap_max'] / d['pvc'].replace(0, pd.NA)
d['commentaire'] = d.apply(
    lambda r: st.session_state.commentaires.get((r['marque'], r['format']), r.get('commentaire', '')),
    axis=1,
)

# =============================================================================
# KPI
# =============================================================================
n_ok = int((d['statut'] == 'OK').sum())
n_total = len(d)
taux = n_ok / n_total * 100 if n_total else 0
n_pap = int((d['pap_max'] > 0).sum())
hausse_moy_txt = safe_signed_pct(d['hausse_pct'])

if cfg['has_competitors']:
    n_star = int((d['type'] == 'STAR').sum())
    n_comp = int((d['type'] == 'Concurrent').sum())
    kpi_html = f"""
    <div class="kpi-band">
        <div class="kpi-tile"><div class="lab">SKU STAR</div><div class="val">{n_star}</div></div>
        <div class="kpi-tile"><div class="lab">SKU Concurrents</div><div class="val">{n_comp}</div></div>
        <div class="kpi-tile"><div class="lab">Conformes</div><div class="val" style="color:{'#34D399' if taux>=70 else '#d29922' if taux>=40 else '#F87171'};">{n_ok}/{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Hausse moyenne</div><div class="val">{hausse_moy_txt}</div></div>
        <div class="kpi-tile"><div class="lab">PAP renseignés</div><div class="val">{n_pap}/{n_total}</div></div>
    </div>
    """
else:
    marge_ds_moy_txt = safe_mean_pct(d['marge_ds_pct'])
    kpi_html = f"""
    <div class="kpi-band">
        <div class="kpi-tile"><div class="lab">Références</div><div class="val">{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Conformes</div><div class="val" style="color:{'#34D399' if taux>=70 else '#d29922' if taux>=40 else '#F87171'};">{n_ok}/{n_total}</div></div>
        <div class="kpi-tile"><div class="lab">Hausse moyenne</div><div class="val">{hausse_moy_txt}</div></div>
        <div class="kpi-tile"><div class="lab">Marge DS moy.</div><div class="val">{marge_ds_moy_txt}</div></div>
        <div class="kpi-tile"><div class="lab">PAP renseignés</div><div class="val">{n_pap}/{n_total}</div></div>
    </div>
    """
st.markdown(kpi_html, unsafe_allow_html=True)

# =============================================================================
# TABLEAU PRINCIPAL
# =============================================================================
st.markdown("### Vue d'ensemble")
html = [
    '<table class="obppc"><thead><tr>',
    '<th class="left">Marque</th>', '<th class="left">Rôle</th>', '<th class="left">Format</th>',
    '<th>Vol (L)</th>', '<th>OLD PVC</th>', '<th>P/L OLD PVC</th>', '<th>Index P/L</th>',
    '<th>NEW PVC</th>', '<th>Hausse</th>', '<th>PAP min</th>', '<th>PAP max</th>',
    '<th>Marge PDV/PAP max</th>', '</tr></thead><tbody>',
]
for _, row in d.iterrows():
    color = ROLE_COLORS.get(row['role'], '#64748b')
    statut_cls = 'ok' if row['statut'] == 'OK' else 'ko'
    hp_val = row['hausse_pct']
    if pd.notna(hp_val):
        hp = float(hp_val) * 100
        hausse_color = '#34D399' if hp > 0 else '#9CB4AA' if hp == 0 else '#F87171'
        hausse_txt = f"{fmt(row['hausse'])} ({hp:+.1f}%)"
    else:
        hausse_color = '#9CB4AA'
        hausse_txt = '—'
    pap_min_txt = fmt(row['pap_min'])
    if row['pap_max'] > 0:
        pap_max_txt = fmt(row['pap_max'])
        marge_pap = safe_pct(row['marge_pdv_pap_max_pct'])
    else:
        pap_max_txt = '<span class="muted">—</span>'
        marge_pap = '<span class="muted">—</span>'
    html.append(
        '<tr>'
        f'<td class="left bold">{brand_name_html(row["marque"], cfg["star_brands"])}</td>'
        f'<td class="left"><span class="role-dot" style="background:{color};"></span>{row["role"]}</td>'
        f'<td class="left">{row["format"]}</td>'
        f'<td class="center">{row["vol"]:.2f}</td>'
        f'<td class="bold">{fmt(row["pvf"])}</td>'
        f'<td>{fmt(row["p_litre"])}</td>'
        f'<td class="{statut_cls}">{fmt(row["idx_pl"])} ●</td>'
        f'<td class="bold">{fmt(row["prop_pvf"])}</td>'
        f'<td style="color:{hausse_color};">{hausse_txt}</td>'
        f'<td>{pap_min_txt}</td>'
        f'<td>{pap_max_txt}</td>'
        f'<td class="muted">{marge_pap}</td>'
        '</tr>'
    )
html.append('</tbody></table>')
st.markdown(''.join(html), unsafe_allow_html=True)

# =============================================================================
# ANALYSE CONCURRENTIELLE
# =============================================================================
if cfg['has_competitors']:
    st.markdown("---")
    st.markdown("### Analyse concurrentielle")
    st.caption("Comparaison STAR vs Concurrents sur le prix au litre moyen.")
    ref_pl = cfg['ref_pl']
    agg = d.groupby('type')['p_litre'].mean().round(0)
    c1, c2 = st.columns(2)
    with c1:
        star_val = agg.get('STAR', 0)
        star_val = 0 if pd.isna(star_val) else star_val
        st.markdown(f"""
        <div class="kpi-tile" style="padding:1rem 1.2rem;">
            <div class="lab">Prix / L moyen STAR</div>
            <div class="val" style="font-size:1.6rem; color:#5EEAD4;">{star_val:,.0f} Ar</div>
            <div style="font-size:0.75rem; color:#9CB4AA; margin-top:6px;">
                Index vs référence : {(star_val/ref_pl*100):.0f}
            </div>
        </div>
        """.replace(',', ' '), unsafe_allow_html=True)
    with c2:
        comp_val = agg.get('Concurrent', 0)
        comp_val = 0 if pd.isna(comp_val) else comp_val
        st.markdown(f"""
        <div class="kpi-tile" style="padding:1rem 1.2rem;">
            <div class="lab">Prix / L moyen Concurrents</div>
            <div class="val" style="font-size:1.6rem; color:#F3F7F5;">{comp_val:,.0f} Ar</div>
            <div style="font-size:0.75rem; color:#9CB4AA; margin-top:6px;">
                Index vs référence : {(comp_val/ref_pl*100):.0f}
            </div>
        </div>
        """.replace(',', ' '), unsafe_allow_html=True)

    st.markdown("##### Écart de positionnement par rôle")
    roles_present = [r for r in ['Entry', 'Frequency', 'Upsize', 'Upscale'] if r in d['role_simple'].unique()]
    for role in roles_present:
        sub = d[d['role_simple'] == role]
        s = sub[sub['type'] == 'STAR']['p_litre'].mean()
        c = sub[sub['type'] == 'Concurrent']['p_litre'].mean()
        if pd.isna(s) or pd.isna(c) or c == 0:
            continue
        ecart = (s - c) / c * 100
        color = '#F87171' if ecart > 15 else '#d29922' if ecart > 5 else '#34D399'
        sign = 'plus cher' if ecart > 0 else 'moins cher'
        st.markdown(
            f"<div style='padding:8px 12px; background:rgba(12, 34, 33, 0.72); "
            f"border-left:3px solid {color}; border-radius:6px; margin-bottom:6px;'>"
            f"<b style='color:#FFFFFF;'>{role}</b> — STAR est "
            f"<span style='color:{color}; font-weight:600;'>{abs(ecart):.0f}% {sign}</span> que la concurrence "
            f"<span style='color:#9CB4AA; font-size:0.8rem;'>"
            f"(STAR {fmt(s)} vs Concur. {fmt(c)} Ar/L)</span></div>",
            unsafe_allow_html=True,
        )

    st.markdown("---")
    st.markdown("##### Comparaison par contenance — tous formats confondus")
    st.caption("Regroupement par volume (L), trié du OLD PVC le plus bas au plus élevé.")
    for vol_ in sorted(d['vol'].unique()):
        sub = d[d['vol'] == vol_]
        if sub.empty:
            continue
        star_rows = sub[sub['type'] == 'STAR']
        comp_rows = sub[sub['type'] == 'Concurrent']
        star_pl = star_rows['p_litre'].max() if not star_rows.empty else None
        comp_pl = comp_rows['p_litre'].max() if not comp_rows.empty else None
        if star_pl is not None and comp_pl is not None and pd.notna(comp_pl) and comp_pl > 0:
            ecart = (star_pl - comp_pl) / comp_pl * 100
            if ecart > 15:
                ecart_color, ecart_label = '#F87171', f"STAR {ecart:+.0f}% plus cher"
            elif ecart > 5:
                ecart_color, ecart_label = '#d29922', f"STAR {ecart:+.0f}% plus cher"
            elif ecart < -5:
                ecart_color, ecart_label = '#34D399', f"STAR {ecart:+.0f}% moins cher"
            else:
                ecart_color, ecart_label = '#9CB4AA', "Positionnement aligné"
        elif star_pl is not None and comp_pl is None:
            ecart_color, ecart_label = '#5EEAD4', "Pas de concurrent sur cette contenance"
        elif star_pl is None and comp_pl is not None:
            ecart_color, ecart_label = '#7C928D', "STAR absent sur cette contenance"
        else:
            ecart_color, ecart_label = '#9CB4AA', "—"

        vol_cl = int(round(vol_ * 100))
        st.markdown(
            f"<div style='background:rgba(12, 34, 33, 0.72); border:1px solid rgba(142, 182, 155, 0.18); "
            f"border-radius:8px; padding:8px 12px; margin:14px 0 6px 0; "
            f"display:flex; justify-content:space-between; align-items:center;'>"
            f"<div style='font-weight:700; color:#FFFFFF; font-size:0.95rem;'>"
            f"📦 {vol_cl} cl <span style='color:#9CB4AA; font-weight:400; font-size:0.8rem;'>· {len(sub)} SKU</span></div>"
            f"<div style='font-size:0.75rem; color:{ecart_color}; font-weight:600;'>{ecart_label}</div></div>",
            unsafe_allow_html=True,
        )
        c_html = [
            '<table class="obppc"><thead><tr>',
            '<th class="left">Type</th>', '<th class="left">Marque</th>',
            '<th class="left">Format</th>', '<th class="left">Rôle</th>',
            '<th>OLD PVC</th>', '<th>P/L OLD PVC</th>', '<th>Index P/L</th>',
            '<th>PAP min</th>', '<th>PAP max</th>', '<th>Marge PDV/PAP max</th>',
            '</tr></thead><tbody>',
        ]
        for _, row in sub.sort_values('pvf', ascending=True).iterrows():
            type_label = brand_tag(row['marque'], cfg['star_brands'])
            statut_cls = 'ok' if row['statut'] == 'OK' else 'ko'
            role_color = ROLE_COLORS.get(row['role'], '#64748b')
            pap_min_txt = fmt(row['pap_min'])
            pap_max_txt = fmt(row['pap_max']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
            marge_pap = safe_pct(row['marge_pdv_pap_max_pct']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
            c_html.append(
                '<tr>'
                f'<td class="left">{type_label}</td>'
                f'<td class="left bold">{brand_name_html(row["marque"], cfg["star_brands"])}</td>'
                f'<td class="left">{row["format"]}</td>'
                f'<td class="left"><span class="role-dot" style="background:{role_color};"></span>{row["role"]}</td>'
                f'<td class="bold">{fmt(row["pvf"])}</td>'
                f'<td>{fmt(row["p_litre"])}</td>'
                f'<td class="{statut_cls}">{fmt(row["idx_pl"])}</td>'
                f'<td>{pap_min_txt}</td>'
                f'<td>{pap_max_txt}</td>'
                f'<td class="muted">{marge_pap}</td>'
                '</tr>'
            )
        c_html.append('</tbody></table>')
        st.markdown(''.join(c_html), unsafe_allow_html=True)

# =============================================================================
# DÉTAILS EN ONGLETS
# =============================================================================
st.markdown("### Détails par SKU")
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Prix & Index",
    "Marges OLD PVC",
    "Marges NEW PVC",
    "📊 Tarifs OLD / NEW PVC",
    "📈 Graphe Volume / Prix",
])

with tab1:
    html = [
        '<table class="obppc"><thead>',
        '<tr><th class="left" rowspan="2">Marque</th><th class="left" rowspan="2">Format</th>',
        '<th class="group-2026" colspan="4">OLD PVC</th>',
        '<th class="group-2027" colspan="4">NEW PVC</th>',
        '<th class="group-comment" rowspan="2">Commentaire</th></tr>',
        '<tr><th>OLD PVC</th><th>P/L</th><th>Idx PVC</th><th>Idx P/L</th>',
        '<th>NEW PVC</th><th>P/L</th><th>Idx P/L</th><th>Hausse</th></tr></thead><tbody>',
    ]
    for _, row in d.iterrows():
        statut_cls = 'ok' if row['statut'] == 'OK' else 'ko'
        hp_txt = safe_pct(row['hausse_pct'], 1)
        if pd.notna(row['hausse_pct']) and float(row['hausse_pct']) > 0:
            hp_txt = f"+{hp_txt}"
        html.append(
            '<tr>'
            f'<td class="left bold">{brand_name_html(row["marque"], cfg["star_brands"])}</td>'
            f'<td class="left">{row["format"]}</td>'
            f'<td>{fmt(row["pvf"])}</td><td>{fmt(row["p_litre"])}</td>'
            f'<td class="muted">{fmt(row["idx_pvf"])}</td><td class="{statut_cls}">{fmt(row["idx_pl"])}</td>'
            f'<td>{fmt(row["prop_pvf"])}</td><td>{fmt(row["prop_p_litre"])}</td>'
            f'<td class="muted">{fmt(row["idx_pl_prop"])}</td><td>{hp_txt}</td>'
            f'<td class="left muted">{row["commentaire"]}</td></tr>'
        )
    html.append('</tbody></table>')
    st.markdown(''.join(html), unsafe_allow_html=True)

    st.markdown("###### ✏️ Modifier les commentaires")
    st.caption("Cliquez dans la colonne Commentaire pour saisir ou modifier.")
    comment_df = pd.DataFrame([{
        'Marque': row['marque'],
        'Format': row['format'],
        'Commentaire': st.session_state.commentaires.get((row['marque'], row['format']), row.get('commentaire', '')),
    } for _, row in d.iterrows()])
    edited_comments = st.data_editor(
        comment_df,
        column_config={
            'Marque': st.column_config.TextColumn("Marque", disabled=True, width=120),
            'Format': st.column_config.TextColumn("Format", disabled=True, width=280),
            'Commentaire': st.column_config.TextColumn("Commentaire", width=650),
        },
        hide_index=True,
        width="stretch",
        num_rows="fixed",
        height=min(500, 80 + 36 * len(comment_df)),
        key=f"comment_editor_{cat_key}",
    )
    for _, r in edited_comments.iterrows():
        st.session_state.commentaires[(r['Marque'], r['Format'])] = r['Commentaire']
    d['commentaire'] = d.apply(
        lambda r: st.session_state.commentaires.get((r['marque'], r['format']), r.get('commentaire', '')),
        axis=1,
    )

with tab2:
    html = [
        '<table class="obppc"><thead><tr>',
        '<th class="left">Marque</th><th class="left">Format</th>',
        '<th>PVA</th><th>PV DS</th><th>Marge DS</th><th>Taux DS</th>',
        '<th>NEW PVC</th><th>PAP min</th><th>PAP max</th><th>Marge PDV/PAP max</th></tr></thead><tbody>',
    ]
    for _, row in d.iterrows():
        pap_min_txt = fmt(row['pap_min'])
        pap_max_txt = fmt(row['pap_max']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
        marge_pap = safe_pct(row['marge_pdv_pap_max_pct']) if row['pap_max'] > 0 else '<span class="muted">—</span>'
        html.append(
            '<tr>'
            f'<td class="left bold">{brand_name_html(row["marque"], cfg["star_brands"])}</td>'
            f'<td class="left">{row["format"]}</td>'
            f'<td>{fmt(row["pva"])}</td><td>{fmt(row["pv_ds"])}</td>'
            f'<td>{fmt(row["marge_ds"])}</td><td class="muted">{safe_pct(row["marge_ds_pct"])}</td>'
            f'<td>{fmt(row["pvc"])}</td><td>{pap_min_txt}</td><td>{pap_max_txt}</td>'
            f'<td class="muted">{marge_pap}</td></tr>'
        )
    html.append('</tbody></table>')
    st.markdown(''.join(html), unsafe_allow_html=True)

with tab3:
    html = [
        '<table class="obppc"><thead><tr>',
        '<th class="left">Marque</th><th class="left">Format</th>',
        '<th>PVA NEW</th><th>DS NEW</th><th>Marge NEW</th><th>Taux DS</th>',
        '<th>NEW PVC</th><th>Marge PDV NEW</th><th>Taux PDV NEW</th></tr></thead><tbody>',
    ]
    for _, row in d.iterrows():
        html.append(
            '<tr>'
            f'<td class="left bold">{brand_name_html(row["marque"], cfg["star_brands"])}</td>'
            f'<td class="left">{row["format"]}</td>'
            f'<td>{fmt(row["pva_2027"])}</td><td>{fmt(row["pv_ds_2027"])}</td>'
            f'<td>{fmt(row["marge_ds_2027"])}</td><td class="muted">{safe_pct(row["marge_ds_2027_pct"])}</td>'
            f'<td>{fmt(row["pvc_2027"])}</td><td>{fmt(row["marge_pdv_2027"])}</td>'
            f'<td class="muted">{safe_pct(row["marge_pdv_2027_pct"])}</td></tr>'
        )
    html.append('</tbody></table>')
    st.markdown(''.join(html), unsafe_allow_html=True)

with tab4:
    st.markdown("##### 📊 Tarifs — Matrice Marque × Format")
    st.caption("Mise à jour tarifaire STAR : **01/12/2026** (OLD PVC → NEW PVC)")
    st.caption("~~OLD PVC~~ barré en haut · **NEW PVC** en bas · Montants en **Ariary (Ar)**")
    brands_in_cat = sorted(df['marque'].unique())

    def _emb_of(fmt_str):
        f = str(fmt_str).upper()
        if 'FUT' in f: return 'FUT'
        if 'CAN' in f: return 'CAN'
        if 'VC' in f:  return 'VC'
        if 'PET' in f: return 'PET'
        if 'VER' in f or 'VERRE' in f: return 'VER'
        return '?'

    col_pairs = sorted(
        {(round(float(r['vol']), 2), _emb_of(r['format'])) for _, r in df.iterrows()},
        key=lambda x: (-x[0], x[1]),
    )
    html = ['<table class="tarif-table"><thead><tr><th class="corner">en Ariary</th>']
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
                pvf, prop_pvf = int(match.iloc[0]['pvf']), int(match.iloc[0]['prop_pvf'])
                pvf_txt, prop_txt = f"{pvf:,}".replace(',', ' '), f"{prop_pvf:,}".replace(',', ' ')
                cell = (
                    f'<div class="same-price">{pvf_txt}</div>'
                    if pvf == prop_pvf
                    else f'<div class="old-price">{pvf_txt}</div><div class="new-price">{prop_txt}</div>'
                )
            html.append(f'<td class="price-cell">{cell}</td>')
        html.append('</tr>')
    html.append('</tbody></table>')
    st.markdown(''.join(html), unsafe_allow_html=True)
    st.markdown(
        '<div style="margin-top:14px; font-size:0.72rem; color:#9CB4AA;">'
        '<b style="color:#FFFFFF;">Légende :</b> '
        '<span style="color:#7C928D; text-decoration:line-through;">OLD PVC</span> '
        '→ <span style="color:#34D399; font-weight:700;">NEW PVC</span> '
        '· Montants en <b>Ariary</b>.</div>',
        unsafe_allow_html=True,
    )

# =============================================================================
# ONGLET 5 : GRAPHE EN ESCALIER VOLUME (col) & VALEUR CA (PVC × col)
# =============================================================================
with tab5:
    st.markdown("##### 📈 Cumul Star — Graphe en escalier Volume (col) & Valeur CA (Ar)")
    st.caption("Axe X : PVC (Ar) · Axe Y1 : Volume (% col, fixe Gauche → Droite) · Axe Y2 : Cumul CA · Étiquettes : Prix + % + YoY vs A-1")
    vol_file = st.file_uploader(
        "Charger le fichier Volume / SKU (ex. data - 2026-12-21T165602.223.xlsx ou CSV)",
        type=["xlsx", "xls", "csv"],
        key="vol_sku_uploader",
    )
    if vol_file is not None:
        try:
            sheet_choice = None
            if not vol_file.name.lower().endswith(".csv"):
                vol_file.seek(0)
                xls_vol = pd.ExcelFile(vol_file)
                sheet_choice = (
                    xls_vol.sheet_names[0]
                    if len(xls_vol.sheet_names) == 1
                    else st.selectbox("Feuille Excel", xls_vol.sheet_names, key="vol_sheet_select")
                )
            df_parsed, is_star_export = _parse_volume_sku_file(vol_file, sheet_name=sheet_choice)

            if is_star_export:
                df_unmatched = df_parsed[df_parsed["PVC"].isna()].copy()
                if not df_unmatched.empty:
                    st.caption(
                        f"ℹ️ {len(df_unmatched)} article(s) sans PVC exact dans le catalogue OBPPC — exclus du graphe."
                    )
                    with st.expander(f"Voir les {len(df_unmatched)} articles non rattachés"):
                        st.dataframe(
                            df_unmatched[["Segment", "Marque", "Article", "Volume_col"]],
                            width="stretch",
                            hide_index=True,
                        )
                df_v = df_parsed.copy()
                df_v["PVC"] = pd.to_numeric(df_v["PVC"], errors="coerce")
                df_v["Volume_col"] = pd.to_numeric(df_v["Volume_col"], errors="coerce")
                df_v = df_v.dropna(subset=["PVC", "Volume_col"])
                df_v["Valeur_CA"] = df_v["PVC"] * df_v["Volume_col"]
                if "Volume_A1" in df_v.columns:
                    df_v["Valeur_CA_A1"] = df_v["PVC"] * pd.to_numeric(df_v["Volume_A1"], errors="coerce")
                else:
                    df_v["Valeur_CA_A1"] = np.nan
            else:
                cols = list(df_parsed.columns)
                none_opt = ["(Aucune)"]

                def _guess_col(keywords, fallback_idx=0):
                    for kw in keywords:
                        for c in cols:
                            if kw in str(c).lower():
                                return c
                    return cols[min(fallback_idx, len(cols) - 1)]

                c1, c2, c3, c4, c5, c6 = st.columns(6)
                col_seg = c1.selectbox(
                    "Colonne Segment", cols,
                    index=cols.index(_guess_col(["segment", "cat", "famille", "type"], 0)),
                    key="vol_col_seg",
                )
                col_marque = c2.selectbox(
                    "Colonne Marque", cols,
                    index=cols.index(_guess_col(["marque", "brand", "produit"], 0)),
                    key="vol_col_marque",
                )
                col_pvc = c3.selectbox(
                    "Colonne Prix (PVC)", cols,
                    index=cols.index(_guess_col(["pvc", "prix", "price", "tarif"], 0)),
                    key="vol_col_pvc",
                )
                col_vol = c4.selectbox(
                    "Colonne Volume (col)", cols,
                    index=cols.index(_guess_col(["col", "volume", "vol", "qte", "quantite"], 0)),
                    key="vol_col_vol",
                )
                col_a1 = c5.selectbox(
                    "Colonne Volume A-1 (optionnel)", none_opt + cols,
                    index=0,
                    key="vol_col_a1",
                )
                yoy_guess = _guess_col(["yoy", "evo", "evol", "var", "vs a-1"], 0)
                yoy_default_idx = (none_opt + cols).index(yoy_guess) if any(k in str(yoy_guess).lower() for k in ("yoy", "evo", "evol", "var", "a-1")) else 0
                col_yoy = c6.selectbox(
                    "Colonne YoY (%) déjà présente", none_opt + cols,
                    index=yoy_default_idx,
                    key="vol_col_yoy",
                )
                sku_col_guess = _guess_col(["article", "sku", "libelle", "produit", "format"], 0)
                df_v = pd.DataFrame({
                    "Segment": df_parsed[col_seg].astype(str).str.strip(),
                    "Marque": df_parsed[col_marque].astype(str).str.strip(),
                    "Article": df_parsed[sku_col_guess].astype(str).str.strip() if sku_col_guess in df_parsed.columns else df_parsed[col_marque].astype(str).str.strip(),
                    "PVC": pd.to_numeric(df_parsed[col_pvc], errors="coerce"),
                    "Volume_col": pd.to_numeric(df_parsed[col_vol], errors="coerce"),
                }).dropna(subset=["PVC", "Volume_col"])
                df_v["Valeur_CA"] = df_v["PVC"] * df_v["Volume_col"]
                if col_a1 != "(Aucune)":
                    df_v["Volume_A1"] = pd.to_numeric(df_parsed[col_a1], errors="coerce")
                    df_v["Valeur_CA_A1"] = df_v["PVC"] * df_v["Volume_A1"]
                else:
                    df_v["Volume_A1"] = np.nan
                    df_v["Valeur_CA_A1"] = np.nan
                df_v["YoY_pct_file"] = _parse_yoy_series(df_parsed[col_yoy]) if col_yoy != "(Aucune)" else np.nan

            if df_v.empty:
                st.warning("Aucune ligne valide (PVC et Volume en col numériques) détectée dans le fichier.")
            else:
                f1, f2, f3, f4 = st.columns(4)
                all_segs = sorted(df_v["Segment"].unique())
                sel_segs = f1.multiselect("Filtrer par Segment", options=all_segs, default=all_segs, key="vol_filter_seg")
                df_seg = df_v[df_v["Segment"].isin(sel_segs)] if sel_segs else df_v.iloc[0:0]
                all_brands = sorted(df_seg["Marque"].unique())
                sel_brands = f2.multiselect("Filtrer par Marque", options=all_brands, default=all_brands, key="vol_filter_brand")

                ca_cumul_mode = f3.selectbox(
                    "Mode cumul CA",
                    options=["Pourcentage (%)", "Valeur CA (Ar)"],
                    key="ca_cumul_mode_select",
                )
                ca_cumul_dir = f4.selectbox(
                    "Sens cumul CA",
                    options=["Gauche → Droite", "Droite → Gauche"],
                    key="ca_cumul_dir_select",
                )

                lbl_c1, lbl_c2, lbl_c3, lbl_c4, lbl_c5 = st.columns([1.0, 1.0, 1.1, 1.1, 1.6])
                show_vol_labels = lbl_c1.checkbox("Étiquettes Volume", value=True, key="show_vol_labels")
                show_ca_labels = lbl_c2.checkbox("Étiquettes CA", value=True, key="show_ca_labels")
                show_yoy = lbl_c3.checkbox("Inclure YoY vs A-1", value=True, key="show_yoy_labels")
                force_all_prices = lbl_c4.checkbox("Tous les prix", value=True, key="force_all_prices")
                highlight_cross = lbl_c5.checkbox("Mettre en évidence le croisement", value=True, key="highlight_cross")

                min_step_pct = st.slider(
                    "Seuil d'affichage (si 'Tous les prix' est décoché)",
                    min_value=0.0, max_value=15.0, value=3.0, step=0.5,
                    key="label_min_step_pct",
                )

                df_plot = df_seg[df_seg["Marque"].isin(sel_brands)].copy()

                if df_plot.empty:
                    st.warning("Aucune donnée à afficher avec ces filtres.")
                else:
                    # Pondération du YoY fichier par Volume_col quand disponible
                    df_plot["YoY_weighted_num"] = df_plot["YoY_pct_file"] * df_plot["Volume_col"].abs()
                    df_plot["YoY_weight_den"] = np.where(df_plot["YoY_pct_file"].notna(), df_plot["Volume_col"].abs(), np.nan)

                    agg_plot = (
                        df_plot.groupby("PVC", as_index=False)
                        .agg(
                            Volume_col=("Volume_col", "sum"),
                            Valeur_CA=("Valeur_CA", "sum"),
                            Volume_A1=("Volume_A1", "sum"),
                            Valeur_CA_A1=("Valeur_CA_A1", "sum"),
                            YoY_weighted_num=("YoY_weighted_num", "sum"),
                            YoY_weight_den=("YoY_weight_den", "sum"),
                            YoY_pct_file=("YoY_pct_file", "mean"),
                        )
                        .sort_values("PVC", ascending=True)
                        .reset_index(drop=True)
                    )
                    agg_plot["YoY_file_agg"] = np.where(
                        agg_plot["YoY_weight_den"] > 0,
                        agg_plot["YoY_weighted_num"] / agg_plot["YoY_weight_den"],
                        agg_plot["YoY_pct_file"],
                    )
                    agg_plot = agg_plot.drop(columns=["YoY_weighted_num", "YoY_weight_den"])

                    total_vol = agg_plot["Volume_col"].sum()
                    total_val = agg_plot["Valeur_CA"].sum()
                    if total_vol <= 0:
                        st.warning("Le volume total filtré est nul.")
                    else:
                        agg_plot["Vol_pct"] = agg_plot["Volume_col"] / total_vol * 100.0
                        agg_plot["Cumul_Vol_pct"] = agg_plot["Vol_pct"].cumsum()

                        if ca_cumul_dir == "Gauche → Droite":
                            cumul_ca_val = agg_plot["Valeur_CA"].cumsum()
                        else:
                            cumul_ca_val = agg_plot["Valeur_CA"].iloc[::-1].cumsum().iloc[::-1]

                        if ca_cumul_mode == "Pourcentage (%)":
                            agg_plot["Cumul_CA"] = cumul_ca_val / total_val * 100.0 if total_val > 0 else 0.0
                            y2_label = "Cumul CA (%)"
                        else:
                            agg_plot["Cumul_CA"] = cumul_ca_val
                            y2_label = "Cumul CA (Ar)"

                        has_a1_vol = agg_plot["Volume_A1"].notna() & (agg_plot["Volume_A1"] > 0)
                        agg_plot["YoY_Vol_pct"] = np.where(
                            agg_plot["YoY_file_agg"].notna(),
                            agg_plot["YoY_file_agg"],
                            np.where(
                                has_a1_vol,
                                (agg_plot["Volume_col"] - agg_plot["Volume_A1"]) / agg_plot["Volume_A1"] * 100.0,
                                np.nan,
                            ),
                        )

                        has_a1_ca = agg_plot["Valeur_CA_A1"].notna() & (agg_plot["Valeur_CA_A1"] > 0)
                        agg_plot["YoY_CA_pct"] = np.where(
                            has_a1_ca,
                            (agg_plot["Valeur_CA"] - agg_plot["Valeur_CA_A1"]) / agg_plot["Valeur_CA_A1"] * 100.0,
                            agg_plot["YoY_Vol_pct"],
                        )

                        def _fmt_prix_court(p):
                            return f"{int(round(p)):,}".replace(",", " ")

                        def _fmt_yoy(val):
                            if pd.isna(val):
                                return "YoY —"
                            return f"YoY {val:+.1f}%"

                        plt.style.use("dark_background")
                        fig, ax1 = plt.subplots(figsize=(13.6, 6.2))
                        fig.patch.set_facecolor("#0B1718")
                        ax1.set_facecolor("#0B1718")

                        x_vals = agg_plot["PVC"].to_numpy(dtype=float)
                        y_vol = agg_plot["Cumul_Vol_pct"].to_numpy(dtype=float)
                        y_ca = agg_plot["Cumul_CA"].to_numpy(dtype=float)

                        step_line = ax1.step(
                            x_vals, y_vol, where="post",
                            color="#5EEAD4", linewidth=2.4, label="Cumul Volume (% col, G → D)"
                        )
                        ax1.fill_between(x_vals, y_vol, step="post", color="#5EEAD4", alpha=0.14)
                        ax1.set_xlabel("PVC (Ar)", color="#E8F0ED", fontsize=10)
                        ax1.set_ylabel("Cumul Volume (% col)", color="#5EEAD4", fontsize=10)
                        ax1.tick_params(axis="y", colors="#5EEAD4")
                        ax1.tick_params(axis="x", colors="#E8F0ED")
                        ax1.grid(axis="y", linestyle="--", alpha=0.2, color="#9CB4AA")
                        ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", " ")))

                        ax2 = ax1.twinx()
                        ca_line = ax2.step(
                            x_vals, y_ca, where="post",
                            color="#FBBF24", linewidth=2.2, linestyle="--",
                            label=f"{y2_label} ({ca_cumul_dir})"
                        )
                        ax2.set_ylabel(y2_label, color="#FBBF24", fontsize=10)
                        ax2.tick_params(axis="y", colors="#FBBF24")
                        if ca_cumul_mode == "Valeur CA (Ar)":
                            ax2.yaxis.set_major_formatter(
                                mticker.FuncFormatter(
                                    lambda v, _: f"{v/1e6:.1f}M" if abs(v) >= 1e6 else f"{int(v):,}".replace(",", " ")
                                )
                            )

                        crossings = []
                        if ca_cumul_mode == "Pourcentage (%)" and len(x_vals) > 1:
                            for i in range(len(x_vals) - 1):
                                x0, x1 = x_vals[i], x_vals[i + 1]
                                if x1 <= x0:
                                    continue
                                d0 = y_vol[i] - y_ca[i]
                                d1 = y_vol[i + 1] - y_ca[i + 1]
                                if d0 == 0:
                                    crossings.append((x0, y_vol[i]))
                                elif (d0 < 0 and d1 > 0) or (d0 > 0 and d1 < 0):
                                    y_mid = 0.5 * (y_vol[i + 1] + y_ca[i + 1])
                                    crossings.append((x1, y_mid))

                        n_pts = len(agg_plot)

                        if show_vol_labels:
                            last_v = None
                            for i, (xv, yv, dv, yoy_v) in enumerate(
                                zip(x_vals, y_vol, agg_plot["Vol_pct"], agg_plot["YoY_Vol_pct"])
                            ):
                                is_edge = i in (0, n_pts - 1)
                                show_this = force_all_prices or is_edge or dv >= min_step_pct or (
                                    last_v is None or abs(yv - last_v) >= min_step_pct
                                )
                                if show_this:
                                    tier = (i % 3) - 1
                                    offset_y = (-18 - (i % 2) * 14) if yv > 90 else (10 + (tier + 1) * 13)
                                    parts = [f"{_fmt_prix_court(xv)} Ar", f"{yv:.0f}%"]
                                    if show_yoy:
                                        parts.append(_fmt_yoy(yoy_v))
                                    ax1.scatter([xv], [yv], s=26, color="#5EEAD4", zorder=5)
                                    ax1.annotate(
                                        " · ".join(parts),
                                        xy=(xv, yv),
                                        xytext=(0, offset_y),
                                        textcoords="offset points",
                                        ha="center", va="bottom" if offset_y > 0 else "top",
                                        fontsize=6.8, fontweight="bold", color="#5EEAD4",
                                        bbox=dict(boxstyle="round,pad=0.18", fc="#0B1718", ec="#5EEAD4", lw=0.45, alpha=0.92),
                                        zorder=6,
                                    )
                                    last_v = yv

                        if show_ca_labels:
                            ca_max = float(np.max(np.abs(y_ca))) if len(y_ca) else 1.0
                            ca_max = ca_max if ca_max > 0 else 1.0
                            last_c = None
                            for i, (xv, yc, yoy_c) in enumerate(
                                zip(x_vals, y_ca, agg_plot["YoY_CA_pct"])
                            ):
                                rel_delta = 100.0 if last_c is None else abs(yc - last_c) / ca_max * 100.0
                                show_this = force_all_prices or (i in (0, n_pts - 1)) or rel_delta >= min_step_pct
                                if show_this:
                                    tier = (i % 3) - 1
                                    offset_y = (-18 - (i % 2) * 14) if (yc / ca_max) > 0.88 else (10 + (tier + 1) * 13)
                                    pct_txt = f"{yc:.0f}%" if ca_cumul_mode == "Pourcentage (%)" else (
                                        f"{yc/1e6:.1f}M" if abs(yc) >= 1e6 else f"{yc/1e3:.0f}k"
                                    )
                                    parts = [f"{_fmt_prix_court(xv)} Ar", pct_txt]
                                    if show_yoy:
                                        parts.append(_fmt_yoy(yoy_c))
                                    ax2.scatter([xv], [yc], s=26, color="#FBBF24", zorder=5)
                                    ax2.annotate(
                                        " · ".join(parts),
                                        xy=(xv, yc),
                                        xytext=(0, offset_y),
                                        textcoords="offset points",
                                        ha="center", va="bottom" if offset_y > 0 else "top",
                                        fontsize=6.8, fontweight="bold", color="#FBBF24",
                                        bbox=dict(boxstyle="round,pad=0.18", fc="#0B1718", ec="#FBBF24", lw=0.45, alpha=0.92),
                                        zorder=6,
                                    )
                                    last_c = yc

                        if highlight_cross and crossings:
                            for idx_c, (xc, yc) in enumerate(crossings):
                                ax1.axvline(xc, color="#FF4D4D", linestyle=":", linewidth=1.6, alpha=0.9)
                                ax1.scatter([xc], [yc], s=180, facecolors="none", edgecolors="#FF4D4D", linewidths=2.2, zorder=7)
                                ax1.scatter([xc], [yc], s=48, color="#FF4D4D", zorder=8)
                                y_text = min(96.0, max(12.0, yc + (14.0 if idx_c % 2 == 0 else -18.0)))
                                ax1.annotate(
                                    f"Croisement · {_fmt_prix_court(xc)} Ar ({yc:.0f}%)",
                                    xy=(xc, yc),
                                    xytext=(14, y_text - yc),
                                    textcoords="offset points",
                                    ha="left", va="center",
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

                        ax1.legend(
                            lines, labels,
                            loc="lower center", bbox_to_anchor=(0.5, 1.02),
                            ncol=3 if (highlight_cross and crossings) else 2,
                            frameon=True, facecolor="#111F21", edgecolor="#2D4040",
                        )

                        fig.tight_layout()
                        st.pyplot(fig, width="stretch")
                        plt.close(fig)

                        if crossings:
                            resume = " | ".join(
                                f"**{_fmt_prix_court(xc)} Ar** (~{yc:.0f}%)" for xc, yc in crossings
                            )
                            st.info(f"🎯 Point(s) de croisement détecté(s) : {resume}")

                        st.markdown("###### Synthèse par prix (PVC)")
                        st.dataframe(
                            agg_plot.drop(columns=["YoY_pct_file"]).rename(columns={
                                "PVC": "PVC (Ar)",
                                "Volume_col": "Volume (col)",
                                "Volume_A1": "Volume A-1 (col)",
                                "Valeur_CA": "Valeur CA (Ar)",
                                "Valeur_CA_A1": "Valeur CA A-1 (Ar)",
                                "Vol_pct": "Part Vol (%)",
                                "Cumul_Vol_pct": "Cumul Vol (%)",
                                "Cumul_CA": y2_label,
                                "YoY_file_agg": "YoY Fichier (%)",
                                "YoY_Vol_pct": "YoY Vol vs A-1 (%)",
                                "YoY_CA_pct": "YoY CA vs A-1 (%)",
                            }),
                            width="stretch",
                            hide_index=True,
                        )

                        st.markdown("###### SKU rattachés à chaque prix (PVC)")
                        pvc_options = sorted(df_plot["PVC"].unique())
                        sel_pvc_sku = st.multiselect(
                            "Filtrer le tableau SKU par PVC (Ar)",
                            options=pvc_options,
                            default=pvc_options,
                            format_func=lambda p: f"{_fmt_prix_court(p)} Ar",
                            key="vol_sku_pvc_filter",
                        )
                        df_plot["YoY_w_num"] = df_plot["YoY_pct_file"] * df_plot["Volume_col"].abs()
                        df_plot["YoY_w_den"] = np.where(df_plot["YoY_pct_file"].notna(), df_plot["Volume_col"].abs(), np.nan)
                        df_sku_pvc = (
                            df_plot[df_plot["PVC"].isin(sel_pvc_sku)]
                            .groupby(["PVC", "Segment", "Marque", "Article"], as_index=False)
                            .agg(
                                Volume_col=("Volume_col", "sum"),
                                Valeur_CA=("Valeur_CA", "sum"),
                                Volume_A1=("Volume_A1", "sum"),
                                YoY_w_num=("YoY_w_num", "sum"),
                                YoY_w_den=("YoY_w_den", "sum"),
                                YoY_pct_file=("YoY_pct_file", "mean"),
                            )
                        )
                        pvc_totals = df_sku_pvc.groupby("PVC")["Volume_col"].transform("sum").replace(0, np.nan)
                        df_sku_pvc["Part_PVC_pct"] = df_sku_pvc["Volume_col"] / pvc_totals * 100.0
                        yoy_file_sku = np.where(
                            df_sku_pvc["YoY_w_den"] > 0,
                            df_sku_pvc["YoY_w_num"] / df_sku_pvc["YoY_w_den"],
                            df_sku_pvc["YoY_pct_file"],
                        )
                        df_sku_pvc["YoY_Vol_pct"] = np.where(
                            pd.notna(yoy_file_sku),
                            yoy_file_sku,
                            np.where(
                                df_sku_pvc["Volume_A1"].notna() & (df_sku_pvc["Volume_A1"] > 0),
                                (df_sku_pvc["Volume_col"] - df_sku_pvc["Volume_A1"]) / df_sku_pvc["Volume_A1"] * 100.0,
                                np.nan,
                            ),
                        )
                        df_sku_pvc = (
                            df_sku_pvc.drop(columns=["YoY_w_num", "YoY_w_den", "YoY_pct_file"])
                            .sort_values(["PVC", "Volume_col"], ascending=[False, False])
                            .reset_index(drop=True)
                        )

                        st.dataframe(
                            df_sku_pvc.rename(columns={
                                "PVC": "PVC (Ar)",
                                "Volume_col": "Volume (col)",
                                "Valeur_CA": "Valeur CA (Ar)",
                                "Volume_A1": "Volume A-1 (col)",
                                "Part_PVC_pct": "Part dans le prix (%)",
                                "YoY_Vol_pct": "YoY Vol vs A-1 (%)",
                            }),
                            width="stretch",
                            hide_index=True,
                        )
        except Exception as e:
            st.error(f"Erreur lors du traitement du fichier Volume / SKU : {e}")

# =============================================================================
# EXPORT
# =============================================================================
st.markdown("---")
export_df = d[[
    'marque', 'type', 'role', 'format', 'vol',
    'pvf', 'p_litre', 'idx_pvf', 'idx_pl',
    'prop_pvf', 'prop_p_litre', 'idx_pl_prop', 'hausse', 'hausse_pct',
    'pva', 'pv_ds', 'marge_ds', 'marge_ds_pct',
    'pvc', 'pap_min', 'pap_max', 'marge_pdv_pap_max', 'marge_pdv_pap_max_pct',
    'pva_2027', 'pv_ds_2027', 'marge_ds_2027', 'marge_ds_2027_pct',
    'pvc_2027', 'marge_pdv_2027', 'marge_pdv_2027_pct',
    'statut', 'commentaire',
]].rename(columns={
    'pvf': 'OLD_PVC',
    'p_litre': 'PL_OLD_PVC',
    'idx_pvf': 'IDX_OLD_PVC',
    'prop_pvf': 'NEW_PVC',
    'prop_p_litre': 'PL_NEW_PVC',
    'idx_pl_prop': 'IDX_PL_NEW_PVC',
    'pva_2027': 'PVA_NEW',
    'pv_ds_2027': 'PV_DS_NEW',
    'marge_ds_2027': 'MARGE_DS_NEW',
    'marge_ds_2027_pct': 'MARGE_DS_NEW_PCT',
    'pvc_2027': 'PVC_NEW',
    'marge_pdv_2027': 'MARGE_PDV_NEW',
    'marge_pdv_2027_pct': 'MARGE_PDV_NEW_PCT',
}).copy()

c_exp1, c_exp2 = st.columns(2)
with c_exp1:
    st.download_button(
        "📥 Exporter CSV",
        data=export_df.to_csv(index=False, sep=';').encode('utf-8-sig'),
        file_name=f"OBPPC_{cat_key}_NEW_PVC.csv",
        mime="text/csv",
        width="stretch",
    )
with c_exp2:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as writer:
        export_df.to_excel(writer, sheet_name=f"OBPPC_{cat_key}", index=False)
    st.download_button(
        "📥 Exporter Excel",
        data=buf.getvalue(),
        file_name=f"OBPPC_{cat_key}_NEW_PVC.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch",
    )

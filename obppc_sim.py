import streamlit as st
import pandas as pd
import io
import re
import base64
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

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
            letter-spacing: 0.0

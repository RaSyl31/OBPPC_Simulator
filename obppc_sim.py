# =============================================================================
# STYLE CSS — Fidèle au modèle Image 1 (sans bordures vert fluo)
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

        /* Fond sombre profond émeraude/ardoise */
        .stApp {
            background: radial-gradient(circle at 80% 10%, rgba(20, 184, 166, 0.10) 0%, transparent 45%),
                        linear-gradient(180deg, #051616 0%, #071E1E 50%, #051717 100%);
        }

        /* Sidebar sobre sans surcharge */
        [data-testid="stSidebar"] {
            background-color: var(--bg-sidebar) !important;
            border-right: 1px solid var(--border-subtle);
        }

        /* Champs de saisie & selectboxes */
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

        /* Tags multiselect discrets (remplace le rouge vif par défaut) */
        [data-baseweb="tag"] {
            background-color: #173432 !important;
            border: 1px solid rgba(94, 234, 212, 0.30) !important;
            border-radius: 4px !important;
        }
        [data-baseweb="tag"] span {
            color: #E2F1EC !important;
        }

        /* Zone d'import Excel sombre (plus de gros bloc blanc) */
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

        /* =========================================================
           HERO BANNER (Exactement comme Image 1)
           ========================================================= */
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

        .sop-hero-content {
            flex: 1;
        }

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

        /* Logo STAR sans fond blanc */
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

        /* TABLEAUX OBPPC & TARIFS (Style épuré Image 1) */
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

        /* Bouton téléchargement discret et moderne */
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

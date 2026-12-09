import streamlit as st

PLOTLY_CONFIG = {"displayModeBar": False}


def format_compact(value, suffix=""):
    """Format large counts into compact Spanish labels (mil / M)."""
    if abs(value) >= 1_000_000:
        text = f"{value / 1_000_000:.2f}".rstrip("0").rstrip(".") + " M"
    elif abs(value) >= 1_000:
        text = f"{value / 1_000:.0f} mil"
    else:
        text = f"{value:.0f}"
    return text + suffix


def format_pen(value):
    """Format monetary values in Peruvian Soles (S/)."""
    if abs(value) >= 1_000_000:
        return f"S/ {value / 1_000_000:,.0f} M"
    if abs(value) >= 1_000:
        return f"S/ {value / 1_000:,.0f} mil"
    return f"S/ {value:,.0f}"


def format_bar_vol(value):
    """Format bar labels cleanly with M or k suffix."""
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.0f}k"
    return f"{value:.0f}"


def short_modality(name):
    """Shorten long modality names for chart axes and subtitles."""
    return "Violencia F." if name == "Violencia contra la mujer e integrantes" else name


def short_region(name):
    """Shorten canonical SIDPOL region names for narrative callouts."""
    mapping = {
        "LIMA METROPOLITANA": "Lima Met.",
        "PROV. CONST. DEL CALLAO": "Callao",
        "REGION LIMA": "Región Lima",
    }
    return mapping.get(name, name.title() if isinstance(name, str) else name)


def inject_styles():
    """Inject the global dashboard stylesheet."""
    st.markdown(
        """
        <style>
        :root {
          --navy: #10286a;
          --blue: #0877d1;
          --border: #dde5ef;
        }
        html, body, [class*="css"] {
          font-family: Arial, Helvetica, sans-serif;
        }
        .stApp {
          background: #eef3f9;
        }
        header[data-testid="stHeader"] {
          height: 0;
          background: transparent;
        }
        [data-testid="stToolbar"], [data-testid="stDecoration"] {
          display: none;
        }
        .block-container {
          max-width: none;
          padding: 8px 30px 10px 30px;
        }
        .topbar {
          height: 76px;
          margin: 0 -30px;
          background: linear-gradient(90deg, #08174f 0%, #102568 50%, #182f78 100%);
          border-bottom: 1px solid #1d3a76;
          display: grid;
          grid-template-columns: 58% 10.5% 10.5% 10.5% 10.5%;
          align-items: center;
          padding: 0 31px;
        }
        .topbar-story {
          margin: 0 -30px 12px -30px;
          background: linear-gradient(90deg, #08174f 0%, #102568 50%, #182f78 100%);
          border-bottom: 1px solid #1d3a76;
          padding: 16px 31px 18px 31px;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 16px;
        }
        .brand-kicker {
          color: #6f94dc;
          font-size: 10px;
          letter-spacing: 1.1px;
          margin-bottom: 6px;
        }
        .brand-title {
          color: #dce8ff;
          font-size: 17px;
          font-weight: 600;
        }
        .story-headline {
          color: #ffffff;
          font-size: 20px;
          font-weight: 700;
          line-height: 1.25;
          margin-bottom: 4px;
        }
        .story-sub {
          color: #c5d6f5;
          font-size: 13px;
          line-height: 1.35;
        }
        .story-badge {
          color: #9dc0ff;
          font-size: 10.5px;
          letter-spacing: 1px;
          font-weight: 600;
          white-space: nowrap;
          padding-top: 2px;
        }
        [data-testid="stSelectbox"] label {
          color: #aab8d4 !important;
          font-size: 9px !important;
          margin-bottom: -5px;
        }
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
          background: #102864;
          border: 1px solid #2c4177;
          min-height: 40px;
          color: #dce6fb;
          font-size: 11px;
        }
        [data-testid="stSelectbox"] svg {
          fill: #91a8d1;
        }
        .kpi {
          height: 96px;
          background: #fff;
          border: 1px solid #dfe7f0;
          border-radius: 7px;
          box-shadow: 0 1px 3px rgba(31,54,82,.10);
          position: relative;
          padding: 16px 18px 10px 22px;
          overflow: hidden;
        }
        .kpi:before {
          content: "";
          width: 6px;
          height: 67px;
          position: absolute;
          left: 9px;
          top: 14px;
          border-radius: 3px;
          background: #163a78;
        }
        .kpi.red:before { background: #ef1111; }
        .kpi.cyan:before { background: #1267a8; }
        .kpi.blue:before { background: #087eda; }
        .kpi-label {
          color: #718097;
          font-size: 9.5px;
          margin-bottom: 12px;
        }
        .kpi-value {
          color: #18375d;
          font-size: 23px;
          font-weight: 500;
          line-height: 1;
        }
        .kpi-value.red { color: #df0606; }
        .kpi-value.blue { color: #0876dc; }
        .kpi-sub {
          color: #738198;
          font-size: 9.5px;
          margin-top: 12px;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
          background: #ffffff;
          border-color: #dfe7f0 !important;
          border-radius: 7px !important;
          box-shadow: 0 1px 3px rgba(31,54,82,.09);
          padding: 10px 14px 4px 14px;
        }
        .chart-title {
          color: #263a54;
          font-size: 12.5px;
          font-weight: 600;
          margin: 2px 0 4px 0;
        }
        .chart-subtitle {
          color: #7c8ba0;
          font-size: 9.5px;
          margin-bottom: 2px;
        }
        .story-note {
          color: #52647a;
          font-size: 10.5px;
          margin-top: 2px;
          padding-top: 6px;
          border-top: 1px solid #edf2f7;
        }
        .action-box {
          background: #fff5f5;
          border: 1px solid #f5c2c7;
          border-left: 5px solid #df0606;
          border-radius: 7px;
          padding: 14px 16px;
          margin-top: 4px;
        }
        .action-kicker {
          color: #b91c1c;
          font-size: 10px;
          font-weight: 700;
          letter-spacing: 0.8px;
          margin-bottom: 6px;
        }
        .action-body {
          color: #1e293b;
          font-size: 12.5px;
          line-height: 1.45;
        }
        .footer {
          height: 23px;
          display: flex;
          justify-content: space-between;
          align-items: end;
          color: #718198;
          font-size: 8.5px;
          padding: 0 2px;
        }
        [data-testid="stVerticalBlock"] { gap: 10px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label, value, subtitle, card_variant="", value_variant=""):
    """Render a styled KPI card using a consistent layout."""
    card_cls = f"kpi {card_variant}".strip()
    val_cls = f"kpi-value {value_variant}".strip()
    st.markdown(
        f'<div class="{card_cls}"><div class="kpi-label">{label}</div>'
        f'<div class="{val_cls}">{value}</div>'
        f'<div class="kpi-sub">{subtitle}</div></div>',
        unsafe_allow_html=True,
    )


def render_footer(page_label):
    """Render the bottom attribution bar for a dashboard page."""
    st.markdown(
        '<div class="footer"><div>Fuente: Sistema de Denuncias Policiales (SIDPOL) 2018–2026 '
        '(DuckDB · Modelo Estrella: 378,187 registros) | *2026: Enero–Octubre.</div>'
        f"<div>{page_label}</div></div>",
        unsafe_allow_html=True,
    )

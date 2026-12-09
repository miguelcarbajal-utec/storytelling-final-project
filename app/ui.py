import streamlit as st

PLOTLY_CONFIG = {"displayModeBar": False}

PALETTE = {
    "primary": "#0F766E",
    "primary_dark": "#115E59",
    "primary_deep": "#0B2A2B",
    "primary_mid": "#0F3D3E",
    "primary_muted": "#4F827E",
    "primary_soft": "#99F6E4",
    "alert": "#BE123C",
    "alert_bg": "#FFF1F2",
    "alert_border": "#FECDD3",
    "secondary_alert": "#C2410C",
    "info": "#0E7490",
    "neutral_bar": "#CBD5E1",
    "neutral_bar_mid": "#94A3B8",
    "neutral_bar_dark": "#64748B",
    "bg": "#F4F6F9",
    "surface": "#FFFFFF",
    "border": "#E2E8F0",
    "grid": "#E2E8F0",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "heatmap_scale": [
        [0, "#E6F4F1"],
        [0.25, "#B5E2DC"],
        [0.50, "#7ECBC2"],
        [0.75, "#3EA99F"],
        [1, "#0F766E"],
    ],
}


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
    """Inject the global dashboard stylesheet using native st.html."""
    st.html(
        f"""
        <style>
        :root {{
          --teal-primary: {PALETTE["primary"]};
          --teal-dark: {PALETTE["primary_dark"]};
          --teal-deep: {PALETTE["primary_deep"]};
          --border: {PALETTE["border"]};
        }}
        html, body, [class*="css"] {{
          font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        }}
        .stApp {{
          background: {PALETTE["bg"]};
        }}
        header[data-testid="stHeader"] {{
          height: 0;
          background: transparent;
        }}
        [data-testid="stToolbar"], [data-testid="stDecoration"] {{
          display: none;
        }}
        .block-container {{
          max-width: none;
          padding: 8px 30px 10px 30px;
        }}
        .topbar {{
          min-height: 78px;
          margin: 0 -30px;
          background: linear-gradient(90deg, {PALETTE["primary_deep"]} 0%, {PALETTE["primary_mid"]} 52%, {PALETTE["primary_dark"]} 100%);
          border-bottom: 1px solid #164E4A;
          display: grid;
          grid-template-columns: 52% repeat(4, 12%);
          align-items: center;
          padding: 0 31px;
        }}
        .topbar-story {{
          margin: 0 -30px 12px -30px;
          background: linear-gradient(90deg, {PALETTE["primary_deep"]} 0%, {PALETTE["primary_mid"]} 52%, {PALETTE["primary_dark"]} 100%);
          border-bottom: 1px solid #164E4A;
          padding: 16px 31px 18px 31px;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 16px;
        }}
        .brand-kicker {{
          color: #5EEAD4;
          font-size: 10px;
          letter-spacing: 1.1px;
          margin-bottom: 6px;
        }}
        .brand-title {{
          color: #F0FDFA;
          font-size: 17px;
          font-weight: 600;
        }}
        .story-headline {{
          color: #ffffff;
          font-size: 20px;
          font-weight: 700;
          line-height: 1.25;
          margin-bottom: 4px;
        }}
        .story-sub {{
          color: #CCFBF1;
          font-size: 13px;
          line-height: 1.35;
        }}
        .story-badge {{
          color: {PALETTE["primary_soft"]};
          font-size: 10.5px;
          letter-spacing: 1px;
          font-weight: 600;
          white-space: nowrap;
          padding-top: 2px;
        }}
        [data-testid="stSelectbox"] label {{
          color: {PALETTE["primary_soft"]} !important;
          font-size: 10px !important;
          margin-bottom: -5px;
        }}
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
          background: #0D3435;
          border: 1px solid #1E5B58;
          min-height: 40px;
          color: #F0FDFA;
          font-size: 11.5px;
        }}
        [data-testid="stSelectbox"] svg {{
          fill: #5EEAD4;
        }}
        .kpi {{
          min-height: 98px;
          height: auto;
          background: {PALETTE["surface"]};
          border: 1px solid {PALETTE["border"]};
          border-left: 4px solid {PALETTE["primary"]};
          border-radius: 7px;
          box-shadow: 0 1px 3px rgba(15, 23, 42, .07);
          padding: 14px 16px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 6px;
        }}
        .kpi.red {{ border-left-color: {PALETTE["alert"]}; }}
        .kpi.cyan {{ border-left-color: {PALETTE["primary_dark"]}; }}
        .kpi.blue {{ border-left-color: {PALETTE["info"]}; }}
        .kpi-label {{
          color: {PALETTE["text_muted"]};
          font-size: 10.5px;
          font-weight: 600;
          letter-spacing: 0.5px;
          text-transform: uppercase;
        }}
        .kpi-value {{
          color: {PALETTE["text_primary"]};
          font-size: 25px;
          font-weight: 600;
          font-variant-numeric: tabular-nums;
          line-height: 1.05;
        }}
        .kpi-value.red {{ color: {PALETTE["alert"]}; }}
        .kpi-value.blue {{ color: {PALETTE["info"]}; }}
        .kpi-sub {{
          color: {PALETTE["text_secondary"]};
          font-size: 10.5px;
        }}
        [data-testid="stVerticalBlockBorderWrapper"] {{
          background: {PALETTE["surface"]};
          border-color: {PALETTE["border"]} !important;
          border-radius: 7px !important;
          box-shadow: 0 1px 3px rgba(15, 23, 42, .06);
          padding: 10px 14px 4px 14px;
        }}
        .chart-title {{
          color: {PALETTE["text_primary"]};
          font-size: 13px;
          font-weight: 600;
          margin: 2px 0 4px 0;
        }}
        .chart-subtitle {{
          color: {PALETTE["text_muted"]};
          font-size: 10.5px;
          margin-bottom: 2px;
        }}
        .story-note {{
          color: {PALETTE["text_secondary"]};
          font-size: 10.5px;
          margin-top: 2px;
          padding-top: 6px;
          border-top: 1px solid {PALETTE["border"]};
        }}
        .action-box {{
          background: {PALETTE["alert_bg"]};
          border: 1px solid {PALETTE["alert_border"]};
          border-left: 5px solid {PALETTE["alert"]};
          border-radius: 7px;
          padding: 14px 16px;
          margin-top: 4px;
        }}
        .action-kicker {{
          color: #9F1239;
          font-size: 10px;
          font-weight: 700;
          letter-spacing: 0.8px;
          margin-bottom: 6px;
        }}
        .action-body {{
          color: {PALETTE["text_primary"]};
          font-size: 12.5px;
          line-height: 1.45;
        }}
        .footer {{
          height: 23px;
          display: flex;
          justify-content: space-between;
          align-items: end;
          color: {PALETTE["text_muted"]};
          font-size: 9.5px;
          padding: 0 2px;
        }}
        [data-testid="stVerticalBlock"] {{ gap: 10px; }}
        </style>
        """
    )


def render_kpi_card(label, value, subtitle, card_variant="", value_variant=""):
    """Render a styled KPI card using st.html."""
    card_cls = f"kpi {card_variant}".strip()
    val_cls = f"kpi-value {value_variant}".strip()
    st.html(
        f'<div class="{card_cls}"><div class="kpi-label">{label}</div>'
        f'<div class="{val_cls}">{value}</div>'
        f'<div class="kpi-sub">{subtitle}</div></div>'
    )


def render_footer(page_label):
    """Render the bottom attribution bar for a dashboard page."""
    st.html(
        '<div class="footer"><div>Fuente: Sistema de Denuncias Policiales (SIDPOL) 2018–2026 '
        '(DuckDB · Modelo Estrella: 378,187 registros) | *2026: Enero–Octubre.</div>'
        f"<div>{page_label}</div></div>"
    )

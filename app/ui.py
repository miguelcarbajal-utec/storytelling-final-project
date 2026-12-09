import html

import streamlit as st

PLOTLY_CONFIG = {"displayModeBar": False}

CARD_KEYS = (
    "card_filters",
    "card_p1",
    "card_p2",
    "card_p3",
    "card_p4",
    "card_p5",
    "card_p6",
    "card_story_1",
    "card_story_2",
    "card_story_3",
)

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


def format_pen_case(value):
    """Format per-case monetary loss cleanly (e.g. S/ 4,573/caso)."""
    return f"S/ {value:,.0f}/caso"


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
    """Inject minimal CSS scoped to custom HTML components and keyed cards."""
    card_selectors = ",\n        ".join(f".st-key-{key}" for key in CARD_KEYS)
    st.html(
        f"""
        <style>
        {card_selectors} {{
          background: {PALETTE["surface"]};
          box-shadow: 0 1px 3px rgba(15, 23, 42, .05);
        }}
        .hero-banner {{
          background: linear-gradient(90deg, {PALETTE["primary_deep"]} 0%, {PALETTE["primary_mid"]} 52%, {PALETTE["primary_dark"]} 100%);
          border: 1px solid #164E4A;
          border-radius: 10px;
          padding: 18px 22px;
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          gap: 16px;
        }}
        .hero-kicker {{
          color: #5EEAD4;
          font-size: 10.5px;
          font-weight: 600;
          letter-spacing: 1.1px;
          margin-bottom: 4px;
        }}
        .hero-title {{
          color: #FFFFFF;
          font-size: 20px;
          font-weight: 700;
          line-height: 1.25;
          margin-bottom: 4px;
        }}
        .hero-sub {{
          color: #CCFBF1;
          font-size: 13px;
          line-height: 1.35;
        }}
        .hero-badge {{
          color: {PALETTE["primary_soft"]};
          font-size: 10.5px;
          letter-spacing: 1px;
          font-weight: 600;
          white-space: nowrap;
          padding-top: 2px;
        }}
        .kpi {{
          min-height: 98px;
          height: auto;
          background: {PALETTE["surface"]};
          border: 1px solid {PALETTE["border"]};
          border-left: 4px solid {PALETTE["primary"]};
          border-radius: 8px;
          box-shadow: 0 1px 3px rgba(15, 23, 42, .07);
          padding: 14px 16px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 6px;
        }}
        .kpi.red {{ border-left-color: {PALETTE["alert"]}; }}
        .kpi.amber {{ border-left-color: {PALETTE["secondary_alert"]}; }}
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
        .kpi-value.amber {{ color: {PALETTE["secondary_alert"]}; }}
        .kpi-value.blue {{ color: {PALETTE["info"]}; }}
        .kpi-sub {{
          color: {PALETTE["text_secondary"]};
          font-size: 10.5px;
        }}
        .action-box {{
          background: {PALETTE["primary_deep"]};
          border: 1px solid {PALETTE["primary"]};
          border-left: 5px solid {PALETTE["primary_soft"]};
          border-radius: 10px;
          padding: 16px 18px;
          margin-top: 4px;
        }}
        .action-kicker {{
          color: {PALETTE["primary_soft"]};
          font-size: 10.5px;
          font-weight: 700;
          letter-spacing: 0.9px;
          margin-bottom: 6px;
        }}
        .action-body {{
          color: #FFFFFF;
          font-size: 13px;
          line-height: 1.48;
        }}
        </style>
        """
    )


def render_banner(kicker, title, subtitle="", badge=""):
    """Render a consistent Deep Teal hero banner using st.html."""
    sub_html = f'<div class="hero-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    badge_html = f'<div class="hero-badge">{html.escape(badge)}</div>' if badge else ""
    st.html(
        f"""
        <div class="hero-banner">
          <div>
            <div class="hero-kicker">{html.escape(kicker)}</div>
            <div class="hero-title">{html.escape(title)}</div>
            {sub_html}
          </div>
          {badge_html}
        </div>
        """
    )


def render_kpi_card(label, value, subtitle, card_variant="", value_variant=""):
    """Render a styled KPI card using st.html."""
    card_cls = f"kpi {card_variant}".strip()
    val_cls = f"kpi-value {value_variant}".strip()
    st.html(
        f'<div class="{card_cls}"><div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="{val_cls}">{html.escape(str(value))}</div>'
        f'<div class="kpi-sub">{html.escape(subtitle)}</div></div>'
    )


def render_footer(page_label):
    """Render the bottom attribution bar using native Streamlit primitives."""
    st.divider()
    st.caption(
        "Fuente: Sistema de Denuncias Policiales (SIDPOL) 2018-2026 "
        f"(DuckDB · Modelo Estrella: 378,187 registros) | *2026: Enero-Octubre · **{page_label}**"
    )

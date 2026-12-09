from pathlib import Path

import duckdb
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st


st.set_page_config(
    page_title="Observatorio SIDPOL",
    page_icon="",
    layout="wide",
    initial_sidebar_state="collapsed",
)

DATASET_DIR = Path(__file__).resolve().parent / "dataset"


@st.cache_resource
def get_db():
    """Initialize an in-memory DuckDB database with the SIDPOL star schema."""
    con = duckdb.connect(":memory:")
    fact_path = str(DATASET_DIR / "Fact_Denuncias.csv")
    cal_path = str(DATASET_DIR / "Dim_Calendario.csv")
    loc_path = str(DATASET_DIR / "Dim_Ubicacion.csv")
    mod_path = str(DATASET_DIR / "Dim_Modalidad.csv")
    can_path = str(DATASET_DIR / "Dim_Canal.csv")
    franja_path = str(DATASET_DIR / "Dim_Franja_Horaria.csv")

    con.execute(
        f"""
        CREATE TABLE fact AS
        SELECT * REPLACE (LPAD(TRIM(CAST(UBIGEO_HECHO AS VARCHAR)), 6, '0') AS UBIGEO_HECHO)
        FROM read_csv_auto('{fact_path}', types={{'UBIGEO_HECHO': 'VARCHAR'}});

        CREATE TABLE dim_cal AS
        SELECT * FROM read_csv_auto('{cal_path}');

        CREATE TABLE dim_loc AS
        SELECT * REPLACE (LPAD(TRIM(CAST(UBIGEO_HECHO AS VARCHAR)), 6, '0') AS UBIGEO_HECHO)
        FROM read_csv_auto('{loc_path}', types={{'UBIGEO_HECHO': 'VARCHAR'}});

        CREATE TABLE dim_mod AS
        SELECT * FROM read_csv_auto('{mod_path}');

        CREATE TABLE dim_can AS
        SELECT * FROM read_csv_auto('{can_path}');

        CREATE TABLE dim_franja AS
        SELECT * FROM read_csv_auto('{franja_path}');

        CREATE VIEW v_denuncias AS
        SELECT
            f.ID_Denuncia,
            f.Fecha_Key,
            f.UBIGEO_HECHO,
            f.ID_Modalidad,
            f.ID_Franja,
            f.ID_Canal,
            f.Estado_Emergencia,
            f.Cantidad_Denuncias,
            f.Casos_Resueltos,
            f.Tiempo_Respuesta_Min,
            f.Perdida_Economica_PEN,
            c.Anio,
            c.Mes,
            c.Nombre_Mes,
            c.Mes_Corto,
            c.Anio_Mes,
            c.Trimestre,
            c.Semestre,
            c.Es_Comparable_Ene_Oct,
            l.Departamento,
            l.Provincia,
            l.Distrito,
            l.Poblacion_Estimada,
            m.Modalidad,
            m.Grupo_Delito,
            ca.Canal_Denuncia,
            fr.Franja_Horaria,
            fr.Turno_Corto,
            fr.Orden_Franja
        FROM fact f
        LEFT JOIN dim_cal c ON f.Fecha_Key = c.Fecha_Key
        LEFT JOIN dim_loc l ON f.UBIGEO_HECHO = l.UBIGEO_HECHO
        LEFT JOIN dim_mod m ON f.ID_Modalidad = m.ID_Modalidad
        LEFT JOIN dim_can ca ON f.ID_Canal = ca.ID_Canal
        LEFT JOIN dim_franja fr ON f.ID_Franja = fr.ID_Franja;
        """
    )
    return con


@st.cache_data
def get_filter_options():
    """Return sorted filter values from the star-schema dimensions."""
    cur = get_db().cursor()
    years = cur.execute("SELECT DISTINCT Anio FROM dim_cal ORDER BY Anio DESC").fetchall()
    depts = cur.execute(
        "SELECT DISTINCT Departamento FROM dim_loc WHERE Departamento IS NOT NULL ORDER BY Departamento"
    ).fetchall()
    mods = cur.execute(
        "SELECT DISTINCT Modalidad FROM dim_mod WHERE Modalidad IS NOT NULL ORDER BY Modalidad"
    ).fetchall()
    chans = cur.execute(
        "SELECT DISTINCT Canal_Denuncia FROM dim_can WHERE Canal_Denuncia IS NOT NULL ORDER BY Canal_Denuncia"
    ).fetchall()
    return {
        "years": [str(r[0]) for r in years],
        "regions": [r[0] for r in depts],
        "modalities": [r[0] for r in mods],
        "channels": [r[0] for r in chans],
    }


def build_where_clause(year_choice, region_choice, modality_choice, channel_choice, include_year=True):
    """Build a parameterized SQL WHERE clause and parameter list."""
    clauses = []
    params = []
    if include_year and year_choice != "2018–2026":
        clauses.append("Anio = ?")
        params.append(int(year_choice))
    if region_choice != "Todas":
        clauses.append("Departamento = ?")
        params.append(region_choice)
    if modality_choice != "Todas":
        clauses.append("Modalidad = ?")
        params.append(modality_choice)
    if channel_choice != "Todos":
        clauses.append("Canal_Denuncia = ?")
        params.append(channel_choice)
    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params


def format_compact(value, suffix=""):
    if abs(value) >= 1_000_000:
        text = f"{value / 1_000_000:.2f}".rstrip("0").rstrip(".") + " M"
    elif abs(value) >= 1_000:
        text = f"{value / 1_000:.0f} mil"
    else:
        text = f"{value:.0f}"
    return text + suffix


def format_pen(value):
    if abs(value) >= 1_000_000:
        return f"S/ {value / 1_000_000:,.0f} M"
    if abs(value) >= 1_000:
        return f"S/ {value / 1_000:,.0f} mil"
    return f"S/ {value:,.0f}"


def format_bar_vol(value):
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.0f}k"
    return f"{value:.0f}"


def short_modality(name):
    return "Violencia F." if name == "Violencia contra la mujer e integrantes" else name


def short_region(name):
    mapping = {
        "LIMA METROPOLITANA": "Lima Met.",
        "PROV. CONST. DEL CALLAO": "Callao",
        "REGION LIMA": "Región Lima",
    }
    return mapping.get(name, name.title() if isinstance(name, str) else name)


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


def render_exploratory_page():
    """Render Page 1: Exploratory Dashboard (P1–P6) queried via DuckDB."""
    cur = get_db().cursor()
    opts = get_filter_options()

    st.markdown(
        """
        <div class="topbar">
          <div>
            <div class="brand-kicker">OBSERVATORIO SIDPOL</div>
            <div class="brand-title">Dashboard Exploratorio de Denuncias Policiales (2018–2026)</div>
          </div>
          <div></div><div></div><div></div>
          <div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    filter_col1, filter_col2, filter_col3, filter_col4, filter_col5 = st.columns([58, 10.5, 10.5, 10.5, 10.5])
    with filter_col1:
        st.markdown("<div style='height:1px'></div>", unsafe_allow_html=True)
    with filter_col2:
        year_choice = st.selectbox("Año", ["2018–2026"] + opts["years"])
    with filter_col3:
        region_choice = st.selectbox("Región", ["Todas"] + opts["regions"])
    with filter_col4:
        modality_choice = st.selectbox("Modalidad", ["Todas"] + opts["modalities"])
    with filter_col5:
        channel_choice = st.selectbox("Canal", ["Todos"] + opts["channels"])

    st.markdown(
        "<style>div[data-testid='stHorizontalBlock']:has([data-testid='stSelectbox']){margin-top:-61px;height:61px;align-items:end}</style>",
        unsafe_allow_html=True,
    )

    where_sql, params = build_where_clause(year_choice, region_choice, modality_choice, channel_choice)

    # KPI metrics query
    kpi_row = cur.execute(
        f"""
        SELECT
            COALESCE(SUM(Cantidad_Denuncias), 0) AS total,
            COALESCE(SUM(Casos_Resueltos), 0) AS resolved,
            COALESCE(SUM(Perdida_Economica_PEN), 0) AS loss,
            COALESCE(SUM(Tiempo_Respuesta_Min * Cantidad_Denuncias), 0) AS wt_sum,
            COALESCE(SUM(CASE WHEN Estado_Emergencia = 1 THEN Cantidad_Denuncias ELSE 0 END), 0) AS emerg_total,
            COALESCE(SUM(CASE WHEN Estado_Emergencia = 1 THEN Tiempo_Respuesta_Min * Cantidad_Denuncias ELSE 0 END), 0) AS emerg_wt,
            COALESCE(SUM(CASE WHEN ID_Canal = 1 THEN Cantidad_Denuncias ELSE 0 END), 0) AS digital_total
        FROM v_denuncias
        {where_sql}
        """,
        params,
    ).fetchone()

    total, resolved, loss, wt_sum, emergency_total, emergency_wt, digital_total = [float(x) for x in kpi_row]
    resolution_rate = resolved / total if total else 0.0
    weighted_time = wt_sum / total if total else 0.0
    emergency_time = emergency_wt / emergency_total if emergency_total else 0.0
    digital_share = (digital_total / total * 100.0) if total else 0.0
    presencial_share = (100.0 - digital_share) if total else 0.0

    # Annual aggregation (P1 + KPI1/KPI3 subtitles)
    annual = cur.execute(
        f"""
        SELECT
            Anio,
            SUM(Cantidad_Denuncias) AS Cantidad_Denuncias,
            SUM(Perdida_Economica_PEN) AS Perdida_Economica_PEN,
            SUM(CASE WHEN ID_Canal = 1 THEN Cantidad_Denuncias ELSE 0 END) AS digital_den
        FROM v_denuncias
        {where_sql}
        GROUP BY Anio
        ORDER BY Anio
        """,
        params,
    ).fetchdf()

    # Modality aggregation (P3 + KPI2 subtitle)
    mod = cur.execute(
        f"""
        SELECT
            Modalidad,
            SUM(Cantidad_Denuncias) AS Cantidad_Denuncias,
            SUM(Casos_Resueltos) AS Casos_Resueltos
        FROM v_denuncias
        {where_sql}
        GROUP BY Modalidad
        HAVING SUM(Cantidad_Denuncias) > 0
        ORDER BY Cantidad_Denuncias ASC
        """,
        params,
    ).fetchdf()

    # Dynamic KPI subtitles
    years_present = annual["Anio"].astype(int).tolist() if not annual.empty else []
    if not years_present:
        kpi1_sub = "Sin registros para el filtro"
    elif len(years_present) == 9:
        kpi1_sub = "9 años (2026*: Ene–Oct)"
    elif len(years_present) == 1:
        yr = years_present[0]
        kpi1_sub = f"Año {yr}* (Ene–Oct)" if yr == 2026 else f"Año {yr}"
    else:
        kpi1_sub = f"{len(years_present)} años ({years_present[0]}–{years_present[-1]})"
    kpi1_val = f"{total / 1_000_000:.2f} M" if total >= 1_000_000 else format_compact(total)

    if mod.empty:
        kpi2_sub = "Sin datos para el filtro"
    elif len(mod) == 1:
        r0 = mod.iloc[0]
        kpi2_sub = f"{format_compact(r0['Casos_Resueltos'])} de {format_compact(r0['Cantidad_Denuncias'])} casos"
    else:
        mod_rates = mod["Casos_Resueltos"] / mod["Cantidad_Denuncias"] * 100.0
        min_idx = mod_rates.idxmin()
        kpi2_sub = f"{short_modality(mod.loc[min_idx, 'Modalidad'])}: {mod_rates.loc[min_idx]:.1f}% (mín.)"

    if annual.empty or loss == 0:
        kpi3_sub = "Sin pérdida económica registrada"
    elif len(annual) == 1:
        yr = int(annual.iloc[0]["Anio"])
        kpi3_sub = f"Año {yr}* (Ene–Oct)" if yr == 2026 else f"Año {yr}"
    else:
        peak_idx = annual["Perdida_Economica_PEN"].idxmax()
        peak_year = int(annual.loc[peak_idx, "Anio"])
        peak_loss = float(annual.loc[peak_idx, "Perdida_Economica_PEN"])
        kpi3_sub = f"Pico en {peak_year}: {format_pen(peak_loss)}"

    if total == 0:
        kpi4_sub = "Sin datos para el filtro"
    elif emergency_total == 0:
        kpi4_sub = "Sin registros en Emergencia"
    else:
        diff_emerg = emergency_time - weighted_time
        kpi4_sub = f"{emergency_time:.1f} min en Emergencia ({diff_emerg:+.1f} min)"

    # KPI cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="kpi"><div class="kpi-label">DENUNCIAS TOTALES</div>'
            f'<div class="kpi-value">{kpi1_val}</div>'
            f'<div class="kpi-sub">{kpi1_sub}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="kpi red"><div class="kpi-label">TASA DE RESOLUCIÓN</div>'
            f'<div class="kpi-value red">{resolution_rate * 100:.1f}%</div>'
            f'<div class="kpi-sub">{kpi2_sub}</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="kpi cyan"><div class="kpi-label">PÉRDIDA ECONÓMICA EST.</div>'
            f'<div class="kpi-value">{format_pen(loss)}</div>'
            f'<div class="kpi-sub">{kpi3_sub}</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f'<div class="kpi blue"><div class="kpi-label">TIEMPO PROM. RESPUESTA</div>'
            f'<div class="kpi-value blue">{weighted_time:.1f} min</div>'
            f'<div class="kpi-sub">{kpi4_sub}</div></div>',
            unsafe_allow_html=True,
        )

    # Chart 1: Annual evolution (P1)
    if not annual.empty:
        annual["rate"] = (annual["digital_den"] / annual["Cantidad_Denuncias"].replace(0, pd.NA) * 100).fillna(0.0)
        annual["presencial_rate"] = (100.0 - annual["rate"]).where(annual["Cantidad_Denuncias"] > 0, 0.0)
        annual["color"] = annual["Anio"].apply(
            lambda y: "#173b7a" if y == 2023 else ("#677fa8" if y == 2024 else "#ccd3ee")
        )
    else:
        annual["rate"] = pd.Series(dtype="float")
        annual["presencial_rate"] = pd.Series(dtype="float")
        annual["color"] = pd.Series(dtype="str")

    annual_fig = go.Figure()
    annual_fig.add_trace(
        go.Bar(
            x=annual["Anio"].astype(str),
            y=annual["Cantidad_Denuncias"] / 1000,
            marker=dict(color=annual["color"]),
            text=[f"{v/1000:.0f}k" for v in annual["Cantidad_Denuncias"]],
            textposition="outside",
            textfont=dict(size=8, color="#52647a"),
            hovertemplate="%{x}: %{y:,.0f} mil denuncias<extra></extra>",
            width=0.58,
        )
    )
    annual_fig.add_trace(
        go.Scatter(
            x=annual["Anio"].astype(str),
            y=annual["rate"],
            mode="lines+markers",
            line=dict(color="#087ed1", width=2),
            marker=dict(size=6, color="#087ed1"),
            customdata=annual["presencial_rate"],
            yaxis="y2",
            hovertemplate="%{x}: %{y:.1f}% digital · %{customdata:.1f}% presencial<extra></extra>",
        )
    )
    y1_max = (annual["Cantidad_Denuncias"].max() / 1000) if not annual.empty else 1
    y2_max = annual["rate"].max() if not annual.empty else 0
    annual_fig.update_layout(
        height=205,
        margin=dict(l=25, r=22, t=16, b=24),
        barmode="group",
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(range=[0, max(1, y1_max) * 1.22], showticklabels=False, showgrid=False),
        yaxis2=dict(range=[0, max(30, y2_max * 1.25)], overlaying="y", side="right", showticklabels=False, showgrid=False),
    )
    annual_fig.update_xaxes(tickfont=dict(size=9, color="#657790"), showgrid=False, zeroline=False)

    # Chart 2: Modality bars (P3)
    if not mod.empty:
        mod["resolution_rate"] = (mod["Casos_Resueltos"] / mod["Cantidad_Denuncias"] * 100.0).fillna(0.0)
    else:
        mod["resolution_rate"] = pd.Series(dtype="float")

    modal_fig = go.Figure()
    for _, row in mod.iterrows():
        modal_fig.add_trace(
            go.Bar(
                x=[row["Cantidad_Denuncias"] / 1_000_000],
                y=[row["Modalidad"]],
                orientation="h",
                marker=dict(
                    color=(
                        "#ef3b43"
                        if "Extorsión" in row["Modalidad"]
                        else ("#d9e1f4" if row["Modalidad"] in ["Estafa", "Secuestro"] else "#4c75ad")
                    )
                ),
                text=f"{format_bar_vol(row['Cantidad_Denuncias'])} ({row['resolution_rate']:.1f}%)",
                textposition="outside",
                textfont=dict(size=8, color="#52647a"),
                customdata=[[row["Cantidad_Denuncias"], row["Casos_Resueltos"], row["resolution_rate"]]],
                hovertemplate="%{y}: %{customdata[0]:,.0f} denuncias · %{customdata[1]:,.0f} resueltos (%{customdata[2]:.1f}%)<extra></extra>",
                showlegend=False,
                width=0.42,
            )
        )
    mod_max_x = (mod["Cantidad_Denuncias"].max() / 1_000_000) if not mod.empty else 1
    modal_fig.update_layout(
        height=205,
        margin=dict(l=92, r=42, t=8, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        bargap=0.12,
        xaxis=dict(range=[0, max(0.001, mod_max_x) * 1.28]),
    )
    modal_fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
    modal_fig.update_yaxes(tickfont=dict(size=9, color="#52647a"), showgrid=False, zeroline=False)

    # Chart 4: Hourly heatmap (P5)
    heat = cur.execute(
        f"""
        SELECT Modalidad, Turno_Corto, SUM(Cantidad_Denuncias) AS Cantidad_Denuncias
        FROM v_denuncias
        {where_sql}
        GROUP BY Modalidad, Turno_Corto
        """,
        params,
    ).fetchdf()
    turn_order = ["Madrugada", "Mañana", "Tarde", "Noche"]
    heat_modalities = ["Robo", "Violencia contra la mujer e integrantes", "Hurto", "Estafa", "Extorsión"]
    present_heat_mods = [m for m in heat_modalities if not heat.empty and m in heat["Modalidad"].unique()]
    if not present_heat_mods and not heat.empty:
        present_heat_mods = sorted(heat["Modalidad"].dropna().unique())
    heat_pivot = (
        heat.pivot(index="Modalidad", columns="Turno_Corto", values="Cantidad_Denuncias").fillna(0)
        if not heat.empty
        else pd.DataFrame()
    )
    heat_pivot = heat_pivot.reindex(index=present_heat_mods, columns=turn_order, fill_value=0)
    row_share = heat_pivot.div(heat_pivot.sum(axis=1).replace(0, 1), axis=0) * 100

    heat_labels = [short_modality(m) for m in heat_pivot.index]
    heat_fig = go.Figure()
    heat_fig.add_trace(
        go.Heatmap(
            z=row_share.values,
            x=["Madrugada\n(00–06h)", "Mañana\n(06–12h)", "Tarde\n(12–18h)", "Noche\n(18–24h)"],
            y=heat_labels,
            colorscale=[[0, "#bcd5ed"], [0.25, "#96bee4"], [0.50, "#6ba6d7"], [0.75, "#3f89c7"], [1, "#0c63ad"]],
            zmin=0,
            zmax=50,
            text=[[f"{v:.0f}%" for v in row] for row in row_share.values],
            texttemplate="%{text}",
            textfont=dict(size=9, color="#18375d"),
            hovertemplate="%{y} · %{x}: %{z:.1f}%<extra></extra>",
            showscale=False,
        )
    )
    heat_fig.update_layout(height=190, margin=dict(l=90, r=10, t=6, b=25), paper_bgcolor="rgba(0,0,0,0)")
    heat_fig.update_xaxes(side="bottom", tickfont=dict(size=8, color="#657790"), showgrid=False)
    heat_fig.update_yaxes(tickfont=dict(size=8.5, color="#52647a"), showgrid=False, autorange="reversed")

    # Chart 5: Monthly seasonality 2026 vs 2025 (P2)
    p2_where, p2_params = build_where_clause(
        year_choice, region_choice, modality_choice, channel_choice, include_year=False
    )
    p2_filter_sql = f"{p2_where} AND" if p2_where else "WHERE"
    p2_df = cur.execute(
        f"""
        WITH meses AS (
            SELECT DISTINCT Mes, Mes_Corto
            FROM dim_cal
            WHERE Es_Comparable_Ene_Oct = 1
        ),
        agg AS (
            SELECT
                Mes,
                SUM(CASE WHEN Anio = 2025 THEN Cantidad_Denuncias ELSE 0 END) AS d2025,
                SUM(CASE WHEN Anio = 2026 THEN Cantidad_Denuncias ELSE 0 END) AS d2026
            FROM v_denuncias
            {p2_filter_sql} Es_Comparable_Ene_Oct = 1 AND Anio IN (2025, 2026)
            GROUP BY Mes
        )
        SELECT m.Mes, m.Mes_Corto, COALESCE(a.d2025, 0) AS d2025, COALESCE(a.d2026, 0) AS d2026
        FROM meses m
        LEFT JOIN agg a USING (Mes)
        ORDER BY m.Mes
        """,
        p2_params,
    ).fetchdf()

    p2_months = p2_df["Mes_Corto"].tolist()
    p2_2025 = p2_df["d2025"].astype(float).values
    p2_2026 = p2_df["d2026"].astype(float).values
    p2_var = [((v26 - v25) / v25 * 100) if v25 else 0.0 for v25, v26 in zip(p2_2025, p2_2026)]
    tot_2025 = float(p2_2025.sum())
    tot_2026 = float(p2_2026.sum())
    tot_var = ((tot_2026 - tot_2025) / tot_2025 * 100) if tot_2025 else 0.0
    p2_note = " · Filtro Año no aplica" if year_choice not in ("2018–2026", "2025", "2026") else ""
    p2_subtitle = (
        f"Ene–Oct 2026: {format_compact(tot_2026)} vs. {format_compact(tot_2025)} en 2025 ({tot_var:+.1f}%){p2_note}"
        if (tot_2025 or tot_2026)
        else f"Sin datos comparables 2025–2026 para los filtros activos{p2_note}"
    )

    p2_fig = go.Figure()
    p2_fig.add_trace(
        go.Scatter(
            x=p2_months,
            y=p2_2025 / 1000,
            name="2025",
            mode="lines+markers",
            line=dict(color="#8ea2c4", width=2, dash="dot"),
            marker=dict(size=5, color="#8ea2c4"),
            customdata=p2_2025,
            hovertemplate="2025 %{x}: %{customdata:,.0f} denuncias<extra></extra>",
        )
    )
    p2_fig.add_trace(
        go.Scatter(
            x=p2_months,
            y=p2_2026 / 1000,
            name="2026*",
            mode="lines+markers",
            line=dict(color="#087ed1", width=2.5),
            marker=dict(size=6, color="#087ed1"),
            customdata=list(zip(p2_2026, p2_var)),
            hovertemplate="2026* %{x}: %{customdata[0]:,.0f} denuncias (%{customdata[1]:+.1f}% vs 2025)<extra></extra>",
        )
    )
    p2_max_y = max(
        float(p2_2025.max()) / 1000 if len(p2_2025) else 0,
        float(p2_2026.max()) / 1000 if len(p2_2026) else 0,
    )
    p2_fig.update_layout(
        height=195,
        margin=dict(l=34, r=14, t=12, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=9, color="#52647a")),
        yaxis=dict(
            range=[0, max(1, p2_max_y) * 1.18],
            tickfont=dict(size=8.5, color="#657790"),
            ticksuffix="k",
            showgrid=True,
            gridcolor="#edf2f7",
            zeroline=False,
        ),
        xaxis=dict(tickfont=dict(size=9, color="#657790"), showgrid=False, zeroline=False),
    )

    # Chart 6: Estado de Emergencia vs Sin Declaratoria (P6)
    p6_df = cur.execute(
        f"""
        SELECT
            Estado_Emergencia,
            SUM(Cantidad_Denuncias) AS den,
            SUM(Casos_Resueltos) AS res,
            SUM(Tiempo_Respuesta_Min * Cantidad_Denuncias) AS wt
        FROM v_denuncias
        {where_sql}
        GROUP BY Estado_Emergencia
        """,
        params,
    ).fetchdf()

    p6_map = {}
    for _, r in p6_df.iterrows():
        den = float(r["den"])
        p6_map[int(r["Estado_Emergencia"])] = {
            "den": den,
            "res_rate": (float(r["res"]) / den * 100.0) if den else 0.0,
            "avg_time": (float(r["wt"]) / den) if den else 0.0,
        }

    has_emerg = 1 in p6_map and p6_map[1]["den"] > 0
    has_no_emerg = 0 in p6_map and p6_map[0]["den"] > 0
    if has_emerg and has_no_emerg:
        dt = p6_map[1]["avg_time"] - p6_map[0]["avg_time"]
        dr = p6_map[1]["res_rate"] - p6_map[0]["res_rate"]
        p6_subtitle = f"Con Emergencia vs. Sin Declaratoria: {dt:+.1f} min en respuesta | {dr:+.1f} pp en resolución"
    elif has_emerg:
        p6_subtitle = f"Solo registros con Estado de Emergencia ({p6_map[1]['avg_time']:.1f} min · {p6_map[1]['res_rate']:.1f}% res.)"
    elif has_no_emerg:
        p6_subtitle = f"Solo registros sin Declaratoria ({p6_map[0]['avg_time']:.1f} min · {p6_map[0]['res_rate']:.1f}% res.)"
    else:
        p6_subtitle = "Sin registros para los filtros activos"

    p6_labels = ["Sin Declaratoria", "Con Emergencia"]
    p6_times = [p6_map.get(0, {}).get("avg_time", 0.0), p6_map.get(1, {}).get("avg_time", 0.0)]
    p6_rates = [p6_map.get(0, {}).get("res_rate", 0.0), p6_map.get(1, {}).get("res_rate", 0.0)]
    p6_dens = [p6_map.get(0, {}).get("den", 0.0), p6_map.get(1, {}).get("den", 0.0)]

    emerg_fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Tiempo Prom. Respuesta (min)", "Tasa de Resolución (%)"),
        horizontal_spacing=0.14,
    )
    emerg_fig.add_trace(
        go.Bar(
            x=p6_labels,
            y=p6_times,
            marker=dict(color=["#9fb1cf", "#087ed1"]),
            text=[f"{v:.1f} min" if d > 0 else "—" for v, d in zip(p6_times, p6_dens)],
            textposition="outside",
            textfont=dict(size=9, color="#263a54"),
            customdata=p6_dens,
            hovertemplate="%{x}: %{y:.1f} min (%{customdata:,.0f} denuncias)<extra></extra>",
            showlegend=False,
            width=0.46,
        ),
        row=1,
        col=1,
    )
    emerg_fig.add_trace(
        go.Bar(
            x=p6_labels,
            y=p6_rates,
            marker=dict(color=["#9fb1cf", "#ef3b43"]),
            text=[f"{v:.1f}%" if d > 0 else "—" for v, d in zip(p6_rates, p6_dens)],
            textposition="outside",
            textfont=dict(size=9, color="#263a54"),
            customdata=p6_dens,
            hovertemplate="%{x}: %{y:.1f}% resuelto (%{customdata:,.0f} denuncias)<extra></extra>",
            showlegend=False,
            width=0.46,
        ),
        row=1,
        col=2,
    )
    emerg_fig.update_layout(
        height=195,
        margin=dict(l=16, r=16, t=28, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    emerg_fig.update_annotations(font=dict(size=9.5, color="#52647a"))
    emerg_fig.update_xaxes(tickfont=dict(size=8.5, color="#52647a"), showgrid=False, zeroline=False)
    emerg_fig.update_yaxes(
        range=[0, max(10, max(p6_times) * 1.28)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=1
    )
    emerg_fig.update_yaxes(
        range=[0, max(10, max(p6_rates) * 1.28)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=2
    )

    # Layout
    st.markdown('<div style="height:1px"></div>', unsafe_allow_html=True)
    chart1, chart2 = st.columns([58, 42])
    with chart1:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title">Evolución Anual de Denuncias y Adopción del Canal Digital (2018–2026*)</div>'
                f'<div class="chart-subtitle">Barras: Miles de denuncias | Línea celeste: {digital_share:.1f}% Digital vs. {presencial_share:.1f}% Presencial</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(annual_fig, width="stretch", config={"displayModeBar": False})
    with chart2:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title">Volumen y Tasa de Resolución por Modalidad</div>'
                '<div class="chart-subtitle">Acumulado 2018–2026 | Etiqueta derecha: % Casos Resueltos</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(modal_fig, width="stretch", config={"displayModeBar": False})

    chart3, chart4 = st.columns([58, 42])
    with chart3:
        with st.container(border=True):
            c3_title_col, c3_ctrl1, c3_ctrl2 = st.columns([50, 25, 25])
            with c3_ctrl1:
                geo_level = st.segmented_control(
                    "Nivel territorial",
                    ["Regiones", "Distritos"],
                    default="Regiones",
                    label_visibility="collapsed",
                    key="geo_level",
                ) or "Regiones"
            with c3_ctrl2:
                geo_metric = st.segmented_control(
                    "Métrica territorial",
                    ["Volumen", "Tasa x 10k"],
                    default="Volumen",
                    label_visibility="collapsed",
                    key="geo_metric",
                ) or "Volumen"

            order_col = "Cantidad_Denuncias" if geo_metric == "Volumen" else "tasa_10k"
            if geo_level == "Regiones":
                geo_top = cur.execute(
                    f"""
                    WITH dept_pop AS (
                        SELECT Departamento, SUM(Poblacion_Estimada) AS Poblacion_Estimada
                        FROM dim_loc
                        GROUP BY Departamento
                    ),
                    agg AS (
                        SELECT Departamento, SUM(Cantidad_Denuncias) AS Cantidad_Denuncias
                        FROM v_denuncias
                        {where_sql}
                        GROUP BY Departamento
                    )
                    SELECT * FROM (
                        SELECT
                            a.Departamento,
                            a.Cantidad_Denuncias,
                            p.Poblacion_Estimada,
                            CASE WHEN p.Poblacion_Estimada > 0 THEN a.Cantidad_Denuncias * 10000.0 / p.Poblacion_Estimada ELSE 0.0 END AS tasa_10k
                        FROM agg a
                        LEFT JOIN dept_pop p USING (Departamento)
                        ORDER BY {order_col} DESC
                        LIMIT 6
                    ) t
                    ORDER BY {order_col} ASC
                    """,
                    params,
                ).fetchdf()
                if not geo_top.empty:
                    geo_top["Label"] = geo_top["Departamento"].replace(
                        {"LIMA METROPOLITANA": "Lima Met.", "PROV. CONST. DEL CALLAO": "Callao"}
                    )
                title_level = "Top 6 Regiones"
            else:
                geo_top = cur.execute(
                    f"""
                    WITH agg AS (
                        SELECT
                            UBIGEO_HECHO,
                            Departamento,
                            Distrito,
                            Poblacion_Estimada,
                            SUM(Cantidad_Denuncias) AS Cantidad_Denuncias
                        FROM v_denuncias
                        {where_sql}
                        GROUP BY 1, 2, 3, 4
                    )
                    SELECT * FROM (
                        SELECT
                            *,
                            CASE WHEN Poblacion_Estimada > 0 THEN Cantidad_Denuncias * 10000.0 / Poblacion_Estimada ELSE 0.0 END AS tasa_10k
                        FROM agg
                        ORDER BY {order_col} DESC
                        LIMIT 8
                    ) t
                    ORDER BY {order_col} ASC
                    """,
                    params,
                ).fetchdf()
                if not geo_top.empty:
                    if region_choice == "Todas":
                        short_dept = geo_top["Departamento"].replace(
                            {"LIMA METROPOLITANA": "Lima", "PROV. CONST. DEL CALLAO": "Callao"}
                        )
                        geo_top["Label"] = geo_top["Distrito"] + " (" + short_dept.str.title() + ")"
                    else:
                        geo_top["Label"] = geo_top["Distrito"]
                title_level = f"Top 8 Distritos{'' if region_choice == 'Todas' else f' · {region_choice.title()}'}"

            geo_fig = go.Figure()
            if not geo_top.empty:
                top_idx = geo_top[order_col].idxmax()
                x_vals = geo_top["Cantidad_Denuncias"] / 1_000_000 if geo_metric == "Volumen" else geo_top["tasa_10k"]
                text_vals = (
                    [format_bar_vol(v) for v in geo_top["Cantidad_Denuncias"]]
                    if geo_metric == "Volumen"
                    else [f"{v:,.0f}" for v in geo_top["tasa_10k"]]
                )
                geo_fig.add_trace(
                    go.Bar(
                        y=geo_top["Label"],
                        x=x_vals,
                        orientation="h",
                        marker=dict(color=["#173b7a" if i == top_idx else "#607ba3" for i in geo_top.index]),
                        text=text_vals,
                        textposition="outside",
                        textfont=dict(size=8, color="#52647a"),
                        customdata=list(
                            zip(geo_top["Cantidad_Denuncias"], geo_top["Poblacion_Estimada"], geo_top["tasa_10k"])
                        ),
                        hovertemplate="%{y}: %{customdata[0]:,.0f} denuncias · %{customdata[2]:,.1f} x 10k hab. (Pob: %{customdata[1]:,.0f})<extra></extra>",
                        width=0.48,
                    )
                )
            geo_max_x = (
                (geo_top["Cantidad_Denuncias"].max() / 1_000_000 if geo_metric == "Volumen" else geo_top["tasa_10k"].max())
                if not geo_top.empty
                else 1
            )
            geo_fig.update_layout(
                height=190,
                margin=dict(l=125 if geo_level == "Distritos" else 108, r=44, t=5, b=12),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                xaxis=dict(range=[0, max(0.001, geo_max_x) * 1.24]),
            )
            geo_fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
            geo_fig.update_yaxes(tickfont=dict(size=8.5, color="#52647a"), showgrid=False, zeroline=False)

            title_metric = "Volumen Acumulado" if geo_metric == "Volumen" else "Riesgo Relativo (x 10,000 hab.)"
            sub_metric = (
                "Denuncias totales según filtros activos"
                if geo_metric == "Volumen"
                else "Denuncias por cada 10,000 habitantes (Población Estimada)"
            )
            with c3_title_col:
                st.markdown(
                    f'<div class="chart-title">{title_level} por {title_metric}</div>'
                    f'<div class="chart-subtitle">{sub_metric}</div>',
                    unsafe_allow_html=True,
                )
            st.plotly_chart(geo_fig, width="stretch", config={"displayModeBar": False})
    with chart4:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title">Patrón Horario por Modalidad Delictiva (% de denuncias)</div>'
                '<div class="chart-subtitle">Base para asignación de turnos de patrullaje localizado</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(heat_fig, width="stretch", config={"displayModeBar": False})

    chart5, chart6 = st.columns([58, 42])
    with chart5:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title">Estacionalidad Mensual: 2026* vs. 2025 (Periodo Comparable Ene–Oct)</div>'
                f'<div class="chart-subtitle">{p2_subtitle}</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(p2_fig, width="stretch", config={"displayModeBar": False})
    with chart6:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title">Evaluación Estado de Emergencia: Respuesta vs. Resolución</div>'
                f'<div class="chart-subtitle">{p6_subtitle}</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(emerg_fig, width="stretch", config={"displayModeBar": False})

    st.markdown(
        '<div class="footer"><div>Fuente: Sistema de Denuncias Policiales (SIDPOL) 2018–2026 (DuckDB · Modelo Estrella: 378,187 registros) | *2026: Enero–Octubre.</div>'
        '<div>PÁGINA 1 · EXPLORATORIO</div></div>',
        unsafe_allow_html=True,
    )


def render_explanatory_page():
    """Render Page 2: Explanatory Storytelling Dashboard based on Maqueta.excalidraw."""
    cur = get_db().cursor()

    st.markdown(
        """
        <div class="topbar-story">
          <div>
            <div class="brand-kicker">OBSERVATORIO SIDPOL · DASHBOARD ACLARATORIO</div>
            <div class="story-headline">Crear unidades especializadas en Extorsión y Estafa:</div>
            <div class="story-sub">los únicos delitos que se dispararon desde 2018 y hoy tienen la menor tasa de resolución.</div>
          </div>
          <div class="story-badge">STORYTELLING · 2018–2026</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. Indexed evolution Base 2018 = 100 (comparable Ene-Oct)
    idx_df = cur.execute(
        """
        WITH base AS (
            SELECT Modalidad, Anio, SUM(Cantidad_Denuncias) AS den
            FROM v_denuncias
            WHERE Es_Comparable_Ene_Oct = 1
              AND Modalidad IN ('Extorsión', 'Estafa', 'Hurto', 'Violencia contra la mujer e integrantes', 'Robo')
            GROUP BY 1, 2
        ),
        b2018 AS (
            SELECT Modalidad, den AS den_2018
            FROM base
            WHERE Anio = 2018
        )
        SELECT
            b.Modalidad,
            b.Anio,
            b.den,
            b.den * 100.0 / NULLIF(b18.den_2018, 0) AS idx_2018
        FROM base b
        JOIN b2018 b18 USING (Modalidad)
        ORDER BY b.Modalidad, b.Anio
        """
    ).fetchdf()

    # 2. Resolution gap and economic loss by modality + national average
    gap_df = cur.execute(
        """
        SELECT
            Modalidad,
            SUM(Cantidad_Denuncias) AS den,
            SUM(Casos_Resueltos) AS res,
            SUM(Casos_Resueltos) * 100.0 / NULLIF(SUM(Cantidad_Denuncias), 0) AS res_rate,
            SUM(Perdida_Economica_PEN) AS loss
        FROM v_denuncias
        GROUP BY Modalidad
        ORDER BY res_rate ASC
        """
    ).fetchdf()

    nat_totals = cur.execute(
        "SELECT SUM(Casos_Resueltos) * 100.0 / NULLIF(SUM(Cantidad_Denuncias), 0) FROM v_denuncias"
    ).fetchone()
    nat_res_rate = float(nat_totals[0]) if nat_totals and nat_totals[0] is not None else 0.0

    # 3. Top 3 critical regions by Extorsión growth (2018 vs 2026, Ene-Oct, >=50 cases in 2018)
    focos_df = cur.execute(
        """
        WITH reg AS (
            SELECT Departamento, Anio, SUM(Cantidad_Denuncias) AS den
            FROM v_denuncias
            WHERE Es_Comparable_Ene_Oct = 1 AND Modalidad = 'Extorsión'
            GROUP BY 1, 2
        )
        SELECT
            r26.Departamento,
            r18.den AS den_2018,
            r26.den AS den_2026,
            r26.den * 1.0 / NULLIF(r18.den, 0) AS mult
        FROM reg r26
        JOIN reg r18 ON r26.Departamento = r18.Departamento AND r18.Anio = 2018
        WHERE r26.Anio = 2026 AND r18.den >= 50
        ORDER BY mult DESC
        LIMIT 3
        """
    ).fetchdf()

    # Joint loss Extorsión + Estafa
    focus_loss_df = gap_df[gap_df["Modalidad"].isin(["Extorsión", "Estafa"])]
    joint_loss_pen = float(focus_loss_df["loss"].sum()) if not focus_loss_df.empty else 0.0

    # Build Story Chart 1: Indexed lines
    story_styles = {
        "Extorsión": {"color": "#df0606", "width": 3.0},
        "Estafa": {"color": "#e66c1c", "width": 2.6},
        "Hurto": {"color": "#8b9cb3", "width": 1.6},
        "Violencia contra la mujer e integrantes": {"color": "#adb9ca", "width": 1.6},
        "Robo": {"color": "#6e8099", "width": 1.8},
    }
    story_order = ["Robo", "Violencia contra la mujer e integrantes", "Hurto", "Estafa", "Extorsión"]

    idx_fig = go.Figure()
    idx_fig.add_hline(y=100, line_dash="dash", line_color="#94a3b8", line_width=1.2)
    idx_fig.add_annotation(
        x=2018.05,
        y=100,
        text="Línea base 2018 = 100",
        showarrow=False,
        yshift=-12,
        xanchor="left",
        font=dict(size=9, color="#64748b"),
    )

    for mod_name in story_order:
        sub = idx_df[idx_df["Modalidad"] == mod_name].sort_values("Anio")
        if sub.empty:
            continue
        style = story_styles[mod_name]
        is_focal = mod_name in ("Extorsión", "Estafa")
        last_row = sub.iloc[-1]
        last_idx = float(last_row["idx_2018"])
        if last_idx >= 200:
            end_label = f"{short_modality(mod_name)} {last_idx / 100:.1f}x"
        else:
            pct_chg = last_idx - 100.0
            end_label = f"{short_modality(mod_name)} ({pct_chg:+.0f}%)"

        idx_fig.add_trace(
            go.Scatter(
                x=sub["Anio"],
                y=sub["idx_2018"],
                name=short_modality(mod_name),
                mode="lines+markers" if is_focal else "lines",
                line=dict(color=style["color"], width=style["width"]),
                marker=dict(size=6 if mod_name == "Extorsión" else 5, color=style["color"]),
                customdata=list(zip(sub["den"], sub["idx_2018"] / 100.0)),
                hovertemplate=f"{short_modality(mod_name)} %{{x}}: índice %{{y:.0f}} (%{{customdata[1]:.1f}}x · %{{customdata[0]:,.0f}} casos)<extra></extra>",
                showlegend=False,
            )
        )
        # Direct end-of-line label (Step 3 & 4: remove legend clutter, focus attention)
        idx_fig.add_annotation(
            x=float(last_row["Anio"]) + 0.08,
            y=last_idx,
            text=f"<b>{end_label}</b>" if is_focal else end_label,
            showarrow=False,
            xanchor="left",
            font=dict(size=10 if is_focal else 9, color=style["color"]),
        )

    # Highlight 2025 peak on Extorsión
    ext_sub = idx_df[idx_df["Modalidad"] == "Extorsión"]
    if not ext_sub.empty:
        peak_r = ext_sub.loc[ext_sub["idx_2018"].idxmax()]
        idx_fig.add_annotation(
            x=int(peak_r["Anio"]),
            y=float(peak_r["idx_2018"]),
            text=f"Pico {int(peak_r['Anio'])}: {peak_r['idx_2018'] / 100:.1f}x ({int(peak_r['den']):,} casos)",
            showarrow=True,
            arrowhead=2,
            arrowsize=0.8,
            arrowcolor="#df0606",
            ax=-40,
            ay=-22,
            font=dict(size=9.5, color="#df0606"),
        )

    max_idx = float(idx_df["idx_2018"].max()) if not idx_df.empty else 1000.0
    idx_fig.update_layout(
        height=390,
        margin=dict(l=28, r=128, t=22, b=26),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="linear",
            dtick=1,
            range=[2017.85, 2027.35],
            tickfont=dict(size=9.5, color="#52647a"),
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(
            range=[0, max_idx * 1.12],
            tickfont=dict(size=8.5, color="#7c8ba0"),
            showgrid=False,
            zeroline=False,
        ),
    )

    # Build Story Chart 2: Resolution gap & loss (show 6 main modalities as in Maqueta)
    gap_plot = gap_df[gap_df["Modalidad"] != "Secuestro"].copy().sort_values("res_rate", ascending=True)
    gap_fig = go.Figure()
    gap_fig.add_vline(x=nat_res_rate, line_dash="dash", line_color="#64748b", line_width=1.2)
    gap_fig.add_annotation(
        x=nat_res_rate,
        y=len(gap_plot) - 0.35,
        text=f"Prom. nacional: {nat_res_rate:.1f}%",
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=9, color="#475569"),
    )

    bar_colors = []
    bar_texts = []
    for _, r in gap_plot.iterrows():
        m = r["Modalidad"]
        if m == "Extorsión":
            bar_colors.append("#df0606")
            bar_texts.append(f"{r['res_rate']:.1f}% ({format_pen(r['loss'])})")
        elif m == "Estafa":
            bar_colors.append("#e66c1c")
            bar_texts.append(f"{r['res_rate']:.1f}% ({format_pen(r['loss'])})")
        else:
            bar_colors.append("#cbd5e1")
            bar_texts.append(f"{r['res_rate']:.1f}%")

    gap_fig.add_trace(
        go.Bar(
            y=[short_modality(m) for m in gap_plot["Modalidad"]],
            x=gap_plot["res_rate"],
            orientation="h",
            marker=dict(color=bar_colors),
            text=bar_texts,
            textposition="outside",
            textfont=dict(size=9.5, color="#263a54"),
            customdata=list(zip(gap_plot["den"], gap_plot["res"], gap_plot["loss"])),
            hovertemplate="%{y}: %{x:.1f}% resuelto (%{customdata[1]:,.0f} / %{customdata[0]:,.0f}) · Pérdida: S/ %{customdata[2]:,.0f}<extra></extra>",
            width=0.52,
        )
    )
    max_rate = float(gap_plot["res_rate"].max()) if not gap_plot.empty else 40.0
    gap_fig.update_layout(
        height=245,
        margin=dict(l=88, r=82, t=22, b=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=[0, max_rate * 1.38], showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(tickfont=dict(size=9.5, color="#334155"), showgrid=False, zeroline=False),
    )

    # Render 2-column Storytelling layout
    col_left, col_right = st.columns([58, 42])
    with col_left:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title" style="font-size:14px">1. El delito mutó: el robo cayó a la mitad, pero extorsión y estafa explotaron</div>'
                '<div class="chart-subtitle">Evolución indexada de denuncias (Base 2018 = 100 | Ene–Oct comparable)</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(idx_fig, width="stretch", config={"displayModeBar": False})
            st.markdown(
                f'<div class="story-note">Fuente: SIDPOL 2018–2026 | Pérdida conjunta Extorsión + Estafa: <b>{format_pen(joint_loss_pen).replace(" M", " millones")}</b>.</div>',
                unsafe_allow_html=True,
            )

    with col_right:
        with st.container(border=True):
            st.markdown(
                '<div class="chart-title" style="font-size:14px">2. La brecha: menor resolución y mayor daño económico</div>'
                '<div class="chart-subtitle">Tasa de resolución promedio (2018–2026) y pérdida acumulada</div>',
                unsafe_allow_html=True,
            )
            st.plotly_chart(gap_fig, width="stretch", config={"displayModeBar": False})

        focos_parts = [f"<b>{short_region(r['Departamento'])} ({r['mult']:.1f}x)</b>" for _, r in focos_df.iterrows()]
        if len(focos_parts) >= 2:
            focos_text = ", ".join(focos_parts[:-1]) + " y " + focos_parts[-1]
        elif focos_parts:
            focos_text = focos_parts[0]
        else:
            focos_text = "zonas críticas de mayor crecimiento"

        st.markdown(
            f"""
            <div class="action-box">
              <div class="action-kicker">ACCIÓN RECOMENDADA (FOCALIZACIÓN)</div>
              <div class="action-body">
                Redirigir presupuesto hacia unidades de inteligencia financiera y rastreo digital en los 3 focos críticos de crecimiento en Extorsión (2018–2026*):
                {focos_text}.<br>
                <span style="color:#64748b;font-size:11px">Impacto conjunto en juego: {format_pen(joint_loss_pen)} en pérdidas acumuladas y las tasas de resolución más bajas del país.</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="footer"><div>Fuente: Sistema de Denuncias Policiales (SIDPOL) 2018–2026 (DuckDB · Modelo Estrella: 378,187 registros) | *2026: Enero–Octubre.</div>'
        '<div>PÁGINA 2 · ACLARATORIO</div></div>',
        unsafe_allow_html=True,
    )


# Page switcher
nav_left, nav_right = st.columns([70, 30])
with nav_left:
    st.markdown(
        '<div style="color:#52647a;font-size:11px;padding-top:6px;font-weight:600">'
        'Observatorio SIDPOL · Análisis de Denuncias Policiales (2018–2026*)'
        '</div>',
        unsafe_allow_html=True,
    )
with nav_right:
    active_page = st.segmented_control(
        "Vista",
        ["Página 1 · Exploratorio", "Página 2 · Aclaratorio"],
        default="Página 1 · Exploratorio",
        label_visibility="collapsed",
        key="active_page",
    ) or "Página 1 · Exploratorio"

if active_page == "Página 1 · Exploratorio":
    render_exploratory_page()
else:
    render_explanatory_page()

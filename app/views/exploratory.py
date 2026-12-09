import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from db import build_where_clause, get_db, get_filter_options
from ui import (
    PALETTE,
    PLOTLY_CONFIG,
    format_bar_vol,
    format_compact,
    format_pen,
    render_footer,
    render_kpi_card,
    short_modality,
)


def _render_header_and_filters(opts):
    """Render the dark header bar and overlaid selectbox filters."""
    st.html(
        """
        <div class="topbar">
          <div>
            <div class="brand-kicker">OBSERVATORIO SIDPOL</div>
            <div class="brand-title">Dashboard Exploratorio de Denuncias Policiales (2018–2026)</div>
          </div>
          <div></div><div></div><div></div>
          <div></div>
        </div>
        """
    )

    filter_col1, filter_col2, filter_col3, filter_col4, filter_col5 = st.columns([52, 12, 12, 12, 12])
    with filter_col1:
        st.html("<div style='height:1px'></div>")
    with filter_col2:
        year_choice = st.selectbox("Año", ["2018–2026"] + opts["years"])
    with filter_col3:
        region_choice = st.selectbox("Región", ["Todas"] + opts["regions"])
    with filter_col4:
        modality_choice = st.selectbox("Modalidad", ["Todas"] + opts["modalities"])
    with filter_col5:
        channel_choice = st.selectbox("Canal", ["Todos"] + opts["channels"])

    st.html(
        "<style>div[data-testid='stHorizontalBlock']:has([data-testid='stSelectbox']){margin-top:-63px;min-height:63px;align-items:end}</style>"
    )
    return year_choice, region_choice, modality_choice, channel_choice


def _fetch_base_data(cur, where_sql, params):
    """Fetch aggregate KPI totals, annual evolution, and modality breakdown."""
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

    return kpi_row, annual, mod


def _render_kpis(kpi_row, annual, mod):
    """Compute dynamic KPI subtitles, render the 4 cards, and return channel shares."""
    total, resolved, loss, wt_sum, emergency_total, emergency_wt, digital_total = [float(x) for x in kpi_row]
    resolution_rate = resolved / total if total else 0.0
    weighted_time = wt_sum / total if total else 0.0
    emergency_time = emergency_wt / emergency_total if emergency_total else 0.0
    digital_share = (digital_total / total * 100.0) if total else 0.0
    presencial_share = (100.0 - digital_share) if total else 0.0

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

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("DENUNCIAS TOTALES", kpi1_val, kpi1_sub)
    with k2:
        render_kpi_card("TASA DE RESOLUCIÓN", f"{resolution_rate * 100:.1f}%", kpi2_sub, "red", "red")
    with k3:
        render_kpi_card("PÉRDIDA ECONÓMICA EST.", format_pen(loss), kpi3_sub, "cyan")
    with k4:
        render_kpi_card("TIEMPO PROM. RESPUESTA", f"{weighted_time:.1f} min", kpi4_sub, "blue", "blue")

    return digital_share, presencial_share


def _build_annual_chart(annual):
    """Build Chart 1: Annual crime reports and digital channel adoption (P1)."""
    df = annual.copy()
    if not df.empty:
        df["rate"] = (df["digital_den"] / df["Cantidad_Denuncias"].replace(0, pd.NA) * 100).fillna(0.0)
        df["presencial_rate"] = (100.0 - df["rate"]).where(df["Cantidad_Denuncias"] > 0, 0.0)
        df["color"] = df["Anio"].apply(
            lambda y: PALETTE["primary_dark"]
            if y == 2023
            else (PALETTE["primary_muted"] if y == 2024 else PALETTE["neutral_bar"])
        )
    else:
        df["rate"] = pd.Series(dtype="float")
        df["presencial_rate"] = pd.Series(dtype="float")
        df["color"] = pd.Series(dtype="str")

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["Anio"].astype(str),
            y=df["Cantidad_Denuncias"] / 1000,
            marker=dict(color=df["color"]),
            text=[f"{v/1000:.0f}k" for v in df["Cantidad_Denuncias"]],
            textposition="outside",
            textfont=dict(size=8, color=PALETTE["text_secondary"]),
            hovertemplate="%{x}: %{y:,.0f} mil denuncias<extra></extra>",
            width=0.58,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Anio"].astype(str),
            y=df["rate"],
            mode="lines+markers",
            line=dict(color=PALETTE["primary"], width=2.2),
            marker=dict(size=6, color=PALETTE["primary"]),
            customdata=df["presencial_rate"],
            yaxis="y2",
            hovertemplate="%{x}: %{y:.1f}% digital · %{customdata:.1f}% presencial<extra></extra>",
        )
    )
    y1_max = (df["Cantidad_Denuncias"].max() / 1000) if not df.empty else 1
    y2_max = df["rate"].max() if not df.empty else 0
    fig.update_layout(
        height=205,
        margin=dict(l=25, r=22, t=16, b=24),
        barmode="group",
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(range=[0, max(1, y1_max) * 1.22], showticklabels=False, showgrid=False),
        yaxis2=dict(range=[0, max(30, y2_max * 1.25)], overlaying="y", side="right", showticklabels=False, showgrid=False),
    )
    fig.update_xaxes(tickfont=dict(size=9, color=PALETTE["text_muted"]), showgrid=False, zeroline=False)
    return fig


def _build_modality_chart(mod):
    """Build Chart 2: Volume and resolution rate by modality (P3)."""
    df = mod.copy()
    if not df.empty:
        df["resolution_rate"] = (df["Casos_Resueltos"] / df["Cantidad_Denuncias"] * 100.0).fillna(0.0)
    else:
        df["resolution_rate"] = pd.Series(dtype="float")

    fig = go.Figure()
    for _, row in df.iterrows():
        fig.add_trace(
            go.Bar(
                x=[row["Cantidad_Denuncias"] / 1_000_000],
                y=[row["Modalidad"]],
                orientation="h",
                marker=dict(
                    color=(
                        PALETTE["alert"]
                        if "Extorsión" in row["Modalidad"]
                        else (PALETTE["neutral_bar"] if row["Modalidad"] in ["Estafa", "Secuestro"] else PALETTE["primary_muted"])
                    )
                ),
                text=f"{format_bar_vol(row['Cantidad_Denuncias'])} ({row['resolution_rate']:.1f}%)",
                textposition="outside",
                textfont=dict(size=8, color=PALETTE["text_secondary"]),
                customdata=[[row["Cantidad_Denuncias"], row["Casos_Resueltos"], row["resolution_rate"]]],
                hovertemplate="%{y}: %{customdata[0]:,.0f} denuncias · %{customdata[1]:,.0f} resueltos (%{customdata[2]:.1f}%)<extra></extra>",
                showlegend=False,
                width=0.42,
            )
        )
    mod_max_x = (df["Cantidad_Denuncias"].max() / 1_000_000) if not df.empty else 1
    fig.update_layout(
        height=205,
        margin=dict(l=92, r=42, t=8, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        bargap=0.12,
        xaxis=dict(range=[0, max(0.001, mod_max_x) * 1.28]),
    )
    fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
    fig.update_yaxes(tickfont=dict(size=9, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)
    return fig


def _render_geo_card(cur, where_sql, params, region_choice):
    """Render Chart 3: Territorial distribution by region/district and volume/rate per 10k (P4)."""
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
                    marker=dict(
                        color=[PALETTE["primary_dark"] if i == top_idx else PALETTE["primary_muted"] for i in geo_top.index]
                    ),
                    text=text_vals,
                    textposition="outside",
                    textfont=dict(size=8, color=PALETTE["text_secondary"]),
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
        geo_fig.update_yaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)

        title_metric = "Volumen Acumulado" if geo_metric == "Volumen" else "Riesgo Relativo (x 10,000 hab.)"
        sub_metric = (
            "Denuncias totales según filtros activos"
            if geo_metric == "Volumen"
            else "Denuncias por cada 10,000 habitantes (Población Estimada)"
        )
        with c3_title_col:
            st.html(
                f'<div class="chart-title">{title_level} por {title_metric}</div>'
                f'<div class="chart-subtitle">{sub_metric}</div>'
            )
        st.plotly_chart(geo_fig, width="stretch", config=PLOTLY_CONFIG)


def _build_heatmap_chart(cur, where_sql, params):
    """Build Chart 4: Hourly distribution heatmap by crime modality (P5)."""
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

    heat_fig = go.Figure()
    heat_fig.add_trace(
        go.Heatmap(
            z=row_share.values,
            x=["Madrugada\n(00–06h)", "Mañana\n(06–12h)", "Tarde\n(12–18h)", "Noche\n(18–24h)"],
            y=[short_modality(m) for m in heat_pivot.index],
            colorscale=PALETTE["heatmap_scale"],
            zmin=0,
            zmax=50,
            text=[[f"{v:.0f}%" for v in row] for row in row_share.values],
            texttemplate="%{text}",
            textfont=dict(size=9, color=PALETTE["text_primary"]),
            hovertemplate="%{y} · %{x}: %{z:.1f}%<extra></extra>",
            showscale=False,
        )
    )
    heat_fig.update_layout(height=190, margin=dict(l=90, r=10, t=6, b=25), paper_bgcolor="rgba(0,0,0,0)")
    heat_fig.update_xaxes(side="bottom", tickfont=dict(size=8, color=PALETTE["text_muted"]), showgrid=False)
    heat_fig.update_yaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, autorange="reversed")
    return heat_fig


def _build_monthly_p2_chart(cur, year_choice, region_choice, modality_choice, channel_choice):
    """Build Chart 5: Comparable Ene–Oct monthly seasonality 2026* vs 2025 (P2)."""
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

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=p2_months,
            y=p2_2025 / 1000,
            name="2025",
            mode="lines+markers",
            line=dict(color=PALETTE["neutral_bar_mid"], width=2, dash="dot"),
            marker=dict(size=5, color=PALETTE["neutral_bar_mid"]),
            customdata=p2_2025,
            hovertemplate="2025 %{x}: %{customdata:,.0f} denuncias<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=p2_months,
            y=p2_2026 / 1000,
            name="2026*",
            mode="lines+markers",
            line=dict(color=PALETTE["primary"], width=2.5),
            marker=dict(size=6, color=PALETTE["primary"]),
            customdata=list(zip(p2_2026, p2_var)),
            hovertemplate="2026* %{x}: %{customdata[0]:,.0f} denuncias (%{customdata[1]:+.1f}% vs 2025)<extra></extra>",
        )
    )
    p2_max_y = max(
        float(p2_2025.max()) / 1000 if len(p2_2025) else 0,
        float(p2_2026.max()) / 1000 if len(p2_2026) else 0,
    )
    fig.update_layout(
        height=195,
        margin=dict(l=34, r=14, t=12, b=24),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1,
            font=dict(size=9, color=PALETTE["text_secondary"]),
        ),
        yaxis=dict(
            range=[0, max(1, p2_max_y) * 1.18],
            tickfont=dict(size=8.5, color=PALETTE["text_muted"]),
            ticksuffix="k",
            showgrid=True,
            gridcolor=PALETTE["grid"],
            zeroline=False,
        ),
        xaxis=dict(tickfont=dict(size=9, color=PALETTE["text_muted"]), showgrid=False, zeroline=False),
    )
    return fig, p2_subtitle


def _build_emergency_p6_chart(cur, where_sql, params):
    """Build Chart 6: State of Emergency impact on response time & resolution rate (P6)."""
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

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Tiempo Prom. Respuesta (min)", "Tasa de Resolución (%)"),
        horizontal_spacing=0.14,
    )
    fig.add_trace(
        go.Bar(
            x=p6_labels,
            y=p6_times,
            marker=dict(color=[PALETTE["neutral_bar_mid"], PALETTE["info"]]),
            text=[f"{v:.1f} min" if d > 0 else "—" for v, d in zip(p6_times, p6_dens)],
            textposition="outside",
            textfont=dict(size=9, color=PALETTE["text_primary"]),
            customdata=p6_dens,
            hovertemplate="%{x}: %{y:.1f} min (%{customdata:,.0f} denuncias)<extra></extra>",
            showlegend=False,
            width=0.46,
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=p6_labels,
            y=p6_rates,
            marker=dict(color=[PALETTE["neutral_bar_mid"], PALETTE["alert"]]),
            text=[f"{v:.1f}%" if d > 0 else "—" for v, d in zip(p6_rates, p6_dens)],
            textposition="outside",
            textfont=dict(size=9, color=PALETTE["text_primary"]),
            customdata=p6_dens,
            hovertemplate="%{x}: %{y:.1f}% resuelto (%{customdata:,.0f} denuncias)<extra></extra>",
            showlegend=False,
            width=0.46,
        ),
        row=1,
        col=2,
    )
    fig.update_layout(
        height=195,
        margin=dict(l=16, r=16, t=28, b=22),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_annotations(font=dict(size=9.5, color=PALETTE["text_secondary"]))
    fig.update_xaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)
    fig.update_yaxes(
        range=[0, max(10, max(p6_times) * 1.28)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=1
    )
    fig.update_yaxes(
        range=[0, max(10, max(p6_rates) * 1.28)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=2
    )
    return fig, p6_subtitle


def render_exploratory_page():
    """Render Page 1: Exploratory Dashboard (P1–P6) queried via DuckDB."""
    cur = get_db().cursor()
    opts = get_filter_options()
    year_choice, region_choice, modality_choice, channel_choice = _render_header_and_filters(opts)
    where_sql, params = build_where_clause(year_choice, region_choice, modality_choice, channel_choice)

    kpi_row, annual, mod = _fetch_base_data(cur, where_sql, params)
    digital_share, presencial_share = _render_kpis(kpi_row, annual, mod)

    annual_fig = _build_annual_chart(annual)
    modal_fig = _build_modality_chart(mod)
    heat_fig = _build_heatmap_chart(cur, where_sql, params)
    p2_fig, p2_subtitle = _build_monthly_p2_chart(cur, year_choice, region_choice, modality_choice, channel_choice)
    emerg_fig, p6_subtitle = _build_emergency_p6_chart(cur, where_sql, params)

    st.html('<div style="height:1px"></div>')
    chart1, chart2 = st.columns([58, 42])
    with chart1:
        with st.container(border=True):
            st.html(
                '<div class="chart-title">Evolución Anual de Denuncias y Adopción del Canal Digital (2018–2026*)</div>'
                f'<div class="chart-subtitle">Barras: Miles de denuncias | Línea verde petróleo: {digital_share:.1f}% Digital vs. {presencial_share:.1f}% Presencial</div>'
            )
            st.plotly_chart(annual_fig, width="stretch", config=PLOTLY_CONFIG)
    with chart2:
        with st.container(border=True):
            st.html(
                '<div class="chart-title">Volumen y Tasa de Resolución por Modalidad</div>'
                '<div class="chart-subtitle">Acumulado 2018–2026 | Etiqueta derecha: % Casos Resueltos</div>'
            )
            st.plotly_chart(modal_fig, width="stretch", config=PLOTLY_CONFIG)

    chart3, chart4 = st.columns([58, 42])
    with chart3:
        _render_geo_card(cur, where_sql, params, region_choice)
    with chart4:
        with st.container(border=True):
            st.html(
                '<div class="chart-title">Patrón Horario por Modalidad Delictiva (% de denuncias)</div>'
                '<div class="chart-subtitle">Base para asignación de turnos de patrullaje localizado</div>'
            )
            st.plotly_chart(heat_fig, width="stretch", config=PLOTLY_CONFIG)

    chart5, chart6 = st.columns([58, 42])
    with chart5:
        with st.container(border=True):
            st.html(
                '<div class="chart-title">Estacionalidad Mensual: 2026* vs. 2025 (Periodo Comparable Ene–Oct)</div>'
                f'<div class="chart-subtitle">{p2_subtitle}</div>'
            )
            st.plotly_chart(p2_fig, width="stretch", config=PLOTLY_CONFIG)
    with chart6:
        with st.container(border=True):
            st.html(
                '<div class="chart-title">Evaluación Estado de Emergencia: Respuesta vs. Resolución</div>'
                f'<div class="chart-subtitle">{p6_subtitle}</div>'
            )
            st.plotly_chart(emerg_fig, width="stretch", config=PLOTLY_CONFIG)

    render_footer("PÁGINA 1 · EXPLORATORIO")

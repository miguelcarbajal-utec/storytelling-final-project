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
    render_banner,
    render_footer,
    render_kpi_card,
    short_modality,
)


def _on_otros_toggle():
    """Reset modality selection if 'Otros' is hidden while selected."""
    if not st.session_state.get("exp_include_otros", False) and st.session_state.get("exp_modality") == "Otros":
        st.session_state["exp_modality"] = "Todas"


def _render_header_and_filters(opts):
    """Render the hero banner and native filter controls with 'Otros' toggle."""
    include_otros_state = bool(st.session_state.get("exp_include_otros", False))
    if not include_otros_state and st.session_state.get("exp_modality") == "Otros":
        st.session_state["exp_modality"] = "Todas"

    kicker = (
        "OBSERVATORIO SIDPOL · UNIVERSO COMPLETO"
        if include_otros_state
        else "OBSERVATORIO SIDPOL · DELITOS TIPIFICADOS"
    )
    subtitle = (
        'Análisis interactivo por año, región, modalidad y canal (incluye categoría residual "Otros")'
        if include_otros_state
        else 'Análisis interactivo por año, región, modalidad y canal (excluye categoría residual "Otros")'
    )
    render_banner(
        kicker,
        "Dashboard Exploratorio de Denuncias Policiales (2018-2026*)",
        subtitle,
        badge="PÁGINA 1 · P1-P6",
    )

    mod_options = opts["modalities"] if include_otros_state else [m for m in opts["modalities"] if m != "Otros"]

    with st.container(border=True, key="card_filters"):
        c1, c2, c3, c4, c5 = st.columns([1.0, 1.2, 1.35, 1.0, 1.15], vertical_alignment="bottom")
        with c1:
            year_choice = st.selectbox("Año", ["2018-2026"] + opts["years"], key="exp_year")
        with c2:
            region_choice = st.selectbox("Región", ["Todas"] + opts["regions"], key="exp_region")
        with c3:
            modality_choice = st.selectbox("Modalidad", ["Todas"] + mod_options, key="exp_modality")
        with c4:
            channel_choice = st.selectbox("Canal", ["Todos"] + opts["channels"], key="exp_channel")
        with c5:
            include_otros = st.toggle(
                'Incluir "Otros"',
                value=False,
                key="exp_include_otros",
                on_change=_on_otros_toggle,
                help=(
                    'La categoría residual "Otros" concentra 36.8% del volumen bruto sin tipificación '
                    "accionable. Actívala para inspeccionar el universo completo."
                ),
            )

    return year_choice, region_choice, modality_choice, channel_choice, include_otros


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
            SUM(Casos_Resueltos) AS Casos_Resueltos,
            SUM(Perdida_Economica_PEN) AS Perdida_Economica_PEN
        FROM v_denuncias
        {where_sql}
        GROUP BY Modalidad
        HAVING SUM(Cantidad_Denuncias) > 0
        ORDER BY Cantidad_Denuncias ASC
        """,
        params,
    ).fetchdf()

    return kpi_row, annual, mod


def _render_kpis(kpi_row, annual, mod, include_otros):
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
        kpi1_sub = f"9 años · {digital_share:.1f}% digital / {presencial_share:.1f}% pres."
    elif len(years_present) == 1:
        yr = years_present[0]
        yr_lbl = f"Año {yr}* (Ene-Oct)" if yr == 2026 else f"Año {yr}"
        kpi1_sub = f"{yr_lbl} · {digital_share:.1f}% digital / {presencial_share:.1f}% pres."
    else:
        kpi1_sub = f"{years_present[0]}-{years_present[-1]} · {digital_share:.1f}% digital"
    kpi1_val = f"{total / 1_000_000:.2f} M" if total >= 1_000_000 else format_compact(total)
    kpi1_label = "DENUNCIAS TOTALES" if include_otros else "DENUNCIAS TIPIFICADAS"

    if mod.empty:
        kpi2_sub = "Sin datos para el filtro"
    elif len(mod) == 1:
        r0 = mod.iloc[0]
        kpi2_sub = f"{format_compact(r0['Casos_Resueltos'])} de {format_compact(r0['Cantidad_Denuncias'])} casos"
    else:
        mod_rates = mod["Casos_Resueltos"] / mod["Cantidad_Denuncias"] * 100.0
        min_idx = mod_rates.idxmin()
        kpi2_sub = f"Mín.: {short_modality(mod.loc[min_idx, 'Modalidad'])} ({mod_rates.loc[min_idx]:.1f}%)"

    if annual.empty or loss == 0:
        kpi3_sub = "Sin pérdida económica registrada"
    elif len(annual) == 1:
        yr = int(annual.iloc[0]["Anio"])
        kpi3_sub = f"Año {yr}* (Ene-Oct)" if yr == 2026 else f"Año {yr}"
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
        render_kpi_card(kpi1_label, kpi1_val, kpi1_sub)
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
        peak_year = int(df.loc[df["Cantidad_Denuncias"].idxmax(), "Anio"])
        df["color"] = df["Anio"].apply(
            lambda y: PALETTE["primary_dark"]
            if int(y) == peak_year
            else (PALETTE["primary"] if int(y) == 2026 else PALETTE["neutral_bar"])
        )
    else:
        df["rate"] = pd.Series(dtype="float")
        df["presencial_rate"] = pd.Series(dtype="float")
        df["color"] = pd.Series(dtype="str")

    x_labels = [f"{int(y)}*" if int(y) == 2026 else str(int(y)) for y in df["Anio"]] if not df.empty else []

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=x_labels,
            y=df["Cantidad_Denuncias"] / 1000,
            marker=dict(color=df["color"]),
            text=[f"{v/1000:.0f}k" for v in df["Cantidad_Denuncias"]],
            textposition="outside",
            textfont=dict(size=8.5, color=PALETTE["text_secondary"]),
            hovertemplate="%{x}: %{y:,.0f} mil denuncias<extra></extra>",
            width=0.56,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x_labels,
            y=df["rate"],
            mode="lines+markers",
            line=dict(color=PALETTE["info"], width=2.4),
            marker=dict(size=6, color=PALETTE["info"]),
            customdata=df["presencial_rate"],
            yaxis="y2",
            hovertemplate="%{x}: %{y:.1f}% digital · %{customdata:.1f}% presencial<extra></extra>",
        )
    )

    if len(df) >= 2:
        first_rate = float(df.iloc[0]["rate"])
        last_rate = float(df.iloc[-1]["rate"])
        fig.add_annotation(
            x=0,
            y=first_rate,
            yref="y2",
            text=f"{first_rate:.1f}% dig.",
            showarrow=False,
            xanchor="left",
            yshift=13,
            font=dict(size=8.5, color=PALETTE["info"]),
        )
        fig.add_annotation(
            x=len(x_labels) - 1,
            y=last_rate,
            yref="y2",
            text=f"<b>{last_rate:.1f}% digital</b>",
            showarrow=False,
            xanchor="right",
            yshift=13,
            font=dict(size=9, color=PALETTE["info"]),
        )

    y1_max = (df["Cantidad_Denuncias"].max() / 1000) if not df.empty else 1
    y2_max = df["rate"].max() if not df.empty else 0
    fig.update_layout(
        height=225,
        margin=dict(l=20, r=20, t=18, b=24),
        barmode="group",
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(range=[0, max(1, y1_max) * 1.24], showticklabels=False, showgrid=False),
        yaxis2=dict(range=[0, max(35, y2_max * 1.32)], overlaying="y", side="right", showticklabels=False, showgrid=False),
    )
    fig.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=x_labels,
        tickfont=dict(size=9, color=PALETTE["text_muted"]),
        showgrid=False,
        zeroline=False,
    )
    return fig


def _build_modality_chart(mod):
    """Build Chart 2: Paired volume and economic loss by modality (P3)."""
    df = mod.copy()
    if not df.empty:
        df["resolution_rate"] = (df["Casos_Resueltos"] / df["Cantidad_Denuncias"] * 100.0).fillna(0.0)
        df["loss_per_case"] = (df["Perdida_Economica_PEN"] / df["Cantidad_Denuncias"].replace(0, pd.NA)).fillna(0.0)
    else:
        df["resolution_rate"] = pd.Series(dtype="float")
        df["loss_per_case"] = pd.Series(dtype="float")

    y_labels = [short_modality(m) for m in df["Modalidad"]] if not df.empty else []
    colors = []
    for m in df["Modalidad"] if not df.empty else []:
        if m == "Extorsión":
            colors.append(PALETTE["alert"])
        elif m == "Estafa":
            colors.append(PALETTE["secondary_alert"])
        elif m == "Otros":
            colors.append(PALETTE["neutral_bar"])
        else:
            colors.append(PALETTE["primary_muted"])

    customdata = (
        list(
            zip(
                df["Cantidad_Denuncias"],
                df["Casos_Resueltos"],
                df["resolution_rate"],
                df["Perdida_Economica_PEN"],
                df["loss_per_case"],
            )
        )
        if not df.empty
        else []
    )

    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.08,
        subplot_titles=("Volumen de denuncias", "Pérdida económica (S/ M)"),
    )
    fig.add_trace(
        go.Bar(
            x=df["Cantidad_Denuncias"] / 1_000_000 if not df.empty else [],
            y=y_labels,
            orientation="h",
            marker=dict(color=colors),
            text=[format_bar_vol(v) for v in df["Cantidad_Denuncias"]] if not df.empty else [],
            textposition="outside",
            textfont=dict(size=8.5, color=PALETTE["text_secondary"]),
            customdata=customdata,
            hovertemplate=(
                "%{y}: %{customdata[0]:,.0f} denuncias · %{customdata[2]:.1f}% res. "
                "· Pérdida: S/ %{customdata[3]:,.0f}<extra></extra>"
            ),
            showlegend=False,
            width=0.52,
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=df["Perdida_Economica_PEN"] / 1_000_000 if not df.empty else [],
            y=y_labels,
            orientation="h",
            marker=dict(color=colors),
            text=[format_pen(v) if v > 0 else "S/ 0" for v in df["Perdida_Economica_PEN"]] if not df.empty else [],
            textposition="outside",
            textfont=dict(size=8.5, color=PALETTE["text_secondary"]),
            customdata=customdata,
            hovertemplate=(
                "%{y}: S/ %{customdata[3]:,.0f} (S/ %{customdata[4]:,.0f}/caso) "
                "· Resolución: %{customdata[2]:.1f}%<extra></extra>"
            ),
            showlegend=False,
            width=0.52,
        ),
        row=1,
        col=2,
    )

    vol_max_x = (df["Cantidad_Denuncias"].max() / 1_000_000) if not df.empty else 1.0
    loss_max_x = (df["Perdida_Economica_PEN"].max() / 1_000_000) if not df.empty else 1.0
    fig.update_layout(
        height=225,
        margin=dict(l=84, r=52, t=26, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_annotations(font=dict(size=9.5, color=PALETTE["text_secondary"]))
    fig.update_xaxes(range=[0, max(0.001, vol_max_x) * 1.35], showticklabels=False, showgrid=False, zeroline=False, row=1, col=1)
    fig.update_xaxes(range=[0, max(1.0, loss_max_x) * 1.42], showticklabels=False, showgrid=False, zeroline=False, row=1, col=2)
    fig.update_yaxes(tickfont=dict(size=9, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)
    return fig


def _render_geo_card(cur, where_sql, params, region_choice, include_otros):
    """Render Chart 3: Territorial distribution by region/district and volume/rate per 10k (P4)."""
    with st.container(border=True, key="card_p4"):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container(gap=None):
                title_slot = st.empty()
                sub_slot = st.empty()
            with st.container(horizontal=True, horizontal_alignment="right", width="content"):
                geo_level = (
                    st.segmented_control(
                        "Nivel territorial",
                        ["Regiones", "Distritos"],
                        default="Regiones",
                        label_visibility="collapsed",
                        key="geo_level",
                    )
                    or "Regiones"
                )
                geo_metric = (
                    st.segmented_control(
                        "Métrica territorial",
                        ["Volumen", "Tasa x 10k"],
                        default="Volumen",
                        label_visibility="collapsed",
                        key="geo_metric",
                    )
                    or "Volumen"
                )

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
        top_label = "sin datos"
        if not geo_top.empty:
            top_idx = geo_top[order_col].idxmax()
            top_label = str(geo_top.loc[top_idx, "Label"])
            x_vals = geo_top["Cantidad_Denuncias"] / 1_000_000 if geo_metric == "Volumen" else geo_top["tasa_10k"]
            text_vals = (
                [format_bar_vol(v) for v in geo_top["Cantidad_Denuncias"]]
                if geo_metric == "Volumen"
                else [f"{v:,.0f} x 10k" for v in geo_top["tasa_10k"]]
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
                    textfont=dict(size=8.5, color=PALETTE["text_secondary"]),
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
            height=210,
            margin=dict(l=125 if geo_level == "Distritos" else 108, r=56, t=6, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(range=[0, max(0.001, geo_max_x) * 1.28]),
        )
        geo_fig.update_xaxes(showticklabels=False, showgrid=False, zeroline=False)
        geo_fig.update_yaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)

        title_metric = "Volumen Acumulado" if geo_metric == "Volumen" else "Riesgo Relativo (x 10,000 hab.)"
        scope_note = "universo completo" if include_otros else 'delitos tipificados sin "Otros"'
        sub_metric = (
            f"Denuncias totales según filtros activos ({scope_note})"
            if geo_metric == "Volumen"
            else f"Denuncias por cada 10,000 habitantes ({scope_note})"
        )
        title_slot.markdown(f"**[P4] {title_level} por {title_metric}**")
        sub_slot.caption(sub_metric)
        st.plotly_chart(
            geo_fig,
            width="stretch",
            config=PLOTLY_CONFIG,
            alt=f"{title_level} por {title_metric}; lidera {top_label}.",
        )


def _build_heatmap_chart(cur, where_sql, params, include_otros):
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
    if include_otros:
        heat_modalities.append("Otros")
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

    x_labels = ["Madrugada\n(00-06h)", "Mañana\n(06-12h)", "Tarde\n(12-18h)", "Noche\n(18-24h)"]
    y_labels = [short_modality(m) for m in heat_pivot.index]

    heat_fig = go.Figure()
    heat_fig.add_trace(
        go.Heatmap(
            z=row_share.values,
            x=x_labels,
            y=y_labels,
            colorscale=PALETTE["heatmap_scale"],
            zmin=0,
            zmax=50,
            hovertemplate="%{y} · %{x}: %{z:.1f}%<extra></extra>",
            showscale=False,
        )
    )
    for row_idx, y_lbl in enumerate(y_labels):
        for col_idx, x_lbl in enumerate(x_labels):
            val = float(row_share.values[row_idx, col_idx])
            heat_fig.add_annotation(
                x=x_lbl,
                y=y_lbl,
                text=f"{val:.0f}%",
                showarrow=False,
                font=dict(size=9.5, color="#FFFFFF" if val >= 35 else PALETTE["text_primary"]),
            )

    heat_fig.update_layout(height=210, margin=dict(l=90, r=10, t=6, b=26), paper_bgcolor="rgba(0,0,0,0)")
    heat_fig.update_xaxes(side="bottom", tickfont=dict(size=8, color=PALETTE["text_muted"]), showgrid=False)
    heat_fig.update_yaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, autorange="reversed")
    return heat_fig


def _build_monthly_p2_chart(cur, year_choice, region_choice, modality_choice, channel_choice, include_otros):
    """Build Chart 5: Comparable Ene-Oct monthly seasonality 2026* vs 2025 (P2)."""
    p2_where, p2_params = build_where_clause(
        year_choice,
        region_choice,
        modality_choice,
        channel_choice,
        include_year=False,
        include_otros=include_otros,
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
    p2_note = " · Filtro Año no aplica" if year_choice not in ("2018-2026", "2025", "2026") else ""
    p2_subtitle = (
        f"Ene-Oct 2026*: {format_compact(tot_2026)} vs. {format_compact(tot_2025)} en 2025 ({tot_var:+.1f}%){p2_note}"
        if (tot_2025 or tot_2026)
        else f"Sin datos comparables 2025-2026 para los filtros activos{p2_note}"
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
        height=205,
        margin=dict(l=34, r=14, t=14, b=24),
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
            marker=dict(color=[PALETTE["neutral_bar_mid"], PALETTE["primary"]]),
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
        height=205,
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
    """Render Page 1: Exploratory Dashboard (P1-P6) aligned with Maqueta_v2."""
    cur = get_db().cursor()
    opts = get_filter_options()
    year_choice, region_choice, modality_choice, channel_choice, include_otros = _render_header_and_filters(opts)
    where_sql, params = build_where_clause(
        year_choice,
        region_choice,
        modality_choice,
        channel_choice,
        include_otros=include_otros,
    )

    kpi_row, annual, mod = _fetch_base_data(cur, where_sql, params)
    digital_share, presencial_share = _render_kpis(kpi_row, annual, mod, include_otros)

    annual_fig = _build_annual_chart(annual)
    modal_fig = _build_modality_chart(mod)
    heat_fig = _build_heatmap_chart(cur, where_sql, params, include_otros)
    p2_fig, p2_subtitle = _build_monthly_p2_chart(
        cur, year_choice, region_choice, modality_choice, channel_choice, include_otros
    )
    emerg_fig, p6_subtitle = _build_emergency_p6_chart(cur, where_sql, params)

    chart1, chart2 = st.columns([55, 45])
    with chart1:
        with st.container(border=True, key="card_p1"):
            st.markdown("**[P1] Evolución Anual de Denuncias y Adopción del Canal Digital (2018-2026*)**")
            st.caption(
                f"Barras: Miles de denuncias | Línea azul: {digital_share:.1f}% Digital vs. {presencial_share:.1f}% Presencial"
            )
            st.plotly_chart(
                annual_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=f"Evolución anual de denuncias de 2018 a 2026 con adopción digital promedio de {digital_share:.1f}%.",
            )
    with chart2:
        with st.container(border=True, key="card_p3"):
            st.markdown("**[P3] Volumen vs. Impacto Económico por Modalidad**")
            scope_p3 = 'Incluye "Otros"' if include_otros else 'Delitos tipificados (sin "Otros")'
            st.caption(f"{scope_p3} | Color focal: Extorsión y Estafa por menor resolución")
            st.plotly_chart(
                modal_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt="Comparación de volumen de denuncias frente a pérdida económica por modalidad delictiva; Extorsión y Estafa concentran alto daño pese a menor volumen.",
            )

    chart3, chart4 = st.columns([55, 45])
    with chart3:
        _render_geo_card(cur, where_sql, params, region_choice, include_otros)
    with chart4:
        with st.container(border=True, key="card_p5"):
            st.markdown("**[P5] Patrón Horario por Modalidad Delictiva (% de denuncias)**")
            st.caption("Base para asignación de turnos: diurno (Estafa/Hurto) vs. nocturno (Robo/Violencia)")
            st.plotly_chart(
                heat_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt="Distribución horaria porcentual por delito mostrando picos diurnos en Estafa y Hurto frente a picos nocturnos en Robo y Violencia.",
            )

    chart5, chart6 = st.columns([55, 45])
    with chart5:
        with st.container(border=True, key="card_p2"):
            st.markdown("**[P2] Estacionalidad Mensual: 2026* vs. 2025 (Periodo Comparable Ene-Oct)**")
            st.caption(p2_subtitle)
            st.plotly_chart(
                p2_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=f"Comparación mensual comparable enero a octubre de 2026 frente a 2025: {p2_subtitle}.",
            )
    with chart6:
        with st.container(border=True, key="card_p6"):
            st.markdown("**[P6] Evaluación Estado de Emergencia: Respuesta vs. Resolución**")
            st.caption(p6_subtitle)
            st.plotly_chart(
                emerg_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=f"Comparativa de zonas con y sin Estado de Emergencia en tiempo de respuesta y tasa de resolución: {p6_subtitle}.",
            )

    render_footer(f'PÁGINA 1 · EXPLORATORIO · {"CON" if include_otros else "SIN"} "OTROS"')

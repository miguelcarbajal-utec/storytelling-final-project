import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from db import get_db
from ui import (
    PALETTE,
    PLOTLY_CONFIG,
    format_compact,
    format_pen,
    format_pen_case,
    render_banner,
    render_footer,
    render_kpi_card,
    short_modality,
    short_region,
)


def _fetch_story_data(cur):
    """Fetch tipified story datasets (excluding residual 'Otros') via DuckDB."""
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

    gap_df = cur.execute(
        """
        SELECT
            Modalidad,
            SUM(Cantidad_Denuncias) AS den,
            SUM(Casos_Resueltos) AS res,
            SUM(Casos_Resueltos) * 100.0 / NULLIF(SUM(Cantidad_Denuncias), 0) AS res_rate,
            SUM(Perdida_Economica_PEN) AS loss,
            SUM(Perdida_Economica_PEN) * 1.0 / NULLIF(SUM(Cantidad_Denuncias), 0) AS loss_per_case
        FROM v_denuncias
        WHERE Modalidad != 'Otros'
        GROUP BY Modalidad
        ORDER BY res_rate ASC
        """
    ).fetchdf()

    tip_summary = cur.execute(
        """
        SELECT
            COALESCE(SUM(Cantidad_Denuncias), 0) AS tip_den,
            COALESCE(SUM(Casos_Resueltos), 0) AS tip_res,
            COALESCE(SUM(Perdida_Economica_PEN), 0) AS tip_loss,
            COALESCE(SUM(CASE WHEN Modalidad IN ('Extorsión', 'Estafa') THEN Cantidad_Denuncias ELSE 0 END), 0) AS focus_den,
            COALESCE(SUM(CASE WHEN Modalidad IN ('Extorsión', 'Estafa') THEN Casos_Resueltos ELSE 0 END), 0) AS focus_res,
            COALESCE(SUM(CASE WHEN Modalidad IN ('Extorsión', 'Estafa') THEN Perdida_Economica_PEN ELSE 0 END), 0) AS focus_loss
        FROM v_denuncias
        WHERE Modalidad != 'Otros'
        """
    ).fetchone()

    emerg_focus_df = cur.execute(
        """
        SELECT
            Estado_Emergencia,
            SUM(Cantidad_Denuncias) AS den,
            SUM(Casos_Resueltos) * 100.0 / NULLIF(SUM(Cantidad_Denuncias), 0) AS res_rate,
            SUM(Tiempo_Respuesta_Min * Cantidad_Denuncias) / NULLIF(SUM(Cantidad_Denuncias), 0) AS avg_time
        FROM v_denuncias
        WHERE Modalidad IN ('Extorsión', 'Estafa')
        GROUP BY Estado_Emergencia
        ORDER BY Estado_Emergencia
        """
    ).fetchdf()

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

    return idx_df, gap_df, tip_summary, emerg_focus_df, focos_df


def _build_indexed_chart(idx_df):
    """Build Story Chart 1: Indexed crime growth (Base 2018 = 100, comparable Ene-Oct)."""
    story_styles = {
        "Extorsión": {"color": PALETTE["alert"], "width": 3.2},
        "Estafa": {"color": PALETTE["secondary_alert"], "width": 2.7},
        "Hurto": {"color": PALETTE["neutral_bar_mid"], "width": 1.6},
        "Violencia contra la mujer e integrantes": {"color": PALETTE["neutral_bar"], "width": 1.6},
        "Robo": {"color": PALETTE["neutral_bar_dark"], "width": 1.9},
    }
    story_order = ["Robo", "Violencia contra la mujer e integrantes", "Hurto", "Estafa", "Extorsión"]

    fig = go.Figure()
    fig.add_hline(y=100, line_dash="dash", line_color=PALETTE["neutral_bar_mid"], line_width=1.2)
    fig.add_annotation(
        x=2018.05,
        y=100,
        text="Línea base 2018 = 100",
        showarrow=False,
        yshift=-13,
        xanchor="left",
        font=dict(size=9.5, color=PALETTE["text_muted"]),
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

        fig.add_trace(
            go.Scatter(
                x=sub["Anio"],
                y=sub["idx_2018"],
                name=short_modality(mod_name),
                mode="lines+markers" if is_focal else "lines",
                line=dict(color=style["color"], width=style["width"]),
                marker=dict(size=6.5 if mod_name == "Extorsión" else 5.5, color=style["color"]),
                customdata=list(zip(sub["den"], sub["idx_2018"] / 100.0)),
                hovertemplate=(
                    f"{short_modality(mod_name)} %{{x}}: índice %{{y:.0f}} "
                    "(%{customdata[1]:.1f}x · %{customdata[0]:,.0f} casos)<extra></extra>"
                ),
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=float(last_row["Anio"]) + 0.08,
            y=last_idx,
            text=f"<b>{end_label}</b>" if is_focal else end_label,
            showarrow=False,
            xanchor="left",
            font=dict(size=10.5 if is_focal else 9.5, color=style["color"]),
        )

    ext_sub = idx_df[idx_df["Modalidad"] == "Extorsión"]
    if not ext_sub.empty:
        peak_r = ext_sub.loc[ext_sub["idx_2018"].idxmax()]
        fig.add_annotation(
            x=int(peak_r["Anio"]),
            y=float(peak_r["idx_2018"]),
            text=f"Pico {int(peak_r['Anio'])}: {peak_r['idx_2018'] / 100:.1f}x ({int(peak_r['den']):,} casos)",
            showarrow=True,
            arrowhead=2,
            arrowsize=0.8,
            arrowcolor=PALETTE["alert"],
            ax=-46,
            ay=-22,
            font=dict(size=10, color=PALETTE["alert"]),
        )

    max_idx = float(idx_df["idx_2018"].max()) if not idx_df.empty else 1000.0
    fig.update_layout(
        height=475,
        margin=dict(l=28, r=132, t=22, b=26),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="linear",
            dtick=1,
            range=[2017.85, 2027.45],
            tickfont=dict(size=9.5, color=PALETTE["text_secondary"]),
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(
            range=[0, max_idx * 1.12],
            tickfont=dict(size=8.5, color=PALETTE["text_muted"]),
            showgrid=False,
            zeroline=False,
        ),
    )
    return fig


def _build_resolution_gap_chart(gap_df, tip_res_rate):
    """Build Story Chart 2: Resolution gap vs tipified average and per-case economic loss."""
    gap_plot = gap_df.copy().sort_values("res_rate", ascending=True)
    fig = go.Figure()
    fig.add_vline(x=tip_res_rate, line_dash="dash", line_color=PALETTE["text_muted"], line_width=1.2)
    fig.add_annotation(
        x=tip_res_rate,
        y=len(gap_plot) - 0.35,
        text=f"Prom. tipificado: {tip_res_rate:.1f}%",
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=9, color=PALETTE["text_secondary"]),
    )

    bar_colors = []
    bar_texts = []
    for _, r in gap_plot.iterrows():
        m = r["Modalidad"]
        lpc = float(r["loss_per_case"])
        if m == "Extorsión":
            bar_colors.append(PALETTE["alert"])
            bar_texts.append(f"{r['res_rate']:.1f}% · {format_pen_case(lpc)}")
        elif m == "Estafa":
            bar_colors.append(PALETTE["secondary_alert"])
            bar_texts.append(f"{r['res_rate']:.1f}% · {format_pen_case(lpc)}")
        elif m in ("Robo", "Hurto"):
            bar_colors.append(PALETTE["neutral_bar_mid"] if m == "Robo" else PALETTE["neutral_bar"])
            bar_texts.append(f"{r['res_rate']:.1f}% · {format_pen_case(lpc)}")
        else:
            bar_colors.append(PALETTE["neutral_bar"])
            bar_texts.append(f"{r['res_rate']:.1f}%")

    fig.add_trace(
        go.Bar(
            y=[short_modality(m) for m in gap_plot["Modalidad"]],
            x=gap_plot["res_rate"],
            orientation="h",
            marker=dict(color=bar_colors),
            text=bar_texts,
            textposition="outside",
            textfont=dict(size=9.5, color=PALETTE["text_primary"]),
            customdata=list(zip(gap_plot["den"], gap_plot["res"], gap_plot["loss"], gap_plot["loss_per_case"])),
            hovertemplate=(
                "%{y}: %{x:.1f}% resuelto (%{customdata[1]:,.0f} / %{customdata[0]:,.0f}) "
                "· Pérdida: S/ %{customdata[2]:,.0f} (S/ %{customdata[3]:,.0f}/caso)<extra></extra>"
            ),
            width=0.54,
        )
    )
    max_rate = float(gap_plot["res_rate"].max()) if not gap_plot.empty else 45.0
    fig.update_layout(
        height=215,
        margin=dict(l=88, r=104, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=[0, max_rate * 1.48], showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(tickfont=dict(size=9.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False),
    )
    return fig


def _build_emergency_paradox_chart(emerg_focus_df):
    """Build Story Chart 3: Reactive patrol faster arrival vs flat resolution on focal crimes."""
    em_map = {
        int(r["Estado_Emergencia"]): {
            "den": float(r["den"]),
            "res_rate": float(r["res_rate"]),
            "avg_time": float(r["avg_time"]),
        }
        for _, r in emerg_focus_df.iterrows()
    }
    labels = ["Sin Decl.", "Emergencia"]
    times = [em_map.get(0, {}).get("avg_time", 0.0), em_map.get(1, {}).get("avg_time", 0.0)]
    rates = [em_map.get(0, {}).get("res_rate", 0.0), em_map.get(1, {}).get("res_rate", 0.0)]
    dens = [em_map.get(0, {}).get("den", 0.0), em_map.get(1, {}).get("den", 0.0)]

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Tiempo Respuesta (min)", "Tasa Resolución (%)"),
        horizontal_spacing=0.16,
    )
    fig.add_trace(
        go.Bar(
            x=labels,
            y=times,
            marker=dict(color=[PALETTE["neutral_bar_mid"], PALETTE["primary"]]),
            text=[f"{v:.1f} min" for v in times],
            textposition="outside",
            textfont=dict(size=9, color=PALETTE["text_primary"]),
            customdata=dens,
            hovertemplate="Extorsión + Estafa · %{x}: %{y:.1f} min (%{customdata:,.0f} casos)<extra></extra>",
            showlegend=False,
            width=0.48,
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=labels,
            y=rates,
            marker=dict(color=[PALETTE["neutral_bar_mid"], PALETTE["alert"]]),
            text=[f"{v:.1f}%" for v in rates],
            textposition="outside",
            textfont=dict(size=9, color=PALETTE["text_primary"]),
            customdata=dens,
            hovertemplate="Extorsión + Estafa · %{x}: %{y:.1f}% resuelto (%{customdata:,.0f} casos)<extra></extra>",
            showlegend=False,
            width=0.48,
        ),
        row=1,
        col=2,
    )
    fig.update_layout(
        height=145,
        margin=dict(l=12, r=12, t=24, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_annotations(font=dict(size=9.5, color=PALETTE["text_secondary"]))
    fig.update_xaxes(tickfont=dict(size=8.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False)
    fig.update_yaxes(
        range=[0, max(10, max(times) * 1.32)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=1
    )
    fig.update_yaxes(
        range=[0, max(5, max(rates) * 1.4)], showticklabels=False, showgrid=False, zeroline=False, row=1, col=2
    )
    return fig, em_map


def _format_focus_regions(focos_df):
    """Format top 3 focal regions into Spanish narrative prose."""
    focos_parts = [f"<b>{short_region(r['Departamento'])} ({r['mult']:.1f}x)</b>" for _, r in focos_df.iterrows()]
    if len(focos_parts) >= 2:
        return ", ".join(focos_parts[:-1]) + " y " + focos_parts[-1]
    if focos_parts:
        return focos_parts[0]
    return "zonas críticas de mayor crecimiento"


def render_explanatory_page():
    """Render Page 2: Explanatory Storytelling Dashboard aligned with Maqueta_v2."""
    cur = get_db().cursor()

    idx_df, gap_df, tip_summary, emerg_focus_df, focos_df = _fetch_story_data(cur)
    tip_den, tip_res, tip_loss, focus_den, focus_res, focus_loss = [float(x) for x in tip_summary]

    tip_res_rate = (tip_res / tip_den * 100.0) if tip_den else 0.0
    focus_den_share = (focus_den / tip_den * 100.0) if tip_den else 0.0
    focus_loss_share = (focus_loss / tip_loss * 100.0) if tip_loss else 0.0
    focus_res_rate = (focus_res / focus_den * 100.0) if focus_den else 0.0

    idx_fig = _build_indexed_chart(idx_df)
    gap_fig = _build_resolution_gap_chart(gap_df, tip_res_rate)
    paradox_fig, em_map = _build_emergency_paradox_chart(emerg_focus_df)
    focos_text = _format_focus_regions(focos_df)

    dt_focus = em_map.get(1, {}).get("avg_time", 0.0) - em_map.get(0, {}).get("avg_time", 0.0)
    dr_focus = em_map.get(1, {}).get("res_rate", 0.0) - em_map.get(0, {}).get("res_rate", 0.0)

    render_banner(
        "OBSERVATORIO SIDPOL · PASO 1: MENSAJE Y ACCIÓN",
        "Crear unidades especializadas en Extorsión y Estafa:",
        (
            f"son solo el {focus_den_share:.1f}% de denuncias tipificadas, pero concentran "
            f"{focus_loss_share:.1f}% de la pérdida económica y {focus_res_rate:.1f}% de resolución."
        ),
        badge="STORYTELLING · 2018-2026*",
    )

    s1, s2, s3 = st.columns(3)
    with s1:
        render_kpi_card(
            "ASIMETRÍA DEL DAÑO",
            f"{focus_den_share:.1f}% → {focus_loss_share:.1f}%",
            f"{format_compact(focus_den)} denuncias tipificadas generan {format_pen(focus_loss)}",
            "red",
            "red",
        )
    with s2:
        render_kpi_card(
            "BRECHA DE IMPUNIDAD",
            f"{focus_res_rate:.1f}%",
            f"Resolución Extorsión + Estafa (vs. {tip_res_rate:.1f}% prom. tipificado)",
            "amber",
            "amber",
        )
    with s3:
        render_kpi_card(
            "PARADOJA EMERGENCIA",
            f"{dt_focus:+.1f} min · {dr_focus:+.1f} pp",
            "En Extorsión/Estafa: llega antes, pero la resolución sigue estancada",
            "blue",
            "blue",
        )

    col_left, col_right = st.columns([55, 45])
    with col_left:
        with st.container(border=True, key="card_story_1"):
            st.markdown("**1. El delito mutó: el robo bajó a la mitad, pero extorsión y estafa explotaron**")
            st.caption('Evolución indexada de denuncias (Base 2018 = 100 | Ene-Oct comparable · Sin "Otros")')
            st.plotly_chart(
                idx_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=(
                    "Evolución indexada desde 2018: Extorsión y Estafa crecen varias veces mientras Robo cae a casi la mitad."
                ),
            )
            st.caption(
                f'Paso 3 y 4: contexto en gris y foco en los 2 delitos en expansión | Sin categoría residual "Otros" '
                f'| Pérdida conjunta: **{format_pen(focus_loss).replace(" M", " millones")}**.'
            )

    with col_right:
        with st.container(border=True, key="card_story_2"):
            st.markdown('**2. Menor resolución y mayor pérdida por caso (Sin "Otros")**')
            st.caption("Tasa de resolución (2018-2026*) y pérdida económica promedio por denuncia")
            st.plotly_chart(
                gap_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=(
                    f"Extorsión y Estafa registran las tasas de resolución más bajas del grupo tipificado frente al promedio de {tip_res_rate:.1f}% y la mayor pérdida por caso."
                ),
            )

        with st.container(border=True, key="card_story_3"):
            st.markdown("**3. El patrullaje reactivo no resuelve delitos complejos**")
            st.caption("Estado de Emergencia en Extorsión y Estafa (Sin Declaratoria vs. Con Emergencia)")
            st.plotly_chart(
                paradox_fig,
                width="stretch",
                config=PLOTLY_CONFIG,
                alt=(
                    f"En Extorsión y Estafa el Estado de Emergencia reduce el tiempo de respuesta en {abs(dt_focus):.1f} minutos, pero la resolución varía solo {dr_focus:+.1f} puntos porcentuales."
                ),
            )

        st.html(
            f"""
            <div class="action-box">
              <div class="action-kicker">ACCIÓN RECOMENDADA (FOCALIZACIÓN)</div>
              <div class="action-body">
                Redirigir presupuesto de patrullaje reactivo hacia unidades de inteligencia financiera y rastreo digital en los 3 focos críticos de crecimiento en Extorsión (2018-2026*):
                {focos_text}.<br>
                <span style="color:{PALETTE["primary_soft"]};font-size:11.5px">En juego: {format_pen(focus_loss)} en pérdidas acumuladas y solo {focus_res_rate:.1f}% de resolución conjunta.</span>
              </div>
            </div>
            """
        )

    render_footer('PÁGINA 2 · ACLARATORIO · SIN "OTROS"')

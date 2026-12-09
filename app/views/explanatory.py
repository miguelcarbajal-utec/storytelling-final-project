import plotly.graph_objects as go
import streamlit as st

from db import get_db
from ui import PALETTE, PLOTLY_CONFIG, format_pen, render_footer, short_modality, short_region


def _fetch_story_data(cur):
    """Fetch indexed evolution, resolution gap/loss, national rate, and critical regions."""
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

    return idx_df, gap_df, nat_res_rate, focos_df


def _build_indexed_chart(idx_df):
    """Build Story Chart 1: Indexed crime growth (Base 2018 = 100, comparable Ene–Oct)."""
    story_styles = {
        "Extorsión": {"color": PALETTE["alert"], "width": 3.0},
        "Estafa": {"color": PALETTE["secondary_alert"], "width": 2.6},
        "Hurto": {"color": PALETTE["neutral_bar_mid"], "width": 1.6},
        "Violencia contra la mujer e integrantes": {"color": PALETTE["neutral_bar"], "width": 1.6},
        "Robo": {"color": PALETTE["neutral_bar_dark"], "width": 1.8},
    }
    story_order = ["Robo", "Violencia contra la mujer e integrantes", "Hurto", "Estafa", "Extorsión"]

    fig = go.Figure()
    fig.add_hline(y=100, line_dash="dash", line_color=PALETTE["neutral_bar_mid"], line_width=1.2)
    fig.add_annotation(
        x=2018.05,
        y=100,
        text="Línea base 2018 = 100",
        showarrow=False,
        yshift=-12,
        xanchor="left",
        font=dict(size=9, color=PALETTE["text_muted"]),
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
                marker=dict(size=6 if mod_name == "Extorsión" else 5, color=style["color"]),
                customdata=list(zip(sub["den"], sub["idx_2018"] / 100.0)),
                hovertemplate=f"{short_modality(mod_name)} %{{x}}: índice %{{y:.0f}} (%{{customdata[1]:.1f}}x · %{{customdata[0]:,.0f}} casos)<extra></extra>",
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=float(last_row["Anio"]) + 0.08,
            y=last_idx,
            text=f"<b>{end_label}</b>" if is_focal else end_label,
            showarrow=False,
            xanchor="left",
            font=dict(size=10 if is_focal else 9, color=style["color"]),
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
            ax=-40,
            ay=-22,
            font=dict(size=9.5, color=PALETTE["alert"]),
        )

    max_idx = float(idx_df["idx_2018"].max()) if not idx_df.empty else 1000.0
    fig.update_layout(
        height=390,
        margin=dict(l=28, r=128, t=22, b=26),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            tickmode="linear",
            dtick=1,
            range=[2017.85, 2027.35],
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


def _build_resolution_gap_chart(gap_df, nat_res_rate):
    """Build Story Chart 2: Resolution gap vs national average and economic loss."""
    gap_plot = gap_df[gap_df["Modalidad"] != "Secuestro"].copy().sort_values("res_rate", ascending=True)
    fig = go.Figure()
    fig.add_vline(x=nat_res_rate, line_dash="dash", line_color=PALETTE["text_muted"], line_width=1.2)
    fig.add_annotation(
        x=nat_res_rate,
        y=len(gap_plot) - 0.35,
        text=f"Prom. nacional: {nat_res_rate:.1f}%",
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=9, color=PALETTE["text_secondary"]),
    )

    bar_colors = []
    bar_texts = []
    for _, r in gap_plot.iterrows():
        m = r["Modalidad"]
        if m == "Extorsión":
            bar_colors.append(PALETTE["alert"])
            bar_texts.append(f"{r['res_rate']:.1f}% ({format_pen(r['loss'])})")
        elif m == "Estafa":
            bar_colors.append(PALETTE["secondary_alert"])
            bar_texts.append(f"{r['res_rate']:.1f}% ({format_pen(r['loss'])})")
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
            customdata=list(zip(gap_plot["den"], gap_plot["res"], gap_plot["loss"])),
            hovertemplate="%{y}: %{x:.1f}% resuelto (%{customdata[1]:,.0f} / %{customdata[0]:,.0f}) · Pérdida: S/ %{customdata[2]:,.0f}<extra></extra>",
            width=0.52,
        )
    )
    max_rate = float(gap_plot["res_rate"].max()) if not gap_plot.empty else 40.0
    fig.update_layout(
        height=245,
        margin=dict(l=88, r=82, t=22, b=14),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(range=[0, max_rate * 1.38], showticklabels=False, showgrid=False, zeroline=False),
        yaxis=dict(tickfont=dict(size=9.5, color=PALETTE["text_secondary"]), showgrid=False, zeroline=False),
    )
    return fig


def _format_focus_regions(focos_df):
    """Format top 3 focal regions into Spanish narrative prose."""
    focos_parts = [f"<b>{short_region(r['Departamento'])} ({r['mult']:.1f}x)</b>" for _, r in focos_df.iterrows()]
    if len(focos_parts) >= 2:
        return ", ".join(focos_parts[:-1]) + " y " + focos_parts[-1]
    if focos_parts:
        return focos_parts[0]
    return "zonas críticas de mayor crecimiento"


def render_explanatory_page():
    """Render Page 2: Explanatory Storytelling Dashboard based on Maqueta.excalidraw."""
    cur = get_db().cursor()

    st.html(
        """
        <div class="topbar-story">
          <div>
            <div class="brand-kicker">OBSERVATORIO SIDPOL · DASHBOARD ACLARATORIO</div>
            <div class="story-headline">Crear unidades especializadas en Extorsión y Estafa:</div>
            <div class="story-sub">los únicos delitos que se dispararon desde 2018 y hoy tienen la menor tasa de resolución.</div>
          </div>
          <div class="story-badge">STORYTELLING · 2018–2026</div>
        </div>
        """
    )

    idx_df, gap_df, nat_res_rate, focos_df = _fetch_story_data(cur)
    focus_loss_df = gap_df[gap_df["Modalidad"].isin(["Extorsión", "Estafa"])]
    joint_loss_pen = float(focus_loss_df["loss"].sum()) if not focus_loss_df.empty else 0.0

    idx_fig = _build_indexed_chart(idx_df)
    gap_fig = _build_resolution_gap_chart(gap_df, nat_res_rate)
    focos_text = _format_focus_regions(focos_df)

    col_left, col_right = st.columns([58, 42])
    with col_left:
        with st.container(border=True):
            st.html(
                '<div class="chart-title" style="font-size:14px">1. El delito mutó: el robo cayó a la mitad, pero extorsión y estafa explotaron</div>'
                '<div class="chart-subtitle">Evolución indexada de denuncias (Base 2018 = 100 | Ene–Oct comparable)</div>'
            )
            st.plotly_chart(idx_fig, width="stretch", config=PLOTLY_CONFIG)
            st.html(
                f'<div class="story-note">Fuente: SIDPOL 2018–2026 | Pérdida conjunta Extorsión + Estafa: <b>{format_pen(joint_loss_pen).replace(" M", " millones")}</b>.</div>'
            )

    with col_right:
        with st.container(border=True):
            st.html(
                '<div class="chart-title" style="font-size:14px">2. La brecha: menor resolución y mayor daño económico</div>'
                '<div class="chart-subtitle">Tasa de resolución promedio (2018–2026) y pérdida acumulada</div>'
            )
            st.plotly_chart(gap_fig, width="stretch", config=PLOTLY_CONFIG)

        st.html(
            f"""
            <div class="action-box">
              <div class="action-kicker">ACCIÓN RECOMENDADA (FOCALIZACIÓN)</div>
              <div class="action-body">
                Redirigir presupuesto hacia unidades de inteligencia financiera y rastreo digital en los 3 focos críticos de crecimiento en Extorsión (2018–2026*):
                {focos_text}.<br>
                <span style="color:{PALETTE["text_muted"]};font-size:11px">Impacto conjunto en juego: {format_pen(joint_loss_pen)} en pérdidas acumuladas y las tasas de resolución más bajas del país.</span>
              </div>
            </div>
            """
        )

    render_footer("PÁGINA 2 · ACLARATORIO")

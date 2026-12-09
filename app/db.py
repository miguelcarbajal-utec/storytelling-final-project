from pathlib import Path

import duckdb
import streamlit as st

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


def build_where_clause(
    year_choice,
    region_choice,
    modality_choice,
    channel_choice,
    include_year=True,
    include_otros=False,
):
    """Build a parameterized SQL WHERE clause and parameter list."""
    clauses = []
    params = []
    if include_year and year_choice != "2018-2026":
        clauses.append("Anio = ?")
        params.append(int(year_choice))
    if region_choice != "Todas":
        clauses.append("Departamento = ?")
        params.append(region_choice)
    if modality_choice != "Todas":
        clauses.append("Modalidad = ?")
        params.append(modality_choice)
    if not include_otros and modality_choice != "Otros":
        clauses.append("Modalidad != 'Otros'")
    if channel_choice != "Todos":
        clauses.append("Canal_Denuncia = ?")
        params.append(channel_choice)
    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return where_sql, params

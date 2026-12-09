# 📊 Observatorio SIDPOL — Proyecto Final de Data Storytelling (CMT8002)

Análisis exploratorio y narrativa visual con datos (**Data Storytelling**) sobre denuncias policiales registradas en el Sistema de Denuncias Policiales (**SIDPOL**, Perú, periodo **2018–2026\***).

> **Curso:** CMT8002 – Comunicación efectiva y storytelling con datos  
> **Docentes:** David Chira *(Componente Técnico / Storytelling)* · Martín Alcandré *(Comunicación y Liderazgo)*  
> **Planificación y bitácora:** [`00_Plan_y_Decisiones.md`](./00_Plan_y_Decisiones.md) · **Auditoría técnica:** [`hallazgos/00_Resumen_Hallazgos.md`](./hallazgos/00_Resumen_Hallazgos.md)

---

## 📑 Tabla de Contenidos

- [Entregables del Proyecto](#-entregables-del-proyecto)
- [Stack Tecnológico](#-stack-tecnológico)
- [Cómo ejecutar la aplicación en local](#-cómo-ejecutar-la-aplicación-en-local)
- [Modelo de Datos (`app/dataset/`)](#-modelo-de-datos-appdataset)
- [Estructura del Repositorio](#-estructura-del-repositorio)
- [Estado Actual](#-estado-actual)
- [Flujo de Trabajo Colaborativo (Git)](#-flujo-de-trabajo-colaborativo-git)

---

## 🎯 Entregables del Proyecto

1. **Presentación (`presentacion/`):** Contexto del dataset, listado de preguntas de negocio ([`Posibles Preguntas.md`](./Posibles%20Preguntas.md)) y maqueta de diseño ([`presentacion/Maqueta.excalidraw`](./presentacion/Maqueta.excalidraw)).
2. **Dashboard Exploratorio (`app/` — Página 1):** Exploración interactiva por año, región, modalidad y canal para responder las preguntas de negocio (`P1`–`P6`), incluyendo comparativa mensual `2026* vs. 2025`, vista regional/distrital por volumen o tasa por `10,000` hab. y evaluación de `Estado_Emergencia`.
3. **Dashboard Aclaratorio (`app/` — Página 2):** Narrativa enfocada en el hallazgo central (*explosión de Extorsión y Estafa vs. caída del Robo tradicional, brecha de resolución y focalización presupuestal en 3 regiones críticas*).

---

## 🛠️ Stack Tecnológico

- **Frontend / Dashboards:** Python + [Streamlit](https://streamlit.io/) + [Plotly](https://plotly.com/python/) + [Pandas](https://pandas.pydata.org/)
- **Motor Analítico:** [DuckDB](https://duckdb.org/) *(consultas SQL parametrizadas en memoria sobre la vista estrella `v_denuncias`)*
- **Prototipado / Maqueta:** Excalidraw

---

## 🚀 Cómo ejecutar la aplicación en local

`app/db.py` resuelve automáticamente la ruta absoluta a `app/dataset/`, por lo que puedes lanzar Streamlit tanto desde `app/` como desde la raíz del repositorio:

```bash
# 1. Clonar el repositorio
git clone https://github.com/miguelcarbajal-utec/storytelling-final-project.git
cd storytelling-final-project/app

# 2. Crear y activar entorno virtual
python3 -m venv .venv
source .venv/bin/activate        # En macOS / Linux
# .venv\Scripts\activate         # En Windows (PowerShell/CMD)

# 3. Instalar dependencias y lanzar Streamlit
pip install -r requirements.txt
streamlit run app.py
```

*(Opcionalmente, desde la raíz del proyecto con el entorno activado: `app/.venv/bin/streamlit run app/app.py`).*

---

## 🗄️ Modelo de Datos (`app/dataset/`)

El dataset consolidado sigue un **modelo estrella** con **378,187** registros de hechos (**7,614,774** denuncias acumuladas, periodo `2018–2026*`, con `*2026` comparable de enero a octubre). Consulta los detalles de validación en [`app/dataset/README.md`](./app/dataset/README.md):

| Archivo | Tipo | Filas | Descripción |
| :--- | :--- | ---: | :--- |
| `Fact_Denuncias.csv` | Hechos | 378,187 | Denuncias, casos resueltos, tiempo de respuesta (min), pérdida económica (PEN) y bandera `Estado_Emergencia`. |
| `Dim_Calendario.csv` | Dimensión | 106 | Periodos mensuales (`2018–2026`) y bandera `Es_Comparable_Ene_Oct`. |
| `Dim_Ubicacion.csv` | Dimensión | 1,840 | `UBIGEO_HECHO` (6 dígitos), departamento, provincia, distrito y `Poblacion_Estimada`. |
| `Dim_Modalidad.csv` | Dimensión | 7 | Modalidad delictiva y agrupación (`Grupo_Delito`). |
| `Dim_Franja_Horaria.csv` | Dimensión | 4 | Franjas horarias (`Madrugada`, `Mañana`, `Tarde`, `Noche`). |
| `Dim_Canal.csv` | Dimensión | 2 | Canal de registro (`Denuncia Digital` vs. `Presencial Comisaría`). |

---

## 🗂️ Estructura del Repositorio

```text
storytelling-final-project/
├── .gitignore                             # Ignora .venv/, .DS_Store, __pycache__/, etc.
├── README.md                              # Guía general del proyecto
├── 00_Plan_y_Decisiones.md                # Plan maestro, acuerdos técnicos y bitácora del equipo
├── Proyecto Final - Indicaciones.md       # Consigna oficial y ejemplos visuales
├── Rubrica_CMT8002.md                     # Rúbrica de evaluación de ambos docentes
├── Posibles Preguntas.md                  # Preguntas de negocio (P1–P6)
├── hallazgos/                             # Auditoría de bugs, brechas y métricas verificadas
│   ├── 00_Resumen_Hallazgos.md
│   ├── 01_Bugs_y_Deuda_Tecnica_App.md
│   ├── 02_Brechas_Preguntas_Maqueta_Rubrica.md
│   └── 03_Resumen_Dataset_y_Metricas_Base.md
├── app/                                   # Aplicación Streamlit + DuckDB
│   ├── app.py                             # Punto de entrada y selector de páginas
│   ├── db.py                              # Conexión DuckDB (esquema estrella) y filtros SQL
│   ├── ui.py                              # Estilos CSS, formateadores y componentes compartidos
│   ├── views/                             # Vistas del dashboard
│   │   ├── __init__.py                    # Exportación de páginas
│   │   ├── exploratory.py                 # Página 1 · Exploratorio (P1–P6)
│   │   └── explanatory.py                 # Página 2 · Aclaratorio (Storytelling)
│   ├── requirements.txt                   # Dependencias (pandas, streamlit, plotly, duckdb)
│   └── dataset/                           # Única ruta oficial de datos (6 CSV SIDPOL + README.md)
├── presentacion/                          # Maqueta Excalidraw y futura presentación PPT
│   └── Maqueta.excalidraw
└── imagenes/                              # Imágenes de referencia de las indicaciones
```

---

## 📌 Estado Actual

Consulta el tablero detallado en [`hallazgos/00_Resumen_Hallazgos.md`](./hallazgos/00_Resumen_Hallazgos.md):

1. **P0 — Bugs críticos:** Corregidos (`modal_fig` con `% Casos Resueltos`, KPIs dinámicos y tooltips).
2. **P1 — Brechas `P1`–`P6`:** Implementadas comparativa `2026* vs. 2025` (`P2`), tasa por `10,000` hab. + detalle distrital (`P4`) y comparativa `Estado_Emergencia` (`P6`).
3. **P2 — DuckDB + Página 2:** Migración completa a **DuckDB** e implementación del **Dashboard Aclaratorio**.
4. **P3 — Higiene y modularización:** Eliminado `app/main.py`, consolidada la ruta única de datos en `app/dataset/`, y dividida la aplicación en `app/app.py`, `app/db.py`, `app/ui.py` y `app/views/`.
5. **Pendiente:** Armar la presentación final en `presentacion/` para la sustentación.

---

## 🤝 Flujo de Trabajo Colaborativo (Git)

Para evitar conflictos en `main`:

```bash
git checkout main
git pull origin main
git checkout -b feat/nombre-de-tu-tarea
# ... realiza tus cambios y commits ...
git push -u origin feat/nombre-de-tu-tarea
```

Luego abre un **Pull Request** hacia `main` en GitHub describiendo brevemente qué resuelve el cambio.

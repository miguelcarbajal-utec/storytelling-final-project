# 📊 Proyecto Final: Observatorio SIDPOL — Data Storytelling (CMT8002)

> **Materia:** Comunicación efectiva y storytelling con datos — Ciclo 1  
> **Docentes:** David Chira (Componente Técnico / Storytelling) · Martín Alcandré (Comunicación y Liderazgo)  
> **Repositorio Colaborativo:** GitHub (cuenta institucional UTEC — carpeta raíz `final-project/`)  
> **Hub del Vault (Obsidian):** [[ciclo-1/data-storytelling/Index - Data Storytelling|Volver al Índice de Data Storytelling]]

---

## 📚 Documentos y Artefactos del Proyecto

- [📋 Indicaciones Oficiales y Ejemplos](./Proyecto%20Final%20-%20Indicaciones.md)
- [📏 Rúbrica de Evaluación (Martín Alcandré & David Chira)](./Rubrica_CMT8002.md)
- [❓ Listado de Preguntas de Negocio (P1–P6)](./Posibles%20Preguntas.md)
- [🎨 Maqueta en Excalidraw v2 — Vigente (Pág. 1 Exploratorio + Pág. 2 Aclaratorio)](./presentacion/Maqueta_v2.excalidraw) *(versión inicial en [`Maqueta.excalidraw`](./presentacion/Maqueta.excalidraw))*
- [🧭 Guía de Rúbrica, Hallazgos y Defensa (Q&A)](./presentacion/01_Guia_Rubrica_y_Defensa.md)
- [🎤 Indicaciones de Diapositivas y Guion (5 Expositores — Borrador)](./presentacion/02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt)
- [🔍 Auditoría y Hallazgos Detectados](./hallazgos/00_Resumen_Hallazgos.md)
- [💻 Aplicación Streamlit + DuckDB (`app/app.py`)](./app/app.py)

---

## 🧭 Contexto del Proyecto y Modelo de Datos

- **Tema:** **Observatorio SIDPOL** — Análisis de Denuncias Policiales en Perú (`2018–2026`, con `2026*` comparable de enero a octubre).
- **Volumen consolidado:** `378,187` registros en tabla de hechos (`7,614,774` denuncias acumuladas).
- **Arquitectura de Datos (Modelo Estrella en `app/dataset/`):**
  - `Fact_Denuncias.csv`: métricas de denuncias, casos resueltos, tiempo de respuesta (min), pérdida económica (PEN) y bandera `Estado_Emergencia`.
  - `Dim_Calendario.csv` (`106` periodos, incluye bandera `Es_Comparable_Ene_Oct`), `Dim_Ubicacion.csv` (`1,840` distritos con `Poblacion_Estimada`), `Dim_Modalidad.csv` (`7` modalidades), `Dim_Franja_Horaria.csv` (`4` franjas) y `Dim_Canal.csv` (`2` canales).

---

## 🛠️ Decisiones de Arquitectura y Stack Técnico

> Registro de acuerdos técnicos del equipo *(actualizado al 9 de diciembre de 2026)*.

| Componente | Decisión | Justificación / Rol en el Proyecto | Estado |
| :--- | :--- | :--- | :--- |
| **Interfaz / Dashboards** | **Streamlit + Plotly** | Construcción modular de los dashboards **Exploratorio (Pág. 1)** y **Aclaratorio / Storytelling (Pág. 2)** con paleta Verde Petróleo, tarjetas nativas estilizadas, toggle para `"Otros"` y títulos accionables alineados a `Maqueta_v2`. | ✅ Completado (v2 en `feat/dashboard-v2`) |
| **Motor Analítico** | **DuckDB** | Lectura y agregaciones SQL parametrizadas sobre la vista estrella `v_denuncias` (`app/db.py`), evitando `.merge()` en memoria. | ✅ Completado |
| **Dataset Base** | **Modelo Estrella CSV limpio** | 6 archivos normalizados en `app/dataset/` con **0 nulos** en cruces referenciales (`378,187` hechos / `7,614,774` denuncias; `4,812,763` tipificadas sin `"Otros"`). | ✅ Completado |
| **Colaboración y Versionado** | **GitHub (Cuenta UTEC)** | Repositorio compartido con flujo por ramas y Pull Requests (`PR #1` bugs/DuckDB/modularización, `PR #2` estética, rama `feat/dashboard-v2` lista para PR). | ✅ Activo (`feat/dashboard-v2` por mergear) |

### 💡 Alineación con la Rúbrica
- **Componente Técnico (David Chira):** Asegurar que cada pregunta (`P1`–`P6`) tenga visualización clara, corregir los bugs de la Página 1, cubrir las brechas detectadas (`P2` mensual 2026 vs 2025, `P4` tasa por 10,000 hab. + detalle distrital, `P6` comparativa Estado de Emergencia) e implementar la Página 2 (4 pasos de Data Storytelling). Ver detalle en [02_Brechas_Preguntas_Maqueta_Rubrica.md](./hallazgos/02_Brechas_Preguntas_Maqueta_Rubrica.md).
- **Comunicación y Liderazgo (Martín Alcandré):** Documentar aquí las decisiones clave (elección de Streamlit + DuckDB, flujo de trabajo en GitHub UTEC, validación cruzada de cifras entre equipo de datos y desarrollo) como insumos concretos para la reflexión final de 3 minutos.

---

## 👥 Bitácora de Coordinación y Avance (*Team Log*)

### 📌 Estado actual (9 Dic 2026)
- [x] Exportación de indicaciones, imágenes de ejemplo y rúbrica unificada al proyecto.
- [x] Limpieza, normalización y modelado estrella de los 6 CSV de SIDPOL (`app/dataset/`).
- [x] Publicación del repositorio en GitHub (cuenta UTEC) con flujo de ramas y Pull Requests.
- [x] **PR #1 (`feat/fix-findings-and-bugs`):** Corrección de bugs P0, cierre de brechas `P2`/`P4`/`P6`, migración a **DuckDB**, implementación inicial de Página 2 y modularización de `app/` (`app.py`, `db.py`, `ui.py`, `views/`).
- [x] **PR #2 (`feat/visual-improves`):** Tema Verde Petróleo (`app/.streamlit/config.toml`), migración a `st.navigation` y `st.html` sin hackeos de `data-testid`.
- [x] **Rama actual (`feat/dashboard-v2`):** Refinamiento de `Posibles Preguntas.md`, diseño de `Maqueta_v2.excalidraw`, creación de `01_Guia_Rubrica_y_Defensa.md` y borrador `02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt`, e implementación completa de `Maqueta_v2` en `app/` (exclusión por defecto de `"Otros"`, tarjetas blancas `.st-key-card_*` y corrección de eje categórico en `P1`).
- [ ] **Pendiente para cierre y sustentación:**
  1. Mergear `feat/dashboard-v2` a `main` mediante Pull Request.
  2. Completar los marcadores `[COMPLETAR...]` en `presentacion/02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt` con las cifras definitivas ya verificadas en `app/`.
  3. Tomar capturas de alta calidad de `Maqueta_v2.excalidraw` y de ambos dashboards en ejecución (`http://localhost:8501`).
  4. Construir la presentación final (`.pptx` / Google Slides) en `presentacion/` con los 5 bloques definidos.
  5. Asignar los 5 roles de exposición, ensayar tiempos (~13–14 min + 3 min de reflexión) y repasar el banco de Q&A (`presentacion/01_Guia_Rubrica_y_Defensa.md`).

### 📝 Registro de Acuerdos y Decisiones
- **2026-11-22 (10:54) — Acuerdo de Stack:** Se define **Streamlit + DuckDB** como stack del proyecto.
- **2026-11-22 (11:30) — Avance paralelo:** El equipo entregó los CSV limpios en modelo estrella (`app/dataset/`), el borrador de preguntas `P1`–`P6`, la maqueta en Excalidraw y el prototipo inicial de Página 1 en Streamlit.
- **2026-11-22 (12:02) — Auditoría y Repositorio Compartido:** Se documentaron los hallazgos técnicos y brechas en `hallazgos/` y se subió `final-project/` a GitHub bajo la cuenta UTEC.
- **2026-12-09 — Rediseño v2 y Decisión sobre `"Otros"`:** Se resolvió mantener intactos los CSV originales, excluir `"Otros"` (`36.8%`) por defecto en Página 1 con toggle transparente y en Página 2 por completo, documentar la trazabilidad en `Maqueta_v2.excalidraw` y `01_Guia_Rubrica_y_Defensa.md`, e implementar la v2 en `app/`.

---

## 🗂️ Estructura Actual del Repositorio (`final-project/`)

```text
final-project/
├── .gitignore                            # Ignora .DS_Store, .venv, __pycache__, etc.
├── 00_Plan_y_Decisiones.md               # Plan maestro, stack, bitácora y enlaces
├── Proyecto Final - Indicaciones.md      # Consigna y ejemplos visuales del docente
├── Rubrica_CMT8002.md                    # Rúbrica oficial (Martín Alcandré & David Chira)
├── Posibles Preguntas.md                 # Preguntas de negocio P1–P6
├── hallazgos/                            # Auditoría técnica, brechas y cifras base
│   ├── 00_Resumen_Hallazgos.md
│   ├── 01_Bugs_y_Deuda_Tecnica_App.md
│   ├── 02_Brechas_Preguntas_Maqueta_Rubrica.md
│   └── 03_Resumen_Dataset_y_Metricas_Base.md
├── app/                                  # Aplicación Streamlit + DuckDB
│   ├── .streamlit/config.toml            # Tema Verde Petróleo y configuración de layout
│   ├── app.py                            # Punto de entrada y navegación multipágina
│   ├── db.py                             # Conexión DuckDB (esquema estrella) y filtros SQL
│   ├── ui.py                             # Estilos CSS (.st-key-card_*), formateadores y componentes
│   ├── views/                            # Vistas del dashboard
│   │   ├── exploratory.py                # Página 1 · Exploratorio (P1–P6 + toggle "Otros")
│   │   └── explanatory.py                # Página 2 · Aclaratorio (Storytelling v2)
│   ├── requirements.txt
│   └── dataset/                          # Única ruta oficial: 6 CSV SIDPOL + README.md (~18.6 MB)
├── presentacion/                         # Maquetas, guía de defensa, guion y futura PPT
│   ├── Maqueta.excalidraw                # Maqueta inicial (v1)
│   ├── Maqueta_v2.excalidraw             # Maqueta vigente alineada a P1–P6 y Storytelling
│   ├── 01_Guia_Rubrica_y_Defensa.md      # Cumplimiento de rúbrica, hallazgos y Q&A
│   └── 02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt  # Borrador guion 5 expositores
└── imagenes/                             # Imágenes de ejemplo extraídas de indicaciones
```

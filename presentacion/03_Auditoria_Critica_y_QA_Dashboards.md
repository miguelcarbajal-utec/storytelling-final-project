# Auditoría Crítica y Q&A Técnico de los Dashboards (v2)

> **Propósito:** Condensar las preguntas críticas, decisiones de diseño y verificaciones determinísticas (DuckDB) surgidas al auditar los dashboards **Exploratorio (Página 1)** y **Aclaratorio (Página 2)** para un proyecto universitario (`CMT8002`).  
> **Fecha:** 9 de diciembre de 2026 · **Referencia técnica:** [`app/views/exploratory.py`](../app/views/exploratory.py) · [`app/views/explanatory.py`](../app/views/explanatory.py) · [`01_Guia_Rubrica_y_Defensa.md`](./01_Guia_Rubrica_y_Defensa.md)

---

## 1. ¿Son necesarias 6 gráficas en el Dashboard Exploratorio?

- **Diagnóstico honesto:** desde diseño visual puro, 6 gráficas en 3 filas generan densidad y requieren scroll (lo ideal en una sola pantalla suele ser 3–4). Sin embargo, **para la rúbrica de CMT8002 sí conviene mantener las 6**.
- **Justificación:** el criterio de David Chira (`25%`) evalúa que *cada pregunta de negocio (`P1`–`P6`) tenga al menos una visualización clara*. La estructura actual ofrece trazabilidad exacta **1-a-1** contra [`Posibles Preguntas.md`](../Posibles%20Preguntas.md) y [`Maqueta_v2.excalidraw`](./Maqueta_v2.excalidraw).
- **Puntos de atención en la defensa:**
  - `P2` (estacionalidad mensual `2026* vs. 2025`) es el gráfico más prescindible en un dashboard general, pero cierra explícitamente la pregunta `P2` de comparabilidad interanual.
  - En `P3` (Volumen vs. Pérdida económica), *Violencia Familiar* es líder en volumen (`2,208,353` casos) pero registra `S/ 0` de pérdida patrimonial en el dataset; conviene aclararlo verbalmente para que no se perciba como dato faltante.
- **Frase de defensa:** *"El exploratorio responde 1-a-1 las 6 preguntas del negocio; la depuración agresiva y síntesis ejecutiva ocurren en la Página 2 (Aclaratorio)."*

---

## 2. ¿Tienen sentido los filtros del Exploratorio? ¿Qué casos límite provocan?

Los 5 controles (`Año`, `Región`, `Modalidad`, `Canal` y el toggle `Incluir "Otros"`) responden coherentemente a las dimensiones del modelo estrella y **no generan errores ni caídas**, pero existen **4 comportamientos visualmente limitados** que conviene conocer antes del demo en vivo:

| Filtro / Combinación | Qué ocurre en la app | Impacto |
| :--- | :--- | :--- |
| **Un solo `Año`** (ej. `2023`) | `P1` (Evolución anual) colapsa a 1 barra + 1 punto sin línea de tendencia; `P2` (`2026* vs. 2025`) ignora `Año` (`include_year=False`, `exploratory.py:611`) y muestra el aviso `"Filtro Año no aplica"`. | Confusión conceptual si se prueba sin explicar. |
| **Un solo `Canal`** (`Digital` o `Presencial`) | La línea secundaria `% digital` de `P1` se vuelve una recta plana en `100%` o `0%`. | El eje secundario pierde utilidad analítica bajo ese filtro. |
| **Una sola `Modalidad`** | `P3` queda con 1 barra y `P5` (heatmap) con 1 fila. Si se elige *Violencia Familiar*, la subgráfica de `Pérdida (S/ M)` en `P3` queda en `0`. | Gráfica válida, pero poco comparativa. |
| **Una sola `Región`** con `P4` en `Regiones` | `Top 6 Regiones` muestra 1 sola barra hasta que el usuario cambia el selector local de `P4` a `Distritos`. | Requiere un clic manual adicional. |

### ¿Vale la pena limitar o bloquear estos filtros con disclaimers?
- **Decisión: NO para esta entrega universitaria.**
  1. No hay fallos técnicos ni errores de consola.
  2. El equipo controla la secuencia de clics durante el demo (~3 min).
  3. Bloquear filtros en un dashboard *Exploratorio* puede ser contraproducente si un docente pide probar un corte puntual.
  4. El esfuerzo rinde mucho más en cerrar el guion con cifras verificadas, construir el PPT y ensayar los 5 expositores.
- **Recorrido recomendado en el demo en vivo:** usar el toggle `Incluir "Otros"`, alternar `P4` entre `Volumen` / `Tasa x 10k` y `Regiones` / `Distritos`, y filtrar `Modalidad = Extorsión` para mostrar el impacto en `P6` y territorio.

---

## 3. ¿Omitir `Secuestro` en el heatmap `P5` es un error o una mejora opcional?

- **Veredicto:** **no es un error; es una decisión de alcance heredada** (y solo una mejora menor opcional si se buscara simetría 6 vs. 6 con `P3`).
- **Evidencia determinística (delitos tipificados sin `"Otros"`, `4,812,763` denuncias):**
  - Las 5 modalidades fijas en `heat_modalities` (`exploratory.py:557`: `Violencia` `45.89%`, `Hurto` `31.54%`, `Robo` `15.11%`, `Estafa` `4.79%`, `Extorsión` `2.47%`) concentran el **`99.79%`** del volumen tipificado.
  - `Secuestro` suma `10,332` denuncias (**`0.21%`**), y **sí aparece** automáticamente en `P5` si el usuario lo selecciona en el filtro de `Modalidad`.
  - Además, `P5` en [`Posibles Preguntas.md`](../Posibles%20Preguntas.md) pregunta por *"las **principales** modalidades delictivas"* y [`Maqueta_v2.excalidraw`](./Maqueta_v2.excalidraw) define una matriz `5×4`.

---

## 4. ¿Es suficientemente interesante el insight del Aclaratorio? ¿Qué alternativas hay?

- **Veredicto:** **Sí; es la historia más sólida y accionable que ofrece el dataset.**
  - Combina un contraste contraintuitivo (`Robo -47.1%` vs. `Extorsión 7.6x` y `Estafa 4.4x`), asimetría de daño e impunidad (`7.3%` de casos tipificados = `35.5%` de la pérdida y `~10.6%` de resolución) y la **Paradoja del Estado de Emergencia** (`-9.9 min` de respuesta sin mejora real en resolución), cerrando en una acción presupuestal concreta (inteligencia financiera/digital en los 3 focos críticos).
  - **Cuidado narrativo:** al tener 3 bloques en Página 2, el expositor debe hilarlos como una sola cadena causal (*Qué creció → Cuánto duele y qué poco se resuelve → Por qué el patrullaje de emergencia solo no basta*), sin leer tablas de números.

### Alternativas evaluadas en DuckDB (y por qué son secundarias)
1. **Solo "Paradoja del Estado de Emergencia":** potente y más sintética (2 gráficos), pero pierde el peso del crecimiento `7.6x` y los `S/ 1,229 M` de pérdida; *ya está integrada como bloque 3 de la narrativa actual*.
2. **"Brecha de la Denuncia Digital":** `Denuncia Digital` (`751,395` casos tipificados) atiende delitos con mayor pérdida unitaria (`S/ 918/caso` vs. `S/ 681/caso` presencial) y menor tiempo de respuesta (`35.3` vs. `40.4 min`), pero resuelve menos (`21.8%` vs. `24.8%`). Brecha de `3 pp`, menos contundente visualmente.
3. **"Volumen vs. Riesgo Relativo per cápita":** Callao supera a Lima Met. en tasa regional (`1,698` vs. `1,145 x 10k hab.`), y por distrito lideran Lima Cercado (`6,394 x 10k`), Chiclayo (`3,986`), Trujillo (`2,646`) y Callao (`2,213`). Excelente lección descriptiva (ya cubierta en `P4`), pero menos concluyente para definir el tipo de intervención policial.

---

## 5. Año `2026*` incompleto: verificación exacta, comparabilidad YTD y si conviene excluirlo

### A. Cobertura exacta verificada en DuckDB
- **`2018`–`2025`:** 12 meses completos (`Mes 1` a `Mes 12`).
- **`2026`:** exactamente **10 meses completos (`Enero` a `Octubre`, `Mes 1` a `Mes 10`)** tanto en `Dim_Calendario.csv` como en `Fact_Denuncias.csv`. Noviembre y diciembre tienen `0` registros.

### B. ¿El descenso de Extorsión en `2026*` es un espejismo por falta de Nov–Dic?
**No.** En [`explanatory.py:27`](../app/views/explanatory.py#L27), la serie indexada filtra `WHERE Es_Comparable_Ene_Oct = 1` para **todos** los años (10 meses contra 10 meses). Además, la caída de Extorsión en `2026` frente a `2025` ocurre en **los 10 meses sin excepción** (`-16.3%` a `-28.6%`):
- **Ene–Oct comparable:** `23,494` (`2025`) vs. `17,978` (`2026*`) = **`-23.48%` real**.
- **Cierre anual probable:** `2025` completo cerró en `27,102` (Nov `1,962` + Dic `1,646`). Para igualarlo, `2026` necesitaría `9,124` casos solo en Nov–Dic (`4,562/mes`, más del doble de su pico mensual de `2,006` en abril). Al ritmo actual (`1,798/mes`), cerraría cerca de `~21,574`.
- **Dónde sí existe efecto visual `10m vs. 12m`:** en `P1` (Página 1, barras anuales absolutas), donde `2025` suma `527,979` tipificadas en 12 meses (`43,998/mes`) frente a `429,253` en 10 meses de `2026*` (`42,925/mes`, ritmo mensual apenas `-2.4%` menor). Por eso `P1` lleva el asterisco `2026*` y se complementa con `P2`.

### C. ¿Se pierden datos de Nov–Dic en todo el proyecto?
**No.** El proyecto conserva el **100% de los 12 meses** (`4,812,763` denuncias tipificadas; los `751,663` casos de Nov–Dic equivalen al `15.6%`) en casi todas las visualizaciones, y aplica el corte **YTD (`Es_Comparable_Ene_Oct = 1`) únicamente donde se compara crecimiento contra `2026*`**:

| Alcance en código | Qué incluye | Criterio |
| :--- | :--- | :--- |
| **100% de meses (`12m` en `2018–2025` + `10m` en `2026*`)** | Pág. 1 (`4 KPIs`, `P1`, `P3`, `P4`, `P5`, `P6`) y Pág. 2 (`3 KPIs`, Brecha de Resolución, Paradoja de Emergencia). | Totales acumulados, tasas históricas y pérdidas reales sin descartar registros. |
| **Corte comparable YTD (`Es_Comparable_Ene_Oct = 1`)** | Pág. 1 (`P2` en `exploratory.py:620,628`) y Pág. 2 (Serie indexada y Top 3 focos en `explanatory.py:27,96`). | Evitar el sesgo artificial de `~16.7%` al comparar `10` meses contra `12` en tasas de crecimiento. |

### D. ¿Conviene excluir `2026` del Dashboard Aclaratorio?
**Decisión: NO excluir `2026`.**

| Escenario | Extorsión vs. 2018 | Estafa vs. 2018 | Robo vs. 2018 | Top 3 focos Extorsión |
| :--- | :---: | :---: | :---: | :--- |
| **Mantener `2018–2026*` (`Ene–Oct`, actual)** | `7.6x` (`idx 759.5`) | `4.4x` (`idx 439.9`) | `-47.1%` (`idx 52.9`) | Lima Met. (`16.6x`), Región Lima (`12.4x`), Callao (`12.0x`) |
| **Excluir `2026` (`2018–2025`, 12 meses)** | `9.0x` (`idx 899.8`) | `4.4x` (`idx 442.5`) | `-40.3%` (`idx 59.7`) | Lima Met. (`20.8x`), Callao (`14.0x`), Arequipa (`9.1x`) |

- **Por qué mantenerlo:** descartar 10 meses del año en curso (`83%` del año) podría leerse como *cherry-picking* para ocultar la moderación reciente y subir el titular de `7.6x` a `9.0x`. Mantener `2026*` con corte YTD `Ene–Oct` preserva coherencia entre ambas páginas y demuestra rigor metodológico.
- **Frase de defensa:** *"En todos los acumulados y tasas usamos el 100% de los meses; solo aplicamos corte YTD Enero–Octubre en las comparaciones interanuales con 2026\* para comparar manzanas con manzanas. Aunque 2026\* modera el pico de 2025 (`-23.5%`), la extorsión sigue `7.6` veces arriba de 2018 y mantiene la peor resolución del país (`9.4%`)."*

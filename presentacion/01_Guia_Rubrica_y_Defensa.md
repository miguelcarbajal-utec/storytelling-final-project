# Guía de Cumplimiento de Rúbrica, Hallazgos y Defensa (Q&A)

> **Estado del documento:** Actualizado al 9 de diciembre de 2026. Línea base verificada sobre `app/dataset/` (`378,187` registros de hechos, `7,614,774` denuncias acumuladas entre `2018` y `2026*`; `4,812,763` denuncias tipificadas sin `"Otros"`).  
> **Nota importante:** `Maqueta_v2.excalidraw` ya fue implementada y verificada en `app/` (`feat/dashboard-v2`). Este documento funciona como guía de defensa y Q&A para la sustentación del equipo (5 expositores); el siguiente paso es trasladar las cifras definitivas y capturas al guion ([`02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt`](./02_Indicaciones_Diapositivas_y_Guion_5_Expositores.txt)) y construir el deck final.

---

## 1. Checklist de Cumplimiento — Rúbrica Técnica y Storytelling (David Chira · 100%)

### 1.1 Estructura de la maqueta que responde a las preguntas del negocio (`25%`)
*Meta Nivel 4 (Excelente): Todos los gráficos responden a `P1`–`P6`; cada pregunta cuenta con al menos una visualización que la resuelve con claridad.*

| Pregunta | Qué exige el negocio | Cómo se resuelve en `Maqueta_v2.excalidraw` | Brecha cerrada respecto a `Maqueta.excalidraw` (v1) |
| :--- | :--- | :--- | :--- |
| **P1** | Volumen anual, proporción Digital vs. Presencial, resolución global y pérdida económica | **KPIs 1–3** + **Gráfico 1A** (barras anuales + línea `% digital` con porcentaje complementario presencial) | Hace explícita la proporción **Digital vs. Presencial** y separa el ruido de `"Otros"` mediante toggle |
| **P2** | Evolución mensual comparable **Ene–Oct 2026\*** vs. **2025** | **Gráfico 3A** (líneas mensuales `Ene–Oct`, `2025` punteada vs. `2026*` sólida con variación `%`) | En v1 no existía gráfico mensual 2026 vs. 2025 |
| **P3** | Modalidades con mayor volumen, mayor impacto económico (total y por caso) y menor resolución | **Página 1 · Gráfico 1B** (barras pareadas *Volumen vs. Pérdida S/ M*) + **Página 2 · Gráficos 1 y 2** | En v1, Página 1 no mostraba impacto económico y confundía participación vs. tasa de resolución |
| **P4** | Regiones y distritos líderes en volumen absoluto **y riesgo relativo x 10,000 hab.** | **Gráfico 2A** con doble selector segmentado (`Regiones / Distritos` y `Volumen / Tasa x10k`) | En v1 solo mostraba Top 6 regiones por volumen absoluto sin cálculo per cápita |
| **P5** | Concentración horaria por modalidad (turnos de patrullaje) | **Gráfico 2B** (mapa de calor Modalidad × Franja Horaria en `%` por fila) | Se mantiene y se alinea con la paleta secuencial Verde Petróleo |
| **P6** | Tiempo promedio de respuesta y tasa de resolución en **Estado de Emergencia vs. Sin Declaratoria** | **KPI 4** + **Gráfico 3B** (comparativa dual Respuesta `min` vs. Resolución `%`) + **Bloque 3 en Página 2** | En v1 solo aparecía un texto parcial en el KPI 4 sin comparar la tasa de resolución |

### 1.2 Buenas prácticas de visualización en dashboard exploratorio (`25%`)
*Meta Nivel 4 (Excelente): Elección correcta del gráfico según tipo de dato y pregunta; uso moderado e intencional del color; lectura fluida.*

- **Disciplina de gráfico según dato:**
  - *Serie temporal + tasa:* combo barras + línea (`P1`) y líneas superpuestas (`P2`) para comparar estacionalidad mes a mes.
  - *Comparación de magnitudes en dos dimensiones (`P3`):* barras horizontales pareadas ordenadas (evita gráficos circulares o ejes dobles engañosos).
  - *Ranking territorial (`P4`):* barras horizontales ordenadas (etiquetas de texto largas legibles sin inclinación).
  - *Matriz categórica de densidad (`P5`):* heatmap 5×4 normalizado por fila (`%` por delito) para no dejar que los delitos masivos opaquen el patrón horario de Extorsión o Estafa.
  - *Contraste binario de política pública (`P6`):* comparación directa de dos estados (`Sin Declaratoria` vs. `Con Emergencia`) en dos métricas.
- **Uso intencional del color (Paleta Verde Petróleo + Neutros + Alerta Focal):**
  - *Base institucional y estructura:* Verde Petróleo (`#0F766E`, `#115E59`, `#0B2A2B`) y Cyan operativo (`#0E7490`) para identidad, navegación, KPIs y focos principales.
  - *Contexto sin protagonismo:* Grises pizarra (`#CBD5E1`, `#94A3B8`, `#64748B`) para años regulares y modalidades estables.
  - *Alerta focal preatentiva:* Carmesí (`#BE123C`) y Ámbar quemado (`#C2410C`) **reservados exclusivamente** para baja resolución crítica, Extorsión y Estafa.

### 1.3 Aplicación de los 4 primeros pasos del Data Storytelling (`25%`)
1. **Paso 1 — Identificar el mensaje y la acción a comunicar:**  
   - *Mensaje central:* Aunque representan una fracción menor de los delitos tipificados, **Extorsión y Estafa** son las únicas modalidades que se dispararon desde 2018, tienen las tasas de resolución más bajas y concentran más de un tercio de la pérdida económica. Además, el patrullaje bajo Estado de Emergencia acorta el tiempo de llegada pero no eleva la resolución.  
   - *Acción concreta:* Redirigir presupuesto de patrullaje reactivo hacia **unidades especializadas de inteligencia financiera y rastreo digital** focalizadas en los 3 departamentos con mayor expansión de extorsión.
2. **Paso 2 — Escoger el gráfico adecuado para comunicar el mensaje:**  
   - *Líneas indexadas (`Base 2018 = 100`, Ene–Oct):* permite comparar en una misma escala el crecimiento explosivo de Extorsión (`7.6x`) y Estafa (`4.4x`) frente al descenso del Robo (`-47%`).  
   - *Barras horizontales de brecha de resolución con pérdida por caso:* muestra en un solo golpe de vista dónde están la menor eficiencia y el mayor daño por evento.  
   - *Comparativa sin/con Emergencia (Bloque 3 en `Maqueta_v2`):* contrasta caída en tiempo de respuesta frente al estancamiento en tasa de resolución.
3. **Paso 3 — Eliminar el desorden:**  
   - Se excluye la categoría residual `"Otros"` en Página 2 para limpiar el análisis.  
   - Se eliminan cuadrículas innecesarias, bordes recargados, leyendas redundantes (reemplazadas por etiquetas directas al final de cada línea) y texto repetitivo.
4. **Paso 4 — Capturar la atención:**  
   - Uso preatentivo del color: contexto en escala de grises y solo 2 series/barras en carmesí y ámbar.  
   - Cintillo de 3 cifras clave arriba + caja oscura de **Acción Recomendada** abajo para guiar el ojo en patrón **F / Z**.

### 1.4 Comunicación del mensaje (`25%`)
- **Arco narrativo único entre los 5 expositores:** Problema público → Preguntas `P1`–`P6` → Diseño trazable (`Maqueta_v2`) → Exploración neutra (`Pág. 1`) → Diagnóstico y decisión presupuestal (`Pág. 2`) → Reflexión y aprendizajes.
- **Transparencia sobre herramientas:** Si la rúbrica menciona Power BI como referencia estándar del curso, explicar brevemente que el equipo optó por **Streamlit + DuckDB + Plotly** para tener control exacto de la paleta focal, anotaciones directas y consultas SQL sobre `378k` filas sin sacrificar reproducibilidad.

---

## 2. Checklist de Cumplimiento — Rúbrica de Comunicación y Liderazgo (Martín Alcandré · 100%)

| Criterio (Peso) | Qué exige Nivel 4 (Excelente) | Evidencias concretas de nuestro proceso para citar en clase |
| :--- | :--- | :--- |
| **Presentación de alto impacto (`30%`)** | Apertura que conecta, mensaje central claro, síntesis, fluidez entre los 5 expositores, manejo del tiempo y cierre memorable | Apertura con contraste real (*“robos caen a la mitad, pero el ciudadano siente más extorsión”*), transiciones explícitas entre los 5 expositores y cierre conectado con la acción recomendada |
| **Comunicación productiva y coordinación (`25%`)** | Acuerdos, pedidos, responsabilidades y compromisos específicos; cómo la escucha mejoró el producto | División de roles en GitHub con ramas y Pull Requests; separación de responsabilidades entre modelo estrella (`app/dataset/`), auditoría (`hallazgos/`), diseño (`Maqueta_v2`) e implementación modular (`db.py`, `ui.py`, `views/`) |
| **Gestión de quiebres, diferencias y conversaciones difíciles (`20%`)** | Explica una diferencia/dificultad; **distingue hechos e interpretaciones**; muestra cómo construyeron acuerdos | **Caso `"Otros"` (`36.8%`):** *Hecho:* 2.80 M de registros sin tipificación específica crecen de `32.5%` a `42.6%`. *Interpretación inicial:* podía parecer falta de calidad o “ruido” a borrar del CSV. *Acuerdo:* no alterar los datos crudos y crear un toggle transparente en Pág. 1 + exclusión declarada en Pág. 2. También aplica al desacuerdo/ajuste de `Maqueta` v1 → v2 al detectar brechas en `P2`, `P4` y `P6` |
| **Liderazgo consciente y responsabilidad compartida (`15%`)** | Iniciativa, cumplimiento de compromisos y adaptación a fortalezas del equipo | Auditoría temprana en `hallazgos/`, refactorización del código monolítico para facilitar trabajo paralelo de varios integrantes y revisión cruzada de métricas antes de exponer |
| **Reflexión y aprendizaje (`10%`)** | Aprendizajes específicos, oportunidades de mejora y transferencia a proyectos reales | No presentar promedios brutos ni años incompletos sin contexto comparable (`Ene–Oct`), validar la arquitectura con maquetas previas al código y separar exploración de storytelling |

### Guía para la Reflexión Final del Equipo (~3 minutos)
El docente espera respuestas concretas (no frases genéricas) a estas 3 preguntas, y **cualquiera de los 5 integrantes** debe poder responder por su aporte:
1. **¿Qué acuerdo o forma de coordinación fue clave?**  
   - Fijar un esquema estrella único (`app/dataset/`) + una auditoría escrita (`hallazgos/`) antes de corregir código, y trabajar por ramas/PRs para integrar mejoras funcionales sin romper lo avanzado.
2. **¿Qué diferencia de interpretación, dificultad o decisión enfrentaron y cómo la abordaron?**  
   - La auditoría reveló que la primera maqueta y la app v1 no respondían `P2`, `P4` per cápita ni `P6`, además de incluir `"Otros"` (`36.8%`) distorsionando el foco. En lugar de improvisar en código o borrar filas del dataset, rediseñamos `Maqueta_v2.excalidraw` como acuerdo visual previo.
3. **¿Qué aprendizaje aplicarían en un futuro proyecto profesional?**  
   - Validar primero la comparabilidad de los datos (años incompletos, categorías residuales y tasas per cápita) y diseñar la narrativa de decisión antes de construir gráficos, distinguiendo hechos medidos de interpretaciones apresuradas.

---

## 3. Decisión Metodológica sobre la Categoría `"Otros"` (`36.8%`)

### Hechos verificados en el dataset
- **Volumen:** `2,802,011` denuncias (`36.8%` de los `7,614,774` registros globales).
- **Tendencia peligrosa para la lectura:** pasa de `32.5%` del total en `2018` (`251,022` de `771,473`) a **`42.6%` en `2026*`** (`318,915` de `748,168`).
- **Métricas:** tasa de resolución de `22.0%`, pérdida acumulada de `S/ 635.7 M` (`S/ 227` por denuncia) y tiempo de respuesta promedio de `40.7 min`.
- **Efecto en el análisis:** al ser una bolsa heterogénea sin tipificación accionable, infla los totales absolutos y opaca la participación real de los delitos específicos (por ejemplo, sin `"Otros"`, Extorsión + Estafa pasan de verse como `4.6%` del volumen bruto a **`7.3%` de los delitos tipificados** y **`35.5%` de la pérdida económica**).

### Regla de implementación recomendada (sin borrar nada del CSV)
1. **No eliminar `"Otros"` del dataset (`app/dataset/`):** preservar la integridad de la fuente original.
2. **En código — Página 1 (`Exploratorio`):** agregar filtro/toggle explícito **`Incluir categoría "Otros"`** en estado **apagado (`OFF`) por defecto**, manteniendo el subtítulo transparente sobre qué universo se está mostrando.
3. **En código — Página 2 (`Aclaratorio`):** excluir `"Otros"` de todas las visualizaciones ejecutivas (`WHERE Modalidad != 'Otros'`) y declararlo en el subtítulo/nota metodológica.

---

## 4. Banco de Hallazgos Preliminares del Dataset (`app/dataset/`)

> **Nota:** Cifras medidas directamente sobre `app/dataset/` y reflejadas en la implementación vigente de `Maqueta_v2` en `app/`.

### 4.1 Universo completo vs. Delitos tipificados (sin `"Otros"`)
| Universo | Denuncias | % Total | Tasa Resolución | Pérdida Económica | Tiempo Prom. Respuesta |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Total SIDPOL (con `"Otros"`)** | `7,614,774` | `100.0%` | `23.5%` | `S/ 4,092.7 M` | `40.0 min` |
| **Solo `"Otros"` (residual)** | `2,802,011` | `36.8%` | `22.0%` | `S/ 635.7 M` | `40.7 min` |
| **Delitos tipificados (sin `"Otros"`)** | `4,812,763` | `63.2%` | `24.3%` | `S/ 3,457.0 M` | `39.6 min` |

### 4.2 Asimetría económica e impunidad por modalidad (sin `"Otros"`)
- **Extorsión + Estafa juntas:** `349,195` denuncias (`7.3%` de las tipificadas), pero **`S/ 1,228.7 M` en pérdidas (`35.5%` del daño económico tipificado)** y apenas **`10.6%` de resolución promedio** (vs. `25.4%` del resto tipificado).
- **Daño económico por caso (`PEN / denuncia`):**
  - `Secuestro`: `S/ 10,829 / caso` (`10,332` casos · `42.2%` resolución · `S/ 111.9 M` total).
  - `Extorsión`: **`S/ 4,573 / caso`** (`118,737` casos · **`9.4%` resolución**, la más baja · `S/ 543.0 M` total).
  - `Estafa`: **`S/ 2,976 / caso`** (`230,458` casos · **`11.2%` resolución** · `S/ 685.8 M` total).
  - `Robo`: `S/ 1,295 / caso` (`727,061` casos · `14.2%` resolución · `S/ 941.7 M` total).
  - `Hurto`: `S/ 774 / caso` (`1,517,822` casos · `18.1%` resolución · `S/ 1,174.7 M` total).
  - `Violencia contra la mujer e integrantes`: `2,208,353` casos · `34.1%` resolución · `S/ 0` pérdida patrimonial registrada.

### 4.3 Mutación delictiva `2018 → 2026*` (periodo comparable `Ene–Oct`)
- **Extorsión:** de `2,367` (2018) a `17,978` (2026\*) = **`759.5%` (`7.6x`)**, con pico histórico en **2025 (`23,494`)**. Matiz clave: entre `2025` y `2026*` retrocede `-23.5%`, manteniéndose casi 8 veces por encima de 2018.
- **Estafa:** de `7,547` (2018) a `33,202` (2026\*) = **`439.9%` (`4.4x`)**, sosteniendo niveles máximos en `2025` (`34,333`) y `2026*` (`-3.3%`).
- **Robo:** cae de `79,137` a `41,843` = **`52.9%` (`-47.1%`)**.
- **Violencia Familiar:** baja levemente de `202,709` a `185,140` (`91.3%`, `-8.7%`).
- **Hurto:** moderadamente por encima de 2018 (`132,558 → 150,152`, `113.3%`).

### 4.4 La Paradoja del Estado de Emergencia (`P6`)
- **Global:** con Estado de Emergencia, el tiempo promedio de llegada baja de **`42.2 min` a `32.3 min`** (`-9.9 min` / `~23%` más rápido), pero la tasa de resolución **no mejora** (`23.6%` sin declaratoria vs. `23.3%` con declaratoria).
- **En delitos focales:**
  - `Extorsión`: respuesta mejora de `40.4 → 31.1 min`, pero la resolución apenas pasa de `9.1% → 9.9%`.
  - `Estafa`: respuesta mejora de `41.4 → 31.1 min`, pero la resolución apenas pasa de `11.1% → 11.7%`.
- **Lectura ejecutiva:** el patrullaje reactivo y la velocidad de llegada no resuelven delitos que requieren trazabilidad financiera, levantamiento de comunicaciones y seguimiento digital.

### 4.5 Riesgo relativo territorial (`x 10,000 hab.`, sin `"Otros"`) y focos críticos
- **Top regiones por tasa tipificada `x 10k hab.`:**
  1. `Prov. Const. del Callao`: **`1,698 x 10k`** (`181,098` tipificadas)
  2. `Lima Metropolitana`: **`1,145 x 10k`** (`1,830,396` tipificadas)
  3. `Lambayeque`: **`1,016 x 10k`** (`271,054` tipificadas)
  4. `Ucayali`: **`949 x 10k`** (`63,981` tipificadas)
  5. `La Libertad`: **`911 x 10k`** (`250,104` tipificadas)
  6. `Piura`: **`846 x 10k`** (`259,704` tipificadas)
- **Top 3 focos críticos en crecimiento de Extorsión (`2018 → 2026*`, `Ene–Oct`):** `Lima Met. (16.6x)`, `Región Lima (12.4x)` y `Callao (12.0x)`.

### 4.6 Digitalización (`P1`) y turnos de patrullaje (`P5`)
- **Canal digital:** crece **`4.5x`**, de **`7.7%` en 2018** a **`34.7%` en 2026\*** (en `Estafa` alcanza `26.6%` del histórico y en `Hurto` `23.2%`, frente a `10.3%` en `Violencia Familiar`).
- **Patrones horarios diferenciados (`%` por fila):**
  - *Perfil diurno:* `Estafa` (`35.1%` mañana + `44.8%` tarde = **`79.9%`**) y `Hurto` (`27.3%` mañana + `35.3%` tarde = `62.6%`).
  - *Perfil nocturno:* `Robo` (`40.1%` noche + `22.2%` madrugada = **`62.3%`**), `Violencia Familiar` (`38.3%` noche + `24.8%` madrugada = **`63.1%`**) y `Secuestro` (`35.9%` noche + `29.3%` madrugada = `65.2%`).
  - *Perfil continuo:* `Extorsión` (`26.1%` mañana, `29.8%` tarde, `29.3%` noche), coherente con amenazas sostenidas en jornada comercial y noche.

---

## 5. Banco de Preguntas Difíciles del Jurado y Respuestas Modelo (Q&A)

1. **¿Por qué desarrollaron el dashboard en Streamlit + DuckDB y no en Power BI, si la rúbrica menciona Power BI?**  
   *Respuesta:* Elegimos **Streamlit + DuckDB + Plotly** por acuerdo técnico del equipo: necesitábamos consultas SQL rápidas sobre `378k` filas con filtros dinámicos (`x 10k hab.`, comparabilidad `Ene–Oct`), control exacto de la paleta Verde Petróleo/Alerta y etiquetas directas que replicaran exactamente los 4 pasos de storytelling de la maqueta. Lo importante evaluado en la rúbrica —trazabilidad con `P1`–`P6`, elección de gráficos y narrativa— se cumple íntegramente.

2. **¿Por qué excluyen `"Otros"` (`36.8%` del dataset)? ¿No están ocultando parte del problema?**  
   *Respuesta:* No la ocultamos del dataset ni la borramos de los CSV. `"Otros"` creció de `32.5%` a `42.6%` y agrupa casos no tipificados con menor pérdida unitaria (`S/ 227/caso`) que no permiten asignar turnos ni unidades especializadas. Por eso aplicamos una regla transparente: en el dashboard exploratorio está excluida por defecto pero puede activarse con un clic para inspeccionar los `7.61 M` totales, y en el dashboard aclaratorio la excluimos explícitamente para enfocar la decisión presupuestal sobre delitos accionables.

3. **Mencionaron que parte de los datos fue aumentada sintéticamente con permiso académico; ¿eso invalida el análisis?**  
   *Respuesta:* Al contrario, se mantuvo coherencia estructural mediante un **modelo estrella de 6 tablas** con `0` nulos referenciales y relaciones verosímiles entre delitos, poblaciones distritales, horarios y pérdidas. El objetivo del curso es demostrar rigor analítico, diseño de maqueta y storytelling sobre el negocio; además, nosotros mismos auditamos y señalamos limitaciones reales del dataset como `"Otros"` o el año `2026` incompleto.

4. **Si `2026` solo llega hasta octubre, ¿no es injusto compararlo contra años completos?**  
   *Respuesta:* Exacto, detectamos ese riesgo al inicio y por eso usamos la bandera `Es_Comparable_Ene_Oct = 1` de `Dim_Calendario.csv` en **ambos** gráficos comparativos (`P2` mensual `2025 vs 2026*` y `Pág. 2` serie indexada `2018–2026*`). Así comparamos siempre **10 meses contra 10 meses**.

5. **Si la Extorsión cayó `-23.5%` entre `2025` y `2026*`, ¿por qué sigue siendo su prioridad número 1?**  
   *Respuesta:* Porque mirar solo el último año es ver el árbol y perder el bosque: incluso tras esa moderación reciente frente al pico de `2025`, la Extorsión en `2026*` sigue **`7.6x` por encima de 2018**, tiene la **peor tasa de resolución del país (`9.4%`)** y un impacto de **`S/ 4,573` por denuncia** (`~6x` más que un hurto).

6. **Si el Estado de Emergencia redujo en casi `10 minutos` el tiempo de respuesta policial, ¿por qué dicen que no basta?**  
   *Respuesta:* Los datos muestran dos caras: la declaratoria mejora la reacción física (`42.2 → 32.3 min`), algo útil para delitos callejeros, pero la tasa de resolución se mantiene plana (`23.6% → 23.3%` global, y apenas `9.1% → 9.9%` en Extorsión). No proponemos eliminar patrullaje para Robo/Hurto, sino **no depender únicamente de patrullaje reactivo** para delitos complejos que exigen inteligencia financiera y digital.

7. **¿Por qué Callao aparece primero en tasa por `10,000 hab.` si Lima Metropolitana tiene casi 10 veces más denuncias?**  
   *Respuesta:* Porque **volumen absoluto** mide tamaño de carga operativa (`P4` para dotación total), mientras que **tasa por `10,000 habitantes`** mide riesgo relativo ajustado por población. Lima Met. tiene `~15x` la población del Callao en el acumulado de periodos del modelo, de modo que un ciudadano en Callao enfrenta una densidad relativa mayor (`1,698` vs. `1,145` tipificadas x 10k hab.). Mostrar ambos selectores responde exactamente las dos partes de `P4`.

8. **Son 5 integrantes en el equipo: ¿cómo garantizaron que todos aportaran y no hubiera trabajo duplicado?**  
   *Respuesta:* Organizamos el proyecto como un repositorio colaborativo en GitHub con ramas y Pull Requests, separando responsabilidades claras: diseño y refinamiento de preguntas/maqueta, limpieza del modelo estrella, auditoría de métricas en `hallazgos/`, refactorización modular en Streamlit/DuckDB (`db.py`, `ui.py`, `views/`) y armado narrativo de la presentación. Cada integrante conoce tanto su módulo como las cifras base comunes.

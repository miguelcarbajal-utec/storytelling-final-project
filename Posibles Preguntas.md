# Preguntas de Negocio — Observatorio SIDPOL (`P1`–`P6`)

> **Alcance analítico:** Denuncias registradas entre **2018 y 2026\*** (con `2026*` comparable de **enero a octubre**). El análisis principal prioriza las **6 modalidades delictivas tipificadas** y documenta de forma transparente la categoría residual `"Otros"` (activable como filtro opcional en el dashboard exploratorio).

- **P1 (Volumen, canal y eficiencia global):** ¿Cuál es el total de denuncias registradas por año, qué proporción ingresa por canal digital frente a presencial y cuál es la tasa global de resolución y pérdida económica estimada?
- **P2 (Estacionalidad y tendencia interanual):** ¿Cómo evoluciona mensualmente el volumen de denuncias en el periodo comparable **enero–octubre de 2026\*** frente al mismo periodo de **2025**?
- **P3 (Priorización por tipo de delito):** ¿Qué modalidades delictivas tipificadas concentran mayor volumen, mayor impacto económico (**total y por caso**) y menor tasa de resolución?
- **P4 (Focalización territorial):** ¿Qué regiones y distritos lideran el volumen absoluto de denuncias y cuáles presentan el mayor riesgo relativo por cada **10,000 habitantes**?
- **P5 (Asignación de turnos de patrullaje):** ¿En qué franjas horarias se concentran las principales modalidades delictivas?
- **P6 (Evaluación de política pública):** ¿Cómo varían el tiempo promedio de respuesta policial y la tasa de resolución en zonas declaradas en **Estado de Emergencia** frente a zonas sin declaratoria?

---

### Trazabilidad rápida hacia [Maqueta_v2.excalidraw](./presentacion/Maqueta_v2.excalidraw)

| Pregunta | Visualización asignada en Página 1 (Exploratorio) | Conexión con Página 2 (Aclaratorio) |
| :--- | :--- | :--- |
| **P1** | KPIs superiores + Evolución Anual y % Canal Digital | Contexto base y tasa promedio de resolución |
| **P2** | Líneas mensuales `Ene–Oct 2026*` vs. `2025` | Comparabilidad `Ene–Oct` en serie indexada |
| **P3** | Barras pareadas: Volumen vs. Impacto Económico (`S/ M`) | Foco central: expansión de **Extorsión** y **Estafa**, baja resolución y alto daño por caso |
| **P4** | Barras territoriales con selector `Regiones / Distritos` y `Volumen / Tasa x10k` | Identificación de los 3 focos críticos en Extorsión |
| **P5** | Mapa de calor Modalidad × Franja Horaria | Respaldo operativo para diferenciación de turnos |
| **P6** | Comparativa Estado de Emergencia (`Respuesta` vs. `Resolución`) | Paradoja operativa: mejora el tiempo de llegada, pero no la resolución de delitos complejos |

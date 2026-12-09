# 🗄️ Carpeta Oficial de Datos (`app/dataset/`)

Única fuente de datos del proyecto **Observatorio SIDPOL**, consumida directamente por **DuckDB** desde [`app/app.py`](../app.py).

> Consolidada desde la antigua carpeta `data/` para mantener una sola ruta de datos en el repositorio.

## Checklist de validación (Completado)
- [x] Archivos del modelo estrella y codificación (`UTF-8`) confirmados (`Fact_Denuncias.csv` + 5 dimensiones).
- [x] Nombres de columnas estandarizados y claves normalizadas (`UBIGEO_HECHO` a 6 dígitos).
- [x] Tipos de datos consistentes (fechas en formato ISO `YYYY-MM-DD`, métricas numéricas limpias).
- [x] Integridad referencial verificada (`0` nulos en cruces entre hechos y dimensiones).

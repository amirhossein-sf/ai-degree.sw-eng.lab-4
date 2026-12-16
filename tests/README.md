# `tests/` — Pruebas del Proyecto

Pruebas de `pytest` del software en `src/`, descubiertas desde `tests/` (`testpaths = ["tests"]` en `pyproject.toml`).

Desde la raíz del repositorio, con las dependencias de `requirements.txt` instaladas:

```bash
python -m pytest
```

Cobertura (16 pruebas en 4 módulos):

- `test_loader.py` — carga y validación del CSV de demanda, conversión de tipos, previsualización y errores de formato o archivo vacío.
- `test_metrics.py` — MAE, RMSE y MAPE zero-safe con valores conocidos, política de ceros y entradas inválidas.
- `test_models_forecast.py` — Naive, SeasonalNaive, MovingAverage y LinearRegressor: predicción causal, contrato de salida (`Prediccion`, float64) y errores de contrato.
- `test_pipeline.py` — optimizer, persistence y pipeline de evaluación de extremo a extremo.

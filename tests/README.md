# `tests/` — Pruebas del Proyecto

Pruebas de `pytest` del software en `src/`, descubiertas desde `tests/` (`testpaths = ["tests"]` en `pyproject.toml`).

Desde la raíz del repositorio, con las dependencias de `requirements.txt` instaladas:

```bash
python -m pytest
```

Cobertura (49 pruebas en 8 módulos):

- `test_cli.py` — flujo extremo a extremo por consola (`src/cli.py`), imputación causal y validación de ventanas. (5 pruebas)

- `test_loader.py` — carga y validación del CSV de demanda, conversión de tipos, previsualización y errores de formato o archivo vacío.
- `test_metrics.py` — MAE, RMSE y MAPE zero-safe con valores conocidos, política de ceros y entradas inválidas.
- `test_models_forecast.py` — Naive, SeasonalNaive, MovingAverage y LinearRegressor: predicción causal, contrato de salida (`Prediccion`, float64) y errores de contrato.
- `test_pipeline.py` — optimizer, persistence y pipeline de evaluación de extremo a extremo.
- `test_preprocessing.py` — estrategias de nulos (`drop`, `rolling_median`, `constant`), ventana y valor inválidos, orden cronológico y errores de preprocesado.
- `test_smoothing.py` — `ExponentialSmoothing` sobre `statsmodels`, validación de `alpha` y contrato de salida. (6 pruebas)
- `test_splitter.py` — división temporal por filas y por duración, orden cronológico, `parse_window_spec` y errores de división.

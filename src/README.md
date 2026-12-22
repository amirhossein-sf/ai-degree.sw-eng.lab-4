# `src/` — Aplicación Python + GUI

Código fuente del paquete `src`, ejecutable como `python -m src` (punto de entrada `src/__main__.py`, que arranca Streamlit sobre `src/ui/app.py`), organizado por capas con dependencias en una sola dirección:

- `src/cli.py` — flujo comparativo extremo a extremo por consola (`python -m src.cli`), con ventanas por argumentos o menú interactivo e imputación causal.
- `src/data/` — `loader.py` (carga y validación del CSV de demanda), `preprocessing.py` (filtrado a Hora/Real y tratamiento de nulos) y `splitter.py` (división temporal cronológica train/test).
- `src/models/` — `base.py` (contrato común `BaseForecastModel`), `forecast_models.py` (`Naive`, `SeasonalNaive`, `MovingAverage`, `ExponentialSmoothing` y `LinearRegressor`) y `persistence.py` (guardado/carga joblib y reentrenamiento).
- `src/evaluation/` — `metrics.py` (MAE, RMSE y MAPE zero-safe), `optimizer.py` (rejilla de modelos y selección por MAPE) y `pipeline.py` (entrenamiento, mejor modelo, reentrenado y smoke).
- `src/ui/` — `app.py`, la GUI Streamlit de una página: carga, preprocesado, división, modelo, métricas y persistencia.

`python -m src` necesita las dependencias de `requirements.txt` (`pandas`, `numpy`, `scikit-learn`, `statsmodels`, `joblib` y `streamlit`).

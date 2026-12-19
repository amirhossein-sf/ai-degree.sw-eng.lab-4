"""GUI Streamlit de la Práctica 4: carga, preprocesado, división, modelos y persistencia.

Interfaz fina: toda la lógica pasa por los módulos ``src/data``, ``src/models``
y ``src/evaluation``. ``Prevista``/``Programada`` nunca se usan como predictores.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

# Al ejecutar con `streamlit run src/ui/app.py`, la raíz del repo debe estar en sys.path.
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import pandas as pd
import streamlit as st

from src.data.loader import load_demand_csv, preview_dataframe
from src.data.preprocessing import detect_missing_values, filter_real_demand, handle_missing_values
from src.data.splitter import temporal_train_test_split
from src.evaluation import pipeline as evaluation_pipeline
from src.evaluation.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    root_mean_squared_error,
)
from src.evaluation.optimizer import build_model
from src.models import persistence

st.set_page_config(page_title="Práctica 4 — Previsión de demanda", layout="wide")
st.title("Previsión de demanda eléctrica (REE / MLSoft)")
st.caption("Sube un CSV (o indica una ruta local) y sigue el flujo: preprocesado → división cronológica → modelo → métricas → persistencia.")

STRATEGY_LABELS = {
    "Eliminar filas con nulos (drop)": "drop",
    "Rellenar con la media (mean)": "mean",
    "Rellenar con mediana móvil (rolling_median)": "rolling_median",
    "Rellenar con constante (constant)": "constant",
}
FAMILY_LABELS = {
    "Naive (último valor)": "naive",
    "SeasonalNaive (k × paso detectado)": "seasonal_naive",
    "MovingAverage (media móvil)": "moving_average",
    "LinearRegressor (lineal, retardos)": "linear_regression",
    "Suavizado exponencial simple": "exponential_smoothing",
}


def _load_frame(uploaded, path_text: str) -> pd.DataFrame:
    """Carga el CSV desde el upload temporal o desde la ruta indicada en la GUI."""
    if uploaded is not None:
        handle = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)
        try:
            handle.write(uploaded.getvalue())
            handle.close()
            return load_demand_csv(handle.name)
        finally:
            Path(handle.name).unlink(missing_ok=True)
    return load_demand_csv(Path(path_text.strip()).expanduser())


def _future_frame(after: pd.DataFrame, horizon: int) -> pd.DataFrame:
    """Marcas futuras equiespaciadas tras el último timestamp de ``after``."""
    timestamps = pd.DatetimeIndex(after["Hora"]).sort_values()
    diffs = timestamps.to_series().diff().dropna()
    positive = diffs[diffs > pd.Timedelta(0)]
    step = pd.Timedelta(positive.median()) if not positive.empty else pd.Timedelta(minutes=5)
    return pd.DataFrame({"Hora": [timestamps[-1] + step * i for i in range(1, horizon + 1)]})


def _parse_lags(text: str) -> tuple[int, ...]:
    """Parsea retardos separados por comas (enteros positivos)."""
    lags = tuple(int(part.strip()) for part in text.split(",") if part.strip())
    if not lags or any(lag <= 0 for lag in lags):
        raise ValueError("Escribe retardos enteros positivos separados por comas, por ejemplo: 1,2,3")
    return lags


def _metrics_row(family: str, params: dict, model, true_values, predictions) -> dict:
    """Fila de métricas MAE/RMSE/MAPE de un modelo sobre una partición."""
    return {
        "Modelo": family,
        "Parámetros": str(params),
        "MAE": mean_absolute_error(true_values, predictions),
        "RMSE": root_mean_squared_error(true_values, predictions),
        "MAPE": mean_absolute_percentage_error(true_values, predictions),
    }


def _chart(frame: pd.DataFrame, predictions, title: str) -> None:
    """Gráfico Real vs Predicción (st.line_chart nativo, sin matplotlib)."""
    st.subheader(title)
    chart = pd.DataFrame(
        {"Real": frame["Real"].to_numpy(dtype=float), "Predicción": list(predictions)},
        index=pd.DatetimeIndex(frame["Hora"]),
    )
    st.line_chart(chart, alt="Demanda observada y predicción durante el periodo de test")


st.header("1. Cargar datos")
uploaded = st.file_uploader("Sube un archivo CSV de demanda", type=["csv"])
csv_path = st.text_input("…o ruta a un CSV en este equipo", placeholder="/ruta/al/archivo.csv")
if st.button("Cargar CSV"):
    try:
        if uploaded is None and not csv_path.strip():
            st.error("Sube un CSV o escribe una ruta antes de cargar.")
        else:
            raw = _load_frame(uploaded, csv_path)
            st.session_state["raw_df"] = raw
            st.success(f"CSV cargado: {len(raw)} filas.")
    except Exception as exc:  # errores visibles sin traceback
        st.error(str(exc))

raw_df = st.session_state.get("raw_df") if "raw_df" in st.session_state else None
if raw_df is None:
    st.info("Sin datos todavía: sube un CSV o escribe una ruta y pulsa «Cargar CSV».")
else:
    st.subheader("Vista previa (loader.preview_dataframe)")
    st.code(preview_dataframe(raw_df, n_rows=10))
    st.dataframe(raw_df.head(20), alt="Primeras 20 filas de demanda ordenadas por hora")

    st.header("2. Informe de nulos y preprocesado")
    try:
        filtered = filter_real_demand(raw_df)
        report = detect_missing_values(filtered, notify=False)
        st.session_state["filtered_df"] = filtered
    except Exception as exc:
        st.error(str(exc))
        report = None
    if report is not None:
        cols = st.columns(4)
        cols[0].metric("Filas totales", report.total_rows)
        cols[1].metric("Nulos en Hora", report.missing_date_count)
        cols[2].metric("Nulos en Real", report.missing_real_count)
        cols[3].metric("Filas afectadas", report.rows_with_missing)

    strategy_label = st.radio(
        "Estrategia de tratamiento de nulos",
        list(STRATEGY_LABELS),
        help="Se aplica con handle_missing_values tras tu confirmación expresa.",
    )
    strategy = STRATEGY_LABELS[strategy_label]
    window_size = st.number_input("Ventana (rolling_median)", min_value=1, value=5, step=1) if strategy == "rolling_median" else None
    constant_value = st.number_input("Valor constante (constant)", value=0.0) if strategy == "constant" else None
    confirmed = st.checkbox("Confirmo que quiero aplicar esta estrategia a los datos filtrados")
    if st.button("Aplicar preprocesado", disabled=not confirmed):
        try:
            clean = handle_missing_values(
                filtered, strategy, window_size=window_size, constant_value=constant_value
            )
            st.session_state["clean_df"] = clean
            st.success(f"Preprocesado completado ({strategy}): {len(clean)} filas sin nulos.")
        except Exception as exc:
            st.error(str(exc))

clean_df = st.session_state.get("clean_df") if "clean_df" in st.session_state else None
if clean_df is not None:
    st.header("3. División cronológica train/test")
    default_train = max(1, int(0.7 * len(clean_df)))
    train_size = st.number_input("Filas de entrenamiento", min_value=1, value=default_train, step=1)
    test_size = st.number_input(
        "Filas de test", min_value=1, value=max(1, len(clean_df) - default_train), step=1
    )
    if st.button("Dividir (cronológico)"):
        try:
            split = temporal_train_test_split(clean_df, int(train_size), int(test_size))
            st.session_state["train_df"] = split.train_df
            st.session_state["test_df"] = split.test_df
            st.success(f"Train: {split.train_size} filas · Test: {split.test_size} filas (sin barajar).")
        except Exception as exc:
            st.error(str(exc))

train_df = st.session_state.get("train_df") if "train_df" in st.session_state else None
test_df = st.session_state.get("test_df") if "test_df" in st.session_state else None
if train_df is not None and test_df is not None:
    st.header("4. Modelo y horizonte")
    model_label = st.selectbox("Modelo", list(FAMILY_LABELS))
    family = FAMILY_LABELS[model_label]
    horizon = st.number_input("Horizonte de pronóstico (pasos futuros a graficar)", min_value=0, value=12, step=1)
    params: dict = {}
    if family == "seasonal_naive":
        params["k"] = int(st.number_input("k estacional (periodo = k × paso detectado; 288 pasos a 5 min = 1 día)", min_value=1, value=288))
    elif family == "exponential_smoothing":
        params["alpha"] = st.number_input("Peso del dato reciente (alpha)", min_value=0.01, max_value=1.0, value=0.3)
    elif family == "moving_average":
        params["k"] = int(st.number_input("Ventana k de la media móvil", min_value=1, value=3))
    elif family == "linear_regression":
        params["lags_text"] = st.text_input("Retardos (lags) separados por comas", value="1,2,3")

    if st.button("Entrenar modelo seleccionado"):
        try:
            build_params = dict(params)
            if family == "linear_regression":
                build_params = {"lags": _parse_lags(build_params.pop("lags_text"))}
            trained = build_model(family, build_params).fit(train_df)
            predictions = trained.predict(test_df)
            row = _metrics_row(family, build_params, trained, test_df[trained.target_column], predictions)
            st.session_state["trained"] = {"model": trained, "row": row, "predictions": predictions, "horizon": int(horizon)}
            st.success(f"Modelo entrenado: {family} {build_params}")
        except Exception as exc:
            st.error(str(exc))

    if "trained" in st.session_state:
        trained_info = st.session_state["trained"]
        st.subheader("Métricas del modelo seleccionado (validación)")
        st.dataframe(pd.DataFrame([trained_info["row"]]), alt="Errores del modelo seleccionado sobre test")
        _chart(test_df, trained_info["predictions"], "Real vs Predicción (test)")
        if trained_info["horizon"] > 0:
            try:
                future_frame = _future_frame(test_df, trained_info["horizon"])
                forecast = trained_info["model"].predict(future_frame)
                st.subheader("Pronóstico futuro (horizonte)")
                st.line_chart(pd.DataFrame({"Pronóstico": list(forecast)}, index=pd.DatetimeIndex(future_frame["Hora"])), alt="Demanda prevista para el horizonte elegido")
            except Exception as exc:
                st.error(str(exc))

    st.header("5. Optimización por rejilla")
    if st.button("Optimizar (rejilla completa)"):
        try:
            results = evaluation_pipeline.train_all(None, train_df, test_df)
            st.session_state["optimized_results"] = results
            st.session_state["optimized"] = results[0]
            st.success(f"Óptimo: {results[0].family} {results[0].params}")
        except Exception as exc:
            st.error(str(exc))

    if "optimized_results" in st.session_state:
        ranked = [
            {"Modelo": r.family, "Parámetros": str(r.params), "MAE": r.mae, "RMSE": r.rmse, "MAPE": r.mape}
            for r in st.session_state["optimized_results"]
        ]
        st.dataframe(pd.DataFrame(ranked), alt="Modelos ordenados de menor a mayor MAPE")
        best = st.session_state["optimized"]
        cols = st.columns(3)
        cols[0].metric("Modelo optimizado", best.family)
        cols[1].metric("MAPE óptimo", f"{best.mape:.4f}")
        cols[2].metric("RMSE óptimo", f"{best.rmse:.4f}")

    st.header("6. Guardar, cargar y reentrenar")
    model_path = st.text_input("Ruta del fichero de modelo (.joblib)", value="modelo.joblib")
    trained_model = st.session_state["trained"]["model"] if "trained" in st.session_state else None
    optimized_model = st.session_state["optimized"].model if "optimized" in st.session_state else None
    loaded_model = st.session_state.get("loaded_model") if "loaded_model" in st.session_state else None
    current_model = loaded_model or optimized_model or trained_model
    if st.button("Guardar modelo", disabled=current_model is None) and current_model is not None:
        try:
            persistence.save_model(current_model, model_path)
            st.success(f"Modelo guardado en {model_path}")
        except Exception as exc:
            st.error(str(exc))
    if st.button("Cargar modelo"):
        try:
            loaded = persistence.load_model(model_path)
            st.session_state["loaded_model"] = loaded
            st.success(f"Modelo cargado: {loaded.get_metadata()}")
        except Exception as exc:
            st.error(str(exc))
    if st.button("Reentrenar modelo cargado/entrenado", disabled=current_model is None):
        try:
            retrained = evaluation_pipeline.retrain(current_model, clean_df)
            st.session_state["loaded_model"] = retrained
            st.success(f"Reentrenado sobre los datos preprocesados: {retrained.get_metadata()}")
        except Exception as exc:
            st.error(str(exc))
    if loaded_model is not None:
        st.subheader("Modelo cargado/reentrenado")
        st.json({key: str(value) for key, value in loaded_model.get_metadata().items()})

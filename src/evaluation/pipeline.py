"""Pipeline de entrenamiento/selección (core-b): train_all, best_model, retrain, smoke.

``python -m src.evaluation.pipeline --smoke`` construye un frame sintético en
memoria (semilla fija, sin rutas a ``data/sample/``), entrena la rejilla,
persiste y recarga el modelo óptimo, lo reentrena y sale 0 si todo va bien.
"""

from __future__ import annotations

import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.evaluation import optimizer
from src.models import persistence
from src.models.base import BaseForecastModel


def train_all(models: Any, train: pd.DataFrame, validation: pd.DataFrame) -> list[optimizer.CandidateResult]:
    """Entrena la rejilla indicada (o la de defecto si ``models`` es None), ordenada."""
    return optimizer.optimize(train, validation, grid=models).results


def best_model(models: Any, train: pd.DataFrame, validation: pd.DataFrame) -> BaseForecastModel:
    """Devuelve el modelo entrenado ganador (min MAPE, desempate RMSE)."""
    return train_all(models, train, validation)[0].model


def retrain(new_data_or_model: Any, model_or_new_data: Any = None, *, model: BaseForecastModel | None = None) -> BaseForecastModel:
    """Reentrena un modelo sobre datos nuevos: ``retrain(model, new_df)`` o ``retrain(new_df, model=...)``."""
    if model is not None and model_or_new_data is None and isinstance(new_data_or_model, pd.DataFrame):
        return persistence.retrain(model, new_data_or_model)
    if isinstance(new_data_or_model, BaseForecastModel) and isinstance(model_or_new_data, pd.DataFrame):
        return persistence.retrain(new_data_or_model, model_or_new_data)
    raise TypeError("retrain requiere modelo y DataFrame nuevos: retrain(model, new_df) o retrain(new_df, model=...).")


def _smoke_frame(n: int = 240, seed: int = 42) -> pd.DataFrame:
    """Frame sintético en memoria: tendencia + seno de periodo 12 pasos + ruido."""
    rng = np.random.default_rng(seed)
    steps = np.arange(n, dtype=float)
    values = 100.0 + 0.05 * steps + 10.0 * np.sin(2.0 * np.pi * steps / 12.0) + rng.normal(0.0, 0.5, n)
    return pd.DataFrame(
        {"Hora": pd.date_range("2026-01-01 00:00", periods=n, freq="5min"), "Real": values}
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Smoke: entrena, imprime métricas por modelo, persiste/recarga el óptimo y sale 0."""
    frame = _smoke_frame()
    train = frame.iloc[:180].reset_index(drop=True)
    validation = frame.iloc[180:].reset_index(drop=True)
    results = train_all(None, train, validation)
    for result in results:
        print(f"{result.family} {result.params} MAE={result.mae:.4f} RMSE={result.rmse:.4f} MAPE={result.mape:.4f}")
    best = results[0]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "best_model.joblib"
        persistence.save_model(best.model, path)
        loaded = persistence.load_model(path)
        if not np.allclose(loaded.predict(validation), best.model.predict(validation)):
            raise RuntimeError("El modelo recargado no reproduce las predicciones del ganador.")
        retrained = retrain(loaded, frame)
        if not retrained.is_fitted:
            raise RuntimeError("El reentrenamiento no marcó el modelo como entrenado.")
    print(f"[OK] smoke completado; selected model: {best.family} {best.params} MAPE={best.mape:.4f} RMSE={best.rmse:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

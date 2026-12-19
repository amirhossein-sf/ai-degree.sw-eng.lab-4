"""Optimización por rejilla (core-b): selección min MAPE, desempate RMSE (D5).

Validación estrictamente cronológica (sin barajar): la validación debe
empezar después de que termine train. Los modelos solo usan ``Real`` vía el
contrato de ``src/models`` — ``Prevista``/``Programada`` nunca se usan.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.evaluation.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    root_mean_squared_error,
)
from src.models.base import BaseForecastModel, ModelContractError
from src.models.forecast_models import ExponentialSmoothing, LinearRegressor, MovingAverage, Naive, SeasonalNaive

_FAMILY_BY_CLASS = {
    Naive: "naive",
    SeasonalNaive: "seasonal_naive",
    MovingAverage: "moving_average",
    LinearRegressor: "linear_regression",
    ExponentialSmoothing: "exponential_smoothing",
}


@dataclass(frozen=True)
class CandidateResult:
    """Resultado de un candidato: familia, parámetros, modelo y métricas."""

    family: str
    params: dict[str, Any]
    model: BaseForecastModel
    mae: float
    rmse: float
    mape: float


@dataclass(frozen=True)
class OptimizationResult:
    """Mejor candidato y resultados ordenados (MAPE asc, RMSE desempata)."""

    best: CandidateResult
    results: list[CandidateResult]


def build_model(family: str, params: dict[str, Any] | None = None) -> BaseForecastModel:
    """Construye un modelo core-a por familia y parámetros de rejilla."""
    name = str(family).strip().lower()
    clean = dict(params or {})
    if name == "exponential_smoothing":
        return ExponentialSmoothing(**clean)
    if name == "naive":
        return Naive(**clean)
    if name in {"seasonal_naive", "seasonal"}:
        return SeasonalNaive(**clean)
    if name in {"moving_average", "movingaverage"}:
        return MovingAverage(**clean)
    if name in {"linear_regression", "linear_regressor", "linear"}:
        if "lags" in clean:
            clean["lags"] = tuple(clean["lags"])
        return LinearRegressor(**clean)
    raise ModelContractError(f"Familia de modelo desconocida: '{family}'.")


def default_grid() -> list[tuple[str, dict[str, Any]]]:
    """Rejilla por defecto sobre las familias core-a."""
    return [
        ("naive", {}),
        ("exponential_smoothing", {"alpha": 0.3}),
        ("seasonal_naive", {"k": 1}),
        ("seasonal_naive", {"k": 12}),
        ("seasonal_naive", {"k": 288}),
        ("moving_average", {"k": 1}),
        ("moving_average", {"k": 3}),
        ("moving_average", {"k": 6}),
        ("moving_average", {"k": 12}),
        ("linear_regression", {"lags": (1,)}),
        ("linear_regression", {"lags": (1, 2)}),
        ("linear_regression", {"lags": (1, 2, 3)}),
    ]


def spec_from_model(model: BaseForecastModel) -> tuple[str, dict[str, Any]]:
    """Especificación (familia, parámetros conocidos) de una instancia."""
    family = _FAMILY_BY_CLASS.get(type(model))
    if family is None:
        raise ModelContractError(f"Familia no reconocida para reentrenar: '{type(model).__name__}'.")
    params = model.get_metadata().get("params", {})
    clean = {key: params[key] for key in ("k", "lags", "alpha") if key in params}
    if "lags" in clean:
        clean["lags"] = tuple(clean["lags"])
    return family, clean


def _normalize_grid(grid: Any) -> list[tuple[str, dict[str, Any]]]:
    """Normaliza specs (tuplas, dicts o instancias) a (familia, params)."""
    specs: list[tuple[str, dict[str, Any]]] = []
    for item in grid:
        if isinstance(item, BaseForecastModel):
            specs.append(spec_from_model(item))
        elif isinstance(item, dict):
            specs.append((str(item["family"]), dict(item.get("params", {}))))
        else:
            family, params = item
            specs.append((str(family), dict(params or {})))
    if not specs:
        raise ModelContractError("La rejilla de optimización está vacía.")
    return specs


def _validate_chronology(train: pd.DataFrame, validation: pd.DataFrame, date_column: str) -> None:
    """Exige validación estrictamente posterior a train (sin barajar)."""
    for label, frame in (("entrenamiento", train), ("validación", validation)):
        if not isinstance(frame, pd.DataFrame) or date_column not in frame.columns:
            raise ModelContractError(f"Datos de {label} inválidos: falta la columna temporal '{date_column}'.")
    if pd.Timestamp(validation[date_column].min()) <= pd.Timestamp(train[date_column].max()):
        raise ModelContractError("Validación no cronológica: debe empezar después de que termine train (sin barajar).")


def evaluate_candidate(family: str, params: dict[str, Any], train: pd.DataFrame, validation: pd.DataFrame) -> CandidateResult:
    """Ajusta un candidato en train y lo puntúa en validación (MAE/RMSE/MAPE)."""
    model = build_model(family, params)
    _validate_chronology(train, validation, model.date_column)
    model.fit(train)
    if model.target_column not in validation.columns:
        raise ModelContractError(f"Validación inválida: falta la columna objetivo '{model.target_column}'.")
    predictions = model.predict(validation[[model.date_column]]).to_numpy()
    y_true = validation[model.target_column].to_numpy()
    return CandidateResult(
        family=family,
        params=dict(params),
        model=model,
        mae=mean_absolute_error(y_true, predictions),
        rmse=root_mean_squared_error(y_true, predictions),
        mape=mean_absolute_percentage_error(y_true, predictions),
    )


def optimize(train: pd.DataFrame, validation: pd.DataFrame, grid: Any = None) -> OptimizationResult:
    """Rejilla completa; selección por min MAPE de validación, desempate RMSE (D5)."""
    specs = default_grid() if grid is None else _normalize_grid(grid)
    results = [evaluate_candidate(family, params, train, validation) for family, params in specs]
    ranked = sorted(results, key=lambda r: (r.mape, r.rmse, r.mae, r.family, str(sorted(r.params.items()))))
    return OptimizationResult(best=ranked[0], results=ranked)

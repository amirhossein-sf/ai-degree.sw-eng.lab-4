"""Métricas de evaluación: MAE y RMSE primarias; MAPE secundario zero-safe.

Política de ceros de MAPE (documentada): las observaciones con
``y_true == 0`` se excluyen del cálculo (división indefinida); si **todos**
los objetivos son cero, MAPE devuelve 0.0 por convención. MAPE va en
porcentaje (0–100).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def _checked_pair(y_true: Sequence[float] | np.ndarray, y_pred: Sequence[float] | np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Convierte a arrays float y valida longitud común, no vacío y finitos."""
    true_arr = np.asarray(y_true, dtype=float).ravel()
    pred_arr = np.asarray(y_pred, dtype=float).ravel()
    if true_arr.size == 0 or pred_arr.size == 0:
        raise ValueError("Las métricas no aceptan vectores vacíos.")
    if true_arr.size != pred_arr.size:
        raise ValueError(
            f"'y_true' e 'y_pred' deben tener la misma longitud ({true_arr.size} != {pred_arr.size})."
        )
    if not (np.all(np.isfinite(true_arr)) and np.all(np.isfinite(pred_arr))):
        raise ValueError("'y_true' e 'y_pred' deben ser finitos (sin NaN ni infinitos).")
    return true_arr, pred_arr


def mean_absolute_error(y_true: Sequence[float] | np.ndarray, y_pred: Sequence[float] | np.ndarray) -> float:
    """Error absoluto medio (MAE)."""
    true_arr, pred_arr = _checked_pair(y_true, y_pred)
    return float(np.mean(np.abs(true_arr - pred_arr)))


def root_mean_squared_error(y_true: Sequence[float] | np.ndarray, y_pred: Sequence[float] | np.ndarray) -> float:
    """Raíz del error cuadrático medio (RMSE)."""
    true_arr, pred_arr = _checked_pair(y_true, y_pred)
    return float(np.sqrt(np.mean((true_arr - pred_arr) ** 2)))


def mean_absolute_percentage_error(y_true: Sequence[float] | np.ndarray, y_pred: Sequence[float] | np.ndarray) -> float:
    """MAPE zero-safe en porcentaje; excluye ``y_true == 0`` (ver docstring del módulo)."""
    true_arr, pred_arr = _checked_pair(y_true, y_pred)
    nonzero = true_arr != 0
    if not np.any(nonzero):
        return 0.0
    return float(np.mean(np.abs(true_arr[nonzero] - pred_arr[nonzero]) / np.abs(true_arr[nonzero])) * 100.0)


# Alias cortos usados por la evaluación/optimización.
mae = mean_absolute_error
rmse = root_mean_squared_error
mape = mean_absolute_percentage_error

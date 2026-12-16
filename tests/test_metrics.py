"""Pruebas de MAE, RMSE y MAPE zero-safe."""

import math

import pandas as pd
import pytest

from src.evaluation.metrics import mae, mape, mean_absolute_error, mean_absolute_percentage_error, rmse


def test_mae_rmse_known_values() -> None:
    """Valores conocidos y predicción perfecta."""
    assert mean_absolute_error([1, 2, 3], [1, 1, 1]) == pytest.approx(1.0)
    assert rmse([1, 2, 3], [1, 1, 1]) == pytest.approx(math.sqrt(5.0 / 3.0))
    assert mae([5.0], [5.0]) == rmse([5.0], [5.0]) == 0.0
    assert mae(pd.Series([1.0, 2.0]), pd.Series([2.0, 2.0])) == pytest.approx(0.5)


def test_mape_and_zero_policy() -> None:
    """MAPE excluye y_true==0; todo ceros devuelve 0.0 (política documentada)."""
    assert mean_absolute_percentage_error([100, 200], [110, 180]) == pytest.approx(10.0)
    assert mape([0, 100], [999, 110]) == pytest.approx(10.0)
    assert mape([0, 0], [5, 7]) == 0.0
    assert mape([0, 0], [0, 0]) == 0.0


def test_metrics_reject_bad_inputs() -> None:
    """Longitudes distintas, vacío o no finitos -> ValueError."""
    for true_vals, pred_vals in (([1, 2], [1]), ([], []), ([1, float("nan")], [1, 2]), ([1], [float("inf")])):
        with pytest.raises(ValueError):
            mae(true_vals, pred_vals)
        with pytest.raises(ValueError):
            mape(true_vals, pred_vals)

"""Pruebas de las estrategias de tratamiento de nulos (src.data.preprocessing)."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data.preprocessing import PreprocessingError, handle_missing_values


def frame(values: list[float | None], freq: str = "5min") -> pd.DataFrame:
    """DataFrame Hora/Real con la frecuencia indicada (None se vuelve NaN)."""
    return pd.DataFrame(
        {
            "Hora": pd.date_range("2026-01-01 00:00", periods=len(values), freq=freq),
            "Real": values,
        }
    )


def test_drop_removes_rows_with_missing() -> None:
    """'drop' elimina las filas con nulos y marca el resultado como preprocesado."""
    result = handle_missing_values(frame([10.0, None, 30.0, float("nan"), 50.0]), "drop")
    assert result["Real"].tolist() == [10.0, 30.0, 50.0]
    assert not result["Real"].isna().any()
    assert bool(result.attrs["preprocessed"]) is True


def test_drop_all_missing_raises() -> None:
    """'drop' con todas las filas nulas no deja dataset válido."""
    with pytest.raises(PreprocessingError):
        handle_missing_values(frame([None, float("nan")]), "drop")


def test_rolling_median_fills_gap() -> None:
    """'rolling_median' rellena el hueco con la mediana de la ventana centrada."""
    result = handle_missing_values(frame([10.0, 20.0, None, 40.0, 50.0]), "rolling_median", window_size=3)
    assert result["Real"].tolist() == [10.0, 20.0, 30.0, 40.0, 50.0]


def test_rolling_median_requires_valid_window() -> None:
    """La ventana de 'rolling_median' debe ser un entero >= 1 (no booleano)."""
    for bad in (None, 0, -1, 1.5, True):
        with pytest.raises(PreprocessingError):
            handle_missing_values(frame([1.0, None, 3.0]), "rolling_median", window_size=bad)


def test_rolling_median_insufficient_window_raises() -> None:
    """Una ventana que no cubre huecos consecutivos deja nulos y falla."""
    with pytest.raises(PreprocessingError):
        handle_missing_values(frame([1.0, None, None, 4.0]), "rolling_median", window_size=1)


def test_constant_fills_with_finite_value() -> None:
    """'constant' rellena los nulos con el valor numérico indicado."""
    result = handle_missing_values(frame([1.0, None, 3.0]), "constant", constant_value=-7.5)
    assert result["Real"].tolist() == [1.0, -7.5, 3.0]


def test_constant_requires_finite_value() -> None:
    """'constant' exige un número finito (no None, NaN, inf, bool ni texto)."""
    for bad in (None, float("nan"), float("inf"), True, "5"):
        with pytest.raises(PreprocessingError):
            handle_missing_values(frame([1.0, None]), "constant", constant_value=bad)


def test_non_drop_strategies_require_valid_dates() -> None:
    """Si todas las fechas son NaT, las estrategias de imputación no pueden seguir."""
    df = pd.DataFrame({"Hora": pd.to_datetime([None, None]), "Real": [1.0, None]})
    with pytest.raises(PreprocessingError):
        handle_missing_values(df, "constant", constant_value=0.0)


def test_invalid_strategy_and_empty_frame_raise() -> None:
    """Estrategia desconocida y DataFrame vacío se rechazan con PreprocessingError."""
    with pytest.raises(PreprocessingError):
        handle_missing_values(frame([1.0]), "unknown")
    with pytest.raises(PreprocessingError):
        handle_missing_values(pd.DataFrame({"Hora": [], "Real": []}), "drop")


def test_result_is_chronologically_ordered() -> None:
    """La salida queda ordenada por 'Hora' aunque la entrada venga desordenada."""
    df = pd.DataFrame(
        {
            "Hora": pd.to_datetime(["2026-01-01 00:10", "2026-01-01 00:00", "2026-01-01 00:05"]),
            "Real": [3.0, 1.0, 2.0],
        }
    )
    result = handle_missing_values(df, "drop")
    assert result["Real"].tolist() == [1.0, 2.0, 3.0]

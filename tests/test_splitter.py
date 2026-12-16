"""Pruebas de la separación temporal train/test (src.data.splitter)."""

from __future__ import annotations

import pandas as pd
import pytest

from src.data.splitter import (
    TemporalSplitError,
    parse_window_spec,
    temporal_train_test_split,
)


def frame(n: int, freq: str = "5min") -> pd.DataFrame:
    """DataFrame preprocesado Hora/Real de ``n`` filas en orden cronológico."""
    df = pd.DataFrame(
        {
            "Hora": pd.date_range("2026-01-01 00:00", periods=n, freq=freq),
            "Real": [float(i) for i in range(n)],
        }
    )
    df.attrs["preprocessed"] = True
    return df


def test_rows_split_sizes_and_order() -> None:
    """La división por filas respeta los tamaños y el orden cronológico."""
    result = temporal_train_test_split(frame(10), train_size=6, test_size=4)
    assert result.train_size == 6 and result.test_size == 4
    assert result.train_df["Real"].tolist() == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]
    assert result.test_df["Real"].tolist() == [6.0, 7.0, 8.0, 9.0]
    assert result.train_end < result.test_start


def test_rows_accepts_numeric_string() -> None:
    """Una cadena numérica equivale a un entero de filas en ambas ventanas."""
    result = temporal_train_test_split(frame(10), train_size="6", test_size="4")
    assert result.train_size == 6 and result.test_size == 4


def test_split_preserves_chronology_even_if_input_shuffled() -> None:
    """No se baraja: una entrada desordenada se ordena antes de dividir."""
    shuffled = frame(10).sample(frac=1, random_state=0).reset_index(drop=True)
    shuffled.attrs["preprocessed"] = True
    result = temporal_train_test_split(shuffled, train_size=5, test_size=5)
    assert result.train_df["Hora"].is_monotonic_increasing
    assert result.test_df["Hora"].is_monotonic_increasing
    assert result.train_end < result.test_start


def test_duration_split_windows() -> None:
    """La división por duración usa los pasos detectados (6 filas por 30 min)."""
    result = temporal_train_test_split(frame(20), train_size="30min", test_size="30min")
    assert result.train_size == 6 and result.test_size == 6
    assert result.train_start == pd.Timestamp("2026-01-01 00:00")
    assert result.train_end == pd.Timestamp("2026-01-01 00:25")
    assert result.test_start == pd.Timestamp("2026-01-01 00:30")
    assert result.test_end == pd.Timestamp("2026-01-01 00:55")


def test_mixed_window_formats_raise() -> None:
    """Ambas ventanas deben expresarse en el mismo formato (filas o duración)."""
    with pytest.raises(TemporalSplitError):
        temporal_train_test_split(frame(10), train_size=5, test_size="30min")


def test_insufficient_rows_raise() -> None:
    """Pedir más filas que las disponibles cancela la separación."""
    with pytest.raises(TemporalSplitError):
        temporal_train_test_split(frame(5), train_size=4, test_size=4)


def test_insufficient_duration_raise() -> None:
    """Pedir más cobertura temporal que la disponible cancela la separación."""
    with pytest.raises(TemporalSplitError):
        temporal_train_test_split(frame(10), train_size="30min", test_size="30min")


def test_requires_preprocessed_flag_by_default() -> None:
    """Sin la marca de preprocesado se rechaza salvo opt-out explícito."""
    df = frame(10)
    df.attrs.clear()
    with pytest.raises(TemporalSplitError):
        temporal_train_test_split(df, train_size=5, test_size=5)
    result = temporal_train_test_split(df, train_size=5, test_size=5, require_preprocessed_flag=False)
    assert result.train_size == 5 and result.test_size == 5


def test_nulls_rejected() -> None:
    """Un dataset preprocesado con nulos pendientes no puede dividirse."""
    df = frame(10)
    df.loc[3, "Real"] = None
    with pytest.raises(TemporalSplitError):
        temporal_train_test_split(df, train_size=5, test_size=5)


def test_invalid_window_specs_raise() -> None:
    """Ventanas no positivas, vacías o con formato desconocido son inválidas."""
    for bad in (0, -1, True, "", "0h", "abc"):
        with pytest.raises(TemporalSplitError):
            temporal_train_test_split(frame(10), train_size=bad, test_size=5)


def test_parse_window_spec_rows_and_duration() -> None:
    """parse_window_spec distingue filas de duración y rechaza formatos inválidos."""
    assert parse_window_spec(100, "entrenamiento") == ("rows", 100)
    mode, offset = parse_window_spec("30min", "test")
    assert mode == "duration"
    assert pd.Timestamp("2026-01-01") + offset == pd.Timestamp("2026-01-01 00:30")
    mode, offset = parse_window_spec("2M", "entrenamiento")
    assert mode == "duration"
    assert pd.Timestamp("2026-01-01") + offset == pd.Timestamp("2026-03-01")
    with pytest.raises(TemporalSplitError):
        parse_window_spec("2 horas", "test")

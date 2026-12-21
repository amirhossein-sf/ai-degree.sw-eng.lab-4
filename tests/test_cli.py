"""Flujo CSV → preprocesado → ventanas → pronóstico y evaluación."""

import pandas as pd
import pytest

from src.cli import main
from src.data.preprocessing import handle_missing_values


def test_demo(capsys):
    assert main(["data/sample/dataset_demo.csv", "--train", "140", "--test", "60"]) == 0
    out = capsys.readouterr().out
    assert "LinearRegressor" in out and "ExponentialSmoothing" in out
    assert "MAE de entrenamiento" in out
    assert out.count("MAPE=") == out.count("RMSE=") == 2


@pytest.mark.parametrize("strategy", ["mean", "rolling_median"])
def test_causal_fill(strategy):
    frame = pd.DataFrame({"Hora": pd.date_range("2025", periods=4), "Real": [1, 3, None, 999]})
    clean = handle_missing_values(frame, strategy, window_size=3, causal=True)
    assert clean["Real"].iloc[2] == 2


def test_interactive_missing(tmp_path, monkeypatch, capsys):
    path = tmp_path / "serie.csv"
    pd.DataFrame({
        "Hora": pd.date_range("2025", periods=9),
        "Real": [10, 12, 14, 11, 13, None, 12, None, 15],
    }).to_csv(path, index=False)
    answers = iter(["2", "s", "6", "3"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
    assert main([str(path)]) == 0
    assert "Observaciones evaluables: 2 de 3" in capsys.readouterr().out


def test_bad_windows(capsys):
    assert main(["data/sample/dataset_demo.csv", "--train", "200", "--test", "1"]) == 1
    assert "insuficientes" in capsys.readouterr().err

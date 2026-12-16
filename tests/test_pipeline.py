"""Pruebas de optimizer, persistence y pipeline (core-b)."""

import joblib
import pandas as pd
import pytest

from src.evaluation import optimizer, pipeline
from src.models import persistence
from src.models.base import ModelContractError, ModelNotFittedError
from src.models.forecast_models import MovingAverage


def frame(values: list[float], start: str = "2026-01-01 00:00") -> pd.DataFrame:
    """DataFrame Hora/Real cada 5 min desde ``start``."""
    return pd.DataFrame({"Hora": pd.date_range(start, periods=len(values), freq="5min"), "Real": [float(v) for v in values]})


def future(periods: int, start: str) -> pd.DataFrame:
    """Solo Hora para predict."""
    return pd.DataFrame({"Hora": pd.date_range(start, periods=periods, freq="5min")})


def _seasonal_split() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Patrón de periodo 4 repetido: train 32 pasos, validación los 8 siguientes."""
    full = frame([10, 20, 30, 40] * 10)
    return full.iloc[:32].reset_index(drop=True), full.iloc[32:].reset_index(drop=True)


def test_optimizer_selects_seasonal_and_ranks() -> None:
    """La rejilla elige SeasonalNaive(k=4) (MAPE 0) y ordena por MAPE/RMSE."""
    train, validation = _seasonal_split()
    grid = [("naive", {}), ("seasonal_naive", {"k": 4}), ("moving_average", {"k": 3})]
    result = optimizer.optimize(train, validation, grid=grid)
    assert result.best.family == "seasonal_naive" and result.best.params == {"k": 4}
    assert result.best.mape == pytest.approx(0.0)
    keys = [(r.mape, r.rmse) for r in result.results]
    assert keys == sorted(keys)


def test_optimizer_rejects_nonchronological_validation() -> None:
    """Validación anterior a train (barajada/traslapada) es rechazada."""
    train, validation = _seasonal_split()
    with pytest.raises(ValueError, match="cronológica"):
        optimizer.optimize(validation, train, grid=[("naive", {})])


def test_persistence_roundtrip_and_errors(tmp_path) -> None:
    """Save/load round-trip reproduce predicciones; errores de contrato claros."""
    model = MovingAverage(k=2).fit(frame([1, 2, 3, 4]))
    data = future(2, "2026-01-01 00:20")
    path = persistence.save_model(model, tmp_path / "model.joblib")
    loaded = persistence.load_model(path)
    assert type(loaded) is MovingAverage and loaded.is_fitted
    assert loaded.predict(data).tolist() == pytest.approx(model.predict(data).tolist())
    with pytest.raises(ModelNotFittedError):
        persistence.save_model(MovingAverage(k=2), tmp_path / "unfitted.joblib")
    bad = tmp_path / "not_a_model.joblib"
    joblib.dump({"x": 1}, bad)
    with pytest.raises(ModelContractError):
        persistence.load_model(bad)
    with pytest.raises(ModelContractError):
        persistence.load_model(tmp_path / "missing.joblib")


def test_retrain_preserves_class_params_and_original() -> None:
    """retrain crea instancia nueva (misma clase/k) sin tocar el original."""
    original = MovingAverage(k=2).fit(frame([1, 2, 3]))
    retrained = persistence.retrain(original, frame([10, 20, 30]))
    assert type(retrained) is MovingAverage and retrained.k == 2 and retrained.is_fitted
    data = future(1, "2026-01-01 00:15")
    assert retrained.predict(data).iloc[0] == pytest.approx(25.0)
    assert original.predict(data).iloc[0] == pytest.approx(2.5)
    via_pipeline = pipeline.retrain(frame([7, 8, 9]), model=original)
    assert via_pipeline.predict(data).iloc[0] == pytest.approx(8.5)


def test_pipeline_train_all_best_and_smoke(capsys) -> None:
    """train_all/best_model ordenados y smoke-equivalente in-process con salida 0."""
    train, validation = _seasonal_split()
    grid = [("naive", {}), ("seasonal_naive", {"k": 4}), ("moving_average", {"k": 3})]
    results = pipeline.train_all(grid, train, validation)
    assert [r.family for r in results][0] == "seasonal_naive"
    best = pipeline.best_model(grid, train, validation)
    assert best.is_fitted and best.get_metadata()["params"]["k"] == 4
    assert pipeline.main([]) == 0
    out = capsys.readouterr().out
    assert "MAE=" in out and "RMSE=" in out and "MAPE=" in out and "selected model" in out

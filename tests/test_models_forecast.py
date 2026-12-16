"""Pruebas de Naive, SeasonalNaive, MovingAverage y LinearRegressor."""

import pandas as pd
import pytest

from src.models.base import ModelContractError, ModelNotFittedError
from src.models.forecast_models import LinearRegressor, MovingAverage, Naive, SeasonalNaive


def frame(values: list[float], freq: str = "5min") -> pd.DataFrame:
    """DataFrame Hora/Real con la frecuencia indicada."""
    return pd.DataFrame({"Hora": pd.date_range("2026-01-01 00:00", periods=len(values), freq=freq), "Real": [float(v) for v in values]})


def future(periods: int, start: str = "2026-01-01 00:30", freq: str = "5min") -> pd.DataFrame:
    """Solo Hora (sin Real: predict no debe necesitar el objetivo)."""
    return pd.DataFrame({"Hora": pd.date_range(start, periods=periods, freq=freq)})


def test_naive_last_overlap_short_and_unfitted() -> None:
    """Naive: último previo causal, serie de un punto y predict sin fit."""
    model = Naive().fit(frame([10, 20, 30]))
    pred = model.predict(future(2))
    assert pred.name == "Prediccion" and pred.dtype == "float64" and not pred.isna().any()
    assert pred.tolist() == [30.0, 30.0]
    assert model.predict(frame([10, 20, 30])).tolist() == [10.0, 10.0, 20.0]
    assert Naive().fit(frame([7])).predict(future(2)).tolist() == [7.0, 7.0]
    assert model.is_fitted and model.get_metadata()["params"] == {}
    with pytest.raises(ModelNotFittedError):
        Naive().predict(future(1))


def test_moving_average_recursive_and_short() -> None:
    """MovingAverage(k) usa las últimas k previas y se extiende recursivo."""
    pred = MovingAverage(k=3).fit(frame([0, 10, 20, 30])).predict(future(2))
    # Recursive window step 2: priors [0,10,20,30,20] -> last3 [20,30,20] -> 70/3.
    assert pred.iloc[0] == pytest.approx(20.0) and pred.iloc[1] == pytest.approx(70.0 / 3.0)
    assert MovingAverage(k=3).fit(frame([4, 8])).predict(future(1)).iloc[0] == pytest.approx(6.0)


def test_seasonal_period_derived_and_edges() -> None:
    """Periodo = k x paso detectado (5 min), no un 288 fijo; bordes inválidos."""
    model = SeasonalNaive(k=2).fit(frame([10, 20, 30, 40, 50, 60]))
    assert model.sampling_step_ == pd.Timedelta(minutes=5) and model.period_ == pd.Timedelta(minutes=10)
    assert model.predict(future(3)).tolist() == [50.0, 60.0, 50.0]
    assert SeasonalNaive(k=288).fit(frame([1, 2, 3])).period_ == pd.Timedelta(days=1)
    with pytest.raises(ModelContractError):
        SeasonalNaive(k=1).fit(frame([7]))


def test_linear_perfect_line_ignores_prevista() -> None:
    """P lineal y=3t+5 exacta sin Real en predict; Prevista/Programada ignoradas."""
    train = frame([3 * i + 5 for i in range(20)])
    train["Prevista"], train["Programada"] = 9999.0, -999.0
    data = future(3, start="2026-01-01 01:40")
    data["Prevista"] = 1.0
    model = LinearRegressor(lags=(1, 2)).fit(train)
    assert model.predict(data).tolist() == pytest.approx([65.0, 68.0, 71.0])
    assert model.get_metadata()["params"]["lags"] == (1, 2)


def test_invalid_params_and_contract_errors() -> None:
    """k/lags inválidos, serie corta y train inválido -> errores de contrato."""
    for bad in (0, -1, 1.5, True):
        with pytest.raises(ModelContractError):
            MovingAverage(k=bad)  # type: ignore[arg-type]
        with pytest.raises(ModelContractError):
            SeasonalNaive(k=bad)  # type: ignore[arg-type]
    with pytest.raises(ModelContractError):
        LinearRegressor(lags=(1, 2, 3)).fit(frame([1, 2, 3]))
    for bad_lags in ((), (1, 1), (0,), (-1,), "12"):
        with pytest.raises(ModelContractError):
            LinearRegressor(lags=bad_lags)  # type: ignore[arg-type]
    with pytest.raises(ModelNotFittedError):
        LinearRegressor(lags=(1,)).predict(future(1))
    bad_frames = [
        frame([]),
        frame([1.0]).drop(columns=["Real"]),
        pd.DataFrame({"Hora": pd.date_range("2026-01-01", periods=2, freq="5min"), "Real": [1.0, None]}),
    ]
    for bad in bad_frames:
        with pytest.raises(ModelContractError):
            Naive().fit(bad)


def test_linear_failed_fit_leaves_unfitted() -> None:
    """Un fit fallido no marca el modelo como entrenado ni deja regresor nulo."""
    too_short = LinearRegressor(lags=(1, 2, 3))
    with pytest.raises(ModelContractError):
        too_short.fit(frame([1, 2, 3]))
    assert not too_short.is_fitted
    with pytest.raises(ModelNotFittedError):
        too_short.predict(future(1))

    few_rows = LinearRegressor(lags=(1, 2, 3))
    with pytest.raises(ModelContractError):
        few_rows.fit(frame([1, 2, 3, 4]))
    assert not few_rows.is_fitted
    with pytest.raises(ModelNotFittedError):
        few_rows.predict(future(1))

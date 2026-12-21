"""Contrato, cálculo del nivel y persistencia del suavizado simple."""

import pandas as pd
import pytest

from src.evaluation.optimizer import build_model, default_grid, spec_from_model
from src.models import ExponentialSmoothing, ModelContractError, ModelNotFittedError
from src.models.persistence import load_model, retrain, save_model


def test_smoothing(tmp_path):
    train = pd.DataFrame({"Hora": pd.date_range("2025", periods=3), "Real": [10, 20, 35]})
    future = pd.DataFrame({"Hora": pd.date_range("2025-01-04", periods=2)}, index=[8, 4])
    model = ExponentialSmoothing(alpha=0.5)
    with pytest.raises(ModelNotFittedError):
        model.predict(future)
    model.fit(train.iloc[::-1])
    assert model.train_mae_ == 15
    expected = pd.Series([25.0, 25.0], index=future.index, name="Prediccion")
    pd.testing.assert_series_equal(model.predict(future), expected)
    pd.testing.assert_series_equal(model.predict(future.assign(Real=-999)), expected)
    assert any(name == "exponential_smoothing" for name, _ in default_grid())
    assert build_model(*spec_from_model(model)).get_params() == {"alpha": 0.5}
    restored = load_model(save_model(model, tmp_path / "model.joblib"))
    pd.testing.assert_series_equal(retrain(restored, train).predict(future), expected)
    with pytest.raises(ModelContractError):
        model.fit(train.iloc[:1])
    assert not model.is_fitted


@pytest.mark.parametrize("alpha", [0, -1, 1.01, True, float("nan")])
def test_bad_alpha(alpha):
    with pytest.raises(ModelContractError):
        ExponentialSmoothing(alpha)

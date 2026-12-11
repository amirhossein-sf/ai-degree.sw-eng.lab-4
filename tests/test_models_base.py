"""Pruebas unitarias para el contrato base en src.models.base."""

from __future__ import annotations

import random

import pandas as pd
import pytest

from src.models import (
    DATE_COLUMN,
    DEFAULT_RANDOM_STATE,
    PREDICTION_COLUMN,
    TARGET_COLUMN,
    BaseForecastModel,
    ModelContractError,
    ModelNotFittedError,
)


class DummyMeanForecastModel(BaseForecastModel):
    """Modelo mínimo de referencia que predice la media con ruido determinista."""

    def __init__(
        self,
        name: str | None = None,
        random_state: int = DEFAULT_RANDOM_STATE,
        jitter: float = 0.0,
    ) -> None:
        super().__init__(
            name=name,
            random_state=random_state,
            params={"jitter": jitter},
        )
        self.jitter: float = jitter
        self._mean_value: float | None = None

    def fit(self, train_data: pd.DataFrame) -> DummyMeanForecastModel:
        """Calcula la media de la serie objetivo tras validar el contrato."""
        validated = self.validate_train_data(train_data)
        self._mean_value = float(validated[self.target_column].mean())
        self._is_fitted = True
        return self

    def predict(self, data: pd.DataFrame) -> pd.Series:
        """Devuelve predicciones constantes (o con ruido reproducible)."""
        self.check_is_fitted()
        validated = self.validate_predict_data(data)
        assert self._mean_value is not None

        rng = random.Random(self.random_state)
        preds = [
            self._mean_value + rng.uniform(-self.jitter, self.jitter)
            for _ in range(len(validated))
        ]
        return self.format_predictions(preds, validated.index)


def _sample_demand_df() -> pd.DataFrame:
    """Construye un DataFrame de ejemplo con el esquema de src.data.loader."""
    return pd.DataFrame(
        {
            DATE_COLUMN: pd.to_datetime(
                [
                    "2025-01-01 00:00",
                    "2025-01-01 00:05",
                    "2025-01-01 00:10",
                ]
            ),
            TARGET_COLUMN: pd.Series([24600.0, 24700.0, 24800.0], dtype="float32"),
            "Prevista": pd.Series([24650.0, 24720.0, 24790.0], dtype="float32"),
            "Programada": pd.Series([24610.0, 24610.0, 24610.0], dtype="float32"),
        }
    )


def test_cannot_instantiate_abstract_base_or_incomplete_subclass() -> None:
    """Verifica que BaseForecastModel exige implementar fit y predict."""
    with pytest.raises(TypeError):
        BaseForecastModel()  # type: ignore[abstract]

    class IncompleteModel(BaseForecastModel):
        def fit(self, train_data: pd.DataFrame) -> IncompleteModel:
            return self

    with pytest.raises(TypeError):
        IncompleteModel()  # type: ignore[abstract]


def test_model_identification_and_metadata() -> None:
    """Comprueba nombre, semilla fija, parámetros defensivos y metadatos."""
    model = DummyMeanForecastModel(name="BaselineMedia", random_state=7, jitter=1.5)

    assert model.name == "BaselineMedia"
    assert model.random_state == 7
    assert model.is_fitted is False
    assert "BaselineMedia" in repr(model)

    params = model.get_params()
    assert params == {"jitter": 1.5}
    params["jitter"] = 999.0
    assert model.get_params() == {"jitter": 1.5}

    metadata = model.get_metadata()
    assert metadata == {
        "name": "BaselineMedia",
        "class_name": "DummyMeanForecastModel",
        "random_state": 7,
        "date_column": DATE_COLUMN,
        "target_column": TARGET_COLUMN,
        "params": {"jitter": 1.5},
        "is_fitted": False,
    }


def test_invalid_init_arguments_raise_contract_error() -> None:
    """Verifica validación de nombre, semilla y columnas en el constructor."""
    with pytest.raises(ModelContractError, match="nombre del modelo"):
        DummyMeanForecastModel(name="   ")

    with pytest.raises(ModelContractError, match="random_state"):
        DummyMeanForecastModel(random_state=True)

    with pytest.raises(ModelContractError, match="random_state"):
        DummyMeanForecastModel(random_state="42")  # type: ignore[arg-type]


def test_predict_before_fit_raises_error() -> None:
    """Verifica que predecir sin entrenar lanza ModelNotFittedError."""
    model = DummyMeanForecastModel()
    val_df = _sample_demand_df()

    with pytest.raises(ModelNotFittedError, match="fit\\(\\)"):
        model.predict(val_df)


def test_fit_and_predict_contract_validation_and_inference() -> None:
    """Comprueba el ciclo fit/predict con validación e inferencia sin target."""
    train_df = _sample_demand_df()
    val_df = pd.DataFrame(
        {
            DATE_COLUMN: pd.to_datetime(["2025-01-01 00:15", "2025-01-01 00:20"]),
            TARGET_COLUMN: pd.Series([24900.0, 25000.0], dtype="float32"),
        },
        index=[10, 11],
    )
    future_df = pd.DataFrame(
        {DATE_COLUMN: pd.to_datetime(["2025-01-01 00:25", "2025-01-01 00:30"])},
        index=[20, 21],
    )

    model = DummyMeanForecastModel()
    fitted = model.fit(train_df)

    assert fitted is model
    assert model.is_fitted is True

    val_preds = model.predict(val_df)
    assert isinstance(val_preds, pd.Series)
    assert val_preds.name == PREDICTION_COLUMN
    assert val_preds.dtype == "float64"
    assert list(val_preds.index) == [10, 11]
    assert val_preds.tolist() == pytest.approx([24700.0, 24700.0])

    future_preds = model.predict(future_df)
    assert list(future_preds.index) == [20, 21]
    assert len(future_preds) == len(future_df)


def test_deterministic_predictions_with_fixed_seed() -> None:
    """Verifica que la misma semilla produce predicciones idénticas."""
    train_df = _sample_demand_df()
    future_df = pd.DataFrame(
        {DATE_COLUMN: pd.to_datetime(["2025-01-01 00:15", "2025-01-01 00:20"])}
    )

    model_a = DummyMeanForecastModel(random_state=123, jitter=5.0).fit(train_df)
    model_b = DummyMeanForecastModel(random_state=123, jitter=5.0).fit(train_df)

    pd.testing.assert_series_equal(
        model_a.predict(future_df),
        model_b.predict(future_df),
    )


def test_validate_train_data_rejects_invalid_inputs() -> None:
    """Comprueba los errores de contrato en datos de entrenamiento."""
    model = DummyMeanForecastModel()

    with pytest.raises(ModelContractError, match="vacío"):
        model.fit(pd.DataFrame())

    missing_target = pd.DataFrame(
        {DATE_COLUMN: pd.to_datetime(["2025-01-01 00:00"])}
    )
    with pytest.raises(ModelContractError, match="columna objetivo"):
        model.fit(missing_target)

    bad_date_type = pd.DataFrame(
        {DATE_COLUMN: ["2025-01-01 00:00"], TARGET_COLUMN: [24500.0]}
    )
    with pytest.raises(ModelContractError, match="tipo datetime"):
        model.fit(bad_date_type)

    nan_target = pd.DataFrame(
        {
            DATE_COLUMN: pd.to_datetime(["2025-01-01 00:00"]),
            TARGET_COLUMN: [float("nan")],
        }
    )
    with pytest.raises(ModelContractError, match="valores nulos"):
        model.fit(nan_target)


def test_format_predictions_rejects_invalid_outputs() -> None:
    """Comprueba que format_predictions rechaza longitudes o valores inválidos."""
    model = DummyMeanForecastModel()
    index = pd.Index([0, 1])

    with pytest.raises(ModelContractError, match="se esperaban 2"):
        model.format_predictions([24000.0], index)

    with pytest.raises(ModelContractError, match="nulos o infinitos"):
        model.format_predictions([24000.0, float("nan")], index)

    with pytest.raises(ModelContractError, match="nulos o infinitos"):
        model.format_predictions([24000.0, float("inf")], index)

    with pytest.raises(ModelContractError, match="numéricos"):
        model.format_predictions(["no-num", "24000"], index)  # type: ignore[arg-type]

"""Persistencia con joblib y reentrenado de modelos (core-b, pasos 3-4 del plan §5.3)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from src.models.base import BaseForecastModel, ModelContractError, ModelNotFittedError


def _clone_unfitted(model: BaseForecastModel) -> BaseForecastModel:
    """Nueva instancia sin entrenar de la misma clase y parámetros conocidos."""
    metadata = model.get_metadata()
    params = metadata.get("params", {})
    kwargs: dict[str, Any] = {
        key: metadata[key] for key in ("name", "random_state", "date_column", "target_column") if key in metadata
    }
    if "lags" in params:
        kwargs["lags"] = tuple(params["lags"])
    if "alpha" in params:
        kwargs["alpha"] = params["alpha"]
    if "k" in params:
        kwargs["k"] = params["k"]
    return type(model)(**kwargs)


def save_model(model: BaseForecastModel, path: str | Path) -> Path:
    """Guarda un modelo entrenado con joblib (crea directorios destino)."""
    if not isinstance(model, BaseForecastModel):
        raise ModelContractError("Solo se pueden persistir modelos BaseForecastModel.")
    if not model.is_fitted:
        raise ModelNotFittedError(f"El modelo '{model.name}' debe entrenarse con fit() antes de persistirse.")
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, destination)
    return destination


def load_model(path: str | Path) -> BaseForecastModel:
    """Carga un modelo persistido y valida que cumple el contrato base."""
    source = Path(path)
    if not source.is_file():
        raise ModelContractError(f"No existe el fichero de modelo: '{source}'.")
    loaded = joblib.load(source)
    if not isinstance(loaded, BaseForecastModel):
        raise ModelContractError(f"El fichero '{source}' no contiene un BaseForecastModel.")
    return loaded


def retrain(model: BaseForecastModel, new_data: pd.DataFrame) -> BaseForecastModel:
    """Reentrena la misma clase/parámetros sobre ``new_data`` (original intacto)."""
    if not isinstance(model, BaseForecastModel):
        raise ModelContractError("Solo se pueden reentrenar modelos BaseForecastModel.")
    return _clone_unfitted(model).fit(new_data)

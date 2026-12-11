"""Interfaz base común y contrato de datos para modelos predictivos (US #2).

Establece la plantilla abstracta ``BaseForecastModel`` y las utilidades de
validación para garantizar que todos los modelos del subsistema de previsión
de demanda se entrenen, predigan y evalúen de forma homogénea y determinista
con ``src/data/`` y ``src/evaluation/``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping
from typing import Any, TypeVar

import pandas as pd

DATE_COLUMN: str = "Hora"
TARGET_COLUMN: str = "Real"
PREDICTION_COLUMN: str = "Prediccion"
DEFAULT_RANDOM_STATE: int = 42

TForecastModel = TypeVar("TForecastModel", bound="BaseForecastModel")


class ModelContractError(ValueError):
    """Error lanzado cuando las entradas o salidas incumplen el contrato."""


class ModelNotFittedError(RuntimeError):
    """Error lanzado al intentar predecir antes de entrenar el modelo."""


class BaseForecastModel(ABC):
    """Clase base abstracta para modelos de previsión de demanda eléctrica.

    Contrato de datos con ``src/data/`` y ``src/evaluation/``:
        - Entrada de entrenamiento (``fit``): ``pd.DataFrame`` no vacío con al
          menos las columnas ``date_column`` (``datetime64``) y
          ``target_column`` (numérica), sin nulos en ambas columnas.
        - Entrada de predicción (``predict``): ``pd.DataFrame`` no vacío con al
          menos ``date_column`` (``datetime64``, sin nulos). La columna
          objetivo no es obligatoria y no debe utilizarse en inferencia.
        - Salida de predicción (``predict``): ``pd.Series`` de tipo ``float64``
          con nombre ``PREDICTION_COLUMN``, misma longitud e índice que el
          ``DataFrame`` de entrada y sin valores nulos ni infinitos.
    """

    def __init__(
        self,
        name: str | None = None,
        random_state: int = DEFAULT_RANDOM_STATE,
        date_column: str = DATE_COLUMN,
        target_column: str = TARGET_COLUMN,
        params: Mapping[str, Any] | None = None,
    ) -> None:
        """Inicializa la identificación, semilla fija y configuración base.

        Args:
            name: Nombre legible del modelo. Si es ``None``, usa el nombre de
                la clase.
            random_state: Semilla entera fija para garantizar reproducibilidad.
            date_column: Nombre de la columna temporal esperada en los datos.
            target_column: Nombre de la columna objetivo esperada en train.
            params: Diccionario opcional con hiperparámetros del modelo.

        Raises:
            ModelContractError: Si ``name``, ``random_state`` o las columnas
                configuradas no son válidas.
        """
        if name is not None and (not isinstance(name, str) or not name.strip()):
            raise ModelContractError(
                "El nombre del modelo debe ser una cadena de texto no vacía."
            )
        if isinstance(random_state, bool) or not isinstance(random_state, int):
            raise ModelContractError(
                "La semilla 'random_state' debe ser un número entero."
            )
        if not isinstance(date_column, str) or not date_column.strip():
            raise ModelContractError(
                "El nombre de 'date_column' debe ser una cadena no vacía."
            )
        if not isinstance(target_column, str) or not target_column.strip():
            raise ModelContractError(
                "El nombre de 'target_column' debe ser una cadena no vacía."
            )

        self.name: str = name.strip() if name is not None else self.__class__.__name__
        self.random_state: int = random_state
        self.date_column: str = date_column
        self.target_column: str = target_column
        self._params: dict[str, Any] = dict(params) if params is not None else {}
        self._is_fitted: bool = False

    @property
    def is_fitted(self) -> bool:
        """Indica si el modelo ya ha sido entrenado."""
        return self._is_fitted

    def get_params(self) -> dict[str, Any]:
        """Devuelve una copia de los hiperparámetros configurados del modelo."""
        return dict(self._params)

    def get_metadata(self) -> dict[str, Any]:
        """Devuelve la ficha identificativa estándar del modelo.

        Returns:
            Diccionario con nombre, clase, semilla, columnas de contrato,
            hiperparámetros y estado de entrenamiento.
        """
        return {
            "name": self.name,
            "class_name": self.__class__.__name__,
            "random_state": self.random_state,
            "date_column": self.date_column,
            "target_column": self.target_column,
            "params": self.get_params(),
            "is_fitted": self.is_fitted,
        }

    def check_is_fitted(self) -> None:
        """Comprueba que el modelo haya sido entrenado antes de predecir.

        Raises:
            ModelNotFittedError: Si ``is_fitted`` es ``False``.
        """
        if not self._is_fitted:
            raise ModelNotFittedError(
                f"El modelo '{self.name}' debe entrenarse con fit() antes de predecir."
            )

    def validate_train_data(self, train_data: pd.DataFrame) -> pd.DataFrame:
        """Valida que el DataFrame de entrenamiento cumple el contrato común.

        Args:
            train_data: DataFrame de entrenamiento procedente de ``src/data/``.

        Returns:
            El mismo DataFrame validado si cumple todas las comprobaciones.

        Raises:
            ModelContractError: Si faltan columnas, el tipo es incorrecto, el
                DataFrame está vacío o hay valores nulos en fecha u objetivo.
        """
        self._validate_common_dataframe(train_data, context="entrenamiento")

        if self.target_column not in train_data.columns:
            raise ModelContractError(
                f"Datos de entrenamiento inválidos: falta la columna objetivo "
                f"'{self.target_column}'."
            )

        target_series = train_data[self.target_column]
        if not pd.api.types.is_numeric_dtype(target_series):
            raise ModelContractError(
                f"Datos de entrenamiento inválidos: la columna "
                f"'{self.target_column}' debe ser numérica."
            )
        if bool(target_series.isna().any()):
            raise ModelContractError(
                f"Datos de entrenamiento inválidos: la columna "
                f"'{self.target_column}' contiene valores nulos."
            )

        return train_data

    def validate_predict_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """Valida que el DataFrame de validación o inferencia cumple el contrato.

        Args:
            data: DataFrame con al menos la columna temporal ``date_column``.

        Returns:
            El mismo DataFrame validado.

        Raises:
            ModelContractError: Si el DataFrame está vacío o su columna
                temporal falta, no es datetime o contiene valores nulos.
        """
        self._validate_common_dataframe(data, context="predicción")
        return data

    def format_predictions(
        self,
        predictions: Iterable[float] | pd.Series,
        index: pd.Index,
    ) -> pd.Series:
        """Normaliza y valida la salida de ``predict`` para ``src/evaluation/``.

        Args:
            predictions: Secuencia, array o Series con los valores predichos.
            index: Índice del DataFrame recibido en ``predict``.

        Returns:
            ``pd.Series`` de tipo ``float64`` alineada con ``index`` y nombrada
            ``PREDICTION_COLUMN``.

        Raises:
            ModelContractError: Si la longitud no coincide con ``index``, los
                valores no son numéricos o contienen NaN/infinitos.
        """
        raw_values: Any = (
            predictions.to_numpy()
            if isinstance(predictions, pd.Series)
            else list(predictions)
        )

        if len(raw_values) != len(index):
            raise ModelContractError(
                f"Salida de predicción inválida: se esperaban {len(index)} "
                f"valores y se recibieron {len(raw_values)}."
            )

        try:
            series = pd.Series(
                raw_values,
                index=index,
                name=PREDICTION_COLUMN,
                dtype="float64",
            )
        except (TypeError, ValueError) as exc:
            raise ModelContractError(
                "Salida de predicción inválida: los valores deben ser numéricos."
            ) from exc

        if bool(series.isna().any()) or bool(
            series.isin([float("inf"), float("-inf")]).any()
        ):
            raise ModelContractError(
                "Salida de predicción inválida: contiene valores nulos o infinitos."
            )

        return series

    def _validate_common_dataframe(
        self,
        df: pd.DataFrame,
        context: str,
    ) -> None:
        """Valida tipo, contenido no vacío y columna temporal de un DataFrame."""
        if not isinstance(df, pd.DataFrame):
            raise ModelContractError(
                f"Datos de {context} inválidos: se esperaba un pandas.DataFrame."
            )
        if df.empty:
            raise ModelContractError(
                f"Datos de {context} inválidos: el DataFrame está vacío."
            )
        if self.date_column not in df.columns:
            raise ModelContractError(
                f"Datos de {context} inválidos: falta la columna temporal "
                f"'{self.date_column}'."
            )

        date_series = df[self.date_column]
        if not pd.api.types.is_datetime64_any_dtype(date_series):
            raise ModelContractError(
                f"Datos de {context} inválidos: la columna '{self.date_column}' "
                f"debe tener tipo datetime."
            )
        if bool(date_series.isna().any()):
            raise ModelContractError(
                f"Datos de {context} inválidos: la columna '{self.date_column}' "
                f"contiene valores nulos."
            )

    @abstractmethod
    def fit(self: TForecastModel, train_data: pd.DataFrame) -> TForecastModel:
        """Entrena el modelo sobre el conjunto de entrenamiento.

        Args:
            train_data: DataFrame cronológico con ``date_column`` y
                ``target_column`` (y opcionalmente variables exógenas).

        Returns:
            La propia instancia entrenada (``self``) con ``is_fitted == True``.
        """

    @abstractmethod
    def predict(self, data: pd.DataFrame) -> pd.Series:
        """Genera predicciones de demanda alineadas con ``data``.

        Args:
            data: DataFrame de validación o inferencia con ``date_column``
                (y opcionalmente variables exógenas). No debe depender de
                ``target_column``.

        Returns:
            ``pd.Series`` de tipo ``float64`` con nombre ``PREDICTION_COLUMN``,
            mismo índice que ``data`` y sin valores nulos ni infinitos.
        """

    def __repr__(self) -> str:
        """Representación textual concisa para trazabilidad y depuración."""
        return (
            f"{self.__class__.__name__}("
            f"name={self.name!r}, "
            f"random_state={self.random_state}, "
            f"fitted={self._is_fitted})"
        )

"""Módulo de preprocesado de demanda eléctrica (US #2 / Tasks #27 y #28).

Incluye el filtrado a la serie temporal de demanda real (``Hora`` y ``Real``),
la detección automática de valores inexistentes (``NaN`` o celdas vacías) y su
tratamiento controlado.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd

DATE_COLUMN: str = "Hora"
TARGET_COLUMN: str = "Real"
REQUIRED_COLUMNS: tuple[str, str] = (DATE_COLUMN, TARGET_COLUMN)
PREPROCESSED_ATTR: str = "preprocessed"


class PreprocessingError(ValueError):
    """Error lanzado cuando el dataset o la configuración de preprocesado falla."""


@dataclass(frozen=True)
class MissingDataReport:
    """Resumen de valores inexistentes detectados en ``Hora`` y ``Real``."""

    total_rows: int
    missing_date_count: int
    missing_real_count: int
    total_missing_cells: int
    rows_with_missing: int

    @property
    def has_missing(self) -> bool:
        """Indica si existe al menos una celda vacía o ``NaN``."""
        return self.total_missing_cells > 0


def _validate_input_dataframe(df: pd.DataFrame) -> None:
    """Comprueba que ``df`` es un DataFrame no vacío con ``Hora`` y ``Real``."""
    if not isinstance(df, pd.DataFrame):
        raise PreprocessingError(
            "Datos inválidos: se esperaba un pandas.DataFrame."
        )
    if df.empty:
        raise PreprocessingError(
            "Datos inválidos: el DataFrame está vacío y no puede preprocesarse."
        )

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        cols_str = ", ".join(f"'{col}'" for col in missing_columns)
        raise PreprocessingError(
            f"Datos inválidos: faltan columnas obligatorias ({cols_str})."
        )


def _is_missing_series(series: pd.Series) -> pd.Series:
    """Devuelve una máscara booleana de celdas ``NaN``/``NaT`` o vacías."""
    missing_mask = series.isna()
    if pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series):
        empty_str_mask = series.map(
            lambda value: isinstance(value, str) and value.strip() == ""
        )
        missing_mask = missing_mask | empty_str_mask
    return missing_mask


def filter_real_demand(df: pd.DataFrame) -> pd.DataFrame:
    """Filtra el DataFrame para conservar únicamente ``Hora`` y ``Real``.

    Descarta columnas auxiliares como ``Programada`` y ``Prevista``, y asegura
    que celdas vacías o valores no convertibles queden marcados como ``NaT`` /
    ``NaN`` para su detección posterior.

    Args:
        df: DataFrame procedente de ``src.data.loader``.

    Returns:
        Copia del DataFrame con únicamente las columnas ``Hora`` y ``Real``.

    Raises:
        PreprocessingError: Si ``df`` está vacío o carece de ``Hora``/``Real``.
    """
    _validate_input_dataframe(df)

    filtered = df.loc[:, list(REQUIRED_COLUMNS)].copy()

    if not pd.api.types.is_datetime64_any_dtype(filtered[DATE_COLUMN]):
        cleaned_dates = filtered[DATE_COLUMN].map(
            lambda value: pd.NA
            if isinstance(value, str) and value.strip() == ""
            else value
        )
        filtered[DATE_COLUMN] = pd.to_datetime(cleaned_dates, errors="coerce")

    if not pd.api.types.is_numeric_dtype(filtered[TARGET_COLUMN]):
        cleaned_target = filtered[TARGET_COLUMN].map(
            lambda value: pd.NA
            if isinstance(value, str) and value.strip() == ""
            else value
        )
        filtered[TARGET_COLUMN] = pd.to_numeric(cleaned_target, errors="coerce")

    filtered.attrs[PREPROCESSED_ATTR] = False
    return filtered


def detect_missing_values(
    df: pd.DataFrame,
    *,
    notify: bool = True,
    output_fn: Callable[[str], None] = print,
) -> MissingDataReport:
    """Detecta automáticamente celdas vacías o ``NaN`` y alerta al usuario.

    Args:
        df: DataFrame filtrado con las columnas ``Hora`` y ``Real``.
        notify: Si es ``True``, muestra por consola la alerta o confirmación.
        output_fn: Función de salida de texto (por defecto ``print``).

    Returns:
        Objeto ``MissingDataReport`` con el recuento de nulos y filas afectadas.

    Raises:
        PreprocessingError: Si ``df`` no es válido o le faltan columnas.
    """
    _validate_input_dataframe(df)

    missing_date_mask = _is_missing_series(df[DATE_COLUMN])
    missing_real_mask = _is_missing_series(df[TARGET_COLUMN])
    rows_with_missing_mask = missing_date_mask | missing_real_mask

    missing_date_count = int(missing_date_mask.sum())
    missing_real_count = int(missing_real_mask.sum())
    report = MissingDataReport(
        total_rows=len(df),
        missing_date_count=missing_date_count,
        missing_real_count=missing_real_count,
        total_missing_cells=missing_date_count + missing_real_count,
        rows_with_missing=int(rows_with_missing_mask.sum()),
    )

    if notify:
        if report.has_missing:
            output_fn(
                f"[ALERTA] Se han detectado {report.total_missing_cells} "
                f"valores inexistentes (NaN o celdas vacías) en "
                f"{report.rows_with_missing} de {report.total_rows} filas "
                f"('{DATE_COLUMN}': {report.missing_date_count}, "
                f"'{TARGET_COLUMN}': {report.missing_real_count})."
            )
        else:
            output_fn(
                f"[OK] No se han detectado valores inexistentes (NaN o celdas "
                f"vacías) en las {report.total_rows} filas."
            )

    return report


def filter_and_detect_missing(
    df: pd.DataFrame,
    *,
    notify: bool = True,
    output_fn: Callable[[str], None] = print,
) -> tuple[pd.DataFrame, MissingDataReport]:
    """Ejecuta el filtrado de demanda real y la detección de nulos en un paso.

    Args:
        df: DataFrame original cargado desde CSV.
        notify: Si es ``True``, emite la alerta por consola.
        output_fn: Función de salida de texto (por defecto ``print``).

    Returns:
        Tupla ``(df_filtrado, informe_nulos)``.
    """
    filtered = filter_real_demand(df)
    report = detect_missing_values(filtered, notify=notify, output_fn=output_fn)
    return filtered, report

"""Módulo de separación temporal entrenamiento/test (US #2 / Task #29).

Garantiza que la partición en ventanas temporales ordenadas (nunca aleatorias)
solo pueda ejecutarse tras el preprocesado y permite configurar sus tamaños por
consola —tanto en número de filas como en duración temporal (``min``, ``h``,
``d``, ``w``, ``M``, ``Y``)— con validación estricta de datos disponibles.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import re

import pandas as pd

from src.data.preprocessing import (
    DATE_COLUMN,
    PREPROCESSED_ATTR,
    REQUIRED_COLUMNS,
    TARGET_COLUMN,
)

WindowSpec = int | str

_DURATION_PATTERN = re.compile(r"^(\d+)\s*(min|h|d|w|m|y)$", re.IGNORECASE)
_DURATION_OFFSET_KWARGS: dict[str, str] = {
    "min": "minutes",
    "h": "hours",
    "d": "days",
    "w": "weeks",
    "m": "months",
    "y": "years",
}


class TemporalSplitError(ValueError):
    """Error lanzado cuando la separación temporal no puede realizarse."""


@dataclass(frozen=True)
class TemporalSplitResult:
    """Resultado de una separación temporal ordenada en entrenamiento y test."""

    train_df: pd.DataFrame
    test_df: pd.DataFrame
    train_size: int
    test_size: int
    train_start: pd.Timestamp
    train_end: pd.Timestamp
    test_start: pd.Timestamp
    test_end: pd.Timestamp


def validate_preprocessed_dataframe(
    df: pd.DataFrame,
    *,
    require_preprocessed_flag: bool = True,
) -> pd.DataFrame:
    """Verifica que el DataFrame ha sido preprocesado antes de dividirlo.

    Args:
        df: DataFrame resultante del preprocesado en ``src.data.preprocessing``.
        require_preprocessed_flag: Si es ``True``, exige el atributo interno de
            preprocesado completado.

    Returns:
        Copia del DataFrame ordenada cronológicamente por ``Hora``.

    Raises:
        TemporalSplitError: Si el dataset no fue preprocesado, está vacío, le
            faltan columnas o aún contiene valores nulos.
    """
    if not isinstance(df, pd.DataFrame):
        raise TemporalSplitError(
            "Separación cancelada: se esperaba un pandas.DataFrame."
        )
    if df.empty:
        raise TemporalSplitError(
            "Separación cancelada: el DataFrame está vacío."
        )
    if require_preprocessed_flag and not bool(
        df.attrs.get(PREPROCESSED_ATTR, False)
    ):
        raise TemporalSplitError(
            "Separación cancelada: debes ejecutar y completar el preprocesado "
            "antes de realizar la separación temporal."
        )

    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_columns:
        cols_str = ", ".join(f"'{col}'" for col in missing_columns)
        raise TemporalSplitError(
            f"Separación cancelada: faltan columnas obligatorias ({cols_str})."
        )

    if not pd.api.types.is_datetime64_any_dtype(df[DATE_COLUMN]):
        raise TemporalSplitError(
            f"Separación cancelada: la columna '{DATE_COLUMN}' debe tener "
            "tipo datetime."
        )
    if not pd.api.types.is_numeric_dtype(df[TARGET_COLUMN]):
        raise TemporalSplitError(
            f"Separación cancelada: la columna '{TARGET_COLUMN}' debe ser "
            "numérica."
        )

    if bool(df[list(REQUIRED_COLUMNS)].isna().any().any()):
        raise TemporalSplitError(
            "Separación cancelada: el dataset aún contiene valores nulos. "
            "Completa primero el tratamiento de nulos."
        )

    ordered = df.sort_values(by=DATE_COLUMN).reset_index(drop=True)
    ordered.attrs[PREPROCESSED_ATTR] = bool(
        df.attrs.get(PREPROCESSED_ATTR, False)
    )
    return ordered


def parse_window_spec(
    raw_value: WindowSpec,
    label: str,
) -> tuple[str, int | pd.DateOffset]:
    """Interpreta una especificación de ventana en filas o duración temporal.

    Formatos aceptados:
        - Entero positivo o cadena numérica: número de filas (p. ej. ``1000``).
        - Duración temporal: entero positivo seguido de ``min``, ``h``, ``d``,
          ``w``, ``M``/``m`` (meses) o ``Y``/``y`` (años), p. ej. ``12M``,
          ``30d``, ``24h``, ``1Y``.

    Args:
        raw_value: Tamaño de ventana recibido por parámetro o consola.
        label: Etiqueta descriptiva del conjunto (``entrenamiento`` o ``test``).

    Returns:
        Tupla ``("rows", n_filas)`` o ``("duration", pd.DateOffset)``.

    Raises:
        TemporalSplitError: Si el formato es inválido o el valor no es positivo.
    """
    if isinstance(raw_value, bool):
        raise TemporalSplitError(
            f"Separación cancelada: el tamaño de {label} no puede ser booleano."
        )

    if isinstance(raw_value, int):
        if raw_value <= 0:
            raise TemporalSplitError(
                f"Separación cancelada: el tamaño de {label} debe ser mayor "
                "que 0."
            )
        return "rows", raw_value

    if isinstance(raw_value, str):
        text = raw_value.strip()
        if not text:
            raise TemporalSplitError(
                f"Separación cancelada: el tamaño de {label} no puede estar "
                "vacío."
            )

        if text.lstrip("+-").isdigit():
            parsed_int = int(text)
            if parsed_int <= 0:
                raise TemporalSplitError(
                    f"Separación cancelada: el tamaño de {label} debe ser "
                    "mayor que 0."
                )
            return "rows", parsed_int

        match = _DURATION_PATTERN.match(text)
        if match:
            amount = int(match.group(1))
            unit = match.group(2).lower()
            if amount <= 0:
                raise TemporalSplitError(
                    f"Separación cancelada: la duración de {label} debe ser "
                    "mayor que 0."
                )
            offset_kwarg = _DURATION_OFFSET_KWARGS[unit]
            return "duration", pd.DateOffset(**{offset_kwarg: amount})

    raise TemporalSplitError(
        f"Separación cancelada: formato inválido para {label} ('{raw_value}'). "
        "Usa un entero positivo (filas, p. ej. 1000) o una duración temporal "
        "(p. ej. 30min, 24h, 30d, 2w, 12M, 1Y)."
    )


def _infer_sampling_step(date_series: pd.Series) -> pd.Timedelta:
    """Estima el paso temporal típico de la serie para validar límites."""
    diffs = date_series.diff().dropna()
    positive_diffs = diffs[diffs > pd.Timedelta(0)]
    if positive_diffs.empty:
        return pd.Timedelta(0)
    return pd.Timedelta(positive_diffs.median())


def _split_by_rows(
    ordered: pd.DataFrame,
    train_rows: int,
    test_rows: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide ``ordered`` en dos ventanas contiguas por número de filas."""
    total_required = train_rows + test_rows
    available_rows = len(ordered)
    if total_required > available_rows:
        raise TemporalSplitError(
            "Separación cancelada por datos insuficientes: se solicitaron "
            f"{train_rows} filas de entrenamiento y {test_rows} de test "
            f"({total_required} en total), pero el dataset preprocesado solo "
            f"dispone de {available_rows} filas."
        )

    train_df = ordered.iloc[:train_rows].copy().reset_index(drop=True)
    test_df = (
        ordered.iloc[train_rows : train_rows + test_rows]
        .copy()
        .reset_index(drop=True)
    )
    return train_df, test_df


def _split_by_duration(
    ordered: pd.DataFrame,
    train_offset: pd.DateOffset,
    test_offset: pd.DateOffset,
    train_label: WindowSpec,
    test_label: WindowSpec,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Divide ``ordered`` en ventanas temporales contiguas usando ``Hora``."""
    dates = ordered[DATE_COLUMN]
    start_ts = pd.Timestamp(dates.iloc[0])
    end_ts = pd.Timestamp(dates.iloc[-1])
    step = _infer_sampling_step(dates)

    train_cutoff = start_ts + train_offset
    test_cutoff = train_cutoff + test_offset
    effective_end = end_ts + step

    if effective_end < test_cutoff:
        raise TemporalSplitError(
            "Separación cancelada por datos insuficientes: las ventanas "
            f"solicitadas ({train_label} entrenamiento + {test_label} test) "
            f"requieren cobertura hasta {test_cutoff}, pero el dataset "
            f"preprocesado solo cubre de {start_ts} a {end_ts}."
        )

    train_mask = (dates >= start_ts) & (dates < train_cutoff)
    test_mask = (dates >= train_cutoff) & (dates < test_cutoff)

    train_df = ordered.loc[train_mask].copy().reset_index(drop=True)
    test_df = ordered.loc[test_mask].copy().reset_index(drop=True)

    if train_df.empty or test_df.empty:
        raise TemporalSplitError(
            "Separación cancelada por datos insuficientes: alguna de las "
            "ventanas temporales solicitadas quedó sin registros "
            f"(entrenamiento: {len(train_df)}, test: {len(test_df)})."
        )

    return train_df, test_df


def temporal_train_test_split(
    df: pd.DataFrame,
    train_size: WindowSpec,
    test_size: WindowSpec,
    *,
    require_preprocessed_flag: bool = True,
) -> TemporalSplitResult:
    """Divide el dataset preprocesado en ventanas temporales ordenadas.

    Nunca realiza particiones aleatorias. Soporta ventanas especificadas tanto
    en número de filas (``int`` o cadena entera) como en duración temporal
    (``min``, ``h``, ``d``, ``w``, ``M``/``m``, ``Y``/``y``).

    Args:
        df: DataFrame preprocesado con ``Hora`` y ``Real`` sin nulos.
        train_size: Tamaño de la ventana de entrenamiento (filas o duración).
        test_size: Tamaño de la ventana de test (filas o duración).
        require_preprocessed_flag: Si es ``True``, exige que el DataFrame haya
            pasado previamente por ``src.data.preprocessing``.

    Returns:
        Objeto ``TemporalSplitResult`` con ``train_df``, ``test_df`` y sus
        tamaños y rangos temporales.

    Raises:
        TemporalSplitError: Si el dataset no está preprocesado, las ventanas
            son inválidas o incompatibles, o no hay suficientes datos.
    """
    ordered = validate_preprocessed_dataframe(
        df,
        require_preprocessed_flag=require_preprocessed_flag,
    )

    train_mode, train_parsed = parse_window_spec(train_size, "entrenamiento")
    test_mode, test_parsed = parse_window_spec(test_size, "test")

    if train_mode != test_mode:
        raise TemporalSplitError(
            "Separación cancelada: ambas ventanas deben expresarse en el "
            "mismo formato (ambas en número de filas o ambas en duración "
            "temporal, p. ej. '12M' y '1M')."
        )

    if train_mode == "rows":
        assert isinstance(train_parsed, int) and isinstance(test_parsed, int)
        train_df, test_df = _split_by_rows(ordered, train_parsed, test_parsed)
    else:
        assert isinstance(train_parsed, pd.DateOffset)
        assert isinstance(test_parsed, pd.DateOffset)
        train_df, test_df = _split_by_duration(
            ordered,
            train_parsed,
            test_parsed,
            train_label=train_size,
            test_label=test_size,
        )

    train_df.attrs[PREPROCESSED_ATTR] = True
    test_df.attrs[PREPROCESSED_ATTR] = True

    return TemporalSplitResult(
        train_df=train_df,
        test_df=test_df,
        train_size=len(train_df),
        test_size=len(test_df),
        train_start=pd.Timestamp(train_df[DATE_COLUMN].iloc[0]),
        train_end=pd.Timestamp(train_df[DATE_COLUMN].iloc[-1]),
        test_start=pd.Timestamp(test_df[DATE_COLUMN].iloc[0]),
        test_end=pd.Timestamp(test_df[DATE_COLUMN].iloc[-1]),
    )


def run_temporal_split_console(
    df: pd.DataFrame,
    *,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
    require_preprocessed_flag: bool = True,
) -> TemporalSplitResult:
    """Solicita tamaños por consola y ejecuta la separación temporal ordenada.

    Solo se permite tras completar el preprocesado. Acepta tamaños en número de
    filas (p. ej. ``1000``) o en duración temporal (p. ej. ``12M``, ``30d``,
    ``24h``, ``1Y``). Si no hay suficientes datos o la entrada es inválida,
    muestra un error explicativo y cancela lanzando ``TemporalSplitError``.

    Args:
        df: DataFrame preprocesado procedente de ``src.data.preprocessing``.
        input_fn: Función de lectura por consola (por defecto ``input``).
        output_fn: Función de escritura por consola (por defecto ``print``).
        require_preprocessed_flag: Si es ``True``, exige marca de preprocesado.

    Returns:
        Objeto ``TemporalSplitResult`` con ambos conjuntos ordenados.

    Raises:
        TemporalSplitError: Si no está preprocesado, la entrada es inválida o
            no hay suficientes registros/cobertura temporal.
    """
    try:
        ordered = validate_preprocessed_dataframe(
            df,
            require_preprocessed_flag=require_preprocessed_flag,
        )
    except TemporalSplitError as exc:
        output_fn(f"[ERROR] {exc}")
        raise

    first_ts = ordered[DATE_COLUMN].iloc[0]
    last_ts = ordered[DATE_COLUMN].iloc[-1]
    output_fn(
        "\n=== Separación temporal entrenamiento / test ===\n"
        f"Registros preprocesados disponibles: {len(ordered)} "
        f"({first_ts} -> {last_ts})\n"
        "Formatos aceptados: filas (p. ej. 1000) o duración temporal "
        "(p. ej. 30min, 24h, 30d, 2w, 12M, 1Y)."
    )

    raw_train = input_fn(
        "Introduce el tamaño de la ventana de entrenamiento: "
    )
    raw_test = input_fn(
        "Introduce el tamaño de la ventana de test: "
    )

    try:
        result = temporal_train_test_split(
            ordered,
            train_size=raw_train,
            test_size=raw_test,
            require_preprocessed_flag=require_preprocessed_flag,
        )
    except TemporalSplitError as exc:
        output_fn(f"[ERROR] {exc}")
        raise

    output_fn(
        "[ÉXITO] Separación temporal completada correctamente "
        "(ventanas temporales ordenadas):\n"
        f"  - Entrenamiento: {result.train_size} filas "
        f"({result.train_start} -> {result.train_end})\n"
        f"  - Test: {result.test_size} filas "
        f"({result.test_start} -> {result.test_end})"
    )
    return result

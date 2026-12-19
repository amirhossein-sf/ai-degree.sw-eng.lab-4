"""Módulo de preprocesado de demanda eléctrica (US #2 / Tasks #27 y #28).

Incluye el filtrado a la serie temporal de demanda real (``Hora`` y ``Real``),
la detección automática de valores inexistentes (``NaN`` o celdas vacías) y su
tratamiento controlado.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import math

import pandas as pd

DATE_COLUMN: str = "Hora"
TARGET_COLUMN: str = "Real"
REQUIRED_COLUMNS: tuple[str, str] = (DATE_COLUMN, TARGET_COLUMN)
PREPROCESSED_ATTR: str = "preprocessed"

STRATEGY_DROP: str = "drop"
STRATEGY_MEAN: str = "mean"
STRATEGY_ROLLING_MEDIAN: str = "rolling_median"
STRATEGY_CONSTANT: str = "constant"
VALID_STRATEGIES: tuple[str, ...] = (
    STRATEGY_DROP,
    STRATEGY_MEAN,
    STRATEGY_ROLLING_MEDIAN,
    STRATEGY_CONSTANT,
)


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


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str,
    *,
    window_size: int | None = None,
    constant_value: float | None = None,
    causal: bool = False,
) -> pd.DataFrame:
    """Aplica la estrategia elegida para tratar valores inexistentes.

    Args:
        df: DataFrame filtrado (o bruto, se filtra a ``Hora`` y ``Real``).
        strategy: Estrategia a aplicar: ``"drop"``, ``"mean"``,
            ``"rolling_median"`` o ``"constant"``.
        window_size: Tamaño entero de la ventana temporal (>= 1), obligatorio
            para ``"rolling_median"``.
        causal: Si se activa, media y mediana usan solo registros anteriores.
        constant_value: Valor numérico finito de relleno, obligatorio para
            ``"constant"``.

    Returns:
        DataFrame preprocesado con únicamente ``Hora`` y ``Real``, ordenado
        cronológicamente, sin nulos y marcado como preprocesado.

    Raises:
        PreprocessingError: Si la estrategia o parámetros son inválidos o el
            tratamiento no logra dejar un dataset válido sin nulos.
    """
    if strategy not in VALID_STRATEGIES:
        allowed = ", ".join(VALID_STRATEGIES)
        raise PreprocessingError(
            f"Estrategia no válida '{strategy}'. Opciones permitidas: {allowed}."
        )

    result = filter_real_demand(df)

    if strategy == STRATEGY_DROP:
        result = result.dropna(subset=list(REQUIRED_COLUMNS))
        if result.empty:
            raise PreprocessingError(
                "No quedan filas válidas tras eliminar los registros con nulos."
            )
    else:
        # Las fechas nulas no pueden imputarse con métricas de demanda.
        result = result.dropna(subset=[DATE_COLUMN])
        if result.empty:
            raise PreprocessingError(
                "No quedan filas con fecha válida en 'Hora' tras filtrar nulos."
            )
        result = result.sort_values(by=DATE_COLUMN).reset_index(drop=True)

        if strategy == STRATEGY_MEAN:
            if result[TARGET_COLUMN].dropna().empty:
                raise PreprocessingError(
                    "No se puede calcular la media: todos los valores de "
                    f"'{TARGET_COLUMN}' son nulos."
                )
            values = result[TARGET_COLUMN].astype(float)
            mean_val = values.expanding().mean() if causal else float(values.mean())
            result[TARGET_COLUMN] = values.fillna(mean_val)
            if result[TARGET_COLUMN].isna().any():
                raise PreprocessingError("Falta historial para la media. Elige eliminar o usar una constante.")

        elif strategy == STRATEGY_ROLLING_MEDIAN:
            if (
                window_size is None
                or isinstance(window_size, bool)
                or not isinstance(window_size, int)
                or window_size < 1
            ):
                raise PreprocessingError(
                    "El tamaño de la ventana temporal debe ser un entero >= 1."
                )
            if result[TARGET_COLUMN].dropna().empty:
                raise PreprocessingError(
                    "No se puede calcular la mediana de ventana: todos los "
                    f"valores de '{TARGET_COLUMN}' son nulos."
                )
            values = result[TARGET_COLUMN].astype(float)
            history = values.shift(1) if causal else values
            rolling_median = (
                history.rolling(window=window_size, min_periods=1, center=not causal)
                .median()
            )
            result[TARGET_COLUMN] = values.fillna(rolling_median)
            if bool(result[TARGET_COLUMN].isna().any()):
                raise PreprocessingError(
                    f"La ventana temporal de tamaño {window_size} no cubre "
                    "todos los huecos consecutivos de nulos. Aumenta el "
                    "tamaño de ventana o elige otra estrategia."
                )

        elif strategy == STRATEGY_CONSTANT:
            if (
                constant_value is None
                or isinstance(constant_value, bool)
                or not isinstance(constant_value, (int, float))
                or not math.isfinite(float(constant_value))
            ):
                raise PreprocessingError(
                    "El valor constante de relleno debe ser un número finito."
                )
            result[TARGET_COLUMN] = result[TARGET_COLUMN].fillna(
                float(constant_value)
            )

    result = result.sort_values(by=DATE_COLUMN).reset_index(drop=True)
    result.attrs[PREPROCESSED_ATTR] = True
    return result


def _ask_confirmation(
    prompt: str,
    *,
    input_fn: Callable[[str], str],
    output_fn: Callable[[str], None],
) -> bool:
    """Solicita confirmación explícita (s/n) por consola."""
    while True:
        answer = input_fn(prompt).strip().lower()
        if answer in {"s", "si", "sí"}:
            return True
        if answer in {"n", "no"}:
            return False
        output_fn("[ERROR] Respuesta no válida. Introduce 's' (sí) o 'n' (no).")


def run_missing_values_menu(
    df: pd.DataFrame,
    *,
    input_fn: Callable[[str], str] = input,
    output_fn: Callable[[str], None] = print,
) -> pd.DataFrame:
    """Ejecuta el flujo de filtrado, alerta y menú por consola para nulos.

    Muestra las opciones de tratamiento de nulos, solicita confirmación antes
    de aplicar la operación, informa del éxito y captura errores permitiendo
    modificar la opción y reintentar.

    Args:
        df: DataFrame cargado desde CSV.
        input_fn: Función de lectura por consola (por defecto ``input``).
        output_fn: Función de escritura por consola (por defecto ``print``).

    Returns:
        DataFrame preprocesado (solo ``Hora`` y ``Real``, ordenado y sin nulos).
    """
    filtered_df, report = filter_and_detect_missing(
        df,
        notify=True,
        output_fn=output_fn,
    )

    if not report.has_missing:
        clean_df = filtered_df.sort_values(by=DATE_COLUMN).reset_index(drop=True)
        clean_df.attrs[PREPROCESSED_ATTR] = True
        output_fn(
            "[ÉXITO] Preprocesado completado: el dataset filtrado no contiene "
            f"valores nulos ({len(clean_df)} filas listas para separación)."
        )
        return clean_df

    while True:
        output_fn(
            "\n=== Menú de tratamiento de valores inexistentes ===\n"
            "1. Eliminar filas con valores nulos\n"
            "2. Rellenar con la media histórica de 'Real'\n"
            "3. Rellenar con la mediana de una ventana anterior\n"
            "4. Rellenar con un valor constante"
        )
        choice = input_fn("Selecciona una opción (1-4): ").strip()

        strategy: str
        window_size: int | None = None
        constant_value: float | None = None
        summary: str

        if choice == "1":
            strategy = STRATEGY_DROP
            summary = "eliminar todas las filas con valores nulos"
        elif choice == "2":
            strategy = STRATEGY_MEAN
            summary = f"rellenar nulos de '{TARGET_COLUMN}' con la media"
        elif choice == "3":
            strategy = STRATEGY_ROLLING_MEDIAN
            raw_window = input_fn(
                "Introduce el tamaño de la ventana temporal "
                "(número de registros, entero >= 1): "
            ).strip()
            try:
                window_size = int(raw_window)
            except ValueError:
                output_fn(
                    "[ERROR] Tamaño de ventana inválido: debe ser un número "
                    "entero. Puedes modificar la opción y reintentar."
                )
                continue
            summary = (
                f"rellenar nulos de '{TARGET_COLUMN}' con la mediana móvil "
                f"(ventana={window_size})"
            )
        elif choice == "4":
            strategy = STRATEGY_CONSTANT
            raw_constant = input_fn(
                f"Introduce el valor numérico constante para '{TARGET_COLUMN}': "
            ).strip().replace(",", ".")
            try:
                constant_value = float(raw_constant)
            except ValueError:
                output_fn(
                    "[ERROR] Valor constante inválido: debe ser un número. "
                    "Puedes modificar la opción y reintentar."
                )
                continue
            summary = (
                f"rellenar nulos de '{TARGET_COLUMN}' con el valor constante "
                f"{constant_value}"
            )
        else:
            output_fn(
                "[ERROR] Opción no válida. Selecciona un número entre 1 y 4 "
                "para reintentar."
            )
            continue

        confirmed = _ask_confirmation(
            f"Vas a {summary}. ¿Confirmar y aplicar? (s/n): ",
            input_fn=input_fn,
            output_fn=output_fn,
        )
        if not confirmed:
            output_fn(
                "[INFO] Operación cancelada. Puedes elegir otra opción y "
                "reintentar."
            )
            continue

        try:
            processed_df = handle_missing_values(
                filtered_df,
                strategy=strategy,
                window_size=window_size,
                constant_value=constant_value,
                causal=True,
            )
        except PreprocessingError as exc:
            output_fn(
                f"[ERROR] No se pudo aplicar el tratamiento: {exc} "
                "Puedes modificar la opción y reintentar."
            )
            continue

        output_fn(
            f"[ÉXITO] Tratamiento aplicado correctamente ({summary}). "
            f"Filas finales: {len(processed_df)} | Valores nulos restantes: 0."
        )
        return processed_df

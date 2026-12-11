"""Módulo de carga, detección de formato y validación de archivos CSV."""

import csv
from pathlib import Path
from typing import Tuple

import pandas as pd

EXPECTED_DATE_COLUMN = "Hora"
NUMERIC_COLUMNS = ("Real", "Prevista", "Programada")


class CSVLoadError(Exception):
    """Excepción lanzada cuando un archivo CSV es inválido o está corrupto."""


def detect_csv_dialect(file_path: Path) -> Tuple[str, str]:
    """Detecta el separador de columnas y el carácter de comillas del CSV.

    Args:
        file_path: Ruta al archivo CSV.

    Returns:
        Tupla con (delimitador, caracter_comillas).

    Raises:
        CSVLoadError: Si el archivo está vacío o no se puede leer.
    """
    try:
        with file_path.open("r", encoding="utf-8") as file:
            sample = file.read(4096)
    except UnicodeDecodeError as exc:
        raise CSVLoadError("Archivo corrupto: codificación no válida.") from exc
    except OSError as exc:
        raise CSVLoadError(f"No se pudo abrir el archivo: {exc}") from exc

    if not sample.strip():
        raise CSVLoadError("Archivo corrupto: el archivo CSV está vacío.")

    sniffer = csv.Sniffer()
    try:
        dialect = sniffer.sniff(sample, delimiters=",;\t|")
        delimiter = dialect.delimiter
        quotechar = dialect.quotechar
    except csv.Error:
        delimiter = ","
        quotechar = '"'

    return delimiter, quotechar


def validate_and_convert_types(df: pd.DataFrame) -> pd.DataFrame:
    """Valida el encabezado y convierte columnas de fecha y valores numéricos.

    Args:
        df: DataFrame recién cargado desde el CSV.

    Returns:
        DataFrame con tipos convertidos (datetime y numéricos) y ordenado por fecha.

    Raises:
        CSVLoadError: Si faltan columnas obligatorias o los tipos no son válidos.
    """
    if df.empty:
        raise CSVLoadError("Archivo corrupto: el CSV no contiene filas de datos.")

    if EXPECTED_DATE_COLUMN not in df.columns:
        raise CSVLoadError(
            f"Formato de archivo inválido: falta la columna '{EXPECTED_DATE_COLUMN}'."
        )

    if "Real" not in df.columns:
        raise CSVLoadError(
            "Formato de archivo inválido: falta la columna obligatoria 'Real'."
        )

    df_converted = df.copy()

    # Conversión de la columna de fecha/hora
    df_converted[EXPECTED_DATE_COLUMN] = pd.to_datetime(
        df_converted[EXPECTED_DATE_COLUMN],
        errors="coerce",
    )
    invalid_dates = int(df_converted[EXPECTED_DATE_COLUMN].isna().sum())
    if invalid_dates == len(df_converted):
        raise CSVLoadError(
            "Formato de archivo inválido: no se pudieron convertir las fechas."
        )

    # Conversión de columnas numéricas presentes en el CSV
    for col in NUMERIC_COLUMNS:
        if col in df_converted.columns:
            df_converted[col] = pd.to_numeric(
                df_converted[col],
                errors="coerce",
            )
            # Usar float32 ahorra memoria con datasets grandes (>100k filas)
            df_converted[col] = df_converted[col].astype("float32")

    df_converted = df_converted.sort_values(by=EXPECTED_DATE_COLUMN).reset_index(
        drop=True
    )
    return df_converted


def load_demand_csv(file_path: str | Path) -> pd.DataFrame:
    """Carga un archivo CSV de demanda eléctrica, detecta su formato y valida tipos.

    Args:
        file_path: Ruta al archivo CSV.

    Returns:
        DataFrame validado y con tipos convertidos.

    Raises:
        CSVLoadError: Si el archivo no existe, no es .csv o está corrupto.
    """
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise CSVLoadError(f"Formato de archivo inválido: no existe '{path}'.")

    if path.suffix.lower() != ".csv":
        raise CSVLoadError(
            "Formato de archivo inválido: el archivo debe tener extensión .csv."
        )

    delimiter, quotechar = detect_csv_dialect(path)

    try:
        df = pd.read_csv(
            path,
            sep=delimiter,
            quotechar=quotechar,
            header=0,
            low_memory=False,
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
        raise CSVLoadError("Archivo corrupto: error al interpretar el CSV.") from exc

    return validate_and_convert_types(df)


def preview_dataframe(df: pd.DataFrame, n_rows: int = 5) -> str:
    """Devuelve una representación en texto de las primeras filas del DataFrame.

    Args:
        df: DataFrame cargado.
        n_rows: Número de filas a previsualizar.

    Returns:
        Cadena formateada con las primeras filas.
    """
    return df.head(n_rows).to_string(index=False)
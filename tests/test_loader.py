"""Pruebas unitarias para el módulo src.data.loader."""

from pathlib import Path

import pandas as pd
import pytest

from src.data.loader import CSVLoadError, load_demand_csv, preview_dataframe


def test_load_valid_csv(tmp_path: Path) -> None:
    """Comprueba la carga, conversión de tipos y previsualización de un CSV válido."""
    csv_file = tmp_path / "demanda_ok.csv"
    csv_file.write_text(
        "Hora,Real,Prevista,Programada\n"
        "2025-01-01 00:00,24620,25052,24805\n"
        "2025-01-01 00:05,24701,24943,24805\n",
        encoding="utf-8",
    )

    df = load_demand_csv(csv_file)

    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["Hora"])
    assert pd.api.types.is_numeric_dtype(df["Real"])
    assert "24620" in preview_dataframe(df, n_rows=2)


def test_load_invalid_extension(tmp_path: Path) -> None:
    """Verifica que rechaza archivos que no sean .csv."""
    txt_file = tmp_path / "datos.txt"
    txt_file.write_text("Hora,Real\n2025-01-01 00:00,24620\n", encoding="utf-8")

    with pytest.raises(CSVLoadError, match="Formato de archivo inválido"):
        load_demand_csv(txt_file)


def test_load_empty_csv(tmp_path: Path) -> None:
    """Verifica que detecta un CSV vacío como archivo corrupto."""
    empty_file = tmp_path / "vacio.csv"
    empty_file.write_text("", encoding="utf-8")

    with pytest.raises(CSVLoadError, match="Archivo corrupto"):
        load_demand_csv(empty_file)
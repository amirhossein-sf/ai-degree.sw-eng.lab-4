"""Evaluación de demanda por consola con un único origen de pronóstico."""

import argparse
import sys
from collections.abc import Sequence

from src.data.loader import CSVLoadError, load_demand_csv, preview_dataframe
from src.data.preprocessing import run_missing_values_menu
from src.data.splitter import run_temporal_split_console, temporal_train_test_split
from src.evaluation.metrics import mae, mape, rmse
from src.models import ExponentialSmoothing, LinearRegressor


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="CSV con Hora y Real")
    parser.add_argument("--train", help="Ventana de entrenamiento en filas o duración")
    parser.add_argument("--test", help="Ventana de test en filas o duración")
    args = parser.parse_args(argv)
    if (args.train is None) != (args.test is None):
        parser.error("Indica --train y --test juntos o deja ambas ventanas en blanco.")

    try:
        raw = load_demand_csv(args.csv)
        print(preview_dataframe(raw))
        if raw["Hora"].dropna().duplicated().any():
            raise ValueError("Hay fechas duplicadas en Hora. Revisa el CSV.")
        observed = raw.loc[raw["Real"].notna(), "Hora"]
        clean = run_missing_values_menu(raw, input_fn=input)
        if args.train is None:
            split = run_temporal_split_console(clean, input_fn=input)
        else:
            split = temporal_train_test_split(clean, args.train, args.test)
            print(f"Entrenamiento: {split.train_size} filas ({split.train_start} a {split.train_end})")
            print(f"Test: {split.test_size} filas ({split.test_start} a {split.test_end})")

        test = split.test_df
        mask = test["Hora"].isin(observed)
        actual = test.loc[mask, "Real"].to_numpy()
        if not len(actual):
            raise ValueError("El test no contiene demanda observada para evaluar.")
        print(f"Observaciones evaluables: {len(actual)} de {len(test)}")
        for model in (LinearRegressor(), ExponentialSmoothing()):
            model.fit(split.train_df)
            predicted = model.predict(test[["Hora"]]).loc[mask].to_numpy()
            print(f"{model.name} {model.get_params()}")
            if isinstance(model, ExponentialSmoothing):
                print(f"  MAE de entrenamiento a un paso: {model.train_mae_:.4f}")
            print(f"  Test  MAE={mae(actual, predicted):.4f}  "
                  f"RMSE={rmse(actual, predicted):.4f}  MAPE={mape(actual, predicted):.4f}%")
    except (CSVLoadError, ValueError, OSError, EOFError) as exc:
        print(f"Error: {exc or 'entrada de consola incompleta'}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

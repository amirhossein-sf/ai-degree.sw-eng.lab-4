"""Modelos concretos de previsión (core-a) sobre ``BaseForecastModel`` (plan §5.3).

Periodo estacional ``k × sampling_step`` detectado, ventanas causales, sin
barajar, y ``Prevista``/``Programada`` nunca como predictores.
"""

from __future__ import annotations

import bisect
from collections.abc import Sequence
from typing import Any, cast

import pandas as pd

from src.models.base import BaseForecastModel, ModelContractError


def _positive_int(value: Any, label: str) -> int:
    """Valida un entero positivo (no booleano) y lo devuelve como ``int``."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ModelContractError(f"'{label}' debe ser un entero positivo.")
    return int(value)


def _sorted_history(model: BaseForecastModel, df: pd.DataFrame) -> tuple[pd.DatetimeIndex, Any]:
    """Valida y ordena el histórico de train por la columna temporal."""
    ordered = model.validate_train_data(df).sort_values(model.date_column, kind="stable")
    timestamps = pd.DatetimeIndex(ordered[model.date_column])
    return timestamps, ordered[model.target_column].to_numpy(dtype=float)


def _detect_step(timestamps: pd.DatetimeIndex) -> pd.Timedelta:
    """Paso de muestreo detectado: mediana de las diferencias positivas."""
    diffs = timestamps.to_series().diff().dropna()
    positive = diffs[diffs > pd.Timedelta(0)]
    if positive.empty:
        raise ModelContractError("No se puede derivar el paso de muestreo: se necesitan al menos dos marcas temporales distintas en train.")
    return cast(pd.Timedelta, positive.median())


def _step_index(moment: Any, start: pd.Timestamp, step: pd.Timedelta) -> int:
    """Índice entero de una marca sobre la malla regular (start, step)."""
    return int(round((pd.Timestamp(moment) - start) / step))


def _prior_value(extended: dict[int, float], step_idx: int) -> float:
    """Último valor con paso < step_idx (o el más antiguo si no hay previos)."""
    prior = [extended[s] for s in sorted(extended) if s < step_idx]
    return prior[-1] if prior else extended[min(extended)]


class _HistoryModel(BaseForecastModel):
    """Base causal: ``_value_for`` solo usa valores con marca < t."""

    def fit(self, train_data: pd.DataFrame) -> "_HistoryModel":
        """Almacena el histórico ordenado y marca el modelo como entrenado."""
        self._timestamps, self._values = _sorted_history(self, train_data)
        self._is_fitted = True
        return self

    def _value_for(self, moment: pd.Timestamp, ext_ts: list, ext_vals: list) -> float:
        """Valor predicho para ``moment`` a partir del histórico extendido."""
        raise NotImplementedError

    def predict(self, data: pd.DataFrame) -> pd.Series:
        """Predice en orden cronológico y devuelve la salida alineada con ``data``."""
        self.check_is_fitted()
        self.validate_predict_data(data)
        ext_ts = list(self._timestamps)
        ext_vals = [float(v) for v in self._values]
        by_pos: dict[int, float] = {}
        order = sorted(range(len(data)), key=lambda i: pd.Timestamp(data[self.date_column].iloc[i]))
        for pos in order:
            moment = cast(pd.Timestamp, data[self.date_column].iloc[pos])
            value = float(self._value_for(moment, ext_ts, ext_vals))
            by_pos[pos] = value
            at = bisect.bisect_left(ext_ts, moment)
            if at == len(ext_ts) or ext_ts[at] != moment:
                ext_ts.insert(at, moment)
                ext_vals.insert(at, value)
        return self.format_predictions([by_pos[i] for i in range(len(data))], data.index)


class Naive(_HistoryModel):
    """Modelo naive: predice el último valor observado (causal)."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(params={}, **kwargs)

    def _value_for(self, moment: pd.Timestamp, ext_ts: list, ext_vals: list) -> float:
        prior = [v for ts, v in zip(ext_ts, ext_vals) if ts < moment]
        return prior[-1] if prior else ext_vals[0]


class MovingAverage(_HistoryModel):
    """Media móvil causal de las últimas ``k`` observaciones previas a t."""

    def __init__(self, k: int = 3, **kwargs: Any) -> None:
        self.k = _positive_int(k, "k")
        super().__init__(params={"k": self.k}, **kwargs)

    def _value_for(self, moment: pd.Timestamp, ext_ts: list, ext_vals: list) -> float:
        prior = [v for ts, v in zip(ext_ts, ext_vals) if ts < moment]
        if not prior:
            return ext_vals[0]
        return float(sum(prior[-self.k:]) / len(prior[-self.k:]))


class _StepModel(_HistoryModel):
    """Base con malla regular detectada: índice de paso entero por marca."""

    def fit(self, train_data: pd.DataFrame) -> "_StepModel":
        """Almacena histórico, paso detectado y mapa paso -> valor."""
        self._timestamps, self._values = _sorted_history(self, train_data)
        self._step = _detect_step(self._timestamps)
        self._start = cast(pd.Timestamp, self._timestamps[0])
        self._by_step = {
            _step_index(ts, self._start, self._step): float(v)
            for ts, v in zip(self._timestamps, self._values)
        }
        self._is_fitted = True
        return self

    def _value_for_step(self, step_idx: int, extended: dict[int, float]) -> float:
        """Valor predicho para el paso ``step_idx`` (implementado por subclases)."""
        raise NotImplementedError

    def predict(self, data: pd.DataFrame) -> pd.Series:
        """Predice por pasos cronológicos, extendiendo la malla recursivamente."""
        self.check_is_fitted()
        self.validate_predict_data(data)
        extended = dict(self._by_step)
        by_pos: dict[int, float] = {}
        order = sorted(range(len(data)), key=lambda i: pd.Timestamp(data[self.date_column].iloc[i]))
        for pos in order:
            idx = _step_index(data[self.date_column].iloc[pos], self._start, self._step)
            value = float(self._value_for_step(idx, extended))
            by_pos[pos] = value
            extended.setdefault(idx, value)
        return self.format_predictions([by_pos[i] for i in range(len(data))], data.index)


class SeasonalNaive(_StepModel):
    """Naive estacional: periodo = ``k × sampling_step`` detectado (nunca 288 fijo)."""

    def __init__(self, k: int = 1, **kwargs: Any) -> None:
        self.k = _positive_int(k, "k")
        super().__init__(params={"k": self.k}, **kwargs)
        self.sampling_step_: pd.Timedelta | None = None
        self.period_: pd.Timedelta | None = None
        self.period_steps_: int | None = None

    def fit(self, train_data: pd.DataFrame) -> "SeasonalNaive":
        """Entrena y deriva ``period_ = k × sampling_step`` desde train."""
        super().fit(train_data)
        self.sampling_step_ = self._step
        self.period_steps_ = self.k
        self.period_ = self.k * self._step
        self._params.update({"sampling_step": str(self._step), "period": str(self.period_)})
        return self

    def _value_for_step(self, step_idx: int, extended: dict[int, float]) -> float:
        src = step_idx - self.k
        if src in extended:
            return extended[src]
        return _prior_value(extended, step_idx)


class LinearRegressor(_StepModel):
    """Regresión lineal (scikit-learn) con rasgos paso temporal + retardos."""

    def __init__(self, lags: Sequence[int] = (1, 2, 3), **kwargs: Any) -> None:
        if isinstance(lags, (str, bytes)) or not isinstance(lags, Sequence) or not lags:
            raise ModelContractError("'lags' debe ser una secuencia no vacía de enteros positivos.")
        checked = tuple(_positive_int(lag, "lags") for lag in lags)
        if len(set(checked)) != len(checked):
            raise ModelContractError("'lags' no puede contener retardos duplicados.")
        self.lags: tuple[int, ...] = tuple(sorted(checked))
        super().__init__(params={"lags": self.lags}, **kwargs)
        self._regressor: Any = None

    def fit(self, train_data: pd.DataFrame) -> "LinearRegressor":
        """Ajusta la regresión sobre filas supervisadas (paso + retardos causales).

        Solo queda marcado como entrenado si toda la validación y el ajuste de
        scikit-learn terminan con éxito: un fallo lo deja sin entrenar.
        """
        try:
            super().fit(train_data)
            if len(self._by_step) <= max(self.lags):
                raise ModelContractError(f"Serie demasiado corta para los retardos pedidos: se necesitan más de {max(self.lags)} pasos distintos en train.")
            rows, targets = [], []
            for idx in sorted(self._by_step):
                if all(idx - lag in self._by_step for lag in self.lags):
                    rows.append([idx] + [self._by_step[idx - lag] for lag in self.lags])
                    targets.append(self._by_step[idx])
            if len(rows) < 2:
                raise ModelContractError("No hay suficientes filas supervisadas para ajustar la regresión.")
            from sklearn.linear_model import LinearRegression

            self._regressor = LinearRegression().fit(rows, targets)
        except Exception:
            self._is_fitted = False
            raise
        return self

    def _lag_value(self, step_idx: int, extended: dict[int, float], lag: int) -> float:
        src = step_idx - lag
        return extended[src] if src in extended else _prior_value(extended, src + 1)

    def _value_for_step(self, step_idx: int, extended: dict[int, float]) -> float:
        features = [step_idx] + [self._lag_value(step_idx, extended, lag) for lag in self.lags]
        return float(self._regressor.predict([features])[0])


class ExponentialSmoothing(BaseForecastModel):
    """Suavizado simple con nivel inicial igual al primer consumo observado."""

    def __init__(self, alpha: float = 0.3, **kwargs: Any) -> None:
        if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not 0 < alpha <= 1:
            raise ModelContractError("El peso alpha debe estar en (0, 1].")
        super().__init__(params={"alpha": alpha}, **kwargs)
        self.alpha = alpha

    def fit(self, train_data: pd.DataFrame) -> "ExponentialSmoothing":
        """Ajusta el nivel y calcula el MAE a un paso sin contar la inicialización."""
        import numpy as np
        from statsmodels.tsa.holtwinters import SimpleExpSmoothing

        self._is_fitted = False
        times, values = _sorted_history(self, train_data)
        if len(values) < 2 or times.has_duplicates or not np.isfinite(values).all():
            raise ModelContractError("Se requieren al menos dos consumos finitos con fechas únicas.")
        result = SimpleExpSmoothing(
            values, initialization_method="known", initial_level=values[0]
        ).fit(smoothing_level=self.alpha, optimized=False)
        self.train_mae_ = float(np.mean(np.abs(result.resid[1:])))
        self.level_ = float(result.level[-1])
        self._is_fitted = True
        return self

    def predict(self, data: pd.DataFrame) -> pd.Series:
        """Sin tendencia ni estacionalidad, todo el horizonte comparte el nivel."""
        self.check_is_fitted()
        self.validate_predict_data(data)
        return self.format_predictions([self.level_] * len(data), data.index)

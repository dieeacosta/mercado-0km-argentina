"""
Modelos de forecast y backtesting.

Modelos:
    - seasonal_naive: "el mes que viene = el mismo mes del año pasado" (baseline)
    - sarima: modelo estadístico de series temporales con estacionalidad anual

Regla del proyecto: un modelo solo vale la pena si le gana al baseline
en el backtesting.
"""

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.statespace.sarimax import SARIMAX


# ── Modelos ───────────────────────────────────────────────────
def seasonal_naive(serie: pd.Series, horizon: int = 12) -> pd.Series:
    """Repite los valores de los últimos 12 meses."""
    last_year = serie.iloc[-12:].to_numpy()
    values = np.resize(last_year, horizon)
    return _to_series(serie, values, horizon)


def sarima(serie: pd.Series, horizon: int = 12) -> pd.Series:
    """
    SARIMA(1,1,1)(1,1,1,12) sobre el logaritmo de la serie.

    - El logaritmo estabiliza la variación (los meses con mucho volumen
      varían más en números absolutos) y evita pronósticos negativos.
    - La parte estacional (12) captura el patrón que se repite cada año,
      por ejemplo el salto de enero.
    """
    serie_log = np.log1p(serie.astype(float))

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # statsmodels avisa mucho de convergencia
        model = SARIMAX(
            serie_log,
            order=(1, 1, 1),
            seasonal_order=(1, 1, 1, 12),
            enforce_stationarity=False,
            enforce_invertibility=False,
        )
        result = model.fit(disp=False)

    pred_log = result.forecast(steps=horizon)
    values = np.clip(np.expm1(pred_log.to_numpy()), 0, None)
    return _to_series(serie, values, horizon)


MODELS = {
    "Baseline (estacional ingenuo)": seasonal_naive,
    "SARIMA": sarima,
}


# ── Métricas ──────────────────────────────────────────────────
def mape(actual, predicted) -> float:
    """Error porcentual absoluto medio (%)."""
    actual, predicted = np.asarray(actual, float), np.asarray(predicted, float)
    mask = actual != 0
    return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100)


def mae(actual, predicted) -> float:
    """Error absoluto medio (en cantidad de vehículos)."""
    return float(np.mean(np.abs(np.asarray(actual, float) - np.asarray(predicted, float))))


# ── Backtesting ───────────────────────────────────────────────
def backtest(serie: pd.Series, model_fn=seasonal_naive, test_months: int = 12) -> dict:
    """
    Simula cómo le hubiera ido al modelo en el pasado:
    entrena con todo menos los últimos `test_months` y compara contra lo que pasó.
    """
    train, test = serie.iloc[:-test_months], serie.iloc[-test_months:]
    pred = model_fn(train, horizon=test_months)
    return {
        "mape_%": round(mape(test, pred), 1),
        "mae": round(mae(test, pred)),
        "test": test,
        "pred": pred,
    }


def compare_models(serie: pd.Series, test_months: int = 12) -> pd.DataFrame:
    """Tabla con el error de cada modelo en el backtesting, ordenada de mejor a peor."""
    rows = []
    for name, fn in MODELS.items():
        result = backtest(serie, fn, test_months)
        rows.append({"Modelo": name, "MAPE (%)": result["mape_%"], "MAE (vehículos)": result["mae"]})
    return pd.DataFrame(rows).sort_values("MAPE (%)").reset_index(drop=True)


# ── Helpers ───────────────────────────────────────────────────
def _to_series(serie: pd.Series, values, horizon: int) -> pd.Series:
    """Arma la serie de pronóstico con fechas a partir del mes siguiente."""
    index = pd.date_range(serie.index[-1] + pd.offsets.MonthBegin(), periods=horizon, freq="MS")
    return pd.Series(np.asarray(values), index=index, name="forecast")

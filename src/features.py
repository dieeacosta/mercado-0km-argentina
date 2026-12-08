"""
Funciones para preparar series temporales a partir de los datos limpios.
"""

import pandas as pd


def national_series(df: pd.DataFrame) -> pd.Series:
    """Total mensual del país (suma de todas las provincias)."""
    return df.groupby("fecha")["cantidad"].sum().asfreq("MS")


def province_series(df: pd.DataFrame, provincia: str) -> pd.Series:
    """Serie mensual de una provincia."""
    serie = df[df["provincia"] == provincia].set_index("fecha")["cantidad"]
    return serie.asfreq("MS", fill_value=0)


def add_calendar_features(serie: pd.Series) -> pd.DataFrame:
    """Columnas útiles para el EDA: año, mes y variación interanual."""
    out = serie.to_frame("cantidad")
    out["anio"] = out.index.year
    out["mes"] = out.index.month
    out["var_interanual_%"] = out["cantidad"].pct_change(12) * 100
    return out

"""
Descarga y limpieza de los datos de inscripciones iniciales (patentamientos 0km)
publicados por la DNRPA en datos.jus.gob.ar.

Uso desde la terminal (en la carpeta del proyecto):
    python -m src.load_data

Genera:
    data/raw/inscripciones_iniciales.csv        -> archivo original
    data/processed/inscripciones_mensuales.csv  -> datos limpios (fecha, provincia, cantidad)
"""

from pathlib import Path

import pandas as pd
import requests

# ── Rutas ─────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "inscripciones_iniciales.csv"
PROCESSED_PATH = ROOT / "data" / "processed" / "inscripciones_mensuales.csv"

# ── Fuente ────────────────────────────────────────────────────
# El nombre del archivo cambia cada mes (…-2000-01-AAAA-MM.csv), así que primero
# se consulta la API del portal para obtener la URL más reciente.
API_URL = (
    "https://datos.jus.gob.ar/api/3/action/package_show"
    "?id=estadistica-de-tramites-de-automotores"
)
FALLBACK_URL = (
    "https://datos.jus.gob.ar/dataset/1ab0cc03-ab9b-4520-975c-5757d87d1061/"
    "resource/4358c995-bb04-4ad9-be4a-a9076dc3e42c/download/"
    "estadistica-inscripciones-iniciales-automotores-2000-01-2026-11.csv"
)


def get_latest_url() -> str:
    """Busca en la API la URL del CSV más reciente. Si falla, usa la URL conocida."""
    try:
        response = requests.get(API_URL, timeout=30)
        response.raise_for_status()
        resources = response.json()["result"]["resources"]
        for resource in resources:
            if "estadistica-inscripciones-iniciales-automotores" in resource["url"]:
                return resource["url"]
    except Exception as error:
        print(f"⚠️  No se pudo consultar la API ({error}). Uso la URL de respaldo.")
    return FALLBACK_URL


def download_raw(force: bool = False) -> Path:
    """Descarga el CSV original a data/raw/. No lo vuelve a bajar si ya existe."""
    if RAW_PATH.exists() and not force:
        print(f"✅ Ya existe {RAW_PATH.name}, no se descarga de nuevo (usá force=True).")
        return RAW_PATH

    url = get_latest_url()
    print(f"⬇️  Descargando {url}")
    response = requests.get(url, timeout=120)
    response.raise_for_status()

    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_PATH.write_bytes(response.content)
    print(f"✅ Guardado en {RAW_PATH}")
    return RAW_PATH


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Deja una tabla simple: fecha (primer día del mes), provincia, cantidad."""
    df = df.rename(columns={
        "anio_inscripcion_inicial": "anio",
        "mes_inscripcion_inicial": "mes",
        "provincia_inscripcion_inicial": "provincia",
        "cantidad_inscripciones_iniciales": "cantidad",
    })

    df["fecha"] = pd.to_datetime(
        dict(year=df["anio"], month=df["mes"], day=1), errors="coerce"
    )
    df["provincia"] = df["provincia"].str.strip().str.title()
    df["cantidad"] = pd.to_numeric(df["cantidad"], errors="coerce")

    df = df.dropna(subset=["fecha", "provincia", "cantidad"])

    # Una fila por mes y provincia (suma todos los tipos de vehículo)
    df = (
        df.groupby(["fecha", "provincia"], as_index=False)["cantidad"]
        .sum()
        .sort_values(["fecha", "provincia"])
    )
    df["cantidad"] = df["cantidad"].astype(int)
    return df


def load_data(force_download: bool = False) -> pd.DataFrame:
    """Descarga (si hace falta), limpia, guarda y devuelve los datos limpios."""
    raw_path = download_raw(force=force_download)
    df_raw = pd.read_csv(raw_path, encoding="utf-8")
    df = clean(df_raw)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED_PATH, index=False)

    print(f"✅ Datos limpios: {len(df):,} filas | "
          f"{df['fecha'].min():%Y-%m} a {df['fecha'].max():%Y-%m} | "
          f"{df['provincia'].nunique()} provincias")
    return df


if __name__ == "__main__":
    load_data()

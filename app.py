"""
Mercado 0km Argentina — Forecast & Explorer

Correr con:
    streamlit run app.py
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.features import national_series, province_series
from src.forecast import MODELS, backtest, compare_models
from src.load_data import PROCESSED_PATH, load_data

st.set_page_config(page_title="Mercado 0km Argentina", page_icon="🚗", layout="wide")

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


# ── Datos ─────────────────────────────────────────────────────
@st.cache_data
def get_data() -> pd.DataFrame:
    if PROCESSED_PATH.exists():
        return pd.read_csv(PROCESSED_PATH, parse_dates=["fecha"])
    return load_data()


@st.cache_data
def get_comparison(serie: pd.Series) -> pd.DataFrame:
    return compare_models(serie)


@st.cache_data
def get_forecast(serie: pd.Series, model_name: str, horizon: int) -> pd.Series:
    return MODELS[model_name](serie, horizon=horizon)


df = get_data()

# ── Sidebar ───────────────────────────────────────────────────
st.sidebar.header("Filtros")
provincias = ["Total país"] + sorted(df["provincia"].unique())
provincia = st.sidebar.selectbox("Provincia", provincias)
desde = st.sidebar.slider("Mostrar desde el año", 2000, int(df["fecha"].dt.year.max()), 2015)

serie = national_series(df) if provincia == "Total país" else province_series(df, provincia)
ultimo_mes = serie.index[-1]

# ── Encabezado + KPIs ─────────────────────────────────────────
st.title("🚗 Mercado 0km Argentina")
st.caption(f"Inscripciones iniciales de automotores — DNRPA (datos.jus.gob.ar) · {provincia}")

col1, col2, col3 = st.columns(3)
col1.metric(f"Último mes ({ultimo_mes:%m/%Y})", f"{serie.iloc[-1]:,.0f}")
col2.metric(
    "Mismo mes año anterior",
    f"{serie.iloc[-13]:,.0f}",
    f"{(serie.iloc[-1] / serie.iloc[-13] - 1) * 100:+.1f}% interanual",
)
col3.metric(f"Acumulado {ultimo_mes.year}", f"{serie[serie.index.year == ultimo_mes.year].sum():,.0f}")

tab_forecast, tab_analisis, tab_provincias = st.tabs(["📈 Pronóstico", "🔍 Análisis", "🗺️ Provincias"])

# ══════════════════════════════════════════════════════════════
# TAB 1 — PRONÓSTICO
# ══════════════════════════════════════════════════════════════
with tab_forecast:
    c1, c2 = st.columns([2, 1])
    model_name = c1.selectbox("Modelo", list(MODELS.keys()), index=1)
    horizon = c2.slider("Meses a pronosticar", 3, 24, 12)

    with st.spinner("Entrenando modelo..."):
        forecast = get_forecast(serie, model_name, horizon)

    historico = serie[serie.index.year >= desde]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=historico.index, y=historico.values, name="Histórico"))
    fig.add_trace(go.Scatter(
        # Se suma el último mes real para que las dos líneas queden unidas
        x=[serie.index[-1], *forecast.index],
        y=[serie.iloc[-1], *forecast.values],
        name=f"Pronóstico ({model_name})",
        line=dict(dash="dash"),
    ))
    fig.update_layout(yaxis_title="Inscripciones", hovermode="x unified", height=450)
    st.plotly_chart(fig, width="stretch")

    st.subheader("¿Qué tan bueno es el modelo?")
    st.write(
        "Backtesting: cada modelo se entrena **sin los últimos 12 meses** y se compara "
        "su pronóstico contra lo que realmente pasó."
    )

    with st.spinner("Comparando modelos..."):
        comparison = get_comparison(serie)

    left, right = st.columns([1, 2])
    left.dataframe(comparison, hide_index=True, width="stretch")

    mejor = comparison.iloc[0]["Modelo"]
    if mejor == "SARIMA":
        left.success("SARIMA le gana al baseline ✅")
    else:
        left.warning("SARIMA no le gana al baseline en esta serie ⚠️")

    # Gráfico real vs. predicho en el período de test
    bt = backtest(serie, MODELS[model_name])
    fig_bt = go.Figure()
    fig_bt.add_trace(go.Scatter(x=bt["test"].index, y=bt["test"].values, name="Real"))
    fig_bt.add_trace(go.Scatter(x=bt["pred"].index, y=bt["pred"].values,
                                name=f"Predicho ({model_name})", line=dict(dash="dash")))
    fig_bt.update_layout(title="Backtesting — últimos 12 meses", height=320,
                         hovermode="x unified", margin=dict(t=40))
    right.plotly_chart(fig_bt, width="stretch")

# ══════════════════════════════════════════════════════════════
# TAB 2 — ANÁLISIS
# ══════════════════════════════════════════════════════════════
with tab_analisis:
    # Total por año
    anual = serie.groupby(serie.index.year).sum()
    anual = anual[anual.index < ultimo_mes.year]  # solo años completos
    fig_anual = px.bar(x=anual.index, y=anual.values,
                       labels={"x": "", "y": "Inscripciones"},
                       title="Total anual (años completos)")
    st.plotly_chart(fig_anual, width="stretch")

    st.caption(
        "El mercado sigue los ciclos de la economía argentina: por ejemplo, la crisis de 2002 "
        "y la pandemia de 2020 se ven como caídas fuertes."
    )

    # Estacionalidad: promedio de cada mes como % del promedio general
    datos = serie[serie.index.year >= 2010]
    estacional = datos.groupby(datos.index.month).mean()
    estacional = (estacional / estacional.mean() * 100).round(1)
    fig_est = px.bar(x=MESES, y=estacional.values,
                     labels={"x": "", "y": "% del promedio mensual"},
                     title="Estacionalidad: ¿qué meses se patenta más? (desde 2010)")
    fig_est.add_hline(y=100, line_dash="dot")
    st.plotly_chart(fig_est, width="stretch")

    st.caption(
        "Valores por encima de 100% = meses más fuertes que el promedio. Enero suele ser el pico: "
        "muchos compradores esperan al año nuevo para que el auto figure como modelo del año siguiente."
    )

# ══════════════════════════════════════════════════════════════
# TAB 3 — PROVINCIAS
# ══════════════════════════════════════════════════════════════
with tab_provincias:
    anio = st.selectbox("Año", sorted(df["fecha"].dt.year.unique(), reverse=True))
    ranking = (
        df[df["fecha"].dt.year == anio]
        .groupby("provincia")["cantidad"].sum()
        .sort_values()
    )
    participacion = (ranking / ranking.sum() * 100).round(1)

    fig_prov = px.bar(
        x=ranking.values, y=ranking.index, orientation="h",
        text=[f"{p}%" for p in participacion.values],
        labels={"x": "Inscripciones", "y": ""},
        title=f"Inscripciones por provincia — {anio}",
    )
    fig_prov.update_layout(height=650)
    st.plotly_chart(fig_prov, width="stretch")

    top3 = participacion.sort_values(ascending=False).head(3)
    st.caption(
        f"Las 3 provincias con más inscripciones concentran el {top3.sum():.0f}% del total: "
        + ", ".join(f"{p} ({v}%)" for p, v in top3.items()) + "."
    )

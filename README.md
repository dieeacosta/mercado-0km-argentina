# 🚗 Mercado 0km Argentina — Forecast & Explorer

> Analysis and forecasting of new vehicle registrations in Argentina using public data from the DNRPA (National Motor Vehicle Registry).

**🔗 Live app: [mercado-0km-argentina.streamlit.app](https://mercado-0km-argentina.streamlit.app)**

![App — forecast view](images/app_forecast.png)

---

## Project Overview

How many new vehicles are registered each month in Argentina, how does it vary by province and season, and what can we expect for the next 12 months?

This project builds an end-to-end pipeline: **data download → cleaning → exploratory analysis → forecasting → interactive app**.

---

## Key Findings

- **A highly cyclical market**: annual registrations ranged from **101k (2002)** to a record **964k (2013)**, almost a 10x swing driven by Argentina's economic cycles.
- **The 2020 pandemic** brought the market down to **344k**, the lowest level since 2004.
- **Strong rebound in 2025**: **615k** registrations, +48% vs 2024. However, January–November 2026 is running **11% below** the same period of 2025.
- **Strong seasonality**: January is **43% above** the average month (buyers wait for the new year so the vehicle registers as the next model year), while December is **42% below**.
- **High geographic concentration**: in 2025, Buenos Aires (28%), CABA (18%) and Córdoba (11%) accounted for **58%** of all registrations.
- **The model beats the baseline**: SARIMA reached a **6.5% error (MAPE)** vs **14.5%** for the seasonal naive baseline, cutting the error by more than half.

---

## Forecasting Approach

| Model | Description | MAPE (last 12 months) |
|-------|-------------|----------------------|
| Seasonal naive (baseline) | Next month = same month last year | 14.5% |
| **SARIMA(1,1,1)(1,1,1,12)** | Log-transformed series with yearly seasonality | **6.5%** |

**Evaluation:** each model is trained without the last 12 months and its forecast is compared against what actually happened (holdout backtest). Every new model must beat the baseline to be considered useful.

![Backtesting](images/app_backtest.png)

---

## Exploratory Analysis

![Annual totals and seasonality](images/app_annual.png)

The app also includes a province ranking with market share for each year.

---

## Limitations

- **Single test window**: results come from one 12-month holdout. A rolling backtest across several years is the next step.
- **Default parameters**: SARIMA orders were not tuned.
- **History only**: the model does not use macroeconomic variables (exchange rate, inflation, taxes), which strongly affect the Argentine market.
- **Scope**: "automotores" include cars, pickups, vans, trucks, buses and trailers. Motorcycles and agricultural machinery are published separately.

---

## Dataset

- **Source**: [Estadística de trámites de automotores — datos.jus.gob.ar](https://datos.jus.gob.ar/dataset/estadistica-de-tramites-de-automotores)
- **Content**: monthly count of initial registrations (0km) by province, from January 2000, updated monthly
- A processed copy is included in `data/processed/` so the app starts without downloading. Run `python -m src.load_data` to refresh it.

---

## Roadmap

- [x] **v0** — Project structure, data pipeline, basic app with seasonal naive baseline
- [x] **v1** — Analysis tab: yearly totals, seasonality, province ranking and market share
- [x] **v2** — Forecasting: SARIMA vs. seasonal naive baseline, 12-month backtest (MAPE, MAE)
- [ ] **v2.1** — Rolling-origin backtest and more models
- [x] **v3** — Streamlit app deployed on Streamlit Community Cloud

---

## Project Structure

```
mercado-0km-argentina/
├── data/              # raw (not tracked) and processed data
├── images/            # screenshots for this README
├── src/
│   ├── load_data.py   # download + cleaning
│   ├── features.py    # time series helpers
│   └── forecast.py    # models + backtesting
├── app.py             # Streamlit app
└── requirements.txt
```

---

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt

python -m src.load_data         # (optional) refresh data
streamlit run app.py            # open the app
```

---

## Author

**Diego Acosta** — BI Manager & Data Science student
[LinkedIn](https://www.linkedin.com/in/diego-omar-acosta) | [GitHub](https://github.com/dieeacosta)

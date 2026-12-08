# 🚗 Mercado 0km Argentina — Forecast & Explorer

> Analysis and forecasting of new vehicle registrations in Argentina using public data from the DNRPA (National Motor Vehicle Registry).

🚧 **Work in progress**

---

## Project Overview

How many new vehicles are registered each month in Argentina, how does it vary by province and season, and what can we expect for the next 12 months?

This project builds an end-to-end pipeline: **data download → cleaning → exploratory analysis → forecasting → interactive app**.

---

## Dataset

- **Source**: [Estadística de trámites de automotores — datos.jus.gob.ar](https://datos.jus.gob.ar/dataset/estadistica-de-tramites-de-automotores)
- **Content**: monthly count of initial registrations (0km) by province, from January 2000, updated monthly
- **Scope**: "automotores" include cars, pickups, vans, trucks, buses and trailers (motorcycles and agricultural machinery are published separately)

---

## Roadmap

- [x] **v0** — Project structure, data pipeline, basic app with seasonal naive baseline
- [x] **v1** — Analysis tab: yearly totals, seasonality, province ranking and market share
- [x] **v2** — Forecasting: SARIMA vs. seasonal naive baseline, 12-month backtest (MAPE, MAE)
- [ ] **v2.1** — Rolling-origin backtest and more models
- [ ] **v3** — Streamlit app deployed on Streamlit Community Cloud

---

## Project Structure

```
mercado-0km-argentina/
├── data/              # raw and processed data (not tracked)
├── notebooks/         # exploration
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

python -m src.load_data         # download and clean data
streamlit run app.py            # open the app
```

---

## Author

**Diego Acosta** — BI Manager & Data Science student
[LinkedIn](https://www.linkedin.com/in/diego-omar-acosta) | [GitHub](https://github.com/dieeacosta)

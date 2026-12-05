
# Saadaal ML

## Disaster Early Warning System

A machine learning system designed to predict rainfall,
river flooding, and drought risk in Jubaland, Somalia.

### Target Regions

- Lower Juba
- Middle Juba
- Gedo

### Objectives

- Collect real historical climate data.
- Predict rainfall for the next 1 to 7 days.
- Assess river flood risk.
- Assess drought risk 3 to 6 months ahead.
- Provide explainable early warnings.
- Evaluate predictions against historical events.

### Data Sources

- CHIRPS
- NASA POWER
- FAO SWALIM
- NASA MODIS
- EM-DAT
- FSNAU
- OCHA HDX
- Open-Meteo

### Technologies

- Python 3.12
- UV
- Pandas and Polars
- GeoPandas
- Scikit-learn
- XGBoost
- LightGBM
- SHAP
- MLflow
- FastAPI

### Data Policy

Only real and verifiable historical data will be used
for model training and evaluation.

Missing observations must not be replaced with
invented historical records.

### Setup

Run:

    uv sync

Verify the environment:

    uv run python scripts/check_environment.py

### Project Status

Day 01 - Project Setup


from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
BOUNDARIES_DIR = DATA_DIR / "boundaries"
EVENTS_DIR = DATA_DIR / "historical_events"
METADATA_DIR = DATA_DIR / "metadata"

# Other directories
MODELS_DIR = BASE_DIR / "models"
EVALUATION_DIR = BASE_DIR / "evaluation"
LOGS_DIR = BASE_DIR / "logs"

# Project information
PROJECT_NAME = "Saadaal ML"

# Historical data collection target
START_DATE = "2000-01-01"
END_DATE = "2025-12-31"

# Target regions
TARGET_REGIONS = [
    "Lower Juba",
    "Middle Juba",
    "Gedo",
]

# Machine learning settings
RANDOM_STATE = 42

RAIN_FORECAST_DAYS = [1, 3, 7]
FLOOD_FORECAST_DAYS = [1, 3, 7]
DROUGHT_FORECAST_MONTHS = [3, 6]

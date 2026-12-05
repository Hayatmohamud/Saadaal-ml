
import sys
import importlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_LIBRARIES = [
    "numpy",
    "pandas",
    "polars",
    "pyarrow",
    "requests",
    "httpx",
    "tqdm",
    "dotenv",
    "geopandas",
    "shapely",
    "pyproj",
    "rasterio",
    "xarray",
    "rioxarray",
    "rasterstats",
    "netCDF4",
    "matplotlib",
    "seaborn",
    "plotly",
    "sklearn",
    "xgboost",
    "lightgbm",
    "scipy",
    "joblib",
    "shap",
    "mlflow",
    "fastapi",
    "uvicorn",
    "pydantic",
    "pytest",
    "ipykernel",
    "jupyterlab",
]

REQUIRED_FOLDERS = [
    "data/raw/rainfall",
    "data/raw/temperature",
    "data/raw/river_levels",
    "data/raw/vegetation",
    "data/raw/soil_moisture",
    "data/raw/food_prices",
    "data/processed",
    "data/boundaries",
    "data/historical_events",
    "data/metadata",
    "scripts",
    "notebooks",
    "models",
    "evaluation",
    "tests",
    "api",
    "config",
    "docs",
    "logs",
]


def check_environment():
    errors = []

    print("=" * 55)
    print("SAADAAL ML - ENVIRONMENT CHECK")
    print("=" * 55)
    print(f"Python version: {sys.version.split()[0]}")
    print(f"Python path: {sys.executable}")
    print(f"Project root: {PROJECT_ROOT}")

    if sys.version_info[:2] != (3, 12):
        errors.append("Python 3.12 is required")

    print("\nCHECKING LIBRARIES")
    print("-" * 55)

    for library in REQUIRED_LIBRARIES:
        try:
            module = importlib.import_module(library)
            version = getattr(module, "__version__", "")
            print(f"[OK] {library} {version}")
        except Exception as error:
            print(f"[FAILED] {library}: {error}")
            errors.append(library)

    print("\nCHECKING PROJECT FOLDERS")
    print("-" * 55)

    for folder in REQUIRED_FOLDERS:
        if (PROJECT_ROOT / folder).is_dir():
            print(f"[OK] {folder}")
        else:
            print(f"[MISSING] {folder}")
            errors.append(folder)

    print("\n" + "=" * 55)

    if errors:
        print("ENVIRONMENT CHECK FAILED")
        print(f"Problems found: {len(errors)}")

        for error in errors:
            print(f" - {error}")

        return 1

    print("ALL CHECKS PASSED")
    print("SAADAAL ML PROJECT IS READY")
    print("=" * 55)

    return 0


if __name__ == "__main__":
    sys.exit(check_environment())

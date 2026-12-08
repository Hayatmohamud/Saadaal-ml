
import sys
from pathlib import Path

import geopandas as gpd
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent

GEOJSON_PATH = (
    BASE_DIR / "data/boundaries/jubbaland.geojson"
)

CSV_PATH = (
    BASE_DIR / "data/processed/districts.csv"
)


def validate():

    gdf = gpd.read_file(GEOJSON_PATH)

    df = pd.read_csv(
        CSV_PATH,
        dtype={
            "district_id": str,
            "region_id": str
        }
    )

    errors = []

    def check(name, condition):

        if bool(condition):
            print(f"[PASS] {name}")
        else:
            print(f"[FAIL] {name}")
            errors.append(name)

    print("=" * 55)
    print("SAADAAL - BOUNDARY VALIDATION")
    print("=" * 55)

    check(
        "Dataset is not empty",
        len(gdf) > 0
    )

    check(
        "Exactly three target regions",
        set(gdf["region"]) == {
            "Gedo",
            "Middle Juba",
            "Lower Juba"
        }
    )

    check(
        "No missing district IDs",
        gdf["district_id"].notna().all()
        and gdf["district_id"]
        .astype(str).str.strip().ne("").all()
    )

    check(
        "No duplicate district IDs",
        gdf["district_id"].is_unique
    )

    check(
        "No missing district names",
        gdf["district"].notna().all()
        and gdf["district"]
        .astype(str).str.strip().ne("").all()
    )

    check(
        "No missing region IDs",
        gdf["region_id"].notna().all()
    )

    check(
        "No missing geometries",
        gdf.geometry.notna().all()
    )

    check(
        "No empty geometries",
        not gdf.geometry.is_empty.any()
    )

    check(
        "All geometries are valid",
        gdf.geometry.is_valid.all()
    )

    check(
        "Polygon geometry types",
        gdf.geom_type.isin(
            ["Polygon", "MultiPolygon"]
        ).all()
    )

    check(
        "Correct coordinate reference system",
        gdf.crs is not None
        and gdf.crs.to_epsg() == 4326
    )

    check(
        "Positive and finite district areas",
        (
            np.isfinite(gdf["area_km2"])
            & (gdf["area_km2"] > 0)
        ).all()
    )

    check(
        "Coordinates within valid ranges",
        (
            gdf["latitude"].between(-90, 90)
            & gdf["longitude"].between(-180, 180)
        ).all()
    )

    points = gpd.GeoSeries(
        gpd.points_from_xy(
            gdf["longitude"],
            gdf["latitude"]
        ),
        index=gdf.index,
        crs="EPSG:4326"
    )

    check(
        "Representative points inside districts",
        gdf.geometry.covers(points).all()
    )

    check(
        "GeoJSON and CSV row counts match",
        len(gdf) == len(df)
    )

    check(
        "CSV district IDs are unique",
        df["district_id"].is_unique
    )

    check(
        "GeoJSON and CSV district IDs match",
        set(gdf["district_id"].astype(str))
        == set(df["district_id"])
    )

    print("\nDistrict summary:")

    print(
        gdf.groupby("region")
        .size()
        .to_string()
    )

    print("\nTotal districts:", len(gdf))

    if len(gdf) != 13:

        print(
            "\n[REVIEW] District count differs "
            "from the initial expected count of 13."
        )

    print("\n" + "=" * 55)

    if errors:

        print("VALIDATION FAILED")
        print("Failed checks:", len(errors))

        return 1

    print("ALL VALIDATION CHECKS PASSED")

    return 0


if __name__ == "__main__":
    sys.exit(validate())

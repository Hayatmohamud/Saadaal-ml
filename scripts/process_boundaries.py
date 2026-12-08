
import re
import json
import hashlib
import zipfile
import tempfile

from pathlib import Path

import geopandas as gpd
import pandas as pd

from shapely import make_valid

BASE_DIR = Path(__file__).resolve().parent.parent

ZIP_PATH = (
    BASE_DIR / "data/raw/boundaries"
    / "somalia_boundaries.zip"
)

OUTPUT_DIR = BASE_DIR / "data/boundaries"
PROCESSED_DIR = BASE_DIR / "data/processed"
METADATA_DIR = BASE_DIR / "data/metadata"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)


def normalize(value):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower()
    )


REGION_ALIASES = {
    "gedo": "Gedo",
    "lowerjuba": "Lower Juba",
    "lowerjubba": "Lower Juba",
    "jubadahoose": "Lower Juba",
    "jubbadahoose": "Lower Juba",
    "middlejuba": "Middle Juba",
    "middlejubba": "Middle Juba",
    "jubadadhexe": "Middle Juba",
    "jubbadadhexe": "Middle Juba",
}


def find_column(frame, aliases):

    lookup = {
        normalize(column): column
        for column in frame.columns
    }

    for alias in aliases:

        key = normalize(alias)

        if key in lookup:
            return lookup[key]

    raise ValueError(
        f"Column not found. Expected: {aliases}"
        f"\nAvailable: {list(frame.columns)}"
    )


def process_boundaries():

    if not ZIP_PATH.exists():
        raise FileNotFoundError(
            "Download OCHA data first."
        )

    with tempfile.TemporaryDirectory() as tmp:

        extract_dir = Path(tmp)

        with zipfile.ZipFile(ZIP_PATH) as archive:

            # Prevent archive paths escaping the folder.
            for member in archive.infolist():

                target = (
                    extract_dir / member.filename
                ).resolve()

                if not target.is_relative_to(
                    extract_dir.resolve()
                ):
                    raise ValueError(
                        "Unsafe ZIP archive path."
                    )

            archive.extractall(extract_dir)

        geographic_files = [
            path
            for path in extract_dir.rglob("*")
            if path.suffix.lower() in (
                ".shp", ".geojson"
            )
        ]

        adm2_files = [
            path
                for path in geographic_files
    if re.search(
        r"adm(?:in)?[_-]?2(?!\d)",
        path.stem.lower()
            )
        ]

        if len(adm2_files) != 1:

            print("Geographic files found:")

            for path in geographic_files:
                print(path.name)

            raise RuntimeError(
                "Cannot uniquely identify ADM2 file."
            )

        source_file = adm2_files[0]

        print("Reading:", source_file.name)

        gdf = gpd.read_file(source_file)

        print("Total Somalia districts:", len(gdf))
        print("Columns:", list(gdf.columns))

        region_col = find_column(
            gdf,
            ["ADM1_EN", "ADM1_NAME", "ADM1"]
        )

        district_col = find_column(
            gdf,
            ["ADM2_EN", "ADM2_NAME", "ADM2"]
        )

        district_id_col = find_column(
            gdf,
            ["ADM2_PCODE", "ADM2PCODE"]
        )

        region_id_col = find_column(
            gdf,
            ["ADM1_PCODE", "ADM1PCODE"]
        )

        print("\nAvailable regions:")

        print(
            gdf[region_col]
            .dropna()
            .unique()
        )

        region_names = (
            gdf[region_col]
            .map(normalize)
            .map(REGION_ALIASES)
        )

        jubbaland = gdf.loc[
            region_names.notna(),
            [
                district_id_col,
                district_col,
                region_id_col,
                region_col,
                "geometry"
            ]
        ].copy()

        jubbaland.columns = [
            "district_id",
            "district",
            "region_id",
            "source_region",
            "geometry"
        ]

        jubbaland["region"] = region_names.loc[
            jubbaland.index
        ]

        if jubbaland["region"].nunique() != 3:
            raise ValueError(
                "Expected exactly three target regions."
            )

        if jubbaland.crs is None:
            raise ValueError(
                "Source CRS is missing."
            )

        if jubbaland.geometry.isna().any():
            raise ValueError("Missing geometry.")

        jubbaland = jubbaland.to_crs("EPSG:4326")

        # Repair only invalid geometries.
        invalid = ~jubbaland.geometry.is_valid

        repaired_ids = jubbaland.loc[
            invalid, "district_id"
        ].tolist()

        if invalid.any():

            jubbaland.loc[
                invalid, "geometry"
            ] = jubbaland.loc[
                invalid, "geometry"
            ].apply(make_valid)

        if not jubbaland.geom_type.isin(
            ["Polygon", "MultiPolygon"]
        ).all():
            raise ValueError(
                "Unexpected non-polygon geometry."
            )

        if jubbaland.geometry.is_empty.any():
            raise ValueError("Empty geometry.")

        if jubbaland["district_id"].isna().any():
            raise ValueError("Missing district P-Code.")

        if jubbaland["district_id"].duplicated().any():
            raise ValueError("Duplicate district P-Code.")

        # Equal-area projection for area calculation.
        projected = jubbaland.to_crs("EPSG:6933")

        jubbaland["area_km2"] = (
            projected.geometry.area / 1_000_000
        ).round(3)

        # Representative points inside each district.
        points = (
            projected.geometry
            .representative_point()
            .to_crs("EPSG:4326")
        )

        jubbaland["latitude"] = points.y.round(6)
        jubbaland["longitude"] = points.x.round(6)

        jubbaland = jubbaland.sort_values(
            ["region", "district"]
        ).reset_index(drop=True)

        geojson_path = (
            OUTPUT_DIR / "jubbaland.geojson"
        )

        jubbaland.to_file(
            geojson_path,
            driver="GeoJSON",
            index=False
        )

        csv_path = (
            PROCESSED_DIR / "districts.csv"
        )

        pd.DataFrame(
            jubbaland.drop(columns="geometry")
        ).to_csv(
            csv_path,
            index=False,
            encoding="utf-8"
        )

        with ZIP_PATH.open("rb") as file:

            source_hash = hashlib.file_digest(
                file, "sha256"
            ).hexdigest()

        report = {
            "source_file": source_file.name,
            "source_zip_sha256": source_hash,
            "somalia_district_count": len(gdf),
            "jubbaland_district_count": len(jubbaland),
            "regions": (
                jubbaland.groupby("region")
                .size()
                .to_dict()
            ),
            "geometry_repairs": repaired_ids,
            "output_crs": "EPSG:4326",
            "area_crs": "EPSG:6933"
        }

        (
            METADATA_DIR
            / "boundary_processing_report.json"
        ).write_text(
            json.dumps(report, indent=4),
            encoding="utf-8"
        )

        print("\nJUBBALAND DISTRICTS")

        print(
            jubbaland[
                ["district_id", "district", "region"]
            ].to_string(index=False)
        )

        print("\nDistricts per region:")

        print(
            jubbaland.groupby("region").size()
        )

        print("\nTotal:", len(jubbaland))

        print("\nPROCESSING SUCCESSFUL")
        print("GeoJSON:", geojson_path)
        print("CSV:", csv_path)


if __name__ == "__main__":
    process_boundaries()

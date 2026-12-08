
import json
import hashlib
import requests
import zipfile

from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data/raw/boundaries"
METADATA_DIR = BASE_DIR / "data/metadata"

RAW_DIR.mkdir(parents=True, exist_ok=True)
METADATA_DIR.mkdir(parents=True, exist_ok=True)

DATASET_ID = "cod-ab-som"

API_URL = (
    "https://data.humdata.org/api/3/action/package_show"
)

SOURCE_URL = (
    "https://data.humdata.org/dataset/cod-ab-som"
)

HEADERS = {
    "User-Agent": "Saadaal-ML/1.0 Academic Research"
}


def download_boundaries():

    print("=" * 60)
    print("SAADAAL - OCHA DATA COLLECTION")
    print("=" * 60)

    response = requests.get(
        API_URL,
        params={"id": DATASET_ID},
        headers=HEADERS,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("success"):
        raise RuntimeError("HDX API request failed.")

    dataset = result["result"]

    resources = dataset["resources"]

    print("\nDataset:", dataset["title"])

    print("\nAvailable resources:")

    candidates = []

    for resource in resources:

        name = resource.get("name", "")
        url = resource.get("url", "")
        fmt = resource.get("format", "").lower()

        print(f" - {name} [{fmt}]")

        text = f"{name} {url}".lower()

        if ".zip" in text:

            if (
                "geojson" in text
                or "shp" in text
                or "shapefile" in text
            ):

                candidates.append(resource)

    if not candidates:
        raise RuntimeError(
            "No suitable geographic ZIP resource found."
        )

    # Prefer GeoJSON and standard administrative boundaries.
    def priority(resource):

        text = (
            resource.get("name", "")
            + resource.get("url", "")
        ).lower()

        return (
            "opz" in text,
            "geojson" not in text
        )

    candidates.sort(key=priority)

    resource = candidates[0]

    url = resource["url"]

    zip_path = RAW_DIR / "somalia_boundaries.zip"

    temporary_path = RAW_DIR / "download.part"

    print("\nSelected resource:", resource["name"])
    print("Download URL:", url)

    checksum = hashlib.sha256()

    with requests.get(
        url,
        headers=HEADERS,
        stream=True,
        timeout=(30, 180)
    ) as download:

        download.raise_for_status()

        with temporary_path.open("wb") as file:

            for chunk in download.iter_content(
                chunk_size=1024 * 1024
            ):

                if chunk:
                    file.write(chunk)
                    checksum.update(chunk)

    if not zipfile.is_zipfile(temporary_path):

        temporary_path.unlink(missing_ok=True)

        raise RuntimeError(
            "Downloaded file is not a valid ZIP."
        )

    temporary_path.replace(zip_path)

    metadata = {
        "source": "OCHA / HDX",
        "dataset_id": DATASET_ID,
        "dataset_title": dataset["title"],
        "source_page": SOURCE_URL,
        "resource_id": resource.get("id"),
        "resource_name": resource.get("name"),
        "download_url": url,
        "dataset_modified": dataset.get(
            "metadata_modified"
        ),
        "downloaded_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "sha256": checksum.hexdigest(),
        "file_size_bytes": zip_path.stat().st_size,
        "local_file": str(
            zip_path.relative_to(BASE_DIR)
        )
    }

    metadata_path = (
        METADATA_DIR / "ocha_boundaries_source.json"
    )

    metadata_path.write_text(
        json.dumps(metadata, indent=4),
        encoding="utf-8"
    )

    print("\nDOWNLOAD SUCCESSFUL")
    print("Saved:", zip_path)
    print("Metadata:", metadata_path)
    print("SHA256:", checksum.hexdigest())


if __name__ == "__main__":
    download_boundaries()

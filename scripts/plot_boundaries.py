
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt

from matplotlib.patches import Patch

BASE_DIR = Path(__file__).resolve().parent.parent

GEOJSON_PATH = (
    BASE_DIR / "data/boundaries/jubbaland.geojson"
)

MAP_DIR = BASE_DIR / "evaluation/maps"

MAP_DIR.mkdir(parents=True, exist_ok=True)

gdf = gpd.read_file(GEOJSON_PATH)

colors = {
    "Gedo": "#2563eb",
    "Middle Juba": "#14b8a6",
    "Lower Juba": "#f59e0b"
}

fig, ax = plt.subplots(
    figsize=(10, 12)
)

fig.patch.set_facecolor("white")

ax.set_facecolor("#eaf4fc")

for region, color in colors.items():

    region_data = gdf[
        gdf["region"] == region
    ]

    region_data.plot(
        ax=ax,
        color=color,
        edgecolor="#ffffff",
        linewidth=1.4,
        alpha=0.85
    )

# Draw external region boundaries.
gdf.dissolve(by="region").boundary.plot(
    ax=ax,
    color="#1e293b",
    linewidth=1.2
)

# Label districts.
for _, row in gdf.iterrows():

    ax.annotate(
        text=row["district"],
        xy=(
            row["longitude"],
            row["latitude"]
        ),
        ha="center",
        fontsize=8,
        fontweight="bold",
        color="#111827",
        bbox={
            "facecolor": "white",
            "alpha": 0.65,
            "edgecolor": "none",
            "pad": 1.5
        }
    )

legend = [
    Patch(
        facecolor=color,
        label=region
    )
    for region, color in colors.items()
]

ax.legend(
    handles=legend,
    loc="upper right",
    title="Regions"
)

ax.set_title(
    "SAADAAL ML\nJubaland Administrative Districts",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

ax.grid(
    alpha=0.15,
    linestyle="--"
)

fig.text(
    0.5,
    0.025,
    "Source: OCHA / HDX - Somalia COD-AB\n"
    "Prepared by Saadaal ML Project",
    ha="center",
    fontsize=9,
    color="#475569"
)

plt.tight_layout(
    rect=(0, 0.06, 1, 1)
)

output = MAP_DIR / "jubbaland_districts_map.png"

plt.savefig(
    output,
    dpi=300,
    bbox_inches="tight"
)

print("Map saved:", output)

plt.show()

from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt

from matplotlib.patches import Patch

BASE_DIR = Path(__file__).resolve().parent.parent

GEOJSON_PATH = (
    BASE_DIR / "data/boundaries/jubbaland.geojson"
)

MAP_DIR = BASE_DIR / "evaluation/maps"

MAP_DIR.mkdir(parents=True, exist_ok=True)

gdf = gpd.read_file(GEOJSON_PATH)

colors = {
    "Gedo": "#2563eb",
    "Middle Juba": "#14b8a6",
    "Lower Juba": "#f59e0b"
}

fig, ax = plt.subplots(
    figsize=(10, 12)
)

fig.patch.set_facecolor("white")

ax.set_facecolor("#eaf4fc")

for region, color in colors.items():

    region_data = gdf[
        gdf["region"] == region
    ]

    region_data.plot(
        ax=ax,
        color=color,
        edgecolor="#ffffff",
        linewidth=1.4,
        alpha=0.85
    )

# Draw external region boundaries.
gdf.dissolve(by="region").boundary.plot(
    ax=ax,
    color="#1e293b",
    linewidth=1.2
)

# Label districts.
for _, row in gdf.iterrows():

    ax.annotate(
        text=row["district"],
        xy=(
            row["longitude"],
            row["latitude"]
        ),
        ha="center",
        fontsize=8,
        fontweight="bold",
        color="#111827",
        bbox={
            "facecolor": "white",
            "alpha": 0.65,
            "edgecolor": "none",
            "pad": 1.5
        }
    )

legend = [
    Patch(
        facecolor=color,
        label=region
    )
    for region, color in colors.items()
]

ax.legend(
    handles=legend,
    loc="upper right",
    title="Regions"
)

ax.set_title(
    "SAADAAL ML\nJubaland Administrative Districts",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

ax.grid(
    alpha=0.15,
    linestyle="--"
)

fig.text(
    0.5,
    0.025,
    "Source: OCHA / HDX - Somalia COD-AB\n"
    "Prepared by Saadaal ML Project",
    ha="center",
    fontsize=9,
    color="#475569"
)

plt.tight_layout(
    rect=(0, 0.06, 1, 1)
)

output = MAP_DIR / "jubbaland_districts_map.png"

plt.savefig(
    output,
    dpi=300,
    bbox_inches="tight"
)

print("Map saved:", output)

plt.show()

"""Draw maps and charts for the 50-state, 150-city dataset.

Run these first:
    python code/build_state_dataset.py
    python code/analyze_state_comparisons.py
Then:
    python code/view_state_data.py

Graphs are saved in figures/states/. Two map inputs are downloaded once and
kept in data/map_cache/ (ignored by git):
  - U.S. Census Bureau 2024 Gazetteer place file (city latitude/longitude)
  - us-atlas state outlines (built from Census cartographic boundary files)
"""

import io
import json
import math
import urllib.request
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm, Normalize
from matplotlib.patches import Polygon

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"
FIGURE_FOLDER = PROJECT_FOLDER / "figures" / "states"
MAP_CACHE = DATA_FOLDER / "map_cache"

STATES_URL = "https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-10m.json"
GAZETTEER_URL = (
    "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
    "2024_Gazetteer/2024_Gaz_place_national.zip"
)

# Colors (validated: the three role colors pass colorblind checks as a set).
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_MUTED = "#52514e"
GRID = "#e4e3df"
STATE_FILL = "#e9e8e4"
STATE_EDGE = "#fcfcfb"
ROLES = {
    "college_town": ("College town", "#2a78d6", "o"),
    "similar_size_city": ("Similar-size city", "#eb6834", "s"),
    "largest_city": ("Largest city", "#1baf7a", "^"),
}
SEQUENTIAL = LinearSegmentedColormap.from_list(
    "blue", ["#cde2fb", "#86b6ef", "#3987e5", "#256abf", "#104281", "#0d366b"]
)
# Blue = college town less burdened, gray = no difference, red = more burdened.
DIVERGING = LinearSegmentedColormap.from_list(
    "blue_red", ["#104281", "#6da7ec", "#f0efec", "#ef8f8e", "#a32b2b"]
)
SOURCE = "Source: U.S. Census Bureau, 2024 ACS five-year estimates (2020–2024), via Census Reporter."

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "text.color": TEXT,
    "axes.labelcolor": TEXT_MUTED,
    "xtick.color": TEXT_MUTED,
    "ytick.color": TEXT_MUTED,
    "axes.edgecolor": GRID,
    "font.size": 10,
})


# ---------- downloads ----------

def cached_download(url: str, name: str) -> bytes:
    MAP_CACHE.mkdir(parents=True, exist_ok=True)
    path = MAP_CACHE / name
    if not path.is_file():
        request = urllib.request.Request(url, headers={"User-Agent": "cs2300-class-project"})
        with urllib.request.urlopen(request, timeout=120) as response:
            path.write_bytes(response.read())
    return path.read_bytes()


def load_city_coordinates() -> pd.DataFrame:
    raw = cached_download(GAZETTEER_URL, "2024_Gaz_place_national.zip")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin-1")
    places = pd.read_csv(io.StringIO(text), sep="\t", dtype={"GEOID": str})
    places.columns = places.columns.str.strip()
    places["geography_id"] = "16000US" + places["GEOID"]
    return places[["geography_id", "INTPTLAT", "INTPTLONG"]].rename(
        columns={"INTPTLAT": "lat", "INTPTLONG": "lon"}
    )


def load_state_shapes() -> dict[str, list[list[tuple[float, float]]]]:
    """Decode the us-atlas TopoJSON into {state name: [rings of (lon, lat)]}."""
    topology = json.loads(cached_download(STATES_URL, "states-10m.json"))
    scale_x, scale_y = topology["transform"]["scale"]
    shift_x, shift_y = topology["transform"]["translate"]
    arcs = []
    for arc in topology["arcs"]:
        x = y = 0
        points = []
        for dx, dy in arc:
            x += dx
            y += dy
            points.append((x * scale_x + shift_x, y * scale_y + shift_y))
        arcs.append(points)

    def ring(indices):
        points = []
        for index in indices:
            arc = arcs[index] if index >= 0 else arcs[~index][::-1]
            points.extend(arc if not points else arc[1:])
        return points

    shapes = {}
    for geometry in topology["objects"]["states"]["geometries"]:
        polygons = geometry["arcs"] if geometry["type"] == "MultiPolygon" else [geometry["arcs"]]
        shapes[geometry["properties"]["name"]] = [ring(polygon[0]) for polygon in polygons]
    return shapes


# ---------- projection (Albers equal-area, with Alaska and Hawaii moved) ----------

def albers(lon, lat, lon0, lat0, parallel1, parallel2):
    lon, lat, lon0, lat0, p1, p2 = map(math.radians, (lon, lat, lon0, lat0, parallel1, parallel2))
    n = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1) ** 2 + 2 * n * math.sin(p1)
    rho = math.sqrt(max(c - 2 * n * math.sin(lat), 0)) / n
    rho0 = math.sqrt(c - 2 * n * math.sin(lat0)) / n
    theta = n * (lon - lon0)
    return rho * math.sin(theta), rho0 - rho * math.cos(theta)


def project(lon: float, lat: float, state: str) -> tuple[float, float]:
    if state == "Alaska":
        if lon > 0:
            lon -= 360
        x, y = albers(lon, lat, -154, 50, 55, 65)
        return 0.35 * x - 0.30, 0.35 * y - 0.23
    if state == "Hawaii":
        x, y = albers(lon, lat, -157, 20, 8, 18)
        return x - 0.13, y - 0.235
    return albers(lon, lat, -96, 37.5, 29.5, 45.5)


# ---------- shared helpers ----------

def add_footer(figure, note: str = "") -> None:
    figure.text(0.01, 0.01, SOURCE + (" " + note if note else ""), fontsize=7.5, color=TEXT_MUTED)


def title(ax, main: str, sub: str) -> None:
    ax.set_title(main, loc="left", fontsize=14, fontweight="bold", color=TEXT, pad=26)
    ax.text(0, 1.015, sub, transform=ax.transAxes, fontsize=9.5, color=TEXT_MUTED, va="bottom")


def draw_states(ax, shapes, values=None, cmap=None, norm=None) -> None:
    for state, rings in shapes.items():
        if values is None or state not in values.index:
            color = STATE_FILL
        else:
            color = cmap(norm(values[state]))
        for points in rings:
            xy = [project(lon, lat, state) for lon, lat in points]
            ax.add_patch(Polygon(xy, closed=True, facecolor=color, edgecolor=STATE_EDGE, linewidth=0.6))
    ax.set_xlim(-0.42, 0.40)
    ax.set_ylim(-0.30, 0.25)
    ax.set_aspect("equal")
    ax.axis("off")


def state_label_points(shapes) -> dict[str, tuple[float, float]]:
    """Label each state at the middle of its largest outline."""
    points = {}
    for state, rings in shapes.items():
        largest = max(rings, key=len)
        xy = np.array([project(lon, lat, state) for lon, lat in largest])
        points[state] = (xy[:, 0].mean(), xy[:, 1].mean())
    return points


# ---------- maps ----------

def choropleth(shapes, values, *, cmap, norm, main, sub, bar_label, output, note=""):
    figure = plt.figure(figsize=(11, 7))
    ax = figure.add_axes((0.02, 0.08, 0.96, 0.82))
    draw_states(ax, shapes, values, cmap, norm)
    title(ax, main, sub)
    bar_ax = figure.add_axes((0.62, 0.11, 0.3, 0.025))
    bar = figure.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=bar_ax, orientation="horizontal")
    bar.set_label(bar_label, fontsize=8.5, color=TEXT_MUTED)
    bar.outline.set_visible(False)
    bar.ax.tick_params(labelsize=8, length=0)
    add_footer(figure, note)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def city_map(shapes, places, output):
    figure = plt.figure(figsize=(11, 7))
    ax = figure.add_axes((0.02, 0.08, 0.96, 0.82))
    draw_states(ax, shapes)
    for role, (label, color, marker) in ROLES.items():
        group = places.loc[places["role"] == role]
        xy = np.array([project(r.lon, r.lat, r.state) for r in group.itertuples()])
        ax.scatter(xy[:, 0], xy[:, 1], s=34, color=color, marker=marker, edgecolors=SURFACE,
                   linewidths=0.8, label=label, zorder=3)
    title(ax, "The 150 places in the study",
          "One college town, one similar-size city, and the largest city in each state")
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1.0, 0.02), fontsize=9)
    add_footer(figure)
    figure.savefig(output, dpi=180)
    plt.close(figure)


# ---------- charts ----------

def scatter_by_role(places, x, x_label, main, sub, output, log_x=False, labels=()):
    figure, ax = plt.subplots(figsize=(10, 6.5))
    for role, (label, color, marker) in ROLES.items():
        group = places.loc[places["role"] == role]
        ax.scatter(group[x], group["rent_cost_burdened_share_pct"], s=44, color=color, marker=marker,
                   edgecolors=SURFACE, linewidths=0.8, label=label, zorder=3)
    for row in places.loc[places["city"].isin(labels)].itertuples():
        ax.annotate(row.city, (getattr(row, x), row.rent_cost_burdened_share_pct), xytext=(6, 4),
                    textcoords="offset points", fontsize=8, color=TEXT_MUTED)
    if log_x:
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1000:,.0f}k"))
    ax.set_xlabel(x_label)
    ax.set_ylabel("Renter households paying 30%+ of income (%)")
    ax.grid(color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    title(ax, main, sub)
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    add_footer(figure)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def strip_by_role(places, output):
    figure, ax = plt.subplots(figsize=(10, 6.5))
    rng = np.random.default_rng(7)
    for position, (role, (label, color, marker)) in enumerate(ROLES.items()):
        values = places.loc[places["role"] == role, "rent_cost_burdened_share_pct"]
        jitter = rng.uniform(-0.18, 0.18, len(values))
        ax.scatter(position + jitter, values, s=34, color=color, marker=marker, alpha=0.9,
                   edgecolors=SURFACE, linewidths=0.8, zorder=3)
        median = values.median()
        ax.plot([position - 0.3, position + 0.3], [median, median], color=TEXT, linewidth=2, zorder=4)
        ax.annotate(f"median {median:.1f}%", (position + 0.32, median), va="center", fontsize=9, color=TEXT)
    ax.set_xticks(range(len(ROLES)), [label for label, _, _ in ROLES.values()])
    ax.set_xlim(-0.5, 2.9)
    ax.set_ylabel("Renter households paying 30%+ of income (%)")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    title(ax, "Renter cost burden by type of place", "Each mark is one place; 50 per group")
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    add_footer(figure)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def dumbbell(summary, output):
    summary = summary.sort_values("town_minus_similar_cost_burdened_pp").reset_index(drop=True)
    figure, ax = plt.subplots(figsize=(10, 13))
    columns = {"college_town": "town_cost_burdened_pct", "similar_size_city": "similar_cost_burdened_pct",
               "largest_city": "largest_cost_burdened_pct"}
    for y, row in summary.iterrows():
        values = [row[c] for c in columns.values()]
        ax.plot([min(values), max(values)], [y, y], color=GRID, linewidth=2, zorder=1)
    for role, column in columns.items():
        label, color, marker = ROLES[role]
        ax.scatter(summary[column], summary.index, s=40, color=color, marker=marker,
                   edgecolors=SURFACE, linewidths=0.8, label=label, zorder=3)
    ax.set_yticks(summary.index, [f"{r.state} ({r.town_city.split(' unified')[0]})" for r in summary.itertuples()],
                  fontsize=8.5)
    ax.set_ylim(-1, len(summary))
    ax.set_xlabel("Renter households paying 30%+ of income (%)")
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower right", fontsize=9)
    title(ax, "Cost burden in each state's three places",
          "Sorted by college town minus similar-size city; the largest gaps are at the top")
    figure.tight_layout(rect=(0, 0.015, 1, 1))
    add_footer(figure)
    figure.savefig(output, dpi=180)
    plt.close(figure)


def dumbbell_top_bottom(summary, output, keep: int = 10):
    """Slide-sized dumbbell: only the `keep` largest and `keep` smallest gaps.

    The full 50-row chart (dumbbell) is too tall to read on a 16:9 slide; this
    version shows the two ends of the ranking with a divider for the middle.
    """
    gap_column = "town_minus_similar_cost_burdened_pp"
    ranked = summary.sort_values(gap_column).reset_index(drop=True)
    bottom, top = ranked.head(keep), ranked.tail(keep)
    hidden = len(ranked) - 2 * keep
    # Bottom group at y = 0..keep-1, a one-row gap for the divider, then the top group.
    rows = pd.concat([bottom.assign(y=range(keep)),
                      top.assign(y=range(keep + 1, 2 * keep + 1))])

    figure, ax = plt.subplots(figsize=(8, 5.9))
    columns = {"college_town": "town_cost_burdened_pct", "similar_size_city": "similar_cost_burdened_pct",
               "largest_city": "largest_cost_burdened_pct"}
    for row in rows.itertuples():
        values = [getattr(row, c) for c in columns.values()]
        ax.plot([min(values), max(values)], [row.y, row.y], color=GRID, linewidth=2.5, zorder=1)
    for role, column in columns.items():
        label, color, marker = ROLES[role]
        ax.scatter(rows[column], rows["y"], s=55, color=color, marker=marker,
                   edgecolors=SURFACE, linewidths=0.8, label=label, zorder=3)

    labels = [f"{r.state} ({r.town_city.split(' unified')[0]})" for r in rows.itertuples()]
    ax.set_yticks(rows["y"], labels, fontsize=10.5)
    ax.set_ylim(-0.7, 2 * keep + 0.7)
    ax.set_xlim(20, 100)  # room on the right for the gap column
    ax.set_xticks(range(20, 91, 10))

    # Gap column on the right, red when the college town is more burdened.
    ax.text(1.0, 2 * keep + 0.9, "Gap (pts)", transform=ax.get_yaxis_transform(),
            ha="right", va="bottom", fontsize=9.5, color=TEXT_MUTED, fontweight="bold")
    for row in rows.itertuples():
        gap = getattr(row, gap_column)
        ax.text(1.0, row.y, f"{gap + 1e-9:+.1f}", transform=ax.get_yaxis_transform(), ha="right", va="center",
                fontsize=10.5, fontweight="bold", color="#a32b2b" if gap >= 0 else "#104281")

    ax.axhline(keep, color=GRID, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(55, keep, f"  {hidden} states in between (see appendix)  ", ha="center", va="center",
            fontsize=9.5, color=TEXT_MUTED, style="italic", backgroundcolor=SURFACE)

    ax.set_xlabel("Renter households paying 30%+ of income (%)", fontsize=10)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, fontsize=10,
              handletextpad=0.3, columnspacing=1.2, borderaxespad=0.2)
    figure.tight_layout(rect=(0, 0.02, 1, 1))
    figure.text(0.01, 0.01, "Source: U.S. Census Bureau, 2024 ACS five-year estimates (2020–2024), via Census Reporter.",
                fontsize=8, color=TEXT_MUTED)
    figure.savefig(output, dpi=200)
    plt.close(figure)


def dumbbell_two_column(summary, output):
    """All 50 states as two side-by-side 25-row panels, sized for a 16:9 appendix slide."""
    gap_column = "town_minus_similar_cost_burdened_pp"
    ranked = summary.sort_values(gap_column, ascending=False).reset_index(drop=True)
    half = (len(ranked) + 1) // 2
    columns = {"college_town": "town_cost_burdened_pct", "similar_size_city": "similar_cost_burdened_pct",
               "largest_city": "largest_cost_burdened_pct"}

    figure, axes = plt.subplots(1, 2, figsize=(13, 6.45), sharex=True)
    for panel, (ax, start) in enumerate(zip(axes, (0, half))):
        rows = ranked.iloc[start:start + half].copy()
        rows["y"] = range(len(rows) - 1, -1, -1)  # rank 1 at the top
        for row in rows.itertuples():
            values = [getattr(row, c) for c in columns.values()]
            ax.plot([min(values), max(values)], [row.y, row.y], color=GRID, linewidth=2, zorder=1)
        for role, column in columns.items():
            label, color, marker = ROLES[role]
            ax.scatter(rows[column], rows["y"], s=32, color=color, marker=marker,
                       edgecolors=SURFACE, linewidths=0.6, label=label, zorder=3)
        ax.set_yticks(rows["y"], [f"{i}. {r.state} ({r.town_city.split(' unified')[0]})"
                                  for i, r in zip(range(start + 1, start + half + 1), rows.itertuples())],
                      fontsize=8.5)
        for row in rows.itertuples():
            gap = getattr(row, gap_column)
            ax.text(1.0, row.y, f"{gap + 1e-9:+.1f}", transform=ax.get_yaxis_transform(), ha="right",
                    va="center", fontsize=8.5, fontweight="bold", color="#a32b2b" if gap >= 0 else "#104281")
        ax.text(1.0, len(rows) - 0.2, "Gap (pts)", transform=ax.get_yaxis_transform(), ha="right",
                va="bottom", fontsize=8.5, color=TEXT_MUTED, fontweight="bold")
        ax.set_ylim(-0.7, len(rows) - 0.3)
        ax.set_xlim(20, 100)
        ax.set_xticks(range(20, 91, 10))
        ax.set_xlabel("Renter households paying 30%+ of income (%)", fontsize=9)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0)
        if panel == 0:
            ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.02), ncol=3, fontsize=9,
                      handletextpad=0.3, columnspacing=1.2, borderaxespad=0)
    figure.tight_layout(rect=(0, 0.03, 1, 1), w_pad=3)
    figure.text(0.01, 0.01, SOURCE + " Ranked by college town minus similar-size city.",
                fontsize=8, color=TEXT_MUTED)
    figure.savefig(output, dpi=200)
    plt.close(figure)


def main() -> None:
    places = pd.read_csv(DATA_FOLDER / "state_city_comparisons_derived.csv")
    summary = pd.read_csv(DATA_FOLDER / "state_city_pair_summary.csv")
    places = places.merge(load_city_coordinates(), on="geography_id", how="left")
    if places["lat"].isna().any():
        raise ValueError("Some places are missing from the Census Gazetteer file.")
    shapes = load_state_shapes()
    FIGURE_FOLDER.mkdir(parents=True, exist_ok=True)
    by_state = summary.set_index("state")
    saved = []

    def path(name):
        saved.append(FIGURE_FOLDER / name)
        return saved[-1]

    city_map(shapes, places, path("map_study_places.png"))

    limit = 30
    choropleth(
        shapes, by_state["town_minus_similar_cost_burdened_pp"],
        cmap=DIVERGING, norm=TwoSlopeNorm(0, -limit, limit),
        main="College town vs. similar-size city: renter cost burden",
        sub="Red: the college town's renters are more often cost-burdened. Blue: less often.",
        bar_label="College town minus similar-size city (percentage points)",
        output=path("map_burden_gap_similar_city.png"),
        note=f"Colors capped at ±{limit} points.",
    )
    choropleth(
        shapes, by_state["town_minus_largest_cost_burdened_pp"],
        cmap=DIVERGING, norm=TwoSlopeNorm(0, -limit, limit),
        main="College town vs. largest city: renter cost burden",
        sub="Red: the college town's renters are more often cost-burdened. Blue: less often.",
        bar_label="College town minus largest city (percentage points)",
        output=path("map_burden_gap_largest_city.png"),
        note=f"Colors capped at ±{limit} points.",
    )
    choropleth(
        shapes, by_state["town_student_share_pct"],
        cmap=SEQUENTIAL, norm=Normalize(0, 80),
        main="How much of each college town is students?",
        sub="Residents enrolled in college or graduate school, as a share of population",
        bar_label="Resident student share (%)",
        output=path("map_college_town_student_share.png"),
    )
    choropleth(
        shapes, by_state["town_cost_burdened_pct"],
        cmap=SEQUENTIAL, norm=Normalize(40, 85),
        main="Renter cost burden in each state's college town",
        sub="Share of renter households paying 30% or more of income on rent",
        bar_label="Cost-burdened renter households (%)",
        output=path("map_college_town_cost_burden.png"),
    )

    scatter_by_role(
        places, "college_resident_share_pct", "Resident college students (% of population)",
        "More students, more cost-burdened renters",
        "All 150 places; each mark is one place",
        path("scatter_student_share_vs_burden.png"),
        labels=("Storrs", "Kingston", "Durham", "State College"),
    )
    scatter_by_role(
        places, "population", "Total population (log scale)",
        "Population size and renter cost burden",
        "Bigger places are not consistently more burdened",
        path("scatter_population_vs_burden.png"), log_x=True,
        labels=("New York", "Los Angeles", "Storrs", "Kingston", "Middlebury"),
    )
    strip_by_role(places, path("strip_burden_by_role.png"))
    dumbbell(summary, path("dumbbell_state_burden.png"))
    dumbbell_top_bottom(summary, path("dumbbell_state_burden_top_bottom.png"))
    dumbbell_two_column(summary, path("dumbbell_state_burden_all_two_column.png"))

    for graph in saved:
        print(f"Saved {graph.relative_to(PROJECT_FOLDER)}")


if __name__ == "__main__":
    main()

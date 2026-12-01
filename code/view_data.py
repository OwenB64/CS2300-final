"""Create descriptive plots for the college-town comparison.

Run ``python code/analyze_college_towns.py`` first to refresh the derived CSVs,
then run this script to save the three graphs in ``figures/``.

The comparisons follow obsidian_notes/Coaching Notes.md: four selected college
towns, two nearby cities for each town, resident student share, population, and
renter cost burden. The plots are descriptive; they do not fit trend lines or
estimate correlation.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd


PROJECT_FOLDER = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_FOLDER / "data"
FIGURE_FOLDER = PROJECT_FOLDER / "figures"

DERIVED_FILE = DATA_FOLDER / "college_town_comparisons_derived.csv"
PAIRS_FILE = DATA_FOLDER / "college_town_pair_summary.csv"

COLLEGE_TOWN_COLOR = "#0E7776"
NEARBY_CITY_COLOR = "#C87939"
GRID_COLOR = "#D9E1E4"
TEXT_COLOR = "#263B49"

ROLE_LABELS = {
    "college_town": "College town",
    "neighboring_city": "Nearby city",
}
ROLE_COLORS = {
    "college_town": COLLEGE_TOWN_COLOR,
    "neighboring_city": NEARBY_CITY_COLOR,
}
# One marker shape per college-town area, shared by the town and its two
# nearby cities so readers can see which places are compared.
PAIR_MARKERS = {
    "Auburn area": "o",
    "Athens area": "s",
    "Manhattan area": "^",
    "Blacksburg area": "D",
}
PAIR_LABELS = {
    "Auburn area": "Auburn, AL area",
    "Athens area": "Athens, GA area",
    "Manhattan area": "Manhattan, KS area",
    "Blacksburg area": "Blacksburg, VA area",
}


def short_city_name(city: str) -> str:
    """Use the familiar city name for the Athens-Clarke County geography."""
    if city.startswith("Athens-Clarke County"):
        return "Athens"
    return city


def load_study_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the derived data and retain the 4 towns and 8 nearby cities."""
    missing = [path for path in (DERIVED_FILE, PAIRS_FILE) if not path.is_file()]
    if missing:
        paths = "\n".join(str(path) for path in missing)
        raise FileNotFoundError(
            "Derived comparison files are missing. Run "
            "'python code/analyze_college_towns.py' first. Missing files:\n"
            f"{paths}"
        )

    places = pd.read_csv(DERIVED_FILE)
    pairs = pd.read_csv(PAIRS_FILE)

    # Missouri remains in the project data as context, outside this comparison.
    places = places.loc[places["pair"] != "Missouri-context"].copy()
    places["plot_city"] = places["city"].map(short_city_name)
    pairs["plot_town"] = pairs["college_town"].map(short_city_name)
    pairs = pairs.sort_values(["pair", "comparison_number"]).reset_index(drop=True)
    role_counts = places["role"].value_counts().to_dict()
    if role_counts != {"neighboring_city": 8, "college_town": 4} or len(pairs) != 8:
        raise ValueError(
            "The graph inputs should contain four college towns, eight nearby "
            "cities, and eight matched comparisons. Check the project CSVs."
        )
    return places, pairs


def make_scatter_plot(
    places: pd.DataFrame,
    *,
    title: str,
    x_column: str,
    x_label: str,
    output_file: Path,
    x_scale: float = 1.0,
    x_limit: tuple[float, float] | None = None,
    label_offsets: dict[str, tuple[int, int]],
) -> None:
    """Plot one note-specified measure against renter cost burden."""
    figure, ax = plt.subplots(figsize=(10, 6.5))

    # Shape = which college-town area (a town and its two nearby cities);
    # color = college town vs. nearby city.
    for pair, marker in PAIR_MARKERS.items():
        for role in ("college_town", "neighboring_city"):
            group = places.loc[(places["pair"] == pair) & (places["role"] == role)]
            ax.scatter(
                group[x_column] / x_scale,
                group["rent_cost_burdened_share_pct"],
                marker=marker,
                color=ROLE_COLORS[role],
                s=95,
                edgecolors="white",
                linewidths=0.8,
                zorder=3,
            )

    label_places = places.copy()
    label_places["plot_x"] = label_places[x_column] / x_scale
    for row in label_places.itertuples(index=False):
        label = row.plot_city
        offset = label_offsets.get(label, (5, 5))
        ax.annotate(
            label,
            (row.plot_x, row.rent_cost_burdened_share_pct),
            xytext=offset,
            textcoords="offset points",
            ha="left" if offset[0] >= 0 else "right",
            va="center",
            fontsize=8,
            color=TEXT_COLOR,
        )

    ax.set_title(title, loc="left", color=TEXT_COLOR, fontsize=13, fontweight="bold")
    ax.set_xlabel(x_label)
    ax.set_ylabel("Renter households paying 30% or more of income (%)")
    color_handles = [
        Line2D([], [], linestyle="", marker="o", markersize=9, color=ROLE_COLORS[role],
               label=ROLE_LABELS[role])
        for role in ("college_town", "neighboring_city")
    ]
    shape_handles = [
        Line2D([], [], linestyle="", marker=marker, markersize=9, color="#7A8A94",
               label=PAIR_LABELS[pair])
        for pair, marker in PAIR_MARKERS.items()
    ]
    color_legend = ax.legend(handles=color_handles, title="Color", frameon=False,
                             loc="lower right", bbox_to_anchor=(1.0, 0.0))
    ax.add_artist(color_legend)
    ax.legend(handles=shape_handles, title="Shape = area", frameon=False,
              loc="lower right", bbox_to_anchor=(0.80, 0.0))
    ax.grid(axis="both", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    if x_limit is not None:
        ax.set_xlim(*x_limit)
    ax.set_ylim(20, 70)
    figure.text(
        0.01,
        0.01,
        "Source: U.S. Census Bureau, 2024 ACS five-year estimates (2020–2024). Selected localities; descriptive comparison.",
        fontsize=8,
        color=TEXT_COLOR,
    )
    figure.tight_layout(rect=(0, 0.035, 1, 1))
    figure.savefig(output_file, dpi=180, bbox_inches="tight")
    plt.close(figure)


def make_paired_burden_plot(pairs: pd.DataFrame, output_file: Path) -> None:
    """Plot each college-town cost-burden rate minus its nearby city rate."""
    labels = [f"{row.plot_town} vs. {row.neighboring_city}" for row in pairs.itertuples()]
    differences = pairs["cost_burden_difference_pp"]
    colors = [COLLEGE_TOWN_COLOR if value >= 0 else NEARBY_CITY_COLOR for value in differences]

    figure, ax = plt.subplots(figsize=(10, 6.5))
    y_positions = range(len(pairs))
    ax.barh(y_positions, differences, color=colors, height=0.62)
    ax.axvline(0, color=TEXT_COLOR, linewidth=0.9)
    ax.set_yticks(list(y_positions), labels)
    ax.invert_yaxis()
    ax.set_xlabel(
        "Difference in cost-burden rate (percentage points; town minus nearby city)\n"
        "Positive values mean higher burden in the college town."
    )
    ax.set_title(
        "Renter cost-burden differences within matched pairs",
        loc="left",
        color=TEXT_COLOR,
        fontsize=13,
        fontweight="bold",
    )
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)

    for y_position, difference in zip(y_positions, differences):
        ax.annotate(
            f"{difference:+.1f}",
            (difference, y_position),
            xytext=(4 if difference >= 0 else -4, 0),
            textcoords="offset points",
            ha="left" if difference >= 0 else "right",
            va="center",
            fontsize=9,
            color=TEXT_COLOR,
        )

    figure.text(
        0.01,
        0.01,
        "Source: U.S. Census Bureau, 2024 ACS five-year estimates (2020–2024). Selected localities; descriptive comparison.",
        fontsize=8,
        color=TEXT_COLOR,
    )
    figure.tight_layout(rect=(0, 0.035, 1, 1))
    figure.savefig(output_file, dpi=180, bbox_inches="tight")
    plt.close(figure)


def main() -> None:
    places, pairs = load_study_data()
    FIGURE_FOLDER.mkdir(parents=True, exist_ok=True)

    student_offsets = {
        "Auburn": (6, 7),
        "Athens": (-6, 9),
        "Manhattan": (-5, -12),
        "Blacksburg": (-7, 7),
        "Opelika": (6, -13),
        "Tuskegee": (6, -11),
        "Watkinsville": (6, -4),
        "Winterville": (6, 7),
        "Junction City": (6, -13),
        "Wamego": (6, -10),
        "Christiansburg": (6, 8),
        "Radford": (6, 7),
    }
    population_offsets = {
        "Auburn": (-4, 8),
        "Athens": (6, 8),
        "Manhattan": (6, -10),
        "Blacksburg": (6, 8),
        "Opelika": (6, 7),
        "Tuskegee": (6, -12),
        "Watkinsville": (6, -6),
        "Winterville": (6, 8),
        "Junction City": (6, -13),
        "Wamego": (6, -10),
        "Christiansburg": (6, 8),
        "Radford": (6, 7),
    }

    student_share_plot = FIGURE_FOLDER / "resident_student_share_vs_cost_burden.png"
    population_plot = FIGURE_FOLDER / "population_vs_cost_burden.png"
    paired_burden_plot = FIGURE_FOLDER / "paired_cost_burden_differences.png"

    make_scatter_plot(
        places,
        title="Resident student share and renter cost burden",
        x_column="college_resident_share_pct",
        x_label="Resident college students (% of population)",
        output_file=student_share_plot,
        x_limit=(0, 60),
        label_offsets=student_offsets,
    )
    make_scatter_plot(
        places,
        title="Total population and renter cost burden",
        x_column="population",
        x_label="Total population (thousands)",
        output_file=population_plot,
        x_scale=1000,
        x_limit=(0, 140),
        label_offsets=population_offsets,
    )
    make_paired_burden_plot(pairs, paired_burden_plot)

    for graph_path in (student_share_plot, population_plot, paired_burden_plot):
        print(f"Saved {graph_path.relative_to(PROJECT_FOLDER)}")


if __name__ == "__main__":
    main()

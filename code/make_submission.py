"""Build the Canvas submission zip for the CS2300 final.

Run:  python code/make_submission.py
Output: CS2300_Final_Submission.zip in the project folder.

The zip contains the slide deck, the notebook (obsidian_notes/, including
Report Summary.md and Running Log.md), the code/ folder, the data/ folder,
figures/ (additional results), the speaker script, and README/pyproject.

The raw Census Reporter API cache (data/census_reporter_cache/, ~40 MB) and the
map downloads (data/map_cache/) are too large to submit, so this script writes
short snippets of them to data/raw_samples/ and includes those instead.
"""

import json
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DATA = PROJECT / "data"
SAMPLES = DATA / "raw_samples"
ZIP_PATH = PROJECT / "CS2300_Final_Submission.zip"

INCLUDE = [
    "CS2300_Final_Presentation.pptx",
    "README.md",
    "speaker_script.md",
    "pyproject.toml",
    "uv.lock",
    "obsidian_notes",
    "code",
    "data",
    "figures",
]
SKIP_PARTS = {"census_reporter_cache", "map_cache", "__pycache__", ".obsidian"}
SKIP_NAMES = {".DS_Store", ".gitkeep", "workspace.json"}


def write_raw_samples() -> None:
    """Save small, readable excerpts of the large raw downloads."""
    SAMPLES.mkdir(exist_ok=True)

    # One state's API response, cut down to its first two places.
    cache_file = DATA / "census_reporter_cache" / "acs2024_5yr_01.json"
    if cache_file.exists():
        response = json.loads(cache_file.read_text())
        first_ids = list(response["data"])[:2]
        excerpt = {
            "_note": (
                f"Excerpt of {cache_file.relative_to(PROJECT)} (Alabama), the raw "
                "Census Reporter API response saved by code/build_state_dataset.py. "
                f"Only 2 of {len(response['data'])} places are kept; other states "
                "have the same structure."
            ),
            "data": {geo: response["data"][geo] for geo in first_ids},
            "geography": {
                geo: response["geography"][geo]
                for geo in first_ids
                if geo in response.get("geography", {})
            },
            "other_top_level_keys": [k for k in response if k not in ("data", "geography")],
        }
        (SAMPLES / "census_reporter_api_excerpt.json").write_text(
            json.dumps(excerpt, indent=2)
        )

    # First lines of the Census Gazetteer place file used for map coordinates.
    gazetteer_zip = DATA / "map_cache" / "2024_Gaz_place_national.zip"
    if gazetteer_zip.exists():
        with zipfile.ZipFile(gazetteer_zip) as archive:
            name = archive.namelist()[0]
            lines = archive.read(name).decode("utf-8", "replace").splitlines()[:6]
        (SAMPLES / "gazetteer_place_first_lines.txt").write_text("\n".join(lines) + "\n")


def should_include(path: Path) -> bool:
    rel_parts = path.relative_to(PROJECT).parts
    return not (SKIP_PARTS & set(rel_parts)) and path.name not in SKIP_NAMES


def main() -> None:
    write_raw_samples()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry in INCLUDE:
            path = PROJECT / entry
            files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
            for file in files:
                if should_include(file):
                    archive.write(file, Path("CS2300_Final") / file.relative_to(PROJECT))
    size_mb = ZIP_PATH.stat().st_size / 1_000_000
    print(f"Wrote {ZIP_PATH.name} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()

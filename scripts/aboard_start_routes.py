#!/usr/bin/env python3
"""Writes the canonical corpus's `sailing-aboard` routes: the `sailing-sea` routes reversed.

For each sea-charting spot the `sailing-sea` routes sail to, a route starts there aboard a boat and
goes to the land place that route started from. Each account setup starts aboard the smallest of its
boats that could be there: one whose hull fits on a tile near the spot (the sailing layer's fits bit
for its kind), that has the part the water needs, and that hazards it has no part for don't shut in.
A setup with no such boat gets no route there, as its player couldn't be there.

The parts each setup has are the best its Sailing and Construction levels build (see
sailing_accounts.py). A raft takes no part for fetid or crystal-flecked water: it has no room for an
inoculation station and no keel. It can carry the eternal brazier, for icy water.

Routes already tagged `sailing-aboard` are replaced; the rest of the corpus is kept as it is.

Usage:
  aboard_start_routes.py CHARTING_TSV COLLISION_MAP_ZIP [ROUTES_JSON]
"""

import json
import sys

from sailing_accounts import AREA_BITS, KINDS, SETUP_AREAS, Sea, Tile
from sea_target_routes import (
    STARTS,
    best_path_commit,
    by_task,
    charting_places,
    charting_source,
    routes_path,
    sea_numbers,
)

TIER = "sailing-aboard"


def aboard_starts(
    sea: Sea, spot: Tile, skipped: dict[str, int]
) -> dict[tuple[str, Tile], list[str]]:
    """Return the setups by the boat and tile each starts on at spot; setups alike share one.

    Each setup starts aboard its smallest boat that could be there. One with none is counted in
    skipped.
    """
    starts = {}
    for setup in SETUP_AREAS:
        for kind in KINDS:
            tile = sea.start_tile(kind, setup, spot)
            if tile is not None:
                starts.setdefault((kind, tile), []).append(setup)
                break
        else:
            skipped[setup] += 1
    return starts


def skipped_note(skipped: dict[str, int]) -> str:
    """Return how many spots each setup had no boat for."""
    return ", ".join(f"{setup} {n}" for setup, n in skipped.items())


def main() -> None:
    """Replace the corpus's `sailing-aboard` routes with one from each sea-charting spot at sea."""
    tsv, zip_path, path = sys.argv[1], sys.argv[2], routes_path(sys.argv)
    commit = best_path_commit(tsv)
    numbers = sea_numbers(zip_path)
    sea = Sea(numbers)
    routes = [r for r in json.loads(path.read_text()) if TIER not in r.get("tiers", [])]
    spots, written, skipped = 0, 0, dict.fromkeys(SETUP_AREAS, 0)
    for line_no, task, text, sea_name, x, y, plane in by_task(charting_places(tsv)):
        if plane != 0 or not numbers.get((x, y), 0) & AREA_BITS:
            continue
        # The land place the sailing-sea route to this spot starts from
        land_name, land = STARTS[spots % len(STARTS)]
        spots += 1
        for (kind, tile), setups in aboard_starts(sea, (x, y), skipped).items():
            written += 1
            source = charting_source(commit, line_no, task, text)
            route = {
                "id": f"sailing-aboard-{written:04d}",
                "name": f"{sea_name} (aboard a {kind}) → {land_name}: from {text} (sea charting)",
                "start": [tile[0], tile[1], 0],
                "target": list(land),
                "startName": f"{sea_name} sea charting task {task}, aboard a {kind}",
                "targetName": land_name,
                "startSource": f"{source}, nearest tile a {kind} fits",
                "targetSource": "corpus start, reused as the sailing-sea route's start",
                "allowTransports": True,
                "tiers": [TIER],
                "aboard": kind,
            }
            if len(setups) < len(SETUP_AREAS):
                route["profiles"] = setups
            routes.append(route)
    path.write_text(json.dumps(routes, indent=2, ensure_ascii=False) + "\n")
    print(
        f"{written} routes from {spots} spots written to {path}; "
        f"setups with no boat that could be there: {skipped_note(skipped)}"
    )


if __name__ == "__main__":
    main()

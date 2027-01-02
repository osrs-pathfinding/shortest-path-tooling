#!/usr/bin/env python3
"""Writes the canonical corpus's `sailing-aboard-to-mooring` routes: from aboard to a mooring.

Pairs are drawn, seeded, from the sea-charting spots the `sailing-sea` routes sail to and the land
tiles of the plugin's moorings, so routes go to islands only a boat reaches as well as to the
mainland. Each account setup starts aboard the smallest of its boats that could be at the spot, as
the `sailing-aboard` routes do; a setup with none gets no route. A route's `negativeProfiles` are
the setups without the level or quests to moor there and no other way in (sailing_accounts.py).

Routes already tagged `sailing-aboard-to-mooring` are replaced; the rest of the corpus is kept as
it is.

Usage:
  aboard_to_mooring_routes.py CHARTING_TSV COLLISION_MAP_ZIP MOORINGS_TSV [ROUTES_JSON]

MOORINGS_TSV is the plugin's src/main/resources/sailing/moorings.tsv.
"""

import json
import random
import sys
from pathlib import Path

from aboard_start_routes import aboard_starts, skipped_note
from sailing_accounts import (
    AREA_BITS,
    SETUP_AREAS,
    Sea,
    can_reach_mooring,
    expectation,
    moorings,
)
from sea_target_routes import by_task, charting_places, sea_numbers

TIER = "sailing-aboard-to-mooring"
PAIRS = 300
SEED = 20261209
# The corpus to write, after the three inputs
ROUTES_ARG = 4
ROUTES_JSON = "corpus/corpus/routes-v1.json"


def main() -> None:
    """Replace the corpus's `sailing-aboard-to-mooring` routes with seeded pairs."""
    tsv, zip_path, moorings_tsv = sys.argv[1], sys.argv[2], sys.argv[3]
    path = Path(sys.argv[ROUTES_ARG] if len(sys.argv) > ROUTES_ARG else ROUTES_JSON)
    numbers = sea_numbers(zip_path)
    sea = Sea(numbers)
    spots = [
        p
        for p in by_task(charting_places(tsv))
        if p[6] == 0 and numbers.get((p[4], p[5]), 0) & AREA_BITS
    ]
    targets = moorings(moorings_tsv)
    rng = random.Random(SEED)  # noqa: S311 - a repeatable draw, not a secret
    pairs = [(rng.randrange(len(spots)), rng.randrange(len(targets))) for _ in range(PAIRS)]
    routes = [r for r in json.loads(path.read_text()) if TIER not in r.get("tiers", [])]
    written, skipped = 0, dict.fromkeys(SETUP_AREAS, 0)
    for a, b in pairs:
        _, task, text, sea_name, x, y, _ = spots[a]
        target = targets[b]
        for (kind, tile), setups in aboard_starts(sea, (x, y), skipped).items():
            written += 1
            route = {
                "id": f"{TIER}-{written:04d}",
                "name": f"{sea_name} (aboard a {kind}) → {target.name} mooring",
                "start": [tile[0], tile[1], 0],
                "target": list(target.land),
                "startName": f"{sea_name} sea charting task {task}, aboard a {kind}",
                "targetName": f"{target.name} mooring",
                "startSource": f"sea charting task {task} ({text}), nearest tile a {kind} fits",
                "targetSource": "the plugin's sailing/moorings.tsv, land tile",
                "allowTransports": True,
                "tiers": [TIER],
                "aboard": kind,
            }
            if len(setups) < len(SETUP_AREAS):
                route["profiles"] = setups
            route |= expectation([s for s in setups if not can_reach_mooring(s, target)])
            routes.append(route)
    path.write_text(json.dumps(routes, indent=2, ensure_ascii=False) + "\n")
    print(
        f"{written} routes from {len(pairs)} pairs written to {path}; "
        f"setups with no boat that could be at the start: {skipped_note(skipped)}"
    )


if __name__ == "__main__":
    main()

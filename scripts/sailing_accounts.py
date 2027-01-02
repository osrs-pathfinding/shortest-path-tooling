"""What each canonical account can do at sea, for the corpus's sailing routes.

The facts are the game's, not the pathfinder's: the levels and quests CanonicalAccounts gives each
account (tests/test_sailing_accounts.py checks they agree), the parts those levels build, and what
each mooring needs. A route that fails where these say it can be done is a finding.
"""

import math
from pathlib import Path
from typing import NamedTuple

type Tile = tuple[int, int]

# The low bits of a sailing layer number: the tile's area code, 0 off the sea
AREA_BITS = 7
# Area codes in the sailing layer: 1 open water, then 2 + each SeaArea's ordinal
OPEN, TEMPOR_TANTRUM, FETID, CRYSTALLINE, KELP, NORTHERN = 1, 2, 3, 4, 5, 6
KINDS = ["raft", "skiff", "sloop"]
FITS_SHIFT = 3
# The restricted areas each setup's parts let its boats enter: the best its Sailing and Construction
# levels build (AccountPathfinderConfig.PART_LEVELS)
SETUP_AREAS = {
    "early": {TEMPOR_TANTRUM, FETID},
    "mid": {TEMPOR_TANTRUM, FETID, CRYSTALLINE, KELP},
    "end": {TEMPOR_TANTRUM, FETID, CRYSTALLINE, KELP, NORTHERN},
    "maxed": {TEMPOR_TANTRUM, FETID, CRYSTALLINE, KELP, NORTHERN},
}
# The restricted areas a raft can never take a part for
NO_RAFT_PART = {FETID, CRYSTALLINE}
# How far from a spot a boat's tile may be, in tiles
REACH = 8
# A tile of the open sea off Port Sarim that every boat fits on
HARBOUR = (3052, 3188)

SAILING_LEVELS = {"early": 60, "mid": 75, "end": 85, "maxed": 99}
# The quests moorings ask for that a setup hasn't finished, by the name or the progress varbit
# moorings.tsv gives them. No canonical account has a quest merely started.
QUEST_VARBITS = {
    "18321>0": "Troubled Tortugans",
    "18335>0": "The Red Reef",
    "15759>0": "Fallen From Grace",
}
# Varbits of places every canonical account has visited (Kourend and Varlamore)
VISITED_VARBITS = {"4897>0", "9650>0"}
UNFINISHED_QUESTS = {
    "early": {
        "Fallen From Grace",
        "Lunar Diplomacy",
        "Making Friends with My Arm",
        "Royal Trouble",
        "Song of the Elves",
        "Swan Song",
        "The Fremennik Isles",
        "The Red Reef",
        "Troubled Tortugans",
    },
    "mid": {"Fallen From Grace", "Lunar Diplomacy", "Royal Trouble", "The Red Reef"},
    "end": set(),
    "maxed": set(),
}
# Setups that can't moor at a place but have another way there
OTHER_WAYS = {
    "Rellekka": {"early"},  # on foot
    "Port Tyras": {"early"},  # charter ship, and on foot after Regicide
    "Jatizso": {"early"},  # ferry from Rellekka
    "Neitiznot": {"early"},  # ferry from Rellekka
    "Waterbirth Island": {"early"},  # ferry from Rellekka
    "Etceteria": {"early", "mid"},  # ferry from Rellekka to Miscellania
    "Buccaneers' Haven": {"mid"},  # rowboat from the Pirates' Cove
    "Weiss": {"mid"},  # icy basalt, after Making Friends with My Arm
    "Red Rock": {"mid"},  # Sailors' amulet
    "Grimstone": {"mid", "end"},  # fairy ring D L P, once visited
}


def expectation(setups: list[str]) -> dict[str, list[str]]:
    """Return the route field naming the setups that can't do a route: none when all can."""
    return {"negativeProfiles": setups} if setups else {}


class Mooring(NamedTuple):
    """A mooring's name, land tile, Sailing level, and the quests and varbits it asks for."""

    name: str
    land: tuple[int, int, int]
    level: int
    quests: list[str]
    varbits: list[str]


def moorings(tsv: str) -> list[Mooring]:
    """Return the moorings of the plugin's moorings.tsv, in its order."""
    lines = Path(tsv).read_text().splitlines()
    header = lines[0].removeprefix("# ").split("\t")
    out = []
    for line in lines:
        if line.startswith("#") or not line.strip():
            continue
        row = dict(zip(header, line.split("\t"), strict=False))
        x, y, plane = map(int, row["Land"].split())
        level, skill = row["Skills"].split()
        if skill != "Sailing":
            msg = f"{row['Name']}: unknown skill requirement {row['Skills']}"
            raise ValueError(msg)
        quests = [q for q in row.get("Quests", "").split(";") if q]
        varbits = [v for v in row.get("Varbits", "").split(";") if v]
        out.append(Mooring(row["Name"], (x, y, plane), int(level), quests, varbits))
    return out


def can_moor(setup: str, mooring: Mooring) -> bool:
    """Return whether the setup has the level and quests to moor there."""
    quests = mooring.quests + [
        QUEST_VARBITS[v] for v in mooring.varbits if v not in VISITED_VARBITS
    ]
    return SAILING_LEVELS[setup] >= mooring.level and UNFINISHED_QUESTS[setup].isdisjoint(quests)


def can_reach_mooring(setup: str, mooring: Mooring) -> bool:
    """Return whether the setup can get to the mooring's land, by its own boat or another way."""
    return can_moor(setup, mooring) or setup in OTHER_WAYS.get(mooring.name, set())


class Sea:
    """The sailing layer's sea tiles, and which of them each setup's boats could be on."""

    def __init__(self, numbers: dict[Tile, int], harbour: Tile = HARBOUR) -> None:
        """Take the tiles' numbers, and a tile of open sea every boat can sail from."""
        self.numbers = numbers
        self.harbour = harbour
        self._sailed: dict[tuple[str, frozenset[int] | None], set[Tile]] = {}

    def can_enter(self, kind: str, setup: str, area: int) -> bool:
        """Return whether the setup's boat of this kind may be in water of this area code."""
        return area in self._areas(kind, setup)

    def start_tile(self, kind: str, setup: str, spot: Tile) -> Tile | None:
        """Return the tile nearest spot that the setup's boat of this kind could be on, or None.

        Its hull fits there, its parts allow the water, and restricted water it has no part for
        doesn't cut the tile off from the open sea.
        """
        best = None
        for dx in range(-REACH, REACH + 1):
            for dy in range(-REACH, REACH + 1):
                tile = (spot[0] + dx, spot[1] + dy)
                d = math.hypot(dx, dy)
                if (
                    d <= REACH
                    and (best is None or d < best[0])
                    and self._fits(kind, tile)
                    and self.can_enter(kind, setup, self.numbers[tile] & AREA_BITS)
                    and not self._cut_off(kind, setup, tile)
                ):
                    best = (d, tile)
        return None if best is None else best[1]

    def can_reach(self, setup: str, spot: Tile) -> bool:
        """Return whether the setup has a boat that can get near spot.

        A spot no hull fits near isn't the account's doing, so it counts as one it can reach.
        """
        if all(self._nowhere_fits(kind, spot) for kind in KINDS):
            return True
        return any(self.start_tile(kind, setup, spot) is not None for kind in KINDS)

    def _areas(self, kind: str, setup: str) -> frozenset[int]:
        areas = SETUP_AREAS[setup] | {OPEN}
        return frozenset(areas - NO_RAFT_PART if kind == "raft" else areas)

    def _fits(self, kind: str, tile: Tile) -> bool:
        return bool(self.numbers.get(tile, 0) & (1 << (FITS_SHIFT + KINDS.index(kind))))

    def _nowhere_fits(self, kind: str, spot: Tile) -> bool:
        return not any(
            self._fits(kind, (spot[0] + dx, spot[1] + dy))
            for dx in range(-REACH, REACH + 1)
            for dy in range(-REACH, REACH + 1)
            if math.hypot(dx, dy) <= REACH
        )

    def _cut_off(self, kind: str, setup: str, tile: Tile) -> bool:
        # Water no boat of the kind sails to, whatever its parts, is left for the pathfinder to show
        # (asked second: most tiles are ones the setup's boat sails to)
        return tile not in self._sailed_to(
            kind, self._areas(kind, setup)
        ) and tile in self._sailed_to(kind, None)

    def _sailed_to(self, kind: str, areas: frozenset[int] | None) -> set[Tile]:
        """Return the tiles a boat of the kind sails to from the harbour, in areas or in any."""
        key = (kind, areas)
        if key not in self._sailed:
            bit = 1 << (FITS_SHIFT + KINDS.index(kind))
            open_to = {
                tile
                for tile, number in self.numbers.items()
                if number & bit and (areas is None or number & AREA_BITS in areas)
            }
            if self.harbour not in open_to:
                msg = f"a {kind} doesn't fit at the harbour tile {self.harbour}"
                raise ValueError(msg)
            open_to.remove(self.harbour)
            reached, stack = {self.harbour}, [self.harbour]
            while stack:
                x, y = stack.pop()
                for tile in (
                    (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1),
                    (x + 1, y + 1), (x + 1, y - 1), (x - 1, y + 1), (x - 1, y - 1),
                ):  # fmt: skip
                    if tile in open_to:
                        open_to.remove(tile)
                        reached.add(tile)
                        stack.append(tile)
            self._sailed[key] = reached
        return self._sailed[key]

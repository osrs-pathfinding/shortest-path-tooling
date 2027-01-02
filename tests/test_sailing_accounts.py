"""Pins for ``scripts/sailing_accounts.py``: who can sail and moor where.

The account facts it repeats must agree with ``CanonicalAccounts``.
"""

import re
from pathlib import Path

import pytest

import sailing_accounts as sa

ACCOUNTS = Path(__file__).resolve().parent.parent / (
    "accounts/src/main/java/shortestpath/accounts/canonical/CanonicalAccounts.java"
)
ALL_FIT = 0b111 << sa.FITS_SHIFT


def mooring(name: str, level: int, quests: str = "", varbits: str = "") -> sa.Mooring:
    return sa.Mooring(
        name,
        (1, 1, 0),
        level,
        quests.split(";") if quests else [],
        varbits.split(";") if varbits else [],
    )


def strip(*areas: int) -> sa.Sea:
    """Return a one-tile-wide channel of 20 tiles of each area in turn, sailed from its west end."""
    numbers = {(x, 0): areas[x // 20] | ALL_FIT for x in range(20 * len(areas))}
    return sa.Sea(numbers, (0, 0))


def method(source: str, name: str) -> str:
    """Return the body of a private static method of CanonicalAccounts."""
    found = re.search(rf"private static \S.* {name}\(\) \{{(.*?)\n    \}}", source, re.DOTALL)
    assert found, name
    return str(found[1])


@pytest.mark.parametrize("setup", ["early", "mid", "end"])
def test_sailing_levels_agree_with_the_canonical_accounts(setup: str) -> None:
    levels = method(ACCOUNTS.read_text(), f"{setup}Levels")
    found = re.search(r"entry\(Skill\.SAILING, (\d+)\)", levels)
    assert found
    assert int(found[1]) == sa.SAILING_LEVELS[setup]


@pytest.mark.parametrize(
    ("setup", "quests"), [("early", "earlyQuests"), ("mid", "progressedQuests")]
)
def test_unfinished_quests_agree_with_the_canonical_accounts(setup: str, quests: str) -> None:
    finished = set(re.findall(r"Quest\.(\w+)", method(ACCOUNTS.read_text(), quests)))
    asked = set().union(*sa.UNFINISHED_QUESTS.values())
    unfinished = {q for q in asked if q.upper().replace("'", "").replace(" ", "_") not in finished}
    assert unfinished == sa.UNFINISHED_QUESTS[setup]


def test_a_mooring_needs_its_level_and_quests() -> None:
    assert not sa.can_reach_mooring("early", mooring("Ynysdail", 73))
    assert sa.can_reach_mooring("mid", mooring("Ynysdail", 73))
    conch = mooring("The Summer Shore", 45, varbits="18321>0")
    assert not sa.can_reach_mooring("early", conch)
    assert sa.can_reach_mooring("mid", conch)
    assert not sa.can_reach_mooring("mid", mooring("Lunar Isle", 76, "Lunar Diplomacy"))


def test_another_way_in_makes_up_for_not_mooring() -> None:
    rellekka = mooring("Rellekka", 62, "The Fremennik Trials")
    assert not sa.can_moor("early", rellekka)
    assert sa.can_reach_mooring("early", rellekka)


def test_an_unknown_varbit_is_an_error() -> None:
    with pytest.raises(KeyError):
        sa.can_moor("maxed", mooring("New", 1, varbits="99999>0"))


def test_hazard_water_needs_its_part() -> None:
    sea = strip(sa.OPEN, sa.NORTHERN)
    assert not sea.can_reach("early", (35, 0))
    assert not sea.can_reach("mid", (35, 0))
    assert sea.can_reach("end", (35, 0))
    # Near enough to the open water it can sail to
    assert sea.start_tile("raft", "early", (22, 0)) == (19, 0)


def test_open_water_shut_in_by_a_hazard_is_out_of_reach() -> None:
    sea = strip(sa.OPEN, sa.NORTHERN, sa.OPEN)
    assert sea.start_tile("raft", "early", (50, 0)) is None
    assert sea.start_tile("raft", "end", (50, 0)) == (50, 0)


def test_a_raft_never_enters_fetid_water() -> None:
    sea = strip(sa.OPEN, sa.FETID)
    assert sea.start_tile("raft", "maxed", (35, 0)) is None
    assert sea.start_tile("skiff", "early", (35, 0)) == (35, 0)


def test_a_spot_no_hull_fits_near_is_not_marked_against_the_account() -> None:
    assert strip(sa.OPEN).can_reach("early", (100, 100))


def test_moorings_are_read_by_column(tmp_path: Path) -> None:
    tsv = tmp_path / "moorings.tsv"
    tsv.write_text(
        "# Name\tLand\tBerth\tSkills\tQuests\tVarbits\n# note\n"
        "Last Light\t2851 2326 0\t2848 2326 0\t52 Sailing\t\t18335>0\n"
    )
    assert sa.moorings(str(tsv)) == [sa.Mooring("Last Light", (2851, 2326, 0), 52, [], ["18335>0"])]

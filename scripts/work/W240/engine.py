"""Exact prefix census and conservative forecasts for a frozen training bank."""

import ctypes
import itertools
from functools import lru_cache

from source import ROOT, model

import force
import oracle
import slots
from run import consensus, verified_menu


BULK = ROOT / "generated/work_W240"
RESULT = ROOT / "results/work/W240"
MODES = ("shared", "separate")
FLAGS = (1, 2)


@lru_cache(maxsize=1)
def native():
    library = ctypes.CDLL(str(BULK / "menu.so"))
    screen = library.screen
    screen.argtypes = [ctypes.c_char_p] * 4 + [ctypes.c_int] * 7
    screen.restype = None
    return screen


def flatten(rows):
    return bytes(itertools.chain.from_iterable(rows))


def encode(rows, alphabet):
    ranks = {ch: index for index, ch in enumerate(alphabet)}
    return tuple(tuple(ranks[ch] for ch in row) for row in rows)


def census(bank, wire, menu, size, n):
    """Compare every bank-by-schedule decision with an equality-pattern test."""
    panels, width = len(wire), len(wire[0])
    assert 0 < size <= 83 and 0 < panels * width < 65535
    assert all(len(entry) == panels and all(len(row) == width for row in entry) for entry in bank)
    assert all(len(row) == width for row in wire)
    assert all(0 <= glyph < size for row in wire for glyph in row)
    assert all(0 <= p < n for entry in bank for row in entry for p in row)
    args = (flatten(wire), b"".join(flatten(rows) for rows in bank), flatten(menu))
    shape = (size, n, panels, width, len(bank), len(menu))
    fits = ctypes.create_string_buffer(len(bank) * len(menu))
    audit = ctypes.create_string_buffer(len(bank) * len(menu))
    native()(*args, fits, *shape, 0)
    native()(*args, audit, *shape, 1)
    decisions = fits.raw
    assert decisions == audit.raw and set(decisions) <= {0, 2, 3}
    by_mode = {name: [[] for _ in bank] for name in MODES}
    for i, status in enumerate(decisions):
        if status:
            member, index = divmod(i, len(menu))
            by_mode["separate"][member].append(index)
            if status & FLAGS[0]:
                by_mode["shared"][member].append(index)
    return by_mode


def checked_bindings(cribs, wire, schedule, size, n):
    direct = oracle.scan(cribs, wire, schedule, size)
    assert direct == slots.scan(cribs, wire, schedule, size, n)
    conflict, bindings = direct
    assert conflict is None
    return bindings


def binding_replays(bank, wire, menu, fits, size, n):
    @lru_cache(maxsize=None)
    def panel_replay(panel, crib, index):
        return checked_bindings([crib], [wire[panel]], menu[index], size, n)

    shared = separate = 0
    for member, cribs in enumerate(bank):
        for index in fits["shared"][member]:
            checked_bindings(cribs, wire, menu[index], size, n)
            shared += 1
        for index in fits["separate"][member]:
            for panel, crib in enumerate(cribs):
                panel_replay(panel, tuple(crib), index)
            separate += 1
    return {
        "shared_memberships": shared,
        "separate_memberships": separate,
        "distinct_panel_replays": panel_replay.cache_info().misses,
    }


def panel_rows(predictions, width):
    return [row + [None] * (width - len(row)) for row in predictions]


def forecast_args(cribs, wire, extra, schedule, size, n):
    bindings = checked_bindings(cribs, wire, schedule, size, n)
    return cribs, extra, schedule, bindings, size, n


def forecast_bank(bank, wire, extra, menu, fits, size, n):
    """Seal member and all leave-one-out forecasts without seeing the truth index."""
    panels, width = len(extra), len(extra[0])
    blank = [[None] * width for _ in extra]
    outcome = {}

    @lru_cache(maxsize=None)
    def single(panel, crib, index):
        return force.verified(*forecast_args(
            [crib], [wire[panel]], [extra[panel]], menu[index], size, n
        ))

    for mode in MODES:
        members, contradiction_counts = [], []
        for member, cribs in enumerate(bank):
            trials, contradictions = [], 0
            for index in fits[mode][member]:
                if mode == "shared":
                    status, rows, _, _ = force.verified(
                        *forecast_args(cribs, wire, extra, menu[index], size, n)
                    )
                    possible = status in {"complete", "stalled"}
                else:
                    reports = [single(panel, tuple(crib), index) for panel, crib in enumerate(cribs)]
                    possible = all(report[0] in {"complete", "stalled"} for report in reports)
                    rows = [report[1][0] for report in reports]
                trials.append(panel_rows(rows, width) if possible else blank)
                contradictions += not possible
            members.append(consensus(trials, width, panels) if trials else None)
            contradiction_counts.append(contradictions)
        outcome[mode] = {
            "members": members,
            "contradictions": contradiction_counts,
            "present": consensus([p for p in members if p is not None], width, panels),
            "leave_one_out": [
                consensus([p for j, p in enumerate(members) if j != i and p is not None], width, panels)
                for i in range(len(bank))
            ],
        }
    return outcome


@lru_cache(maxsize=2)
def action_menu(inventory):
    return verified_menu(inventory)

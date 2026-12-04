"""Reconstruct the physical suffixes and certify local and simultaneous placements."""

import csv
import ctypes
from itertools import combinations
import json
from math import perm
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W251"
sys.path.insert(0, str(ROOT / "scripts/work/W232"))

import five_obstructions as prior_five
import projection_47 as prior
import simultaneous

LENGTHS = (35, 37)
CEILINGS = (16, 21)
HOLD = 66
PANELS = tuple(f"{side}{ordinal}" for ordinal in range(1, 5) for side in ("east", "west"))
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
INDEX_BUFFER = tuple(ctypes.c_int * length for length in range(6))
COUNTS_BUFFER = ctypes.c_uint64 * 5


def load_literal_library(name="literal_origins"):
    source = Path(__file__).with_name("literal_origins.cpp")
    target = BULK / f"{name}.dylib"
    subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(target)],
                   check=True)
    library = ctypes.CDLL(str(target))
    library.literal_new.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint8)]
    library.literal_new.restype = ctypes.c_void_p
    library.literal_delete.argtypes = [ctypes.c_void_p]
    library.literal_delete.restype = None
    library.literal_fits.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint64)]
    library.literal_fits.restype = ctypes.c_int
    return library


class LiteralOrigins:
    def __init__(self, library, ticks, period, ceiling):
        residues = [{tick % period for tick in series} for series in ticks]
        presence = (ctypes.c_uint8 * (period * len(ticks)))(
            *(int(tick in row) for row in residues for tick in range(period)))
        self.library = library
        self.handle = library.literal_new(period, len(ticks), presence)
        self.period = period
        self.ceiling = ceiling
        self.residues = residues

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.library.literal_delete(self.handle)

    def fits(self, labels, opposite=False, counts=None):
        size = len(labels)
        return bool(self.library.literal_fits(self.handle, INDEX_BUFFER[size](*labels), size,
                                              self.ceiling, opposite, counts))

    def cover(self, labels):
        counts = COUNTS_BUFFER()
        if self.fits(labels, opposite=True, counts=counts):
            raise ValueError(f"Proposed cut admits a literal origin tuple: {labels}")
        arity = len(labels)
        prefixes = list(counts[:arity])
        covered = sum(count * perm(self.period - depth, arity - depth)
                      for depth, count in enumerate(prefixes, 1))
        proof = {"anchor_index": labels[-1], "rejected_prefixes": prefixes, "tuples": covered}
        self.check_cover(labels, proof)
        return proof

    def check_cover(self, labels, proof):
        arity = len(labels)
        prefixes = proof["rejected_prefixes"]
        counts = COUNTS_BUFFER()
        possible = perm(self.period - 1, arity - 1)
        if (proof["anchor_index"] != labels[-1] or len(prefixes) != arity
                or any(type(count) is not int or count < 0 for count in prefixes)
                or proof["tuples"] != possible
                or sum(count * perm(self.period - depth, arity - depth)
                       for depth, count in enumerate(prefixes, 1)) != possible
                or self.fits(labels, opposite=True, counts=counts)
                or list(counts[:arity]) != prefixes):
            raise ValueError("Invalid origin-cover certificate")


def triangles(rows):
    """Reconstruct glyphs directly from the paired orientation rows."""
    for upper, lower in zip(rows[::2], rows[1::2], strict=True):
        used = set()
        for col in range(0, len(upper), 3):
            for triangle in (((0, col), (0, col + 1), (1, col)),
                             ((1, col + 2), (1, col + 1), (0, col + 2))):
                eyes = {(row, index) for row, index in triangle
                        if index < len((upper, lower)[row])}
                if not eyes:
                    continue
                if len(eyes) != 3 or eyes & used:
                    raise ValueError("Malformed physical triangle")
                used.update(eyes)
                a, b, c = ((upper, lower)[row][index] for row, index in triangle)
                yield 25 * a + 5 * b + c
        if len(used) != len(upper) + len(lower):
            raise ValueError("Physical reconstruction left unused eyes")


def suffix_panels():
    physical = json.loads(JSON_PATH.read_text())["messages"]
    from_csv = {name: [] for name in PANELS}
    with CSV_PATH.open(newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["message"]
            if name in from_csv:
                code = int(row["digits_base5"], 5)
                if int(row["index"]) != len(from_csv[name]) or code != int(row["value"]):
                    raise ValueError("CSV index or glyph is inconsistent")
                from_csv[name].append(code)
    panels = []
    for name in PANELS:
        reconstructed = list(triangles(physical[name]["rows"]))
        if (reconstructed != physical[name]["values"] or reconstructed != from_csv[name]
                or reconstructed[1] != HOLD or any(not 0 <= code <= 82 for code in reconstructed)):
            raise ValueError(f"Eye frame mismatch in {name}")
        panels.append(reconstructed[2:])
    return panels


def literal_trace(panels, hold, card_count):
    labels = [card for card in range(card_count) if card != hold]
    demands = {label: set() for label in labels}
    traces = []
    for panel in panels:
        frame = list(range(card_count))
        trace = []
        for tick, card in enumerate(panel):
            label = frame.index(card)
            if label == hold:
                raise ValueError("Suffix selected the held site")
            demands[label].add(tick)
            trace.append(label)
            frame[hold], frame[label] = frame[label], frame[hold]
        traces.append(trace)
    return demands, traces


def eye_frame():
    panels = suffix_panels()
    demands, traces = literal_trace(panels, HOLD, 83)
    other, lengths = prior.invert_csv()
    archived = prior.read("prepare")
    if (demands != other or list(map(len, panels)) != lengths or sum(lengths) != 906
            or len(demands) != 82 or not all(any(t % 2 for t in values) for values in demands.values())
            or {str(x): sorted(ticks) for x, ticks in demands.items()} != archived["time_sets"]):
        raise ValueError("Rebuilt time sets disagree with the fixed W232 frame")
    expected_hashes = archived["frame"]["input_sha256"]
    for path in (JSON_PATH, CSV_PATH):
        if prior.placement.sha(path) != expected_hashes[str(path.relative_to(ROOT))]:
            raise ValueError(f"Derived Eye input hash changed: {path.name}")
    return demands, traces, panels


def physical_emit(cycles, traces, hold, ceilings, expected_panels=None):
    """Emit by literal card movements and check the common read-site sets."""
    cards = sorted([hold, *(label for cycle in cycles for label in cycle)])
    if cards != list(range(len(cards))) or not all(cycles) or len(ceilings) != len(cycles):
        raise ValueError("Physical cycles do not partition the deck")
    location = {site: (index, offset) for index, cycle in enumerate(cycles)
                for offset, site in enumerate(cycle)}
    used = [set() for _ in cycles]
    ciphertext = []
    for trace in traces:
        deck = cards.copy()
        panel = []
        for tick, label in enumerate(trace):
            group, origin = location[label]
            cycle = cycles[group]
            site = cycle[(origin + tick) % len(cycle)]
            panel.append(deck[site])
            used[group].add(site)
            deck[site], deck[hold] = deck[hold], deck[site]
            after = deck.copy()
            for rotating in cycles:
                for address, next_address in zip(rotating, rotating[1:] + rotating[:1], strict=True):
                    after[next_address] = deck[address]
            deck = after
        ciphertext.append(panel)
    counts = list(map(len, used))
    if any(n > cap for n, cap in zip(counts, ceilings, strict=True)):
        raise ValueError("Physical replay exceeded a read-site ceiling")
    if expected_panels is not None and ciphertext != expected_panels:
        raise ValueError("Physical replay changed a ciphertext glyph")
    return ciphertext, counts


def cycle_at_origins(members, offsets):
    if sorted(offsets) != list(range(len(members))):
        raise ValueError("The origin tuple does not fill the cycle")
    return [member for _, member in sorted(zip(offsets, members, strict=True))]


def first_block(engine, members, deadline):
    for index, chosen in enumerate(combinations(members, 5), 1):
        if index % 512 == 0:
            prior.guard(deadline)
        if not engine.fits(chosen):
            return chosen, index
    return None, index


def first_primary(library, members, ceiling, deadline):
    for index, chosen in enumerate(combinations(range(len(members)), 5), 1):
        if index % 512 == 0:
            prior.guard(deadline)
        offsets = library.fits(chosen, ceiling)
        if offsets is None:
            return tuple(members[x] for x in chosen), index
        if len(set(offsets)) != 5:
            raise ValueError("Primary quintuplet witness reuses an origin")
        # W232's native bitset routine gives a witness. The independent
        # sweep checks its result using independently shifted demands.
    return None, index


def simultaneous_origins(memberships, ticks, traces, panels, deadline):
    import origin_width_replay

    simultaneous.BULK = BULK
    origin_width_replay.BULK = BULK
    support_engine = simultaneous.load_support_search()
    alternate = origin_width_replay.load_alternate()
    attempts = []
    origins = []
    for members, ceiling in zip(memberships, CEILINGS, strict=True):
        timings = [ticks[label] for label in members]
        primary = simultaneous.exhaustive_supports(support_engine, timings, ceiling,
                                                   min(110, prior.guard(deadline)))
        secondary = alternate(timings, ceiling, min(110, prior.guard(deadline)))
        if {primary["status"], secondary["status"]} == {"WITNESS", "EXHAUSTED"}:
            raise ValueError("Simultaneous origin searches disagree")
        attempts.append({"length": len(members), "primary": primary, "independent": secondary})
        origins.append(next((row["origins"] for row in (primary, secondary)
                             if row["status"] == "WITNESS"), None))
    result = {"status": "UNKNOWN", "attempts": attempts}
    if all(row is not None for row in origins):
        cycles = [cycle_at_origins(group, offsets)
                  for group, offsets in zip(memberships, origins, strict=True)]
        unused = sorted(set(ticks).difference(*memberships))
        cycles += [unused[index:index + 2] for index in range(0, len(unused), 2)]
        _, counts = physical_emit(cycles, traces, HOLD, (*CEILINGS, *(2,) * 5), panels)
        physical = simultaneous.physical_replay(memberships, origins, CEILINGS)
        if physical["used_counts"] != counts:
            raise ValueError("Independent physical re-emissions disagree")
        result.update(status="FEASIBLE_47", uses=counts, physical=physical, cycles=cycles)
    elif any(all(row[mode]["status"] == "EXHAUSTED" for mode in ("primary", "independent"))
             for row in attempts):
        result["status"] = "EXCLUDED_SELECTED_MEMBER"
    return result

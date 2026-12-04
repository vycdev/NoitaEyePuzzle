"""Fixed W271 framing, certified geometric cuts, and direct physical replay."""

from collections import Counter
import csv
from itertools import combinations
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W271"
BULK = ROOT / "generated/work_W271"
sys.path.insert(0, str(ROOT / "scripts/work/W251"))

import origins as w251
import origin_width_replay
import proof_files
import run as w251_run
from membership import Premises

prior = w251.prior
LENGTHS = w251.LENGTHS
HOLD = w251.HOLD
MENU = ((17, 21), (18, 20), (19, 19), (20, 18), (21, 17))
CUT_CAP = 12
PROJECTION_SECONDS = 280
ORIGIN_SECONDS = 140
CELL_SECONDS = PROJECTION_SECONDS + ORIGIN_SECONDS
W251_RESULTS = ROOT / "results/work/W251"

def write_receipt(name, receipt):
    encoded = json.dumps(receipt, separators=(",", ":"), allow_nan=False) + "\n"
    if len(encoded.encode()) >= 1_048_576:
        raise ValueError(f"Oversize W271 receipt: {name}")
    pending = BULK / f"{name}.tmp"
    pending.write_text(encoded)
    pending.replace(RESULTS / f"{name}.json")


def read_json(path):
    return json.loads(path.read_text())


def same_projection(fresh, archived):
    return all(json.loads(json.dumps(fresh[key])) == archived[key]
               for key in ("triples", "quartets", "lifted"))


def setup(scratch=BULK):
    scratch.mkdir(parents=True, exist_ok=True)
    for module in (w251, w251_run, prior, w251.prior_five, w251.simultaneous,
                   origin_width_replay, proof_files):
        module.BULK = scratch
    offsets = w251_run.load_offsets(force=True)
    literal = w251.load_literal_library()
    five = w251.prior_five.load_native()
    supports = w251.simultaneous.load_support_search()
    alternate = origin_width_replay.load_alternate()
    checker = proof_files.build_checker()
    return offsets, literal, five, supports, alternate, checker


def frame():
    ticks, traces, panels = w251.eye_frame()
    # The inherited check compares time sets. Compare every normalized event
    # as well, using a glyph-to-address table independent of frame.index().
    rows = {name: [] for name in w251.PANELS}
    with w251.CSV_PATH.open(newline="") as stream:
        for record in csv.DictReader(stream):
            target = rows.get(record["message"])
            if target is not None and int(record["index"]) >= 2:
                target.append(int(record["digits_base5"], 5))
    all_traces = []
    for panel in rows.values():
        addresses = dict(enumerate(range(83)))
        held = HOLD
        sequence = []
        for glyph in panel:
            site = addresses[glyph]
            if site == HOLD:
                raise ValueError("Inverse tape selected the hold")
            sequence.append(site)
            addresses[held], addresses[glyph] = site, HOLD
            held = glyph
        all_traces.append(sequence)
    digest = prior.prior.times_digest(ticks)
    floor = read_json(W251_RESULTS / "floor_audit.json")
    if (list(rows.values()) != panels or all_traces != traces
            or floor["status"] != "FLOOR_48" or floor["frame_sha256"] != digest
            or [item["ceilings"] for item in floor["inherited_allocations"]]
            != [[10, *caps] for caps in prior.MENU[1:]]
            or floor["lead_split"] != [10, *prior.MENU[0]]):
        raise ValueError("Physical tape or inherited floor premise changed")
    if {caps for caps in MENU} != {(cap, 38 - cap) for cap in range(17, 22)}:
        raise ValueError("Ceilings do not cover the declared frontier")
    return ticks, traces, panels, digest


def archived_cuts():
    # Match the six rows tested by the archived ablation, in its deletion order.
    ablation = read_json(W251_RESULTS / "ablation.json")
    return [arm["omitted_cut"] for arm in ablation["arms"]]


def confirm_archive(engines, indices, archive):
    accepted, inspection = {}, []
    for seed in archive:
        group = LENGTHS.index(seed["length"])
        engine = engines[group]
        labels = tuple(sorted(seed["labels"]))
        cover = []
        report = {"length": engine.period, "ceiling": engine.ceiling, "labels": labels}
        for subset in combinations(labels, 5):
            chosen = tuple(indices[label] for label in subset)
            if engine.fits(chosen):
                report["first_compatible"] = subset
                break
            cover.append({"labels": subset, **engine.cover(chosen)})
        else:
            report["covers"] = cover
            accepted[("quint", group, *(indices[label] for label in labels))] = report
        inspection.append(report)
    return accepted, inspection


def first_conflict(native, ticks, labels, members, engines, deadline):
    results = []
    for group, (items, engine) in enumerate(zip(members, engines, strict=True)):
        with w251.prior_five.FiveOrbits([ticks[labels[x]] for x in items], native) as orbit:
            original, examined = w251.first_primary(orbit, items, engine.ceiling, deadline)
        second, checked = w251.first_block(engine, items, deadline)
        if original != second or examined != checked:
            raise ValueError("First quintuplet or checked prefix differs")
        results.append({"length": engine.period, "quintuplets": checked})
        if original is not None:
            return ("quint", group, *original), results
    return None, results


def validate_cuts(cuts, engines, labels):
    for (kind, group, *block), row in cuts.items():
        engine = engines[group]
        actual = tuple(labels[x] for x in block)
        if (kind != "quint" or (engine.period, engine.ceiling) != (row["length"], row["ceiling"])
                or tuple(row["labels"]) != actual or list(combinations(actual, 5))
                != [tuple(cover["labels"]) for cover in row["covers"]]):
            raise ValueError("Incomplete or cross-ceiling quintuplet certificate")
        for subset, cover in zip(combinations(block, 5), row["covers"], strict=True):
            engine.check_cover(subset, cover)


def independent_premises(times, labels, caps, engines, cuts, model, keys, deadline):
    validate_cuts(cuts, engines, labels)
    access = Premises(times, labels, caps, engines, cuts, deadline)
    try:
        result = access.all_rows(keys, model, caps)
    finally:
        access.blocked.cache_clear()
    return result


def read_sites(cycles, traces):
    placement = {label: (cycle, offset) for cycle in cycles for offset, label in enumerate(cycle)}
    return [[cycle[(origin + tick) % len(cycle)]
             for tick, label in enumerate(trace) for cycle, origin in (placement[label],)]
            for trace in traces]


def replay_sites(cycles, selectors, hold, ceilings, expected_panels=None):
    """Emit directly from fixed physical addresses, gathering inverse-advance."""
    card_count = 1 + sum(map(len, cycles))
    addresses = sorted([hold, *[x for cycle in cycles for x in cycle]])
    if addresses != list(range(card_count)) or len(ceilings) != len(cycles):
        raise ValueError("Physical replay deck is malformed")
    inverse = list(range(card_count))
    for cycle in cycles:
        for before, after in zip(cycle, cycle[1:] + cycle[:1], strict=True):
            inverse[after] = before
    distinct = set()
    emitted = []
    for tape in selectors:
        deck = addresses.copy()
        panel = []
        for site in tape:
            if site == hold or site not in addresses:
                raise ValueError("Illegal physical read address")
            panel.append(deck[site])
            deck[hold], deck[site] = deck[site], deck[hold]
            deck = [deck[before] for before in inverse]
            distinct.add(site)
        emitted.append(panel)
    usage = [len(distinct.intersection(cycle)) for cycle in cycles]
    if any(n > cap for n, cap in zip(usage, ceilings, strict=True)):
        raise ValueError("Direct replay exceeds a shared support ceiling")
    if expected_panels is not None and emitted != expected_panels:
        raise ValueError("Direct replay changed a ciphertext glyph")
    return emitted, usage


def origin_search(times, traces, panels, membership, caps, native, alternate, deadline):
    result = {"status": "UNKNOWN", "cycles": []}
    origins = []
    for members, ceiling in zip(membership, caps, strict=True):
        ticks = [times[x] for x in members]
        primary = w251.simultaneous.exhaustive_supports(native, ticks, ceiling,
                                                        min(34, prior.guard(deadline)))
        secondary = alternate(ticks, ceiling, min(34, prior.guard(deadline)))
        decisions = {primary["status"], secondary["status"]}
        if decisions == {"WITNESS", "EXHAUSTED"}:
            raise ValueError("Independent simultaneous origin engines disagree")
        options = [row["origins"] for row in (primary, secondary) if row["status"] == "WITNESS"]
        result["cycles"].append({"length": len(members), "ceiling": ceiling,
                                 "primary": primary, "independent": secondary})
        origins.append(options[0] if options else None)
        if decisions == {"EXHAUSTED"}:
            result["status"] = "EXCLUDED_SELECTED_MEMBER"
            return result
    if all(origin is not None for origin in origins):
        cycles = [w251.cycle_at_origins(group, offsets)
                  for group, offsets in zip(membership, origins, strict=True)]
        short = sorted(set(times).difference(*membership))
        cycles += [short[i:i + 2] for i in range(0, len(short), 2)]
        ceilings = (*caps, *(2,) * 5)
        _, counts = w251.physical_emit(cycles, traces, HOLD, ceilings, panels)
        selectors = read_sites(cycles, traces)
        _, second = replay_sites(cycles, selectors, HOLD, ceilings, panels)
        if counts != second or sum(counts) != 48 or sum(map(len, selectors)) != 906:
            raise ValueError("Full physical witness disagrees with framing or inherited floor")
        result.update(status="FEASIBLE_48", orders=cycles, uses=counts, events=906,
                      physical_tapes_sha256=prior.prior.digest(selectors))
    return result

"""Replay and measure step 1814's compact-rule tracker on practice decks."""
import argparse
from collections import Counter
from ctypes import POINTER, c_double, c_int, c_uint64, c_void_p
from functools import cache
from itertools import chain, product
from math import log10
import os
from pathlib import Path
from random import Random
import resource
from statistics import median, linear_regression
import subprocess
from time import process_time
from unittest.mock import patch

import ft1578_runtime as rt

ROOT = rt.ROOT
WORK = ROOT / "results/trackscale_1816/generated"
OUT = ROOT / "results/trackscale_1816_20261126"
ARCHIVE = ROOT / "results/exacttrack_1814_20261126"
BINARY = WORK / "track.dylib"
PIN_SOURCE = ROOT / "scripts/ts1816_pins.cpp"
START = rt.read(OUT / "START.json")
HARD = START["hard_awake_seconds"]
CAPS = (1.2, 12, 120, 600)
LANGUAGES = ("en", "fi")
CLOSEOUT = 180

rt.environment(WORK / "tmp")
# Redirect the archived module's import-time scratch setup and its runtime paths.
with patch.object(rt, "environment", lambda _path: None):
    import et1814_data as data
    import et1814_run as replay
    import et1814_solver as solver

data.WORK = WORK
data.OUT = OUT
solver.BINARY = BINARY


def elapsed():
    return rt.awake() - START["start_awake"]


def record(name, status, **fields):
    rt.write(OUT / f"{name}.json", dict(status=status, utc=rt.utc(),
             awake_seconds=round(elapsed(), 3), raw_eye_reads=0, **fields))
    print(name, status, round(elapsed(), 1), flush=True)


def stage(number, seconds):
    current = elapsed()
    deadline = min(current + seconds, HARD - CLOSEOUT)
    if number == 0:
        deadline = min(deadline, 1200)
    tick(deadline)
    record(f"STAGE{number}_START", "RUNNING", deadline_awake_seconds=deadline,
           free_bytes=rt.free_disk())
    return deadline


def tick(limit):
    if elapsed() >= limit:
        raise TimeoutError(f"Awake deadline reached after {elapsed():.3f} seconds")


def used_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def build(limit):
    rt.free_disk()
    tick(limit)
    # This small translation unit is the only child. Searches run in-process.
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(PIN_SOURCE), "-o", str(BINARY)], cwd=ROOT,
                   timeout=min(45, limit - elapsed()), check=True)
    return resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss


@cache
def pin_api():
    function = solver.library().ts_pinned
    function.argtypes = (c_void_p, c_int, c_int, POINTER(c_int), POINTER(c_int),
                         POINTER(c_int), c_double, c_double, POINTER(c_uint64),
                         POINTER(c_int), POINTER(c_int), POINTER(c_int))
    function.restype = c_int
    return function


def pinned(cipher, rule, fixed, readers, budget, limit, *, n=data.N, k=data.K, bank_only=False):
    tick(limit)
    lengths = list(map(len, cipher))
    size = sum(lengths)
    assert lengths == list(map(len, fixed)) and (readers is None or len(readers) == k)
    flat = (c_int * size)(*chain.from_iterable(cipher))
    pins = (c_int * size)(*chain.from_iterable(fixed))
    bank = None if readers is None else (c_int * k)(*readers)
    stats, path, reset = (c_uint64 * 3)(), (c_int * size)(), (c_int * n)()
    rule_handle = solver.native(rule, n, False)
    start_cpu = process_time()
    lengths_array = (c_int * len(lengths))(*lengths)
    deadline = START["start_awake"] + limit
    if bank_only:
        assert readers is not None and set(pins) == {-1}
        code = rule_handle.lib.et_decide(rule_handle.ptr, k, len(lengths), lengths_array, flat,
                                         True, budget, deadline, True, (c_int * 6)(), stats,
                                         path, reset, bank, None)
    else:
        code = pin_api()(rule_handle.ptr, k, len(lengths), lengths_array, flat, pins, budget,
                         deadline, stats, path, reset, bank)
    assert 0 <= code < len(solver.CODES), code
    row = dict(verdict=solver.CODES[code], cpu_seconds=round(process_time()-start_cpu, 6),
               search_nodes=stats[0], farthest_nodes=stats[1], merged_nodes=stats[2])
    if code == 1:
        paths, offset = [], 0
        for length in lengths:
            paths.append(list(path[offset:offset + length]))
            offset += length
        assert all(r == -1 or r == s for a, b in zip(fixed, paths, strict=True)
                   for r, s in zip(a, b, strict=True))
        if readers is not None:
            assert set(chain.from_iterable(paths)) <= set(readers)
        assert len(reset) == n
        row["replayed_characters"] = data.physical_check(
            cipher, paths, [list(reset)] * len(cipher), rule, n, k, False)
    return row


def same_naming(cipher, cards):
    glyph_to_card, card_to_glyph = {}, {}
    for glyph, card in zip(cipher, cards, strict=True):
        if glyph_to_card.setdefault(glyph, card) != card:
            return False
        if card_to_glyph.setdefault(card, glyph) != glyph:
            return False
    return True


def verify_pin_path(limit):
    counts = Counter()
    start = process_time()
    for i in range(120):
        rng = Random(data.seed("trackscale1816", "pin-toy", i))
        n, k = 9, 3
        rule = ("advance", "hop2", "back3", "insert2", "reverse5")[i % 5]
        readers = data.bank("no-adjacent", rng.getrandbits(64), n=n, k=k)
        a = rng.choices(readers, k=3)
        b = a[:1] + rng.choices(readers, k=2)
        sites = [a, b]
        cipher = data.emit(sites, rng.sample(range(n), n), rule)
        if i % 4 == 1:
            cipher[1][-1] = rng.randrange(n)
        fixed = [[r if rng.random() < .55 else -1 for r in path] for path in sites]
        if i % 4 == 2:
            fixed[0][0] = next(r for r in readers if r != fixed[1][0])
        domains = [[r] if r != -1 else readers for r in chain.from_iterable(fixed)]
        # A common reset is an arbitrary bijection on identity-card names.
        expected = any(same_naming(
            list(chain.from_iterable(cipher)),
            list(chain.from_iterable(data.emit([path[:3], path[3:]], range(n), rule))))
            for path in product(*domains))
        got = pinned(cipher, rule, fixed, readers, .9, limit, n=n, k=k)
        assert got["verdict"] == ("FEASIBLE" if expected else "INFEASIBLE"), (i, got)
        counts[got["verdict"]] += 1
    return dict(counts=counts, cpu_seconds=round(process_time()-start, 6))


def stage0():
    limit = stage(0, 1200)
    cpu_start = used_cpu()
    pilot = rt.read(ARCHIVE / "PILOT_FREEZE.json")
    original = rt.read(ARCHIVE / "STAGE0.json")
    tracker_pins = [rt.verify(p) for p in pilot["tracker_pins"]]
    history = [rt.verify(p) for p in original["historical_pins"]]
    assert {p["path"] for p in tracker_pins} == {str(p.relative_to(ROOT)) for p in replay.SOURCE_FILES}
    for path in (ROOT / "generated/jointrule_1807/eye_read_started",
                 ROOT / "generated/driftrule_1810/eye_advance_B.lock",
                 ROOT / "generated/driftrule_1810/eye_hop2_A.lock",
                 ROOT / "generated/driftrule_1810/eye_hop2_B.lock",
                 ROOT / "generated/exacttrack_1814/.gitignore"):
        assert path.is_file()
    record("PINS", "PINNED", tracker=tracker_pins, history=history,
           freezes=[rt.pin(ARCHIVE / f) for f in ("PILOT_FREEZE.json", "STAGE0.json", "STAGE2.json")],
           supplements=[rt.pin(path) for path in (PIN_SOURCE, Path(__file__).resolve())])
    build_peak_rss = build(limit)
    core_replays = replay.replay_cores(limit)
    replay.GATE_TOYS = 96
    toy = replay.toys(limit)
    historical = {(r["i"], r["tier"]): r["verdict"] for r in original["toy_rows"]}
    assert len(toy) == 120 and all(r["verdict"] == historical[r["i"], r["tier"]] for r in toy)
    pin_toys = verify_pin_path(limit)
    print("Stage 0 toy decisions and core replays passed; restoring public books.", flush=True)
    _, _, source_pins = data.practice()
    supplied = []
    for i, rule in ((0, "advance"), (3, "hop2"), (6, "back3"), (7, "reverse5")):
        lang = LANGUAGES[i % 2]
        cipher, sites, readers, reset, meta = data.plant(rule, "correctness", lang, i)
        assert data.digest_packet(cipher) == original["supplied_key_rows"][i]["cipher_sha256"]
        row = replay.decision(cipher, rule, "B", 1, limit, sites, (readers, [reset]))
        assert row["verdict"] == "FEASIBLE" and row["replayed_characters"] == 1027
        assert row["letters_up_to_site_naming"] == 1027
        fixed = pinned(cipher, rule, sites, readers, 1, limit)
        assert fixed["verdict"] == "FEASIBLE" and fixed["replayed_characters"] == 1027
        supplied.append(dict(rule=rule, lang=lang, index=i, **meta,
                             cipher_sha256=data.digest_packet(cipher), key=row, pinned_sites=fixed))
    # Exercise the stock bank-only ABI on a tractable practice case, too.
    bank_only = pinned([[0, 1]], "advance", [[-1, -1]], (0, 2, 4), .9, limit,
                       n=9, k=3, bank_only=True)
    assert bank_only["verdict"] == "FEASIBLE" and bank_only["replayed_characters"] == 2
    tick(limit)
    record("STAGE0", "PASS", toy_decks=replay.GATE_TOYS, toy_rows=toy,
           toy_counts=Counter(r["verdict"] for r in toy), pin_toys=pin_toys, core_replays=core_replays,
           supplied_key=supplied, bank_only_abi=bank_only, public_sources=list(source_pins.values()),
           binary=rt.pin(BINARY), build_peak_rss_bytes=build_peak_rss,
           cpu_seconds=round(used_cpu() - cpu_start, 6))


def fresh_seed(*parts):
    return data.seed("trackscale1816", *parts)


def fresh_controls(stage_name, lang, index):
    """Use the archival paired control draw and recover its true site paths from its seed."""
    pair, meta = data.controls(stage_name, lang, index)
    text, _ = data.text_packet(stage_name, lang, index)
    readers = data.bank("no-adjacent", data.seed(
        stage_name, lang, index, "control-bank", meta["attempts"] - 1))
    paths = [[readers[a] for a in row] for row in text]
    return pair, paths, readers, meta


def merged(cipher):
    """Clock-major order, breaking ties by the archived message order."""
    ordered = {}
    for t in range(max(map(len, cipher))):
        for b, body in enumerate(cipher):
            if t < len(body):
                ordered.setdefault(tuple(body[:t+1]), []).append((b, t))
    return list(ordered.values())


def contradiction(cipher, sites, rule, order):
    identity_cards = data.emit(sites, range(data.N), rule)
    glyph_to_card, card_to_glyph = {}, {}
    for i, members in enumerate(order, 1):
        b, t = members[0]
        glyph, card = cipher[b][t], identity_cards[b][t]
        assert all(identity_cards[j][u] == card and sites[j][u] == sites[b][t] for j, u in members)
        if glyph_to_card.setdefault(glyph, card) != card:
            return i, "same glyph requires two cards"
        if card_to_glyph.setdefault(card, glyph) != glyph:
            return i, "two glyphs require the same card"
    return None, None


def prefix_at(cipher, sites, order, cutoff):
    lengths = [0] * len(cipher)
    for members in order[:cutoff]:
        for b, t in members:
            lengths[b] = t + 1
    return ([[*body[:l]] for body, l in zip(cipher, lengths, strict=True) if l],
            [[*path[:l]] for path, l in zip(sites, lengths, strict=True) if l])


def first_pins(cipher, paths, order, k):
    fixed = [[-1] * len(row) for row in cipher]
    selected = set()
    for members in order:
        if len(selected) == k:
            break
        b, t = members[0]
        glyph = cipher[b][t]
        if glyph in selected:
            continue
        selected.add(glyph)
        for b, t in members:
            fixed[b][t] = paths[b][t]
    return fixed, len(selected)


def depth_summary(depths):
    found = sorted(d for d in depths if d is not None)
    return dict(count=len(depths), contradictions=len(found), none=len(depths)-len(found),
                at_most_300=sum(d <= 300 for d in found), minimum=min(found, default=None),
                median=median(found) if found else None, maximum=max(found, default=None))


def ordinary(cipher, rule, cap, limit, expected=None):
    row = replay.decision(cipher, rule, "B", cap, limit, expected)
    if row["verdict"] == "FEASIBLE":
        assert row["replayed_characters"] == 1027
    return row


def stage1():
    assert rt.read(OUT / "STAGE0.json")["status"] == "PASS"
    limit = stage(1, 2400)
    cpu_start = used_cpu()
    pilot = rt.read(ARCHIVE / "PILOT_FREEZE.json")
    rules = pilot["rules"][:4]
    assert rules == sorted(pilot["rules"], key=lambda r: (*pilot["drift_rank"][r], r))[:4]
    record("ORACLE_FREEZE", "FROZEN_BEFORE_DRAW", rules=rules, tier="B",
           footprint={r: pilot["drift_rank"][r] for r in rules},
           groups_per_language=dict(W4=5, advance=3, true=2), bank_only_cpu_cap=12,
           plant_cpu_cap=12, plant_k=[0, 20, 40, 60], plant_bank_supplied=False,
           order="Clock-major merged prefixes, archived message order at each clock.",
           depth_rule="First physical naming contradiction with supplied bank and every occurrence site.",
           earliest_prefix_replay="Verify prefix immediately before contradiction and at contradiction.",
           stop_rule="Stop if every rule has fewer than half its controls contradict by read 300.",
           seed_namespace="EXACTTRACK1814/trackscale1816/oracle")
    controls, plants = [], []
    status = "COMPLETE"
    try:
        for rule, lang in product(rules, LANGUAGES):
            for group, count in (("W4", 5), ("advance", 0 if rule == "advance" else 3)):
                for i in range(count):
                    tick(limit)
                    label = f"trackscale1816/oracle/{rule}/{group}"
                    pair, paths, readers, meta = fresh_controls(label, lang, i)
                    cipher = pair[group]
                    order = merged(cipher)
                    depth, reason = contradiction(cipher, paths, rule, order)
                    proof = pinned(cipher, rule, paths, readers, .9, limit)
                    assert proof["verdict"] == ("INFEASIBLE" if depth else "FEASIBLE"), proof
                    if depth is not None:
                        for cutoff, verdict in ((depth - 1, "FEASIBLE"), (depth, "INFEASIBLE")):
                            if cutoff:
                                bodies, pins = prefix_at(cipher, paths, order, cutoff)
                                check = pinned(bodies, rule, pins, readers, .9, limit)
                                assert check["verdict"] == verdict, (depth, check)
                                proof["cpu_seconds"] += check["cpu_seconds"]
                    bank = pinned(cipher, rule, [[-1] * len(b) for b in cipher], readers, 12, limit,
                                  bank_only=True)
                    controls.append(dict(rule=rule, lang=lang, group=group, index=i, **meta,
                                         cipher_sha256=data.digest_packet(cipher), depth=depth,
                                         cause=reason, full_sites=proof, bank_only=bank))
            for i in range(2):
                tick(limit)
                label = f"trackscale1816/oracle/{rule}/true"
                cipher, sites, _, _, meta = data.plant(rule, label, lang, i)
                order = merged(cipher)
                for k in (0, 20, 40, 60):
                    fixed, distinct = first_pins(cipher, sites, order, k)
                    assert distinct == k
                    got = (ordinary(cipher, rule, 12, limit, sites) if k == 0 else
                           pinned(cipher, rule, fixed, None, 12, limit))
                    assert got["verdict"] != "INFEASIBLE"
                    plants.append(dict(rule=rule, lang=lang, index=i, k=k, **meta,
                                       cipher_sha256=data.digest_packet(cipher), **got))
            rt.write(WORK / "oracle_progress.json", dict(controls=controls, plants=plants))
            print("Oracle cell", rule, lang, "completed", flush=True)
    except TimeoutError:
        status = "TIME_LIMIT"
    summary = {rule: depth_summary([row["depth"] for row in controls if row["rule"] == rule])
               for rule in rules}
    crossed = [rule for rule, cell in summary.items()
               if cell["count"] and 2 * cell["at_most_300"] >= cell["count"]]
    record("STAGE1", status, controls=controls, plants=plants, depth=summary, oracle_gate=crossed,
           bank_verdicts=Counter(r["bank_only"]["verdict"] for r in controls),
           plant_verdicts={k: Counter(r["verdict"] for r in plants if r["k"] == k)
                           for k in (0, 20, 40, 60)},
           cpu_seconds=round(used_cpu()-cpu_start, 6))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=int, choices=(0, 1))
    args = parser.parse_args()
    (stage0, stage1)[args.stage]()


if __name__ == "__main__":
    main()

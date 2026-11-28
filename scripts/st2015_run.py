"""Freeze and run the step 2015 Noita puzzle practice comparisons."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from functools import cache
from hashlib import sha1, sha256
from itertools import combinations, pairwise
import json
from math import sqrt
from pathlib import Path
from random import Random
from shutil import disk_usage
from statistics import mean
from subprocess import check_output
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from types import SimpleNamespace
from unittest.mock import patch

import pysat
import wl2011_cases as builder
from fm1577_common import encrypt
from st2015_scores import SCORERS, advance_collision, auc, eligible_scores
from wl2011_runtime import pin, read, write

ROOT = Path(__file__).resolve().parents[1]
REL = Path("results/spacetrace_2015_20261128")
OUT = ROOT / REL
WORK = OUT / "generated"
LAYOUT = "results/windowimply_2013_20261128/STAGE0.json"
BOOKS = "results/joinlow_1966_20261128/FREEZE.json"
EYE = "data/derived/trigrams.csv"
EYE_BLOB = "1692167dbf64cd33fdd2ecff856624df33f04e6e"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SPACE = builder.SPACE
ARMS = ("plant", "W4", "shuffle", "advance_only")
CANDIDATES = tuple(SCORERS)
MIN_AUC, CONTROL_LOW, CONTROL_HIGH = 0.70, 0.45, 0.55
SECOND_RESERVE = 4500
PINS = (
    LAYOUT, BOOKS, str(REL / "SHORTLIST.md"), str(REL / "START.json"),
    "scripts/st2015_scores.py", "scripts/st2015_run.py", "scripts/wl2011_cases.py",
    "scripts/wl2011_runtime.py", "scripts/cz1759_model.py", "scripts/cz1760_packets.py",
    "scripts/eg1279_generator.py", "scripts/el1774_model.py", "scripts/fm1577_common.py",
    "scripts/jp1746_model.py", "scripts/mk1961_practice.py", "scripts/nj1775_model.py",
    "scripts/nj1775_run.py", "scripts/nj2009_clauses.py", "scripts/ra1941_model.py",
    "scripts/ra1941_practice.py", "scripts/wj1969_windows.py", "scripts/nc1957_run.py",
)


@cache
def start_record():
    return read(OUT / "START.json")


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start_record()["conservative_uptime_origin"]


def check_clock(reserve=0):
    seconds = elapsed()
    if seconds + reserve >= start_record()["hard_awake_seconds"]:
        raise TimeoutError(f"Awake limit at {seconds:.3f} seconds with {reserve} seconds reserved")
    if process_time() >= 3000:
        raise TimeoutError("Process CPU budget exhausted")
    return seconds


def check_disk():
    free = disk_usage(OUT).free
    if free < 6 * 2**30:
        raise OSError(f"Free disk below 6 GiB: {free} bytes")
    return free


def checkpoint(name, **data):
    assert not (OUT / f"{name}.json").exists()
    row = dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed(), 3),
               process_cpu_seconds=round(process_time(), 6), **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)


def git(*args):
    check_clock()
    check_disk()
    return check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT, timeout=45).strip()


def seed(name, phase, label, purpose):
    text = f"SPACETRACE2015/v1/{name}/{phase}/{label}/{purpose}"
    return int.from_bytes(sha256(text.encode()).digest()[:8], "big")


def suite():
    books = ["EN1", "EN2", "FI1", "FI2"]
    return {"correctness": books, "pilot": [f"{book}-{draw}" for book in books for draw in (1, 2)]}


def seed_plan():
    purposes = ("source", "source/fork-colors", "plant/bank", "plant/moves",
                "plant/conditional-space", "W4/bank", "W4/moves", "shuffle")
    return {name: {phase: {label: {purpose: seed(name, phase, label, purpose) for purpose in purposes}
                           for label in labels} for phase, labels in suite().items()}
            for name in CANDIDATES}


def freeze():
    check_clock()
    free = check_disk()
    metadata = read(ROOT / LAYOUT)
    source = metadata["layout"]
    layout = {key: source[key] for key in ("lengths", "n", "opening_pairs", "opening_tree", "windows")}
    pairs = {(i, s + d, j, t + d) for i, s, j, t, width in layout["windows"] for d in range(width)}
    assert len(pairs) == metadata["unique_aligned_pairs"] == 246
    assert sum(layout["lengths"]) == 1027 and layout["n"] == 83
    assert len(layout["opening_pairs"]) == len(tuple(combinations(range(len(NAMES)), 2)))
    assert git("rev-parse", f"HEAD:{EYE}").decode() == EYE_BLOB
    checkpoint("FREEZE", status="FROZEN_BEFORE_DRAWS", free_bytes=free, raw_eye_reads=0,
               layout=layout, copy_pair_count=len(pairs), books=read(ROOT / BOOKS)["fresh_books"],
               files={relative: pin(ROOT / relative) for relative in PINS},
               stage0_checkout=git("rev-parse", "HEAD").decode(),
               python=sys.version.split()[0], pysat=pysat.__version__,
               suite=suite(), seeds=seed_plan(), candidate_order=CANDIDATES,
               second_reserve_awake_seconds=SECOND_RESERVE,
               max_words={"EN": 12, "FI": 16}, plant_min_auc=MIN_AUC, plant_min_flags=4,
               control_mean_auc_range=[CONTROL_LOW, CONTROL_HIGH], max_control_flags=1,
               eye=dict(path=EYE, blob=EYE_BLOB, order=NAMES, frame="Drop raw CSV index 0",
                        statistic="Root mean square of eligible scores", upper_tail="(1 + count >= Eye) / 9 per arm"))


def checked_freeze():
    frozen = read(OUT / "FREEZE.json")
    remote = git("ls-remote", "--exit-code", "origin", "refs/heads/main").decode().split()[0]
    # A concurrent push may advance origin beyond the most recent local fetch.
    # The locally known main tip must contain the freeze and be an ancestor of HEAD.
    tracked = git("rev-parse", "refs/remotes/origin/main").decode()
    assert git("show", f"{tracked}:{REL}/FREEZE.json") == (OUT / "FREEZE.json").read_bytes().strip()
    assert all(pin(ROOT / path) == saved for path, saved in frozen["files"].items())
    assert (frozen["python"], frozen["pysat"]) == (sys.version.split()[0], pysat.__version__)
    return frozen, dict(origin_main_at_check=remote, local_origin_main=tracked)


def source_and_key(layout, books, parts, labels, seeds, max_word, include_controls):
    # The established builder consumes source/<label> and source/fork-colors/<label>.
    with patch.object(builder, "seed", lambda usage: seeds[usage.removesuffix("/" + labels)]):
        text, provenance = builder.draw_source(layout, books[labels.split("-")[0]], labels, parts, max_word)
    for row in text:
        assert row[0] != SPACE and all(a != SPACE or b != SPACE for a, b in pairwise(row))
        assert "0" * (max_word + 1) not in "".join(str(x) for x in map(int, builder.schedule([row])[0]))
    deck, moves, sites = builder.key("Separator16", seeds["plant/bank"], seeds["plant/moves"])
    rng = Random(seeds["plant/conditional-space"])
    tries = 1
    while not builder.obeys_n(sites, moves[-1]):
        check_clock()
        moves[-1] = builder.derangement(rng, rng.sample(range(layout["n"]), 16))
        tries += 1
    deck, moves, sites = builder.shift_gauge(deck, moves, sites)
    assert sites[-1] == 0 and builder.obeys_n(sites, moves[-1])
    plant = dict(deck=deck, moves=moves, sites=sites)
    physical = {"plant": (plant, tries)}
    if include_controls:
        sites_w4 = builder.bank("no-adjacent", seeds["W4/bank"])
        reset, _, w4, _, rejected = builder.paired_moves("W4", sites_w4, sites_w4, seeds["W4/moves"], check_clock)
        reset, w4, sites_w4 = builder.shift_gauge(reset, w4, sites_w4)
        physical["W4"] = (dict(deck=reset, moves=w4, sites=sites_w4), 1 + rejected)
        physical["advance_only"] = (plant | {"moves": [list(range(layout["n"]))] * (SPACE + 1)}, 1)
    return text, provenance, physical


def inverse_trace(bodies, key):
    """Independently decode and track support from the glyph-to-site direction."""
    n = len(key["deck"])
    initial = {glyph: p for p, glyph in enumerate(key["deck"])}
    readers = {p: letter for letter, p in enumerate(key["sites"])}
    pushes = [{origin: new for new, origin in enumerate(row)} for row in key["moves"]]
    recovered, support = [], []
    for body in bodies:
        positions = initial.copy()
        text, events = [], []
        for t, glyph in enumerate(body):
            letter = readers[positions[glyph]]
            text.append(letter)
            advanced = {g: (p - 1) % n for g, p in positions.items()}
            positions = {g: pushes[letter][p] for g, p in advanced.items()}
            if letter == SPACE:
                events.append((t, sorted(p for g, p in advanced.items() if positions[g] != p)))
        recovered.append(text)
        support.append(events)
    return recovered, support


def audit(bodies, key, text, schedule, law):
    n = len(key["deck"])
    reset, rows, readers = key["deck"], key["moves"], key["sites"]
    assert sorted(reset) == list(range(n)) and len(set(readers)) == SPACE + 1
    assert all(sorted(row) == list(range(n)) for row in rows)
    if law == "W4":
        assert all(sum(p != old for p, old in enumerate(row)) <= 4 for row in rows)
    else:
        assert all(row == list(range(n)) for row in rows[:-1])
        assert builder.obeys_n(readers, rows[-1])
    positions = [p for p, old in enumerate(rows[-1]) if p != old]
    if law != "W4":
        assert len(positions) == (16 if law == "plant" else 0)
    decoded, events = inverse_trace(bodies, key)
    assert decoded == text
    assert [[t for t, _ in row] for row in events] == schedule
    assert all(expected == positions for row in events for _, expected in row)
    assert encrypt(decoded, reset, rows, readers) == bodies
    return dict(messages=len(bodies), glyphs=sum(map(len, bodies)),
                space_events=sum(map(len, schedule)), support_cells=len(positions))


def space_times(text):
    return [[t for t, a in enumerate(row) if a == SPACE] for row in text]


def rms(eligible):
    return sqrt(mean(value * value for _, _, value in eligible))


def grade(scorer, bodies, layout, schedule):
    eligible = eligible_scores(scorer(bodies, layout), layout)
    labels = list(map(set, schedule))
    observed = [(value, t in labels[i]) for i, t, value in eligible]
    return dict(auc=auc(observed), score_rms=rms(eligible), cells=len(eligible),
                spaces_scored=sum(label for _, label in observed))


def write_packets(name, phase, packets):
    target = WORK / f"{name}-{phase}.json"
    assert not target.exists()
    write(target, packets)
    return {"path": str(target.relative_to(ROOT)), **pin(target)}


def draw(name, phase, frozen):
    layout = frozen["layout"]
    books, parts = builder.load_books(), builder.source_parts(layout)
    scorer = SCORERS[name]
    packets, results = {}, {}
    for label in frozen["suite"][phase]:
        check_clock()
        seeds = frozen["seeds"][name][phase][label]
        limit = frozen["max_words"][label[:2]]
        text, provenance, physical = source_and_key(layout, books, parts, label, seeds, limit, phase == "pilot")
        schedule = space_times(text)
        item, rows = {}, {}
        for law, (key, tries) in physical.items():
            glyphs = encrypt(text, key["deck"], key["moves"], key["sites"])
            builder.validate_sheet(layout, glyphs)
            verified = audit(glyphs, key, text, schedule, law)
            item[law] = dict(glyphs=glyphs, key=key)
            rows[law] = dict(verified=verified, **grade(scorer, glyphs, layout, schedule), key_tries=tries)
        if phase == "pilot":
            donor = builder.make_packet(layout, item["plant"]["glyphs"])
            with patch.multiple(builder, seed=lambda _: seeds["shuffle"], check_clock=check_clock):
                shuffled, _, info = builder.shuffle(layout, donor, label)
            bodies = shuffled["glyphs"]
            assert all(Counter(a) == Counter(b) for a, b in zip(donor["glyphs"], bodies, strict=True))
            rows["shuffle"] = grade(scorer, bodies, layout, schedule) | {
                k: info[k] for k in ("changed_cells", "protected_cells")}
            item["shuffle"] = dict(glyphs=bodies)
        packets[label] = dict(source=text, space_times=schedule, data=item, provenance=provenance)
        results[label] = rows
    return results, write_packets(name, phase, packets)


def toy_checks(name):
    # Hand computed 11-card example. Reader two is a space in this toy.
    n = 11
    reset = list(range(n))
    move = reset.copy()
    move[2], move[6], move[3] = 6, 3, 2
    sites = [4, 2, 0]
    pure, special = [reset] * 3, [reset, reset, move]
    assert builder.obeys_n(sites, move)
    if name == "short_bridges":
        with_move = encrypt([[0, 2, 1], [0, 2, 0, 1]], reset, special, sites)
        without_move = encrypt([[0, 0, 1], [0, 0, 0, 1]], reset, pure, sites)
        assert with_move == [[4, 1, 8], [4, 1, 6, 4]]
        assert without_move == [[4, 5, 4], [4, 5, 6, 5]]
        assert [row[0] == row[-1] for row in with_move] == [False, True]
        assert [row[0] == row[-1] for row in without_move] == [True, False]
        banks = [s for s in combinations(range(n), 3) if all((p + 1) % n not in s for p in s)]
        for gap in range(n):
            appearances = sum((p + gap) % n in s for s in banks for p in s) if gap else 0
            assert advance_collision(n, 3, gap) == appearances / (6 * len(banks))
        layout = {"n": 83, "lengths": [11], "opening_pairs": []}
        row = list(range(11))
        assert SCORERS[name]([row], layout)[0][5] == 0
        lag2, lag3 = row.copy(), row.copy()
        lag2[6], lag3[7] = lag2[4], lag3[4]
        assert SCORERS[name]([lag2], layout)[0][5] < 0 < SCORERS[name]([lag3], layout)[0][5]
        return dict(cyclic_banks=len(banks), gap_checks=n, with_move=with_move,
                    without_move=without_move, signs="negative for gap 2 and positive for gap 3")
    layout = {"n": n, "opening_pairs": [[0, 1, 0]], "lengths": [4, 4]}
    text = [[0, 0, 2, 1], [1, 0, 0, 1]]
    one_move = encrypt(text, reset, special, sites)
    no_moves = encrypt(text, reset, pure, sites)
    both_move = encrypt([text[0], [1, 0, 2, 1]], reset, special, sites)
    assert one_move == [[4, 5, 2, 9], [2, 5, 6, 5]]
    assert one_move[0][1] == one_move[1][1] and one_move[0][3] != one_move[1][3]
    assert SCORERS[name](one_move, layout)[0][2] == 1
    assert SCORERS[name](no_moves, layout)[0][2] == SCORERS[name](both_move, layout)[0][2] == 0
    support_test = 0
    for reader in range(n):
        advanced = reset[1:] + reset[:1]
        support_test += advanced[reader] != advanced[move[reader]]
    assert support_test == 3
    return dict(one_move=one_move, no_moves=no_moves, both_move=both_move, silent_common_site_breaks=[3, n])


def stage_start(name, reserve=0):
    check_clock(reserve)
    checkpoint(name + "_START", status="START", free_bytes=check_disk())


def practice(name, phase):
    prefix = "STAGE1" if phase == "correctness" else "STAGE2"
    status = f"{prefix}_{name}"
    stage_start(status, SECOND_RESERVE if prefix == "STAGE1" and name == CANDIDATES[1] else 0)
    frozen, origin = checked_freeze()
    if name == CANDIDATES[1]:
        assert read(OUT / f"STAGE2_{CANDIDATES[0]}.json")["status"] == "FAIL"
    if phase == "correctness":
        toy = toy_checks(name)
        rows, packets = draw(name, phase, frozen)
        checkpoint(status, status="PASS", toy=toy, sheets=rows, packets=packets, **origin)
        return
    assert read(OUT / f"STAGE1_{name}.json")["status"] == "PASS"
    rows, packets = draw(name, phase, frozen)
    summaries = {}
    for arm in ARMS:
        values = [row[arm]["auc"] for row in rows.values()]
        summaries[arm] = dict(mean_auc=mean(values), at_or_above_070=sum(v >= MIN_AUC for v in values),
                              languages={lang: mean(row[arm]["auc"] for label, row in rows.items()
                                                    if label.startswith(lang)) for lang in ("EN", "FI")})
    plant = summaries["plant"]
    passed = plant["mean_auc"] >= MIN_AUC and plant["at_or_above_070"] >= 4
    for arm in ARMS[1:]:
        summary = summaries[arm]
        passed &= CONTROL_LOW <= summary["mean_auc"] <= CONTROL_HIGH and summary["at_or_above_070"] <= 1
    checkpoint(status, status="PASS" if passed else "FAIL", sheets=rows, summaries=summaries,
               packets=packets, **origin)


def eye():
    stage_start("STAGE3")
    frozen, origin = checked_freeze()
    selected = None
    for name in CANDIDATES:
        path = OUT / f"STAGE2_{name}.json"
        if path.exists() and (pilot := read(path))["status"] == "PASS":
            selected = name
            break
    if selected is None:
        checkpoint("STAGE3", status="GATED", raw_eye_reads=0, **origin)
        return
    from nc1957_run import parse

    layout = frozen["layout"]
    assert git("rev-parse", f"HEAD:{EYE}").decode() == EYE_BLOB
    # A durable marker precedes the sole read so a crash cannot repeat it.
    checkpoint("EYE_ACCESS", status="AUTHORIZED_EXPLORATORY_READ", candidate=selected, **origin)
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() == EYE_BLOB
    bodies = parse(payload, SimpleNamespace(lengths=layout["lengths"]))
    assert builder.prefix_lengths(bodies) == list(map(tuple, layout["opening_pairs"]))
    scores = SCORERS[selected](bodies, layout)
    eligible = eligible_scores(scores, layout)
    value = rms(eligible)
    comparisons = {}
    for arm in ARMS[1:]:
        sample = [row[arm]["score_rms"] for row in pilot["sheets"].values()]
        comparisons[arm] = dict(rms=sample, upper_rank=[1 + sum(x >= value for x in sample), 1 + len(sample)])
    target = OUT / "st2015_candidates.json"
    write(target, dict(status="EXPLORATORY", candidate=selected, body_order=NAMES,
                       cell_index="zero-based after frame", score_arrays=scores,
                       score_direction="higher favors space", missing=None, eligible_rms=value,
                       controls=comparisons, upstream_reader="cc1976-v1 with full move supplied",
                       load="Zip body_order and score_arrays. Use scores only to rank legal K18 space schedules."))
    checkpoint("STAGE3", status="EXPLORATORY", raw_eye_reads=1, output=pin(target),
               score_rms=value, eligible_cells=len(eligible), comparisons=comparisons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "correctness", "pilot", "eye"))
    parser.add_argument("--candidate", choices=CANDIDATES, default=CANDIDATES[0])
    args = parser.parse_args()
    if args.stage == "freeze":
        freeze()
    elif args.stage == "eye":
        eye()
    else:
        practice(args.candidate, args.stage)


if __name__ == "__main__":
    main()

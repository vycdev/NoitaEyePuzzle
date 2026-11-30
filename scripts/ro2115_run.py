"""Frozen reading-order check and matched controls for the Noita Eye puzzle."""

import argparse
from collections import Counter
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
import sys
import time


for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

from ro2114_geometry import CSV, DERIVED, LAYOUT, LENGTHS, RAW, ROOT, fill_order, read_order, rebuild
import ro2114_run as old
from ro2114_run import (
    DETECTOR, KEY_TRIES, N, ORIGINAL, SHUFFLE_TRIES, SOURCE, SPACE, TIES, aligned_pairs,
    load_generator_inputs, nosame, pin, read, write,
)
from ro2115_geometry import ADDED, LEGACY_MENU, MENU, geometry, mixed_directions, seam_witnesses


DEFAULT_OUT = ROOT / "results/readorder_2115_20261130"
VERSION = "ro2115-v1"
PLANTS, EYE_SHUFFLES, OFF_MENU = 10, 20, 5
MIN_WINS, SHUFFLE_MAX, OFF_MENU_MAX = 9, 1, 2
OFF_MENU_TRIES = 96
ARMS = ("plant", "shuffle", "off_menu", "off_menu_shuffle")
EYE_FILES = (RAW, DERIVED, CSV)
BUILD = ["clang++", "-O3", "-std=c++17", "-dynamiclib", DETECTOR]


class Detector(old.Detector):
    def __init__(self, binary):
        self.library = ctypes.CDLL(str(binary))
        self.discover = self.library.discover
        self.discover.argtypes = (ctypes.POINTER(ctypes.c_int), ctypes.POINTER(old.Hit), ctypes.c_int)
        self.discover.restype = ctypes.c_int


class Run:
    def __init__(self, path):
        self.out = path
        self.work = path / "generated"
        self.binary = self.work / "ro2115_detector.dylib"
        self.work.joinpath("tmp").mkdir(parents=True, exist_ok=True)
        for variable in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
            os.environ[variable] = str(self.work / "tmp")
        start = path / "START.json"
        if not start.exists():
            write(start, dict(utc=utc(), uptime_at_start=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                              hard_awake_seconds=7200, workers=1))
        self.start = read(start)

    def check(self, stage=None):
        awake = time.clock_gettime(time.CLOCK_UPTIME_RAW) - self.start["uptime_at_start"]
        if stage:
            with self.out.joinpath("CLOCK.jsonl").open("a") as stream:
                stream.write(json.dumps(dict(stage=stage, utc=utc(),
                                             awake_seconds=round(awake, 6))) + "\n")
            print(f"{stage} at {awake:.3f} awake seconds", flush=True)
        if awake >= self.start["hard_awake_seconds"]:
            raise TimeoutError("Step 2115 reached its two-hour awake cap")
        return awake

    def save(self, name, data):
        write(self.out / f"{name.upper()}.json", data)
        self.check(f"{name}_checkpoint")
        return data


def utc():
    return datetime.now(timezone.utc).isoformat()


def seed(*parts):
    key = "/".join(map(str, (VERSION, *parts)))
    return int.from_bytes(sha256(key.encode()).digest()[:16], "big")


def order_hashes(orders):
    return {name: sha256(json.dumps([b[name] for b in orders], separators=(",", ":"))
                         .encode()).hexdigest() for name in MENU}


def spans(layout):
    return sorted(map(tuple, layout["windows"]))


def freeze(run, baseline, orders, books):
    import pysat
    from wl2011_runtime import seed as source_seed

    legacy, fresh, legacy_source, fresh_source = set(), set(), set(), set()
    for version, menu, seeder, base_seeds, source_seeds in (
        (old.VERSION, LEGACY_MENU, old.seed, legacy, legacy_source),
        (VERSION, MENU, seed, fresh, fresh_source),
    ):
        cases = [f"{clock}/{i}" for clock in menu for i in range(1, PLANTS + 1)]
        if version == VERSION:
            cases += [f"{clock}/off/{i}" for clock in menu for i in range(1, OFF_MENU + 1)]
            fresh.update(seed("traversal", case, attempt)
                         for case in cases if "/off/" in case
                         for attempt in range(1, OFF_MENU_TRIES + 1))
        for case in cases:
            base_seeds.update(seeder(case, stream)
                              for stream in ("source", "bank", "reset", "move", "null"))
            label = f"{version}/{seeder(case, 'source')}"
            source_seeds.update(source_seed(f"{prefix}/{label}")
                                for prefix in ("source", "source/fork-colors"))
        base_seeds.update(seeder(f"eye/{i}", "null") for i in range(1, EYE_SHUFFLES + 1))
    assert fresh.isdisjoint(legacy) and fresh_source.isdisjoint(legacy_source)
    baseline_paths = [old.OUT / f"{name}.json"
                      for name in ("FREEZE", "STAGE0", "STAGE1", "VERIFY", "RETAINED")]
    own_sources = ["scripts/ro2115_run.py", "scripts/ro2115_geometry.py"]
    hashes = {str(path.relative_to(ROOT)): pin(path) for path in baseline_paths}
    hashes.update({path: pin(path) for path in own_sources})
    hashes.update({path: spec for path, spec in baseline["hashes"].items() if path not in EYE_FILES})
    run.save("freeze", {
        "version": VERSION, "utc": utc(), "hashes": hashes,
        "eye_input_pins_copied_from_2114_until_stage2": {
            path: baseline["hashes"][path] for path in EYE_FILES},
        "detector_binary": pin(run.binary), "detector_build": BUILD,
        "versions": {"python": sys.version, "python_sat": pysat.__version__},
        "detector_settings": baseline["detector_settings"],
        "framing": baseline["framing"], "menu": MENU,
        "order_coordinate_hashes": order_hashes(orders),
        "score": "Distinct aligned coordinate pairs in all detector windows, with overlaps counted once.",
        "decision": "Only a strictly highest score wins. Any tie for highest score abstains.",
        "plant_design": baseline["plant_design"],
        "book_specs": books,
        "shuffle_design": baseline["null_design"],
        "off_menu_design": (
            "Five fresh plants per cohort with the same copy and key law. Alternate 3 EN/2 FI "
            "and 2 EN/3 FI by 1-based cohort parity. Keep whole row pairs top to bottom and "
            "independently choose left-to-right or right-to-left per pair per body. Reject exact "
            "menu traversals and all-zero menus, changing only the traversal, up to the fixed cap. "
            "Retain the first traversal with a positive score somewhere in the menu. Scores, "
            "margins and winning identities are otherwise unconditioned. A matched shuffle in "
            "the off-menu traversal accompanies each retained draw for reporting."
        ),
        "bars": dict(plant_wins_minimum=MIN_WINS, plants_and_shuffles_each=PLANTS,
                     shuffle_wins_maximum_per_order_in_cohort=SHUFFLE_MAX,
                     off_menu_each=OFF_MENU, off_menu_wins_maximum_per_order_in_cohort=OFF_MENU_MAX,
                     off_menu_all_abstain="Report only", eye_shuffles=EYE_SHUFFLES,
                     eye_decision="Outright menu winner with lead strictly above every Eye shuffle lead."),
        "seed_rule": (
            "First 16 bytes of SHA-256 of UTF-8 'ro2115-v1/' plus slash-joined parts. "
            "Plant case IDs clock/1..10 and off-menu clock/off/1..5, independent source, bank, "
            "reset, move and null streams. Off-menu traversal parts are traversal, case ID, "
            "1-based attempt. Eye shuffle IDs eye/1..20."
        ),
        "seed_disjointness": dict(base_sizes=[len(legacy), len(fresh)],
                                  source_sizes=[len(legacy_source), len(fresh_source)],
                                  overlaps=[0, 0]),
        "budget": dict(awake_seconds=7200, workers=1, space_move_tries=KEY_TRIES,
                       shuffle_tries_per_body=SHUFFLE_TRIES, off_menu_traversal_tries=OFF_MENU_TRIES),
        "prior_exposure": (
            "All-nine canonical 18-window and repaired 246-pair coordinates and fork tree are "
            "archived and were used in the plant design. Stage 0 checks those receipts and "
            "rebuilds geometry from row widths. The unexamined prediction is the Eye menu "
            "ranking and its lead relative to 20 matched shuffle leads."
        ),
    })


def decision(rows):
    values = {name: row["aligned_cells"] for name, row in rows.items()}
    highest, second = sorted(values.values(), reverse=True)[:2]
    top = [name for name, value in values.items() if value == highest]
    return dict(orders=rows, winner=top[0] if len(top) == 1 else None,
                lead=highest - second, tied_at_maximum=top)


def score(detector, physical, orders, menu=MENU, canonical_windows=None):
    scored = {}
    for name in menu:
        windows = detector(read_order(physical, orders, name))
        if name == "canonical" and canonical_windows is not None:
            assert windows == canonical_windows
        pairs = aligned_pairs(windows)
        cells = {(i, s) for i, s, _, _ in pairs} | {(j, t) for _, _, j, t in pairs}
        scored[name] = dict(aligned_cells=len(pairs), windows=len(windows), body_cells=len(cells))
    return decision(scored)


def tally(scores, menu=MENU):
    counts = Counter(sheet["winner"] for sheet in scores)
    return dict(wins={name: counts[name] for name in menu}, abstentions=counts[None])


def regrade(run, detector, orders):
    original = read(old.OUT / "STAGE1.json")
    assert pin(old.OUT / "FREEZE.json") == original["freeze"]
    manifest = read(old.OUT / "RETAINED.json")["pilot_sheets"]
    summary, changes = {}, []
    checked_files = set()
    for clock, cohort in original["scores"].items():
        new = {"plant": [], "shuffle": []}
        for idx, row in enumerate(cohort, 1):
            run.check()
            name = f"pilot_{clock}_{idx:02d}.json"
            path = old.WORK / name
            assert pin(path) == manifest[name]
            checked_files.add(name)
            sheet = read(path)
            assert sheet["label"] == row["label"]
            for arm, key in (("plant", "physical"), ("shuffle", "null_physical")):
                grade = score(detector, sheet[key], orders, LEGACY_MENU)
                previous = row[arm]
                assert all(grade[k] == previous[k] for k in ("orders", "lead", "tied_at_maximum"))
                if grade["winner"] != previous["winner"]:
                    assert grade["winner"] is None and len(grade["tied_at_maximum"]) > 1
                    changes.append((row["label"], arm, previous["winner"]))
                else:
                    assert len(grade["tied_at_maximum"]) == 1
                new[arm].append(grade)
        summary[clock] = {arm: tally(rows, LEGACY_MENU) for arm, rows in new.items()}
    assert checked_files == set(manifest) and len(checked_files) == 50
    return dict(sheets=len(checked_files), score_entries_checked=2 * len(checked_files) * len(LEGACY_MENU),
                changed_only_top_ties=True, changes=changes, cohorts=summary)


def stage0(run):
    run.check("stage0_before")
    start_cpu = time.process_time()
    prior = read(old.OUT / "FREEZE.json")
    for path, spec in prior["hashes"].items():
        if path not in EYE_FILES:
            assert pin(path) == spec, path
    compiler = subprocess.run(["clang++", "--version"], check=True, capture_output=True,
                              text=True, timeout=10).stdout.splitlines()[0]
    subprocess.run([*BUILD, "-o", str(run.binary)], cwd=ROOT,
                   check=True, timeout=min(60, 7200 - run.check()))
    children = getrusage(RUSAGE_CHILDREN)
    detector = Detector(run.binary)
    orders, frames, widths, covered = geometry()
    hashes = order_hashes(orders)
    assert {name: hashes[name] for name in LEGACY_MENU} == prior["order_coordinate_hashes"]
    archived = read(old.OUT / "STAGE0.json")
    assert archived["passed"] and archived["detector"] == pin(DETECTOR)
    assert sum(LENGTHS) == archived["body_glyphs"] == 1027
    assert sum(sum(shape) for shape in widths) == archived["individual_eyes"] == 3108
    books, corpora, layout, parts = load_generator_inputs()
    assert books == prior["book_specs"]
    expected = sorted((w["i"], w["start"], w["j"], w["other_start"], w["length"])
                      for w in read(ORIGINAL)["windows"])
    assert spans(layout) == expected and len(expected) == 18
    assert list(map(list, expected)) == archived["expected_windows"] == archived["detected_windows"]
    ties = read(TIES)
    repaired = aligned_pairs(ties["trim_windows"])
    assert len(repaired) == archived["repaired_panel_unique_pairs"] == 246
    assert repaired == {(i, s, j, t) for (i, s), (j, t) in ties["trim_edges"]}
    assert repaired <= aligned_pairs(expected)
    broken = seam_witnesses(orders, expected)
    for values, winner in (((0, 0, 0), None), ((31, 31, 0), None), ((0, 31, 0), "1")):
        assert decision({str(k): {"aligned_cells": value} for k, value in enumerate(values)})["winner"] == winner
    freeze(run, prior, orders, books)
    historical = regrade(run, detector, orders)
    run.save("stage0", {
        "passed": True, "stage_cpu_seconds": time.process_time() - start_cpu,
        "compiler": compiler, "compiler_cpu_seconds": children.ru_utime + children.ru_stime,
        "body_glyphs": sum(LENGTHS), "frames_excluded": len(frames),
        "canonical_archived_windows": expected, "full_window_unique_pairs": len(aligned_pairs(expected)),
        "repaired_panel_unique_pairs": len(repaired), "glyphs_covered_exactly_once_by_order": covered,
        "original_order_hashes_match": True, "cross_seam_windows_broken_by_added_order": broken,
        "eye_glyph_files_opened": 0, "old_pilot_regrade": historical,
    })
    return detector, orders, frames, widths, corpora, layout, parts


def make_plant(layout, parts, corpus, label):
    """The step 2114 Separator16 plant law with step 2115 seed streams."""
    from cd1917_intake import encode as independent_encrypt
    from el1774_model import universal_no_double
    from fm1577_common import encrypt
    from nj1775_model import bank
    from ra1941_model import derangement
    from wl2011_cases import draw_source, validate_sheet

    plain, source = draw_source(layout, corpus, f"{VERSION}/{seed(label, 'source')}", parts)
    readers = bank("no-adjacent", seed(label, "bank"))
    reset = Random(seed(label, "reset")).sample(range(N), N)
    move_rng = Random(seed(label, "move"))
    identity = list(range(N))
    for attempt in range(1, KEY_TRIES + 1):
        row = derangement(move_rng, move_rng.sample(range(N), 16))
        if universal_no_double(row, SPACE, readers):
            break
    else:
        raise RuntimeError(f"Unresolved zero-double space move for {label}")
    moves = [identity] * SPACE + [row]
    assert sorted(row) == identity and sum(a != b for a, b in enumerate(row)) == 16
    assert all(universal_no_double(move, a, readers) for a, move in enumerate(moves))
    cipher = encrypt(plain, reset, moves, readers)
    assert independent_encrypt(readers, reset, moves, plain) == cipher
    validate_sheet(layout, cipher, plain, (reset, moves, readers))
    return dict(plaintext=plain, ciphertext=cipher, source=source, reset=reset, moves=moves,
                readers=readers, space_move_attempts=attempt)


def shuffle(run, bodies, label, expected_forks):
    """The step 2114 suffix shuffle, retaining the opening through each fork."""
    from fs1883_geometry import forks

    observed = forks(bodies)
    assert observed == list(map(tuple, expected_forks))
    assert all(map(nosame, bodies))
    cuts = [0] * len(bodies)
    for i, j, depth in observed:
        for b in (i, j):
            cuts[b] = max(cuts[b], min(depth + 1, len(bodies[b])))
    rng = Random(seed(label, "null"))
    out = []
    for body, cut in zip(bodies, cuts, strict=True):
        run.check()
        prefix, suffix = body[:cut], body[cut:]
        for _ in range(SHUFFLE_TRIES):
            rng.shuffle(suffix)
            candidate = prefix + suffix
            if nosame(candidate):
                break
        else:
            raise RuntimeError(f"Unresolved zero-double shuffle for {label}")
        assert Counter(candidate) == Counter(body)
        out.append(candidate)
    assert forks(out) == observed and out != bodies
    return out


def roundtrip(detector, sheet, clock, orders):
    from cd1917_intake import encode as independent_encrypt
    from fm1577_common import decrypt
    from fs1883_geometry import scan

    cipher = read_order(sheet["physical"], orders, clock)
    reset, moves, readers = (sheet[field] for field in ("reset", "moves", "readers"))
    recovered = decrypt(cipher, reset, moves, readers)
    assert recovered == sheet["plaintext"]
    assert independent_encrypt(readers, reset, moves, recovered) == cipher
    assert read_order(sheet["physical"], orders, "canonical") != cipher
    for bodies in (cipher, sheet["true_clock_null"]):
        assert detector(bodies) == scan(bodies)
    return dict(sheet=sheet["label"], recovered_glyphs=sum(map(len, recovered)),
                exact_reencryption=True, independent_detector_plant_and_shuffle=True)


def score_case(run, detector, orders, frames, widths, corpus, layout, parts, label, lang, clock):
    run.check()
    plant = make_plant(layout, parts, corpus, label)
    cipher = plant["ciphertext"]
    history = Counter()
    directions = None
    seating = orders
    if clock == "off_menu":
        for attempt in range(1, OFF_MENU_TRIES + 1):
            run.check()
            seating, directions = mixed_directions(orders, Random(seed("traversal", label, attempt)))
            if seating is None:
                history["menu_traversal"] += 1
                continue
            physical = fill_order(cipher, widths, frames, seating, clock)
            grade = score(detector, physical, orders)
            if any(row["aligned_cells"] > 0 for row in grade["orders"].values()):
                break
            history["all_zero"] += 1
        else:
            raise RuntimeError(f"No positive off-menu comparison for {label} in the frozen cap")
    else:
        physical = fill_order(cipher, widths, frames, seating, clock)
        grade = score(detector, physical, orders)
    control = shuffle(run, cipher, label, layout["opening_pairs"])
    control_physical = fill_order(control, widths, frames, seating, clock)
    assert read_order(physical, seating, clock) == cipher
    assert read_order(control_physical, seating, clock) == control
    assert any(cipher[i][s] != control[i][s] or cipher[j][t] != control[j][t]
               for i, s, j, t in aligned_pairs(layout["windows"]))
    sheet = dict(plant, label=label, language=lang, true_order=clock,
                 physical=physical, null_physical=control_physical,
                 true_clock_null=control, off_menu_directions=directions)
    name = f"pilot_{label.replace('/', '_')}.json"
    write(run.work / name, sheet, compact=True)
    return sheet, grade, score(detector, control_physical, orders), dict(history), name


def stage1(run, detector, orders, frames, widths, corpora, layout, parts):
    run.check("stage1_before")
    started = time.process_time()
    results, summaries, manifest, checks = {}, {}, {}, {}
    for cohort_index, clock in enumerate(MENU, 1):
        arm_scores = {arm: [] for arm in ARMS}
        for off_menu, count, arm, null_arm in (
            (False, PLANTS, "plant", "shuffle"),
            (True, OFF_MENU, "off_menu", "off_menu_shuffle"),
        ):
            english = (3 if cohort_index % 2 else 2) if off_menu else 5
            for index in range(1, count + 1):
                label = f"{clock}/off/{index}" if off_menu else f"{clock}/{index}"
                lang = "en" if index <= english else "fi"
                sheet, grade, control, rejects, name = score_case(
                    run, detector, orders, frames, widths, corpora[lang], layout, parts,
                    label, lang, "off_menu" if off_menu else clock,
                )
                record = dict(label=label, language=lang)
                arm_scores[arm].append(dict(record, **grade, off_menu_rejections=rejects))
                arm_scores[null_arm].append(dict(record, **control))
                manifest[name] = pin(run.work / name)
                if not off_menu and index == 1 and clock in ("pair_reverse", "bottom_first"):
                    checks[clock] = roundtrip(detector, sheet, clock, orders)
        counts = {arm: tally(arm_scores[arm]) for arm in ARMS}
        summaries[clock] = dict(
            counts,
            power_pass=counts["plant"]["wins"][clock] >= MIN_WINS,
            shuffle_pass=max(counts["shuffle"]["wins"].values()) <= SHUFFLE_MAX,
            off_menu_pass=max(counts["off_menu"]["wins"].values()) <= OFF_MENU_MAX,
            off_menu_all_abstain=counts["off_menu"]["abstentions"] == OFF_MENU,
        )
        results[clock] = arm_scores
        run.check(f"stage1_{clock}_finished")
    assert set(checks) == {"pair_reverse", "bottom_first"}
    assert len(manifest) == len(MENU) * (PLANTS + OFF_MENU)
    retain = dict(detector=pin(run.binary), pilot_sheets=manifest,
                  retained_bytes=run.binary.stat().st_size + sum(item["bytes"] for item in manifest.values()),
                  synthetic_regeneration="python -B scripts/ro2115_run.py pilot "
                                         "--output results/readorder_2115_20261130/generated/replay")
    run.save("retained", retain)
    passed = all(row["power_pass"] and row["shuffle_pass"] and row["off_menu_pass"]
                 for row in summaries.values())
    return run.save("stage1", dict(
        passed=passed, freeze=pin(run.out / "FREEZE.json"), cohorts=summaries, scores=results,
        known_key_roundtrips=checks, stage_cpu_seconds=time.process_time() - started,
    ))


def stage2(run, pilot):
    run.check("stage2_before")
    if not pilot["passed"]:
        return run.save("stage2", dict(status="gated", reason="Stage 1 did not pass every bar",
                                      eye_glyph_files_opened=0, eye_menu_scoring_runs=0,
                                      eye_shuffles=0, readable=False))
    started = time.process_time()
    assert not (run.out / "STAGE2.json").exists()
    prior = read(run.out / "FREEZE.json")
    assert pin(run.out / "FREEZE.json") == pilot["freeze"]
    for path, spec in prior["hashes"].items():
        assert pin(path) == spec, path
    assert prior["detector_binary"] == pin(run.binary)
    orders, frames, widths, _ = geometry()
    assert order_hashes(orders) == prior["order_coordinate_hashes"]
    detector = Detector(run.binary)
    write(run.work / "eye_scoring_started.json", dict(utc=utc(), freeze=pilot["freeze"]))
    for path, spec in prior["eye_input_pins_copied_from_2114_until_stage2"].items():
        assert pin(path) == spec, path
    physical, actual_frames, legacy_orders = rebuild()
    assert actual_frames == frames
    assert [{name: body[name] for name in LEGACY_MENU} for body in orders] == legacy_orders
    expected = list(map(tuple, read(run.out / "STAGE0.json")["canonical_archived_windows"]))
    observed = score(detector, physical, orders, canonical_windows=expected)
    canonical = read_order(physical, orders, "canonical")
    forks = read(TIES)["opening_pairs"]
    shuffles = []
    for index in range(1, EYE_SHUFFLES + 1):
        label = f"eye/{index}"
        control = shuffle(run, canonical, label, forks)
        shuffled = fill_order(control, widths, frames, orders, "canonical")
        assert read_order(shuffled, orders, "canonical") == control
        shuffles.append(dict(label=label, **score(detector, shuffled, orders)))
    max_lead = max(row["lead"] for row in shuffles)
    rank_tail = 1 + sum(row["lead"] >= observed["lead"] for row in shuffles)
    qualifies = observed["winner"] is not None and observed["lead"] > max_lead
    return run.save("stage2", dict(
        status="scored", eye_glyph_files_opened=len(EYE_FILES), eye_menu_scoring_runs=1,
        eye_shuffles=EYE_SHUFFLES, observed=observed, shuffles=shuffles,
        shuffle_maximum_lead=max_lead, lead_rank_tail=[rank_tail, len(shuffles) + 1],
        supported_order=observed["winner"] if qualifies else None, readable=False,
        stage_cpu_seconds=time.process_time() - started,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "eyes"))
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    output = (ROOT / args.output).resolve()
    if output != DEFAULT_OUT and not output.is_relative_to(DEFAULT_OUT / "generated"):
        parser.error("Replay outputs must be under the step's ignored generated directory.")
    if args.stage == "eyes" and output != DEFAULT_OUT:
        parser.error("Eye scoring is available only in the original gated run.")
    run = Run(output)
    if args.stage == "pilot":
        assert not any((run.out / f"{name}.json").exists()
                       for name in ("FREEZE", "STAGE0", "STAGE1", "STAGE2"))
        pilot = stage1(run, *stage0(run))
        if not pilot["passed"]:
            stage2(run, pilot)
    else:
        assert read(run.out / "STAGE0.json")["passed"]
        pilot = read(run.out / "STAGE1.json")
        assert pilot["passed"]
        stage2(run, pilot)


if __name__ == "__main__":
    main()

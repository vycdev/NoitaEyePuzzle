"""Freeze and test a direction-sensitive reading-order rule for the Noita puzzle."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from math import ceil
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

import pysat
from ro2114_geometry import CSV, DERIVED, LAYOUT, LENGTHS, RAW, ROOT, fill_order, read_order, rebuild
import ro2114_run as step2114
from ro2114_run import DETECTOR, KEY_TRIES, SHUFFLE_TRIES, aligned_pairs, load_generator_inputs, pin, read, write
import ro2115_run as step2115
from ro2115_geometry import LEGACY_MENU, MENU, geometry, mixed_directions, triangle_id
from ro2115_run import Detector, order_hashes, roundtrip, tally
from ro2116_plants import independent_null, key, plant, shuffle
from ro2116_prefix import ALPHABET, OPENING, direction_agreements, intervals, prefix_score, prefix_terms, witness_all_pairs
from wl2011_cases import source_parts, word_clauses
from wl2011_runtime import seed as tree_seed


OUT = ROOT / "results/readorder_2116_20261130"
VERSION = "ro2116-v1"
CALIBRATION = 1000
PLANTS, OFF_MENU, EYE_SHUFFLES = 10, 5, 20
MIN_WINS, MAX_CONTROL_WINS = 9, 1
OFF_MENU_TRIES = 96
ARMS = ("plant", "shuffle", "independent")
EYE_INPUTS = (RAW, DERIVED, CSV)
BUILD = ["clang++", "-O3", "-std=c++17", "-dynamiclib", DETECTOR]


def utc():
    return datetime.now(timezone.utc).isoformat()


class Run:
    def __init__(self, out):
        self.out = out
        self.work = out / "generated"
        self.binary = self.work / "ro2116_detector.dylib"
        tmp = self.work / "tmp"
        tmp.mkdir(parents=True, exist_ok=True)
        for variable in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
            os.environ[variable] = str(tmp)
        start = out / "START.json"
        if not start.exists():
            write(start, dict(utc=utc(), uptime_at_start=time.clock_gettime(time.CLOCK_UPTIME_RAW),
                              hard_awake_seconds=7200, workers=1))
        self.start = read(start)

    def check(self):
        awake = time.clock_gettime(time.CLOCK_UPTIME_RAW) - self.start["uptime_at_start"]
        if awake >= self.start["hard_awake_seconds"]:
            raise TimeoutError("Step 2116 reached its two-hour awake cap")
        return awake

    def mark(self, stage):
        awake = self.check()
        with (self.out / "CLOCK.jsonl").open("a") as stream:
            stream.write(f'{{"stage":"{stage}","utc":"{utc()}","awake_seconds":{awake:.6f}}}\n')
        print(f"{stage} at {awake:.3f} awake seconds", flush=True)

    def save(self, name, data, compact=False):
        write(self.out / f"{name}.json", data, compact=compact)
        self.mark(f"{name.lower()}_checkpoint")
        return data


def seed(*parts):
    payload = "/".join(map(str, (VERSION, *parts))).encode()
    return int.from_bytes(sha256(payload).digest()[:16], "big")


def seed_disjointness():
    known, known_tree, fresh, fresh_tree = set(), set(), set(), set()
    for runner, menu in ((step2114, LEGACY_MENU), (step2115, MENU)):
        labels = [f"{name}/{i}" for name in menu for i in range(1, PLANTS + 1)]
        if runner is step2115:
            off = [f"{name}/off/{i}" for name in menu for i in range(1, OFF_MENU + 1)]
            known.update(runner.seed("traversal", label, attempt)
                         for label in off for attempt in range(1, runner.OFF_MENU_TRIES + 1))
            labels += off
        for label in labels:
            known.update(runner.seed(label, stream) for stream in ("source", "bank", "reset", "move", "null"))
            for prefix in ("source", "source/fork-colors"):
                known_tree.add(tree_seed(f"{prefix}/{runner.VERSION}/{runner.seed(label, 'source')}"))
        known.update(runner.seed(f"eye/{i}", "null") for i in range(1, EYE_SHUFFLES + 1))
    for name in MENU:
        for i in range(1, CALIBRATION + 1):
            label = f"cal/{name}/{i}"
            fresh.update(seed(label, part) for part in ("bank", "move", "independent_reset", "independent_source"))
        for i in range(1, PLANTS + 1):
            label = f"{name}/{i}"
            fresh.update(seed(label, part) for part in
                         ("bank", "move", "reset", "source", "null", "independent_reset", "independent_source"))
        for i in range(1, OFF_MENU + 1):
            label = f"{name}/off/{i}"
            fresh.update(seed(label, part) for part in ("bank", "move", "reset", "source"))
            fresh.update(seed("traversal", label, attempt) for attempt in range(1, OFF_MENU_TRIES + 1))
        for label in ([f"{name}/{i}" for i in range(1, PLANTS + 1)]
                      + [f"{name}/off/{i}" for i in range(1, OFF_MENU + 1)]):
            for prefix in ("source", "source/fork-colors"):
                fresh_tree.add(tree_seed(f"{prefix}/{VERSION}/{seed(label, 'source')}"))
    fresh.update(seed(f"eye/{i}", "null") for i in range(1, EYE_SHUFFLES + 1))
    assert fresh.isdisjoint(known) and fresh_tree.isdisjoint(known_tree)
    return dict(base=[len(known), len(fresh)], tree=[len(known_tree), len(fresh_tree)], overlaps=[0, 0])


def decision(scored, cutoffs):
    eligible = sorted((name for name, row in scored.items() if row["A83"] > cutoffs[name]),
                      key=lambda name: -scored[name]["copy"])
    if not eligible:
        return dict(winner=None, lead=0, eligible=eligible, tied_at_top=[])
    best = scored[eligible[0]]["copy"]
    tied = [name for name in eligible if scored[name]["copy"] == best]
    second = scored[eligible[1]]["copy"] if len(eligible) > 1 else 0
    return dict(winner=tied[0] if len(tied) == 1 else None, lead=best - second,
                eligible=eligible, tied_at_top=tied)


def stage0(run):
    run.mark("stage0_before")
    started = time.process_time()
    prior_path = step2115.DEFAULT_OUT / "FREEZE.json"
    prior = read(prior_path)
    hashes = {path: spec for path, spec in prior["hashes"].items() if path not in EYE_INPUTS}
    extra = [prior_path, step2115.DEFAULT_OUT / "STAGE0.json"]
    extra += [ROOT / f"scripts/ro2116_{name}.py" for name in ("run", "plants", "prefix")]
    extra += [ROOT / "scripts" / f"{module}.py" for module in ("wj1969_windows", "wl2011_cases")]
    hashes.update({str(path.relative_to(ROOT)): pin(path) for path in extra})
    for path, spec in hashes.items():
        assert pin(path) == spec, path
    compiler = subprocess.run(["clang++", "--version"], check=True, capture_output=True,
                              text=True, timeout=10).stdout.splitlines()[0]
    subprocess.run([*BUILD, "-o", str(run.binary)], cwd=ROOT, check=True,
                   timeout=min(60, run.start["hard_awake_seconds"] - run.check()))
    children = getrusage(RUSAGE_CHILDREN)
    detector = Detector(run.binary)

    orders, frames, widths, covered = geometry()
    coordinate_hashes = order_hashes(orders)
    assert coordinate_hashes == prior["order_coordinate_hashes"]
    assert MENU == prior["menu"] and set(covered.values()) == {sum(LENGTHS)}
    books, corpora, layout, parts = load_generator_inputs()
    assert books == prior["book_specs"] and [d for d, _ in layout["opening_tree"]] == [2, 5, 9, 20, 24]
    windows = sorted(map(tuple, layout["windows"]))
    archived = read(step2115.DEFAULT_OUT / "STAGE0.json")
    assert list(map(list, windows)) == archived["canonical_archived_windows"]
    assert len(windows) == 18 and len(aligned_pairs(windows)) == archived["full_window_unique_pairs"] == 365
    null_layout = dict(layout, opening_pairs=[])
    groups, flags, forks = source_parts(null_layout)
    assert not forks
    null_parts = groups, word_clauses(null_layout, flags, forks, 12)

    toy = [[1, 2, 3, 4, 5, 6], [1, 2, 9, 4, 8, 6], [1, 7, 3, 4, 8, 0]]
    terms = prefix_terms(toy)
    # Hand check: L=2/1/1, two later matches per pair, 3/4/4 later comparisons.
    assert [term[2:] for term in terms] == [(2, 2, 3), (1, 2, 4), (1, 2, 4)]
    assert prefix_score(terms) == -155
    witnesses = witness_all_pairs(orders)
    assert len(witnesses) == 21
    for name in ("canonical", "pair_reverse"):
        assert name in MENU
    assert all(body["pair_reverse"] == body["bottom_first"][::-1] for body in orders)
    by_score = {"A": {"A83": 4, "copy": 8}, "B": {"A83": 5, "copy": 8}}
    assert decision(by_score, {"A": 4, "B": 5})["winner"] is None
    assert decision(by_score, {"A": 4, "B": 4})["winner"] == "B"
    assert decision(by_score, {"A": 3, "B": 4})["winner"] is None
    assert decision(by_score, {"A": 4, "B": 4})["lead"] == 8

    run.save("FREEZE", {
        "version": VERSION, "utc": utc(), "hashes": hashes,
        "eye_input_pins_copied_from_prior_until_stage2": prior["eye_input_pins_copied_from_2114_until_stage2"],
        "detector_binary": pin(run.binary), "build": BUILD, "compiler": compiler,
        "versions": dict(python=sys.version, python_sat=pysat.__version__),
        "framing": prior["framing"], "order_coordinates": coordinate_hashes,
        "classes": [[name] for name in MENU], "menu": MENU,
        "equivalence_proof": (
            "For each menu pair pick k<=52 where the first k triangles differ as sets in E1 or W1. "
            "In the left order only E1 and W1 share labels, by assigning 0/1 alternately for the first k "
            "clocks. Every body uses its own disjoint two-label alphabet elsewhere. The left order has "
            "L=k and no post-fork matches for this pair. In the right order at least one reads a private "
            "label within k clocks, so L<k. The chance credit gained is at most (k-L)/83. Other body pairs "
            "contribute identical constants. Every pair is distinguished by A irrespective of the copy score."
        ),
        "copy": dict(rule=prior["score"], detector_settings=prior["detector_settings"]),
        "prefix": {
            "scale": ALPHABET, "opening_read_positions": OPENING,
            "formula": "Sum L - (H - m/83) across all unordered pairs of bodies",
            "L": "Zero-based index of the first mismatch in the complete reads, or shorter length if none.",
            "H": "Equal glyphs at equal indices strictly after the mismatch and below 52 and both lengths.",
            "m": "Count of opportunities for H, max(0,min(52,len(x),len(y))-L-1).",
            "chance": ("For fixed source, bank and moves, independent uniform reset permutations give "
                       "independent uniform labels across bodies at a fixed pair of read indices. "
                       "The marginal equality probability is exactly 1/83. This credit is not a claim "
                       "of conditional independence given the fork or across positions."),
        },
        "null_calibration": {
            "count_per_order": CALIBRATION, "each_language": CALIBRATION // 2,
            "sampling": "Use independent-reset sheets seated and read in that order. Separate seeds from all pilot cases.",
            "cutoff": "Nearest rank ceil(99*n/100) from the ascending A83 values. Strictly above qualifies.",
        },
        "decision": ("Only the strict top copy score among A qualifiers wins. No qualifiers or a shared "
                     "maximum abstains. Lead is the winner's copy score minus the next qualifying copy "
                     "score, or minus zero if there is only one qualifier. Abstentions have lead zero."),
        "plant_design": prior["plant_design"],
        "books": books,
        "shuffle": ("Independently permute each entire body conditional on zero adjacent doubles in the "
                    "true order. Keep lengths and within-body counts and release opening and copy ties. "
                    "The 20 Eye shuffles use the published order as the declared reference clock."),
        "independent_reset": (
            "Retain all 18 plaintext copy coordinates and word constraints. Draw nine independent "
            "within-book offsets and impose no opening tree. Use independent uniform reset permutations "
            "for the nine bodies. Pilot nulls share the bank and move with their matched plant. "
            "Calibration nulls draw their own bank and move."
        ),
        "off_menu": (
            "Five per cohort, 3 EN/2 FI for odd cohorts and 2 EN/3 FI for even. Take the first traversal "
            "outside the menu from random left/right choices within each row pair of each body, with all "
            "pairs top to bottom. Keep all scores. Report exact matching within-pair subsequences "
            "regardless of row-pair schedule and whether a winner maximizes that count, allowing ties."
        ),
        "bars": dict(plant_true_wins_at_least=MIN_WINS, plant_count=PLANTS,
                     control_wins_at_most_per_class_per_cohort=MAX_CONTROL_WINS, control_count_per_arm=PLANTS,
                     off_menu_count=OFF_MENU, off_menu_report_only=True, eye_shuffles=EYE_SHUFFLES,
                     eye="Strict winner with lead strictly above the maximum of the 20 shuffle leads."),
        "seeds": ("Unsigned first 16 bytes of SHA-256 of slash-joined VERSION and parts. Plant IDs "
                  "order/1..10, calibration cal/order/1..1000, off-menu order/off/1..5, "
                  "Eye shuffle eye/1..20. Streams bank, move, source, reset, null, independent_reset, "
                  "independent_source, and traversal (parts traversal, label, 1-based attempt)."),
        "seed_disjointness_vs_2114_2115": seed_disjointness(),
        "budget": dict(awake_seconds=7200, workers=1, move_attempts=KEY_TRIES,
                       shuffle_attempts_per_body=SHUFFLE_TRIES, off_menu_traversal_attempts=OFF_MENU_TRIES),
        "prior_exposure": ("Archived all-nine opening tree, geometry, 18 copy windows and their prior "
                           "canonical recount inform the plant generator. The unexamined prediction "
                           "is the gated direction-sensitive ranking and its lead versus matched shuffles."),
    })
    run.save("STAGE0", dict(passed=True, body_glyphs=sum(LENGTHS), frames_excluded=len(frames),
                           glyphs_read_exactly_once_by_class=covered, canonical_windows=windows,
                           canonical_archived_distinct_copy_pairs=365, equivalence_witnesses=witnesses,
                           pair_reverse_is_full_reversal_of_bottom_first=True,
                           toy=dict(bodies=toy, terms=terms, A83=prefix_score(terms)),
                           stage_cpu_seconds=time.process_time() - started + children.ru_utime + children.ru_stime,
                           eye_glyph_files_opened=0))
    return detector, orders, frames, widths, corpora, layout, parts, null_layout, null_parts


def calibrate(run, corpora, layout, parts):
    run.mark("calibration_before")
    scores = {}
    for name in MENU:
        values = []
        for i in range(1, CALIBRATION + 1):
            run.check()
            label = f"cal/{name}/{i}"
            corpus = corpora["en" if i % 2 else "fi"]
            sheet = independent_null(layout, parts, corpus, label, seed, key(run, seed, label))
            # Fill followed by rereading in the same order is exactly the true-clock sequence.
            values.append(prefix_score(prefix_terms(sheet["ciphertext"])))
        scores[name] = values
        run.mark(f"calibration_{name}_finished")
    rank = ceil(99 * CALIBRATION / 100)
    cutoffs = {name: sorted(values)[rank - 1] for name, values in scores.items()}
    run.save("CALIBRATION", dict(rank=rank, draws_per_class=CALIBRATION, A83_cutoffs=cutoffs,
                                 A83_draw_sequence=scores, freeze=pin(run.out / "FREEZE.json")), compact=True)
    return cutoffs


def score(detector, bodies_by_order, cutoffs, support=None):
    scored = {}
    for name, bodies in bodies_by_order:
        terms = prefix_terms(bodies)
        windows = detector(bodies)
        pairs = aligned_pairs(windows)
        scored[name] = dict(A83=prefix_score(terms), prefix=sum(t[2] for t in terms),
                            later_matches=sum(t[3] for t in terms), later_comparisons=sum(t[4] for t in terms),
                            copy=len(pairs), windows=len(windows))
        if support is not None:
            support[name] = (windows, terms, pairs)
    return dict(orders=scored, **decision(scored, cutoffs))


def physical_score(detector, cipher, seating, orders, frames, widths, name, cutoffs):
    physical = fill_order(cipher, widths, frames, seating, name)
    assert read_order(physical, seating, name) == cipher
    return physical, score(detector, ((m, read_order(physical, orders, m)) for m in MENU), cutoffs)


def copy_leaders(scored):
    best = max(row["copy"] for row in scored.values())
    return [name for name, row in scored.items() if row["copy"] == best]


def off_menu_seating(orders, label):
    for attempt in range(1, OFF_MENU_TRIES + 1):
        traversal, directions = mixed_directions(orders, Random(seed("traversal", label, attempt)))
        if traversal is not None:
            return traversal, directions, attempt
    raise RuntimeError(f"Off-menu traversal draw capped for {label}")


def stage1(run, detector, orders, frames, widths, corpora, layout, parts, null_layout, null_parts):
    run.mark("stage1_before")
    started = time.process_time()
    cutoffs = calibrate(run, corpora, null_layout, null_parts)
    results, summaries, manifest, checks = {}, {}, {}, {}
    for index, clock in enumerate(MENU, 1):
        rows, off_rows = [], []
        for i in range(1, PLANTS + 1):
            run.check()
            label = f"{clock}/{i}"
            lang = "en" if i <= 5 else "fi"
            common_key = key(run, seed, label)
            main = plant(layout, parts, corpora[lang], label, seed, VERSION, common_key)
            null = independent_null(null_layout, null_parts, corpora[lang], label, seed, common_key, audit=True)
            shuffled = shuffle(run, main["ciphertext"], label, seed)
            arms = (main["ciphertext"], shuffled, null["ciphertext"])
            physicals, grades = {}, {}
            for arm, cipher in zip(ARMS, arms, strict=True):
                physicals[arm], grades[arm] = physical_score(detector, cipher, orders, orders,
                                                             frames, widths, clock, cutoffs)
            if i == 1 and clock in ("pair_reverse", "bottom_first"):
                sheet = dict(main, label=label, physical=physicals["plant"], true_clock_null=shuffled)
                checks[clock] = roundtrip(detector, sheet, clock, orders)
            path = run.work / f"pilot_{clock}_{i:02d}.json"
            write(path, dict(label=label, language=lang, plant=main, independent=null,
                             shuffled=shuffled, physical=physicals), compact=True)
            manifest[path.name] = pin(path)
            rows.append(dict(label=label, language=lang, **grades,
                             copy_only_plant_leaders=copy_leaders(grades["plant"]["orders"])))
        for i in range(1, OFF_MENU + 1):
            run.check()
            label = f"{clock}/off/{i}"
            lang = "en" if i <= 2 + index % 2 else "fi"
            main = plant(layout, parts, corpora[lang], label, seed, VERSION, key(run, seed, label))
            traversal, directions, attempt = off_menu_seating(orders, label)
            physical, grade = physical_score(detector, main["ciphertext"], traversal, orders,
                                              frames, widths, "off_menu", cutoffs)
            agreements = direction_agreements(traversal)
            counts = agreements["same_direction"]
            maximum = max(counts.values())
            nearby = [name for name, count in counts.items() if count == maximum]
            off_rows.append(dict(label=label, language=lang, **grade, direction=agreements,
                                 closest_by_direction=nearby))
            path = run.work / f"off_menu_{clock}_{i:02d}.json"
            write(path, dict(label=label, language=lang, plant=main, physical=physical,
                             directions=directions, traversal_attempt=attempt), compact=True)
            manifest[path.name] = pin(path)
        tallies = {arm: tally([row[arm] for row in rows]) for arm in ARMS}
        summaries[clock] = dict(
            **tallies, power_pass=tallies["plant"]["wins"][clock] >= MIN_WINS,
            shuffle_pass=max(tallies["shuffle"]["wins"].values()) <= MAX_CONTROL_WINS,
            independent_pass=max(tallies["independent"]["wins"].values()) <= MAX_CONTROL_WINS,
            off_menu=tally(off_rows),
            off_menu_winner_closest=sum(row["winner"] in row["closest_by_direction"] for row in off_rows),
        )
        results[clock] = dict(matched=rows, off_menu=off_rows)
        run.mark(f"stage1_{clock}_finished")
    run.save("RETAINED", dict(detector=pin(run.binary), pilot_sheets=manifest,
                             retained_bytes=run.binary.stat().st_size + sum(p["bytes"] for p in manifest.values()),
                             regeneration="python -B scripts/ro2116_run.py pilot "
                                          "--output results/readorder_2116_20261130/generated/replay"))
    assert len(manifest) == len(MENU) * (PLANTS + OFF_MENU) and len(checks) == 2
    passed = all(row["power_pass"] and row["shuffle_pass"] and row["independent_pass"]
                 for row in summaries.values())
    return run.save("STAGE1", dict(passed=passed, freeze=pin(run.out / "FREEZE.json"),
                                  calibration=pin(run.out / "CALIBRATION.json"),
                                  A83_cutoffs=cutoffs, known_key_roundtrips=checks,
                                  cohorts=summaries, scores=results,
                                  stage_cpu_seconds=time.process_time() - started), compact=True)


def coverage(order, orders, support):
    _, terms, pairs = support
    inspected = [set(range(min(OPENING, size))) for size in LENGTHS]
    opening_events, copied = ([set() for _ in LENGTHS] for _ in range(2))
    for i, j, depth, _, _ in terms:
        inspected[i].update(range(min(LENGTHS[i], depth + 1)))
        inspected[j].update(range(min(LENGTHS[j], depth + 1)))
        opening_events[i].update(range(min(LENGTHS[i], depth + 1)))
        opening_events[j].update(range(min(LENGTHS[j], depth + 1)))
    for i, s, j, t in pairs:
        copied[i].add(s)
        copied[j].add(t)
    reports = []
    for body, a, events, c in zip(orders, inspected, opening_events, copied, strict=True):
        ranks = {triangle_id(t): idx for idx, t in enumerate(body[order])}
        crib_clocks = [ranks[triangle_id(t)] for t in body["canonical"][:30]]
        reports.append(dict(A_indices=intervals(a), prefix_through_first_mismatch=intervals(events),
                            copy_indices=intervals(c), copy_indices_after_A=intervals(c - a),
                            published_crib_in_this_order=crib_clocks,
                            published_crib_matching_clocks=sum(i == j for i, j in enumerate(crib_clocks)),
                            published_crib_in_A=sum(i in a for i in crib_clocks),
                            published_crib_in_A_or_copy=sum(i in a or i in c for i in crib_clocks)))
    return reports


def stage2(run, pilot):
    run.mark("stage2_before")
    if not pilot["passed"]:
        return run.save("STAGE2", dict(status="gated", reason="Stage 1 did not pass every frozen bar",
                                      eye_glyph_files_opened=0, eye_menu_scoring_runs=0,
                                      eye_shuffles=0, readable=False, stage_cpu_seconds=0))
    started = time.process_time()
    assert not (run.out / "STAGE2.json").exists()
    assert read(run.out / "STAGE0.json")["passed"]
    assert pin(run.out / "FREEZE.json") == pilot["freeze"]
    assert pin(run.out / "CALIBRATION.json") == pilot["calibration"]
    assert read(run.out / "CALIBRATION.json")["A83_cutoffs"] == pilot["A83_cutoffs"]
    frozen = read(run.out / "FREEZE.json")
    for path, spec in frozen["hashes"].items():
        assert pin(path) == spec, path
    assert pin(run.binary) == frozen["detector_binary"]
    orders, frames, widths, _ = geometry()
    assert order_hashes(orders) == frozen["order_coordinates"]
    detector = Detector(run.binary)
    write(run.work / "eye_scoring_started.json", dict(utc=utc(), freeze=pilot["freeze"]))
    for path, spec in frozen["eye_input_pins_copied_from_prior_until_stage2"].items():
        assert pin(path) == spec, path
    physical, actual_frames, legacy_orders = rebuild()
    assert frames == actual_frames
    assert [{m: body[m] for m in LEGACY_MENU} for body in orders] == legacy_orders
    observed_reads = {name: read_order(physical, orders, name) for name in MENU}
    support = {}
    observed = score(detector, observed_reads.items(), pilot["A83_cutoffs"], support)
    assert support["canonical"][0] == list(map(tuple, read(run.out / "STAGE0.json")["canonical_windows"]))
    shuffles = []
    for i in range(1, EYE_SHUFFLES + 1):
        label = f"eye/{i}"
        shuffled = shuffle(run, observed_reads["canonical"], label, seed)
        _, grade = physical_score(detector, shuffled, orders, orders, frames, widths,
                                  "canonical", pilot["A83_cutoffs"])
        shuffles.append(dict(label=label, **grade))
    max_lead = max(row["lead"] for row in shuffles)
    winner = observed["winner"]
    supported = winner if winner is not None and observed["lead"] > max_lead else None
    return run.save("STAGE2", dict(
        status="scored", eye_glyph_files_opened=len(EYE_INPUTS), eye_menu_scoring_runs=1,
        eye_shuffles=EYE_SHUFFLES, observed=observed, shuffles=shuffles,
        shuffle_maximum_lead=max_lead,
        lead_rank_tail=[1 + sum(row["lead"] >= observed["lead"] for row in shuffles), len(shuffles) + 1],
        supported_order=supported, observed_winner_coverage=coverage(winner, orders, support[winner]) if winner else None,
        index_convention="Zero-based body read clocks, half-open intervals, message order E1/W1/E2/W2/E3/W3/E4/W4/E5.",
        readable=False, stage_cpu_seconds=time.process_time() - started,
    ))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("pilot", "eyes"))
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    output = (ROOT / args.output).resolve()
    if output != OUT and not output.is_relative_to(OUT / "generated"):
        parser.error("Replay output belongs under this step's ignored generated directory.")
    if args.stage == "eyes" and output != OUT:
        parser.error("Eye scoring is available only in the original gated run.")
    run = Run(output)
    if args.stage == "pilot":
        assert not any((run.out / f"{name}.json").exists() for name in ("FREEZE", "STAGE0", "STAGE1", "STAGE2"))
        pilot = stage1(run, *stage0(run))
        if not pilot["passed"]:
            stage2(run, pilot)
    else:
        pilot = read(run.out / "STAGE1.json")
        assert pilot["passed"]
        stage2(run, pilot)


if __name__ == "__main__":
    main()

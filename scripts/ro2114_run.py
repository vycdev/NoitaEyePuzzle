"""Freeze and score a gated physical reading-order pilot for the Noita puzzle."""

from collections import Counter
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
from itertools import pairwise
import json
import os
from pathlib import Path
from random import Random
import sys
import time

from ro2114_geometry import (
    CSV, DERIVED, LAYOUT, LENGTHS, MENU, OMITTED, RAW, ROOT, fill_order, read_order, rebuild,
)


OUT = ROOT / "results/readorder_2114_20261130"
WORK = OUT / "generated"
LIBRARY = WORK / "ro2114_detector.dylib"
DETECTOR = "scripts/m61_core751.cpp"
ORIGINAL = "results/coreskel3_1225_20261109/SKELETON1225.json"
TIES = "results/schedprice_2027_20261128/TIES.json"
SOURCE = "results/tiesize_2034_20261128/FREEZE.json"
VERSION = "ro2114-v1"
PLANTS, EYE_SHUFFLES = 10, 20
TRUE_WINS, NULL_TOLERANCE = 9, 2
N, SPACE = 83, 26
KEY_TRIES, SHUFFLE_TRIES = 1000, 20000


def read(path):
    return json.loads((ROOT / path).read_bytes())


def write(path, obj, compact=False):
    with path.open("x") as stream:
        json.dump(obj, stream, indent=None if compact else 2, allow_nan=False)
        stream.write("\n")


def pin(path):
    data = (ROOT / path).read_bytes()
    return dict(bytes=len(data), sha256=sha256(data).hexdigest())


def seed(*parts):
    key = "/".join(map(str, (VERSION, *parts)))
    return int.from_bytes(sha256(key.encode()).digest()[:16], "big")


def tick(stage=None):
    start = read(OUT / "START.json")
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["uptime_at_start"]
    if stage:
        with (OUT / "CLOCK.jsonl").open("a") as stream:
            stream.write(json.dumps({
                "stage": stage, "utc": datetime.now(timezone.utc).isoformat(),
                "awake_seconds": round(elapsed, 6),
            }) + "\n")
        print(stage, round(elapsed, 3), "awake seconds", flush=True)
    if elapsed >= start["hard_awake_seconds"]:
        raise TimeoutError("Step 2114 reached its three-hour awake cap")


def checkpoint(stage, data):
    write(OUT / f"{stage.upper()}.json", data)
    tick(f"{stage}_checkpoint")


class Hit(ctypes.Structure):
    _fields_ = [(name, ctypes.c_int) for name in "i j s t u v d n rich literal".split()]
    _fields_.append(("mapping", ctypes.c_int * N))


class Detector:
    def __init__(self):
        self.library = ctypes.CDLL(str(LIBRARY))
        self.discover = self.library.discover
        self.discover.argtypes = (ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int)
        self.discover.restype = ctypes.c_int

    def __call__(self, bodies):
        assert tuple(map(len, bodies)) == LENGTHS
        labels = sorted({glyph for body in bodies for glyph in body})
        ranks = {glyph: rank for rank, glyph in enumerate(labels)}
        assert len(ranks) <= N
        flat = (ctypes.c_int * sum(LENGTHS))(*(ranks[glyph] for body in bodies for glyph in body))
        hits = (Hit * 4096)()
        count = self.discover(flat, hits, len(hits))
        if count < 0:
            raise RuntimeError("Frozen detector hit buffer exhausted")
        return sorted((hit.i, hit.s, hit.j, hit.u, hit.n) for hit in hits[:count])


def aligned_pairs(windows):
    return {(i, s + k, j, t + k) for i, s, j, t, width in windows for k in range(width)}


def stage0(detector):
    tick("stage0_reader_before")
    began = time.process_time()
    physical, frames, orders = rebuild()
    canonical = read_order(physical, orders, "canonical")
    expected = sorted((w["i"], w["start"], w["j"], w["other_start"], w["length"])
                      for w in read(ORIGINAL)["windows"])
    ties = read(TIES)
    assert expected == sorted(map(tuple, ties["original_windows"]))
    assert len(expected) == len(ties["trim_windows"]) == 18
    found = detector(canonical)
    repaired = aligned_pairs(ties["trim_windows"])
    assert len(repaired) == 246
    assert repaired == {(i, s, j, t) for (i, s), (j, t) in ties["trim_edges"]}
    assert repaired <= aligned_pairs(expected)
    assert len({g for body in canonical for g in body}) == N
    matches = found == expected
    checkpoint("stage0", {
        "passed": matches,
        "exact_window_match": matches,
        "expected_windows": expected,
        "detected_windows": found,
        "missing_windows": sorted(set(expected) - set(found)),
        "extra_windows": sorted(set(found) - set(expected)),
        "repaired_panel_unique_pairs": len(repaired),
        "body_glyphs": sum(map(len, canonical)),
        "full_glyphs": sum(map(len, canonical)) + len(frames),
        "individual_eyes": sum(len(row) for body in physical for row in body),
        "bodies": list(LENGTHS),
        "all_orders_cover_each_body_glyph_once": True,
        "framing_glyphs_kept_out_of_all_orders": len(frames),
        "detector": pin(DETECTOR),
        "layout_check_cpu_seconds": time.process_time() - began,
    })
    return physical, frames, orders, matches


def load_generator_inputs():
    import cd1917_intake
    import fs1883_geometry
    from ls1748_data import encode as tokens
    from nj1775_run import parse_body
    from wl2011_cases import source_parts

    book_specs = read(SOURCE)["books"]
    corpora = {}
    for lang, spec in book_specs.items():
        path = spec["raw"]["path"]
        assert pin(path) == {k: spec["raw"][k] for k in ("bytes", "sha256")}
        prose = parse_body((ROOT / path).read_text(encoding="utf-8-sig"))[1]
        assert sha256(prose.encode()).hexdigest() == spec["normalized_sha256"]
        corpora[lang] = list(tokens(prose[len(prose) // 4:len(prose) // 2], SPACE + 1))
    ties = read(TIES)
    layout = dict(n=N, lengths=list(LENGTHS), windows=ties["original_windows"],
                  opening_pairs=ties["opening_pairs"], opening_tree=ties["opening_tree"])
    return book_specs, corpora, layout, source_parts(layout)


def freeze(orders, books):
    import pysat

    scripts = ROOT / "scripts"
    modules = sorted({str(Path(module.__file__).relative_to(ROOT))
                      for module in tuple(sys.modules.values())
                      if getattr(module, "__file__", None)
                      and Path(module.__file__).is_relative_to(scripts)})
    inputs = (RAW, DERIVED, CSV, LAYOUT, ORIGINAL, TIES, SOURCE, DETECTOR,
              "scripts/eg1279_generator.py", *modules,
              *(spec["raw"]["path"] for spec in books.values()))
    proof = {name: sha256(json.dumps([pair[name] for pair in orders], separators=(",", ":"))
                         .encode()).hexdigest() for name in MENU}
    path = OUT / "FREEZE.json"
    write(path, {
        "version": VERSION,
        "utc": datetime.now(timezone.utc).isoformat(),
        "hashes": {path: pin(path) for path in inputs},
        "detector_binary": pin(LIBRARY),
        "detector_build": "clang++ -O3 -std=c++17 -dynamiclib scripts/m61_core751.cpp",
        "detector_settings": "Unmodified discover() with its recomputed prefix cuts, length >=24, "
                             "at least 3 repeats, at most 1/4 literal matches, maximal bijections.",
        "program_versions": {"python": sys.version, "python_sat": pysat.__version__},
        "menu": MENU,
        "order_coordinate_hashes": proof,
        "excluded": OMITTED,
        "framing": "External fixed triangle zero. Each order permutes intact body triangles only.",
        "score": "Number of distinct aligned coordinate pairs in all detected windows. "
                 "An overlapping alignment contributes each repeated pair only once. "
                 "Tie order is the order of the menu including canonical first.",
        "plant_design": "Ten fresh draws per clock. Each uses the step 2034 copy-constrained "
                        "Separator16 generator with all 18 original full-width window coordinates "
                        "in the true clock, including the 246 repaired pairs. This gives the "
                        "24-glyph detector detectable widths. Five English then five Finnish "
                        "from the second book quarters. No additional "
                        "conditioning on detector score. Physically fill the true traversal "
                        "and read the same sheet in all menu clocks.",
        "book_specs": books,
        "seeds": "First 16 bytes of SHA-256 of UTF-8 'ro2114-v1/' plus slash-joined parts. "
                 "Cohort IDs combine order and 1-based index. Independent source, bank, reset, "
                 "move and null streams. Eye null IDs are eye/1 through eye/20.",
        "null_design": "One shuffle per plant in its true clock, or twenty for Eyes in the "
                       "canonical clock. Fix each prefix through its latest pairwise fork "
                       "including the fork glyph. Uniformly shuffle the rest within each body "
                       "until there are zero within-body doubles in that clock. This preserves "
                       "body lengths, glyph counts and every fork length, and releases copy "
                       "ties. Incidental windows may survive. Score all readings equally.",
        "bars": {
            "true_wins_minimum_each": TRUE_WINS,
            "plants_and_shuffles_each": PLANTS,
            "null_nominal_chance_share_wins_per_cohort": PLANTS / len(MENU),
            "null_maximum_wins_each_order_in_each_cohort": PLANTS // len(MENU) + NULL_TOLERANCE,
            "null_tolerance_wins_above_nominal_chance": NULL_TOLERANCE,
            "eye_shuffles": EYE_SHUFFLES,
            "eye_decision": "Use one observed maximum across the menu, above the range of the "
                            "twenty shuffle maxima to qualify. Report lead over runner-up, "
                            "margin over strongest shuffle, winner's shuffle range and tied orders.",
        },
        "budget": {"awake_seconds": 10800, "workers": 1, "space_move_tries": KEY_TRIES,
                   "shuffle_tries_per_body": SHUFFLE_TRIES},
        "prior_exposure": "Archived canonical windows, repaired tie geometry and opening tree "
                          "are known across all bodies. Stage 0 checks canonical coordinates "
                          "only. Unexamined prediction: the within-menu coverage ranking and "
                          "its shuffle maximum under the frozen score.",
    })
    tick("freeze_checkpoint")
    return pin(path)


def make_plant(layout, parts, corpus, name):
    from cd1917_intake import encode as independent_encrypt
    from el1774_model import universal_no_double
    from fm1577_common import encrypt
    from nj1775_model import bank
    from ra1941_model import derangement
    from wl2011_cases import draw_source, validate_sheet

    plain, source = draw_source(layout, corpus, f"{VERSION}/{seed(name, 'source')}", parts)
    readers = bank("no-adjacent", seed(name, "bank"))
    reset = Random(seed(name, "reset")).sample(range(N), N)
    move_rng = Random(seed(name, "move"))
    identity = list(range(N))
    for attempt in range(1, KEY_TRIES + 1):
        row = derangement(move_rng, move_rng.sample(range(N), 16))
        if universal_no_double(row, SPACE, readers):
            break
    else:
        raise RuntimeError(f"Unresolved zero-double space move for {name}")
    moves = [identity] * SPACE + [row]
    assert sorted(row) == identity and sum(a != b for a, b in enumerate(row)) == 16
    assert all(universal_no_double(move, a, readers) for a, move in enumerate(moves))
    cipher = encrypt(plain, reset, moves, readers)
    assert independent_encrypt(readers, reset, moves, plain) == cipher
    validate_sheet(layout, cipher, plain, (reset, moves, readers))
    return dict(plaintext=plain, ciphertext=cipher, source=source, reset=reset, moves=moves,
                readers=readers, space_move_attempts=attempt)


def nosame(body):
    return all(a != b for a, b in pairwise(body))


def shuffle(bodies, name, expected_forks):
    from fs1883_geometry import forks

    observed = forks(bodies)
    assert observed == list(map(tuple, expected_forks))
    assert all(map(nosame, bodies))
    cuts = [0] * len(bodies)
    for i, j, depth in observed:
        for b in (i, j):
            cuts[b] = max(cuts[b], min(depth + 1, len(bodies[b])))
    rng = Random(seed(name, "null"))
    out = []
    for body, cut in zip(bodies, cuts, strict=True):
        prefix, suffix = body[:cut], body[cut:]
        for _ in range(SHUFFLE_TRIES):
            rng.shuffle(suffix)
            candidate = prefix + suffix
            if nosame(candidate):
                break
        else:
            raise RuntimeError(f"Unresolved zero-double shuffle for {name}")
        assert Counter(candidate) == Counter(body)
        out.append(candidate)
    assert forks(out) == observed and out != bodies
    return out


def score(detector, physical, orders):
    rows = {}
    for name in MENU:
        bodies = read_order(physical, orders, name)
        windows = detector(bodies)
        pairs = aligned_pairs(windows)
        rows[name] = dict(aligned_cells=len(pairs), windows=len(windows),
                          body_cells=len({(i, s) for i, s, _, _ in pairs}
                                         | {(j, t) for _, _, j, t in pairs}))
    ranked = sorted(rows, key=lambda name: -rows[name]["aligned_cells"])
    high, second = (rows[name]["aligned_cells"] for name in ranked[:2])
    return dict(orders=rows, winner=ranked[0], lead=high - second,
                tied_at_maximum=[name for name in ranked if rows[name]["aligned_cells"] == high])


def stage1(detector, orders, frames, widths, frozen, corpora, layout, parts):
    from fm1577_common import decrypt
    from fs1883_geometry import scan

    tick("stage1_before")
    began = time.process_time()
    rows, manifest, roundtrip = {}, {}, None
    for clock in MENU:
        cohort = []
        for index in range(1, PLANTS + 1):
            tick()
            name = f"{clock}/{index}"
            lang = "en" if index <= 5 else "fi"
            plant = make_plant(layout, parts, corpora[lang], name)
            cipher = plant["ciphertext"]
            control = shuffle(cipher, name, layout["opening_pairs"])
            physical = fill_order(cipher, widths, frames, orders, clock)
            null_physical = fill_order(control, widths, frames, orders, clock)
            assert read_order(physical, orders, clock) == cipher
            assert read_order(null_physical, orders, clock) == control
            assert any(cipher[i][s] != control[i][s] or cipher[j][t] != control[j][t]
                       for i, s, j, t in aligned_pairs(layout["windows"]))
            if clock == "pair_reverse" and index == 1:
                key = [plant[field] for field in ("reset", "moves", "readers")]
                recovered = decrypt(read_order(physical, orders, clock), *key)
                assert recovered == plant["plaintext"]
                assert read_order(physical, orders, "canonical") != cipher
                checks = [detector(bodies) == scan(bodies) for bodies in (cipher, control)]
                assert all(checks)
                roundtrip = dict(sheet=name, chars=sum(map(len, recovered)),
                                 reencrypted_exactly=True, independent_detector_pair=True)
            sheet = WORK / f"pilot_{clock}_{index:02d}.json"
            write(sheet, dict(plant, label=name, language=lang, physical=physical,
                              canonical=read_order(physical, orders, "canonical"),
                              null_physical=null_physical, true_clock_null=control), compact=True)
            manifest[sheet.name] = pin(sheet)
            cohort.append(dict(label=name, language=lang, plant=score(detector, physical, orders),
                               shuffle=score(detector, null_physical, orders)))
        rows[clock] = cohort
    assert roundtrip is not None
    null_limit = PLANTS // len(MENU) + NULL_TOLERANCE
    summary = {}
    for clock, cohort in rows.items():
        counts = {arm: Counter(row[arm]["winner"] for row in cohort) for arm in ("plant", "shuffle")}
        summary[clock] = {
            "true_wins": counts["plant"][clock],
            "plant_wins": {k: counts["plant"][k] for k in MENU},
            "shuffle_wins": {k: counts["shuffle"][k] for k in MENU},
            "shuffle_top_ties": sum(len(row["shuffle"]["tied_at_maximum"]) > 1 for row in cohort),
            "power_pass": counts["plant"][clock] >= TRUE_WINS,
            "null_pass": max(counts["shuffle"].values()) <= null_limit,
        }
    result = dict(passed=all(r["power_pass"] and r["null_pass"] for r in summary.values()),
                  freeze=frozen, stage_cpu_seconds=time.process_time() - began,
                  summary=summary, known_key_roundtrip=roundtrip, scores=rows)
    write(OUT / "RETAINED.json", dict(detector=pin(LIBRARY), pilot_sheets=manifest))
    checkpoint("stage1", result)
    return result["passed"]


def stage2(detector, physical, orders, frames, widths, layout, passed):
    tick("stage2_before")
    if not passed:
        checkpoint("stage2", dict(status="gated", reason="Stage 1 did not pass both bars",
                                  eye_menu_scoring_runs=0, eye_shuffles=0, readable=False))
        return
    assert read(OUT / "STAGE1.json")["passed"] and not (OUT / "STAGE2.json").exists()
    began = time.process_time()
    canonical = read_order(physical, orders, "canonical")
    shuffles = []
    for index in range(1, EYE_SHUFFLES + 1):
        tick()
        control = shuffle(canonical, f"eye/{index}", layout["opening_pairs"])
        rows = fill_order(control, widths, frames, orders, "canonical")
        shuffles.append(score(detector, rows, orders))
    observed = score(detector, physical, orders)
    winner = observed["winner"]
    high = observed["orders"][winner]["aligned_cells"]
    maxima = [row["orders"][row["winner"]]["aligned_cells"] for row in shuffles]
    upper_tail = 1 + sum(score_ >= high for score_ in maxima)
    by_order = {}
    for name in MENU:
        nulls = [row["orders"][name]["aligned_cells"] for row in shuffles]
        by_order[name] = [min(nulls), max(nulls)]
    checkpoint("stage2", dict(
        status="scored", eye_menu_scoring_runs=1, stage_cpu_seconds=time.process_time() - began,
        observed=observed, shuffles=shuffles, shuffle_max_range=[min(maxima), max(maxima)],
        shuffle_ranges_by_order=by_order, above_shuffle_max=high > max(maxima),
        margin_over_shuffle_max=high - max(maxima), rank_tail=[upper_tail, len(shuffles) + 1],
        readable=False,
    ))


def main():
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = "1"
    for name in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME"):
        os.environ[name] = str(WORK / "tmp")
    assert not (OUT / "STAGE0.json").exists()
    detector = Detector()
    physical, frames, orders, ready = stage0(detector)
    books, corpora, layout, parts = load_generator_inputs()
    frozen = freeze(orders, books)
    if not ready:
        checkpoint("stage1", dict(passed=False, status="gated", reason="Canonical window replay failed"))
        checkpoint("stage2", dict(status="gated", eye_menu_scoring_runs=0, readable=False))
        return
    widths = [list(map(len, body)) for body in physical]
    passed = stage1(detector, orders, frames, widths, frozen, corpora, layout, parts)
    stage2(detector, physical, orders, frames, widths, layout, passed)


if __name__ == "__main__":
    main()

"""Build, verify and freeze sl2043-v1, then score the archived diagnostics."""

import argparse
from collections import Counter
from itertools import combinations, pairwise, permutations
from pathlib import Path
from random import Random
import shutil
from statistics import median
import subprocess
import sys
from time import process_time

from db2043_cases import (FRESH_BOOK, FRESH_CONTROLS, FRESH_PLANTS, HOLDOUT, LEGACY, PILOT_CONTROLS,
                          PILOT_PLANTS, READ2012, book_spec, frame_from_legacy, seed, space_bands)
from db2043_model import BandSchedule, GradedScore, grade_library
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from sl2033_model import Layout, brute_schedules, grade_reference, native
from sl2033_run import ORACLE_SEED, TAG, independent_grammar, sheet, toy_packet, witness_audit
from wb2008_model import encode

OUT = ROOT / "results/densebank_2043_20261128"
WORK = OUT / "generated"
V_BUILD = WORK / "sl2033_v1.dylib"
BANK_BUILD = WORK / "db2043_bank.dylib"
CLOSE_RESERVE = 90


def elapsed():
    return awake() - read(OUT / "START.json")["start_awake_s"]


def clock(reserve=CLOSE_RESERVE):
    limit = read(OUT / "START.json")["deadline_awake_s"] - reserve
    if awake() >= limit:
        raise TimeoutError("measured awake deadline")
    return limit


def checkpoint(name, **fields):
    result = dict(utc=utc(), awake_s=round(elapsed(), 6), **fields)
    write(OUT / f"{name}.json", result)
    print(name, fields.get("status", ""), result["awake_s"], flush=True)
    return result


def verified(spec):
    return ROOT / verify(spec)["path"]


def libraries():
    return native(V_BUILD), grade_library(BANK_BUILD)


def build():
    flags = ["clang++", "-std=c++20", "-O3", "-DNDEBUG", "-Wall", "-Wextra", "-Werror", "-dynamiclib"]
    command = [*flags, "scripts/db2043_bank.cpp", "-o", str(BANK_BUILD.relative_to(ROOT))]
    subprocess.run(command, check=True, timeout=60)
    old = read(LEGACY / "FREEZE.json")
    for spec in old["files"]:
        verify(spec)
    original = old["build"]["binary"]
    shutil.copyfile(verified(original), V_BUILD)
    verify(original, V_BUILD)
    return dict(commands=[command], unchanged_legacy_binary=original,
                binaries=[pin(V_BUILD), pin(BANK_BUILD)],
                compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                python=sys.version)



def literal_grade(grid, bits, move, readers):
    """Brute-force full reset permutations and reader banks with the space anchors fixed."""
    n = len(move)
    flags = grid.unpack(bits)
    traces = []
    for row, schedule in zip(grid.rows, flags, strict=True):
        state = list(range(n))
        for glyph, space in zip(row, schedule, strict=True):
            traces.append((glyph, space, state))
            shifted = state[1:] + state[:1]
            state = [shifted[p] for p in move] if space else shifted
    letters = [(g, p) for g, space, p in traces if not space]
    best = len(letters) + 1
    for sep in range(n):
        blocked = move.index((sep - 1) % n)
        pins = {(g, p[sep]) for g, space, p in traces if space}
        if len(pins) != len({g for g, _ in pins}) or len(pins) != len({o for _, o in pins}):
            continue
        if any((g, p[s]) in pins for g, p in letters for s in {sep, blocked}):
            continue
        banks = [set(bank) - {sep} for bank in combinations(range(n), readers)
                 if sep in bank and blocked not in bank and all((p + 1) % n not in bank for p in bank)]
        if not banks:
            continue
        # Assign an origin to each glyph directly, then locate it in the physical deck.
        for deck in permutations(range(n)):
            if any(deck[g] != o for g, o in pins):
                continue
            ordinary = [p.index(deck[g]) for g, p in letters]
            for bank in banks:
                best = min(best, sum(site not in bank for site in ordinary))
    return best


def oracle():
    rng = Random(ORACLE_SEED)
    stats = []
    for i in range(24):
        limit = clock()
        grid, move, readers, truth = toy_packet(i, rng)
        witness, keys = brute_schedules(grid, move, readers)
        if truth is not None:
            assert truth in witness
        legal_grammar, exact = [], set()
        bounds = [(1, (len(row) + 1) // 2) for row in grid.rows]
        band = BandSchedule(grid, bounds)
        with GradedScore(*libraries(), grid, move, readers, limit) as sc:
            triggered = Counter()
            for bits in range(1 << grid.size):
                legal = independent_grammar(grid, bits)
                assert legal == grid.legal(bits)
                if not legal:
                    continue
                legal_grammar.append(bits)
                value = sc.load(bits)
                base, extra, _ = sc.components
                assert base == grade_reference(grid, bits, move, bits in witness), (i, bits)
                if value == 0:
                    exact.add(bits)
                    witness_audit(sc, bits)
                if base == 1:
                    reference = literal_grade(grid, bits, move, readers)
                    relaxed = max(1, sc.grade(bits, exact_tiny=False))
                    assert 1 <= relaxed <= extra == reference, (i, bits, extra, reference, relaxed)
                    triggered[extra, relaxed] += 1
            assert exact == witness
            assert band.total == sum(not band.violations(bits) for bits in legal_grammar)
            # Use the historical RNG exactly as the archived oracle did.
            grid.uniform(rng)
            for _ in range(6):
                for kind in ("flip", "shift", "swap"):
                    bits = rng.choice(legal_grammar)
                    grid.proposal(bits, rng, kind)
            test_rng = Random(seed(f"oracle-bands/{i}"))
            checked = 0
            for _ in range(32):
                bits = band.uniform(test_rng)
                assert not band.violations(bits) and grid.legal(bits)
                start = sc.load(bits)
                step = band.proposal(bits, test_rng)
                if step is None:
                    continue
                edits, changed = step
                assert not band.violations(changed) and grid.legal(changed)
                increment = sc.flip(edits)
                assert sc.load(changed) == increment and sc.flip(edits) == start
                checked += 1
            stats.append(dict(toy=i, grammar=len(legal_grammar), bank_deck_candidates=keys,
                              exact=len(exact), exact_grade_checks=triggered.total(),
                              exact_and_relaxed=[[a, b, k] for (a, b), k in sorted(triggered.items())],
                              exact_uniform_count=band.total, incremental_pairs=checked))
    assert sum(row["grammar"] for row in stats) == 3223
    assert sum(row["exact"] for row in stats) == 66
    return stats


def bands_for(grid, language, config):
    table = config["bands"][language]
    return BandSchedule(grid, [table[str(len(row))] for row in grid.rows])


def freeze(build_record):
    old_files = ("FREEZE", "G1_FREEZE", "G1_PACKETS", "G1_SEAL", "STAGE0", "LANDSCAPE", "STAGE2")
    historical = {name: pin(LEGACY / f"{name}.json") for name in old_files}
    density = {lang: [book_spec(*spec) for spec in specs] for lang, specs in HOLDOUT.items()}
    fresh = {lang: book_spec(*spec) for lang, spec in FRESH_BOOK.items()}
    holdout_ids = {spec["pg"] for specs in density.values() for spec in specs}
    legacy_books = read(ROOT / "results/cipheronly_2000_20261128/PROTOCOL.json")["plant_specs"]
    assert holdout_ids.isdisjoint(spec["id"] for spec in legacy_books.values())
    assert holdout_ids.isdisjoint(spec["pg"] for spec in fresh.values())
    frame = frame_from_legacy()
    quantiles, bands = space_bands(density, frame["lengths"])
    prior_seeds = read(LEGACY / "G1_FREEZE.json")["solver_seed"].values()
    draw_seeds = {tag: {field: seed(f"fresh-draw/{tag}/{field}")
                        for field in ("source", "bank", "move")} for tag in FRESH_PLANTS}
    assert set(v for d in draw_seeds.values() for v in d.values()).isdisjoint(prior_seeds)
    files = [pin(ROOT / "scripts" / name) for name in
             ("db2043_bank.cpp", "db2043_model.py", "db2043_cases.py", "db2043_run.py",
              "db2043_search.py", "sl2033_v1.cpp", "sl2033_model.py", "sl2033_run.py",
              "wb2008_model.py", "ft1578_runtime.py", "el1774_model.py", "fm1577_common.py",
              "ra1941_practice.py", "cz1759_sources.py", "pl1988_model.py", "cz1760_packets.py",
              "eg1279_generator.py", "ws1993_cases.py", "nj1775_model.py", "ra1941_model.py",
              "dr2012_model.py", "dr2012_v1.cpp")]
    reader = read(READ2012 / "FREEZE.json")
    for spec in (reader["executable"], *reader["models"].values()):
        verify(spec)
    return checkpoint(
        "FREEZE", status="FROZEN", solver="sl2043-v1", build=build_record, files=files,
        historical=historical, density_sources=density,
        archive_sheet_sources=legacy_books, fresh_sources=fresh, fresh_frame=frame,
        density_rule="All overlapping windows from first through last of L consecutive letters in "
                     "the central 80% (normalized characters) of each disjoint public book. Pool "
                     "counts by language. Inclusive nearest-rank 5th and 95th percentiles. For a "
                     "body of N cells admit S iff S lies within the interval at L=N-S. These sets "
                     "are contiguous. No answer space count enters the table or worker.",
        letter_count_quantiles=quantiles, bands=bands,
        score="Use sl2033-v1 unchanged. Only when V=1, get G from zero-anchor separator sites. "
              "Exact read-edit count for <=7 cards, weighted independent-path relaxation at 83. "
              "The relaxation shares one reader bank across pinned glyphs, permits independent "
              "unpinned origins/banks, and omits bank cardinality after verifying feasible size. "
              "A failed exact fit supplies a floor of one. Report N_letter+1 for impossible "
              "separator banks. Vprime=V+G. A zero always has a native exact witness.",
        diagnostic=dict(samples_per_bin=50, distances=[8, 32, 128],
                        seeds={tag: seed(f"diagnostic/{tag}") for tag in PILOT_PLANTS},
                        rule="Fresh draws in archived monotone legal Hamming shells, no search. "
                             "Random draws are exactly uniform conditioned on all body bands."),
        anneal=dict(epoch_cpu_s=100, temperatures={"en": [15, 15 / 32], "fi": [14, 14 / 32]},
                    move_rule="Equal probabilities for same-body space relocation by 2–8 clocks, "
                              "adjacent space/letter swap, and a global paired add/remove. The pair "
                              "may flip two letters or two spaces, or exchange a space and letter. "
                              "Reject a grammar/band violation in any body. Tied opening decisions "
                              "flip together. Opposite global parity enters through fresh starts.",
                    start="Exact uniform legal band-conditioned starts, independent each epoch.",
                    accept="Metropolis on Vprime, using geometrically falling process-CPU temperature.",
                    selection="First lowest Vprime, stop at first zero, full witness audit.",
                    cap="CPU cutoff between scores, safeguard at next whole CPU second.",
                    snapshots_cpu_s=20, workers=2),
        pilot=dict(plants=PILOT_PLANTS, controls=PILOT_CONTROLS, cpu_s_per_case=300,
                   seeds={tag: seed(f"pilot/search/{PILOT_CONTROLS.get(tag, tag)}")
                          for tag in (*PILOT_PLANTS, *PILOT_CONTROLS)},
                   control_seeds={tag: seed(f"pilot/control/{tag}") for tag in PILOT_CONTROLS},
                   gate="At least 2/4 exact planted decks with Vprime=0, or at least 3/4 have "
                        "Vprime strictly below both complete controls and are within 64 decisions."),
        fresh=dict(plants=FRESH_PLANTS, controls=FRESH_CONTROLS, cpu_s_per_case=1200,
                   seeds={tag: seed(f"fresh/search/{FRESH_CONTROLS.get(tag, tag)}")
                          for tag in (*FRESH_PLANTS, *FRESH_CONTROLS)},
                   control_seeds={tag: seed(f"fresh/control/{tag}") for tag in FRESH_CONTROLS},
                   gate="At least 3/4 Vprime=0 with exact planted deck and nine-body replay. "
                        "No legal control replays. Seal all before grading.",
                   source_rule="Single-seed recursive tree draws on disjoint books. Project "
                               "legacy copy windows, reject grammar or identical corpus windows. "
                               "The density band does not select plants."),
        fresh_seeds=draw_seeds, reader=dict(freeze=pin(READ2012 / "FREEZE.json"),
                                          executable=reader["executable"], models=reader["models"],
                                          cpu_s_per_case=1200, correct_letters_percentage=98),
        eye_reads=0)


def checked_freeze():
    data = read(OUT / "FREEZE.json")
    assert data["status"] == "FROZEN"
    for spec in (*data["files"], *data["build"]["binaries"], *data["historical"].values()):
        verify(spec)
    return data


def intake():
    clock()
    assert not (OUT / "STAGE0.json").exists() and not (OUT / "FREEZE.json").exists()
    checkpoint("STAGE0_START", status="STARTED")
    before = process_time()
    build_record = build()
    original = read(LEGACY / "FREEZE.json")
    try:
        toys = oracle()
        archive = {}
        for tag in TAG:
            limit = clock()
            packet, move, flags, answer, spec = sheet(tag, include_truth=True)
            assert spec == original["input"][tag]
            grid = Layout(packet["ciphertext"])
            truth = grid.pack(flags)
            with GradedScore(*libraries(), grid, move, 27, limit) as sc:
                value = sc.load(truth)
                assert value == 0, (tag, value)
                fit, _, _ = witness_audit(sc, truth)
            assert fit == answer["q"], tag
            assert encode(answer["plaintext"], fit, move, answer["sites"]) == grid.rows
            archive[tag] = dict(input=spec, Vprime=value, planted_deck=True, exact_replay_cells=1027)
    except (AssertionError, ValueError) as error:
        checkpoint("STAGE0", status="FAIL", reason=repr(error), cpu_s=process_time() - before)
        raise
    frozen = freeze(build_record)
    checkpoint("STAGE0", status="PASS", toys=toys, archive=archive, exact_toys=66,
               grammar_schedules=3223, exact_grade_checks=sum(row["exact_grade_checks"] for row in toys),
               cpu_s=process_time() - before, freeze=pin(OUT / "FREEZE.json"),
               bands=frozen["bands"], eye_reads=0)


def spaces_report(band, bits):
    return dict(body_spaces=band.spaces(bits), tied_space_decisions=bits.bit_count(),
                outside_bodies=[i + 1 for i in band.violations(bits)], body_bands=band.bands)


def legacy_minima(config):
    stage = read(LEGACY / "STAGE2.json")["rows"]
    packets = read(LEGACY / "G1_PACKETS.json")["packets"]
    seals = read(LEGACY / "G1_SEAL.json")["outputs"]
    parents = read(LEGACY / "G1_FREEZE.json")["controls"]
    grades = {}
    for tag, spec in seals.items():
        limit = clock()
        packet = read(verified(packets[tag]))
        sealed = read(verified(spec))
        grid = Layout(packet["ciphertext"])
        band = bands_for(grid, packet["language"], config)
        bits = int(sealed["best_bits"], 16)
        assert grid.legal(bits) and bits.bit_count() == stage[tag]["best_space_decisions"]
        parent = parents.get(tag, {}).get("parent", tag)
        _, _, flags, _, _ = sheet(parent, include_truth=True)
        truth = grid.pack(flags)
        with GradedScore(*libraries(), grid, packet["move"], 27, limit) as sc:
            sc.load(bits)
            base, extra, graded = sc.components
            assert base == sealed["best_V"] == stage[tag]["best_V"]
            grades[tag] = dict(V=base, G=extra, Vprime=graded, **spaces_report(band, bits),
                               parent=parent, parent_spaces=band.spaces(truth),
                               parent_outside_bodies=[b + 1 for b in band.violations(truth)],
                               distance_to_parent=(truth ^ bits).bit_count())
    return grades


def scores_summary(rows):
    if not rows:
        return None
    values = [row["Vprime"] for row in rows]
    return dict(median=median(values), range=[min(values), max(values)],
                active_grade_count=sum(row["G"] > 0 for row in rows))


def landscape(config):
    table = {}
    spec = config["diagnostic"]
    for tag in PILOT_PLANTS:
        limit = clock()
        source, move, flags, _, _ = sheet(tag, include_truth=True)
        grid = Layout(source["ciphertext"])
        band = bands_for(grid, tag[6:8], config)
        truth = grid.pack(flags)
        rng = Random(spec["seeds"][tag])
        table[tag] = dict(truth=spaces_report(band, truth), bins={})
        with GradedScore(*libraries(), grid, move, 27, limit) as sc:
            for d in (*spec["distances"], "random"):
                rows = []
                for _ in range(spec["samples_per_bin"]):
                    bits = band.uniform(rng) if d == "random" else grid.shell(truth, d, rng)[0]
                    assert grid.legal(bits) and (d == "random" or (truth ^ bits).bit_count() == d)
                    sc.load(bits)
                    v, g, graded = sc.components
                    row = dict(V=v, G=g, Vprime=graded, distance=(truth ^ bits).bit_count(),
                               in_band=not band.violations(bits), tied_spaces=bits.bit_count())
                    assert d != "random" or row["in_band"]
                    rows.append(row)
                in_band = [row for row in rows if row["in_band"]]
                table[tag]["bins"][str(d)] = dict(all=scores_summary(rows), in_band=scores_summary(in_band),
                                              in_band_n=len(in_band), observations=rows)
    return table


def diagnostic():
    clock()
    assert read(OUT / "STAGE0.json")["status"] == "PASS" and not (OUT / "STAGE1.json").exists()
    config = checked_freeze()
    checkpoint("STAGE1_START", status="STARTED", freeze=pin(OUT / "FREEZE.json"))
    before = process_time()
    minima = legacy_minima(config)
    table = landscape(config)
    checkpoint("STAGE1", status="COMPLETE", minima=minima, landscape=table,
               outside_minima=sum(bool(row["outside_bodies"]) for row in minima.values()),
               grade_changed_minima=sum(row["G"] > 0 for row in minima.values()),
               cpu_s=process_time() - before, eye_reads=0)


if __name__ == "__main__":
    environment(WORK / "tmp")
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("intake", "diagnostic"))
    globals()[parser.parse_args().action]()

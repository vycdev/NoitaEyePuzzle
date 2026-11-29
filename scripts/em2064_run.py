"""Exact-score move descent using only synthetic Separator practice sheets."""

import argparse
import ctypes as ct
from hashlib import sha256
from itertools import combinations, pairwise
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from statistics import median
import subprocess

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/exactmove_2064_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/movedescent_2062_20261129"
ARCHIVE_LOCAL = ARCHIVE / "generated/archive-inputs"
ARCHIVE_BUILD = ARCHIVE / "generated/build/near"
LANE = ROOT.with_name("NoitaEyePuzzle-lane2")
NEAR = Path("results/nearrepair_2059_20261129")
DECK = Path("results/deckerr_2055_20261129")
PEEL = Path("results/peelrepair_2058_20261129")
SEED = "step-2064/2026-11-29/em2064-v1"
TAGS = ("en1", "en2", "fi1", "fi2")
DEV_SIZES = (10, 12, 12, 14)
FRESH_SIZES = (11, 14, 10, 13)
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
START = read(OUT / "START.json")
HARD_END = START["uptime_s"] + START["hard_awake_s"]
END = HARD_END - 120
environment(WORK / "tmp")

from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, make_key, replay, trace
from md2062_model import Native, cpu, descend, distance, left, literal, load_native, support, swap
from pl1988_model import Sheets
from pr2058_frames import generate
from sz1996_practice import digest


def rng(*parts):
    return Random("/".join(map(str, (SEED, *parts))))


def check():
    if awake() >= END:
        raise TimeoutError("Measured awake limit reached with closeout time reserved")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - START["uptime_s"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    check()
    checkpoint(f"{stage}_START", status="RUNNING", soft_deadline_awake=END,
               hard_deadline_awake=HARD_END)


def build():
    BUILD.mkdir(exist_ok=True)
    archive = read(ARCHIVE / "STAGE0.json")["builds"]
    available = {Path(spec["path"]).name: spec for spec in archive["sources"]}
    inherited = [
        verify(available[name], ARCHIVE_BUILD / name)
        for name in ("nd2059_fixed_scorer.hpp", "nd2059_reader.cpp")
    ]
    for name in ("dh2050_replay", "dh2050_search", "ec2055_probe", "ew2057_probe",
                 "ew2057_reader", "pr2058_peel", "nd2059_entry", "nd2059_descent"):
        header = f"{name}.hpp"
        inherited.append(verify(available[header], ARCHIVE_BUILD / "scripts" / header))
    input_files = [verify(spec) for spec in archive["copied_inputs"]]
    exact_reader = BUILD / "em2064_reader.cpp"
    reader = (ARCHIVE_BUILD / "nd2059_reader.cpp").read_text()
    marker = '#include "nd2059_fixed_scorer.hpp"'
    assert reader.count(marker) == 1
    reader = reader.replace(marker, '#include "em2064_scorer.hpp"')
    marker = "nd_packet(packet, key, seed, start, budget, deadline, arm, limit);"
    assert reader.count(marker) == 1
    exact_reader.write_text(reader.replace(marker, """if (arm == 'N')
                Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
            else
                nd_packet(packet, key, seed, start, budget, deadline, arm, limit);"""))
    commands = [
        [*FLAGS, "-dynamiclib", "-DEM2064_ARCHIVED=0", "scripts/em2064_score.cpp",
         "-o", str(BUILD / "em2064-v1.dylib")],
        [*FLAGS, "-dynamiclib", "-DEM2064_ARCHIVED=1", "-I", str(ARCHIVE_BUILD),
         "scripts/em2064_score.cpp", "-o", str(BUILD / "em2064-archived.dylib")],
        [*FLAGS, "-I", str(ARCHIVE_BUILD / "scripts"), "-I", str(ROOT / "scripts"),
         str(exact_reader), "-o", str(BUILD / "em2064-reader")],
    ]
    for command in commands:
        check()
        subprocess.run(command, cwd=ROOT, timeout=min(120, END - awake()), check=True)
    return dict(compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
                inherited_source_pins=inherited, input_pins=input_files, commands=commands,
                binaries=[pin(command[-1]) for command in commands], reader_source=pin(exact_reader))


def load(archived=False):
    variant = "archived" if archived else "v1"
    dll = load_native(BUILD / f"em2064-{variant}.dylib")
    intptr = ct.POINTER(ct.c_int)
    dll.em_bank.argtypes = [intptr, ct.c_int, intptr, ct.c_int]
    dll.em_bank.restype = ct.c_int
    dll.em_sweep.argtypes = dll.md_sweep.argtypes
    dll.em_sweep.restype = ct.c_int
    return dll


def sweep(native, deck, move, flags, cpu_end=float("inf")):
    size = len(native.pairs) * flags.bit_count()
    out = (ct.c_int * size)()
    count = native.dll.em_sweep(native.handle, native.deck_array(*deck), native.move_array(*move),
                                flags, cpu_end, END, out)
    if count != size:
        raise TimeoutError(f"Completed only {count}/{size} candidates")
    return out[:count]


def reader_run(stem, glyphs, deck, move, space, seed, budget, limit=0, arm="A"):
    check()
    lm = [ARCHIVE_LOCAL / DECK / f"generated/{lang}.lm" for lang in ("en", "fi")]
    assert list(map(len, glyphs)) == LENGTHS
    assert sorted(deck) == sorted(move) == list(range(N))
    rows = [[2, 1, seed, budget, END], deck, *([len(row), *row] for row in glyphs),
            [space, 0], move, [arm, limit]]
    filename = stem.with_suffix(".in")
    result = stem.with_suffix(".out")
    error = stem.with_suffix(".log")
    filename.write_text("\n".join(" ".join(map(str, row)) for row in rows) + "\n")
    before = getrusage(RUSAGE_CHILDREN)
    with filename.open("r") as inp, result.open("w") as out, error.open("w") as log:
        subprocess.run([str(BUILD / "em2064-reader"), *map(str, lm)], cwd=ROOT, stdin=inp,
                       stdout=out, stderr=log, check=True, timeout=END - awake())
    after = getrusage(RUSAGE_CHILDREN)
    elapsed = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return dict(cpu_s=round(elapsed, 6), input=pin(filename), output=pin(result), log=pin(error))


def named(output, glyphs, deck, move, space):
    lines = (ROOT / verify(output)["path"]).read_text().splitlines()
    candidate = None
    best = -float("inf")
    for i, line in enumerate(lines):
        if not line.startswith("exact "):
            continue
        witness, cells, rank = lines[i + 1].split()
        assert witness == "witness" and int(cells) == CELLS and float(rank) > best
        reset, sites, pull = [list(map(int, row.split())) for row in lines[i + 2:i + 5]]
        assert reset == deck and pull == move and sites[SPACE] == space
        key = make_key(deck, 1, sites, move)
        plain = trace(key, glyphs)
        assert replay(key, plain, glyphs) == LENGTHS
        best = float(rank)
        candidate = dict(key=key, plain=plain)
    return candidate


def repair_archive(dll):
    folder = ARCHIVE_LOCAL / NEAR / "generated/stage2"
    saved = read(folder / "evaluator/en1-e16.json")
    spec = saved["spec"]
    archive = read(ARCHIVE / "STAGE0.json")["builds"]
    assert digest(spec) == archive["archived_answer_sha256"]
    case = spec["case"]
    glyphs, true = case["glyphs"], case["key"]
    deck, move, space = spec["deck"], true["row"], true["sites"][SPACE]
    wrong = sum(a != b for a, b in zip(deck, true["physical"], strict=True))
    assert wrong == spec["errors"] == 16
    result = reader_run(WORK / "archive-repair", glyphs, deck, move, space,
                        spec["reader_seed"], 600, spec["limit"])
    lines = (ROOT / result["output"]["path"]).read_text().splitlines()
    old_lines = (folder / "solver/en1-e16.out").read_text().splitlines()
    final_deck = list(map(int, next(row for row in lines if row.startswith("deck ")).split()[1:]))
    assert "final 0 1027 0" in lines
    assert literal(glyphs, final_deck, move, space)[0] == 0
    with Native(dll, glyphs, N, space) as native:
        assert native.score(final_deck, move) == 0
    selected = named(result["output"], glyphs, final_deck, move, space)
    assert selected is not None
    mismatches = differences(selected["plain"], case["plain"])
    assert not mismatches
    write(WORK / "archive-final.json", selected)
    swaps = [line for line in lines if line.startswith("swap ")]
    return case, deck, dict(archive="en1-e16", wrong_cards=wrong, final_score=0, replayed_bodies=9,
                            correct_chars=CELLS, swaps=len(swaps),
                            old_swap_path_identical=swaps == [line for line in old_lines if line.startswith("swap ")],
                            final_key=pin(WORK / "archive-final.json"), **result)


def differences(actual, wanted):
    return [[b, t] for b, (row, target) in enumerate(zip(actual, wanted, strict=True))
            for t, (a, x) in enumerate(zip(row, target, strict=True)) if a != x]


def audit_banks(dll):
    checked = {readers: 0 for readers in range(2, 7)}
    shape_counts = dict(infeasible=0, forbidden=0, multiple_cut=0, zero_counts=0)
    r = rng("toy-banks")
    for i in range(6000):
        if i % 100 == 0:
            check()
        readers = 2 + i % 5
        n = r.randrange(1, 16)
        order = r.sample(range(n), n)
        counts = [r.choice((0, 0, r.randrange(1, 120))) for _ in order]
        if i % 4 == 0:
            counts = [0] * n
        sites = [p if r.random() > (i % 11) * .075 else -1 for p in order]
        open_positions = [j for j, p in enumerate(sites) if p >= 0]
        weight = max((sum(counts[sites[p]] for p in selected)
                      for selected in combinations(open_positions, readers - 1)
                      if all(b - a > 1 for a, b in pairwise(selected))), default=-1)
        c = ct.c_int * n
        actual = dll.em_bank(c(*sites), n, c(*counts), readers - 1)
        assert actual == weight, (sites, counts, readers, actual, weight)
        checked[readers] += 1
        shape_counts["infeasible"] += weight < 0
        shape_counts["forbidden"] += -1 in sites
        shape_counts["multiple_cut"] += sites.count(-1) > 1
        shape_counts["zero_counts"] += all(c == 0 for c in counts)
    return dict(checked=sum(checked.values()), by_readers=checked, **shape_counts)


def audit_witness(dll):
    frozen = read(ARCHIVE / "STAGE0.json")["toys"]["mismatch"]
    glyphs, deck, move, space, readers, word = (frozen[k] for k in
        ("glyphs", "deck", "edited_move", "space", "readers", "word"))
    with Native(dll, glyphs, len(deck), space, readers, word) as native:
        score = native.score(deck, move)
        archive_sweep = sweep(native, deck, frozen["baseline_move"], 1)
        assert archive_sweep[frozen["index"]] == score
    brute = literal(glyphs, deck, move, space, readers, word, brute=True)[0]
    assert score == brute == frozen["brute"] == 64
    return dict(old=frozen["native_cold"], exact=score, exhaustive=brute,
                source=pin(ARCHIVE / "STAGE0.json"))


def audit_paths(dll):
    r = rng("toy-paths")
    paths = steps = comparisons = ties = invalid = 0
    for n in range(9, 14):
        for i in range(8):
            check()
            glyphs = [[r.randrange(n) for _ in range(r.randrange(12, 25))] for _ in range(3)]
            deck, move, space = r.sample(range(n), n), r.sample(range(n), n), r.randrange(n)
            readers, word, joint = (n - 1) // 2, 5, i % 2 == 0
            with Native(dll, glyphs, n, space, readers, word) as native:
                exact = lambda d, m: literal(glyphs, d, m, space, readers, word, brute=True)[0]
                observed = descend(native, deck, move, joint, cpu() + 30, END)
                value = exact(deck, move)
                assert value == observed["initial_score"]
                expected = []
                while value != 0:
                    trials = [(deck, left(move, a, b)) for a, b in native.pairs]
                    assert {tuple(m) for _, m in trials} == {tuple(swap(move, a, b)) for a, b in native.pairs}
                    if joint:
                        trials += [(swap(deck, a, b), move) for a, b in native.pairs]
                    scores = [exact(d, m) for d, m in trials]
                    actual = sweep(native, deck, move, 3 if joint else 1, cpu() + 30)
                    assert actual == scores, (n, i, expected, actual, scores)
                    comparisons += len(scores)
                    invalid += scores.count(-1)
                    improving = [(s, len(support(m)), j) for j, (s, (_, m)) in
                                 enumerate(zip(scores, trials, strict=True)) if s >= 0 and (value < 0 or s < value)]
                    if not improving:
                        assert observed["stop"] == "local-minimum"
                        break
                    value, width, index = min(improving)
                    ties += sum(s == value for s, _, _ in improving) > 1
                    deck, move = trials[index]
                    expected.append((index, value, width))
                assert observed["deck"] == deck and observed["move"] == move and observed["final_score"] == value
                assert [(row["index"], row["score"], row["support"]) for row in observed["path"]] == expected
                paths += 1
                steps += len(expected)
    assert paths == 40 and steps > 0 and ties > 0 and invalid > 0
    return dict(completed_paths=paths, comparisons=comparisons, invalid=invalid, tied_steps=ties, accepted_steps=steps)


def audit_full_size(dll, old_dll, case, corrupted):
    true = case["key"]
    glyphs, deck, move, space = case["glyphs"], true["physical"], true["row"], true["sites"][SPACE]
    timings, results = {}, {}
    for name, native_dll in (("old", old_dll), ("exact", dll)):
        with Native(native_dll, glyphs, N, space) as native:
            pair_list = native.pairs
            table = dict(distinct_move=[], labelled_move=[], deck=[])
            for _ in range(3):
                for label, start, flags in (("distinct_move", deck, 1), ("labelled_move", deck, 5),
                                            ("deck", corrupted, 2)):
                    t = cpu()
                    results[name, label] = sweep(native, start, move, flags)
                    table[label].append(round(cpu() - t, 6))
            timings[name] = {label: dict(cpu_s=median(rows), repeats_cpu_s=rows,
                                         neighbours=len(results[name, label])) for label, rows in table.items()}
    half = len(pair_list)
    assert results["exact", "labelled_move"][:half] == results["exact", "distinct_move"]
    right_scores = dict(zip(pair_list, results["exact", "labelled_move"][half:], strict=True))
    assert all(right_scores[a, b] == results["exact", "distinct_move"][i]
               for i, (x, y) in enumerate(pair_list) for a, b in [tuple(sorted((move.index(x), move.index(y))))])
    r = rng("full-size")
    move_indices = set(r.sample(range(half), 240))
    move_indices.update(i for i, s in enumerate(results["exact", "distinct_move"]) if s < 0)
    deck_indices = r.sample(range(half), 240)
    with Native(dll, glyphs, N, space) as native:
        for index in sorted(move_indices):
            check()
            trial = left(move, *pair_list[index])
            expected = literal(glyphs, deck, trial, space)[0]
            assert expected == results["exact", "distinct_move"][index] == native.score(deck, trial)
        for index in deck_indices:
            check()
            trial = swap(corrupted, *pair_list[index])
            expected = literal(glyphs, trial, move, space)[0]
            assert expected == results["exact", "deck"][index] == native.score(trial, move)
    return dict(move_edits=len(move_indices), invalid_move_edits=sum(
                    results["exact", "distinct_move"][i] < 0 for i in move_indices),
                deck_swaps=len(deck_indices), timings=timings,
                sweep_score_hashes={f"{k}-{label}": digest(scores) for (k, label), scores in results.items()},
                old_score_differences={label: sum(a != b for a, b in zip(
                    results["old", label], results["exact", label], strict=True))
                    for label in ("distinct_move", "deck")})


def rescore_stalls(dll, old_dll):
    archive = LANE / NEAR
    seals = read(archive / "STAGE3_SEAL.json")["jobs"]
    stage = read(archive / "STAGE3.json")["rows"]
    retain = {row["path"]: row for row in read(archive / "RETAINED.json")["files"]}
    rows = {}
    for label in ("paired-48-en1", "paired-48-fi1", "scramble-16-fi1"):
        check()
        rel = str(NEAR / f"generated/stage3/evaluator/{label}.json")
        pin_eval = verify(retain[rel], LANE / rel)
        seal = seals[label]
        pin_out = verify(seal["output"], LANE / seal["output"]["path"])
        stored = read(LANE / rel)
        spec, deck = stored["spec"], stored["final_deck"]
        assert digest(spec) == seal["answer_sha256"]
        lines = (LANE / seal["output"]["path"]).read_text().splitlines()
        assert deck == list(map(int, next(line for line in lines if line.startswith("deck ")).split()[1:]))
        case = spec["case"]
        glyphs, key = case["glyphs"], case["key"]
        move, space = key["row"], key["sites"][SPACE]
        entries = {}
        for variant, native_dll in (("archived", old_dll), ("exact", dll)):
            with Native(native_dll, glyphs, N, space) as native:
                base = native.score(deck, move)
                scores = sweep(native, deck, move, 2)
                value, index = min((score, i) for i, score in enumerate(scores))
                a, b = native.pairs[index]
            entries[variant] = dict(score=base, best_swap=[a, b], min_neighbor=value,
                                    downhill=sum(x < base for x in scores), equal=scores.count(base),
                                    local_minimum=value >= base, scores_sha256=digest(scores))
            if variant == "exact":
                assert base == literal(glyphs, deck, move, space)[0]
                assert value == literal(glyphs, swap(deck, a, b), move, space)[0]
        assert entries["archived"]["score"] == stage[label]["final_score"]
        assert entries["archived"]["local_minimum"]
        rows[label] = dict(wrong_cards=stage[label]["wrong_left"], **entries,
                           evaluator=pin_eval, transcript=pin_out)
    return rows


def stage0():
    begin("STAGE0")
    t = cpu()
    builds = build()
    dll, old = load(), load(archived=True)
    witness = audit_witness(dll)
    banks = audit_banks(dll)
    paths = audit_paths(dll)
    case, bad_deck, repair = repair_archive(dll)
    full_size = audit_full_size(dll, old, case, bad_deck)
    stalls = rescore_stalls(dll, old)
    return checkpoint("STAGE0", status="PASS", builds=builds, witness=witness, banks=banks,
                      toy_paths=paths, full_size=full_size, repair=repair, lane2_stalls=stalls,
                      audit_cpu_s=round(cpu() - t, 6))


def fresh_sheets(stage, sizes, tags=TAGS, prior=()):
    archive = read(ARCHIVE / "STAGE0.json")["builds"]
    frame = read(ARCHIVE_LOCAL / PEEL / "generated/framing.json")
    known = set(frame["known_fragments"])
    for filename in [*(ARCHIVE_LOCAL / spec for spec in archive["prior_pools"]), *prior]:
        known.update(read(filename))
    factory = Sheets(frame["frame"], known)
    cases = {tag: generate(factory, archive["books"][tag], ARCHIVE_LOCAL,
                           f"{SEED}/{stage}/{tag}", size, check)
             for tag, size in zip(tags, sizes, strict=True)}
    directory = WORK / stage
    directory.mkdir(exist_ok=True)
    write(directory / "sheets.json", cases)
    write(directory / "fragments.json", sorted(factory.known_fragments))
    return cases


def admissible(move, space):
    return 2 <= len(support(move)) <= 35 and move[space] != (space - 1) % N


def nearby(move, shell, space, rand):
    """Compose transpositions that each increase distance to the original by one."""
    for _ in range(200):
        trial = move
        depth = 0
        for _ in range(2000):
            a, b = rand.sample(range(N), 2)
            candidate = left(trial, a, b)
            if distance(move, candidate) == depth + 1:
                trial = candidate
                depth += 1
                if depth == shell:
                    break
        if depth == shell and admissible(trial, space):
            return trial
    raise RuntimeError(f"Could not draw legal move at transposition distance {shell}")


def random_move(size, space, rand):
    for _ in range(200):
        moved = sorted(rand.sample(range(N), size))
        row = rand.sample(moved, size)
        if any(a == b for a, b in zip(moved, row, strict=True)):
            continue
        move = list(range(N))
        for slot, origin in zip(moved, row, strict=True):
            move[slot] = origin
        if admissible(move, space):
            return move
    raise RuntimeError(f"Could not draw legal move with support {size}")


def equivalent(case, move):
    """Find a legal alternate key emitting the same glyphs from all planted text."""
    from functools import cache
    key, glyphs, plain = case["key"], case["glyphs"], case["plain"]
    deck, space = key["physical"], key["sites"][SPACE]
    score, _, paths = literal(glyphs, deck, move, space)
    if score != 0:
        return None
    mapping = {SPACE: space}
    for body, wanted in zip(paths, plain, strict=True):
        for site, name in zip(body, wanted, strict=True):
            if mapping.setdefault(name, site) != site:
                return None
    required = set(mapping.values()) - {space}
    if len(set(mapping.values())) != len(mapping):
        return None
    candidates = [(space + delta) % N for delta in range(2, N - 1)]
    forbidden = move.index((space - 1) % N)
    if not required.issubset(set(candidates) - {forbidden}):
        return None

    @cache
    def complete(i, remaining, adjacent):
        if remaining < 0:
            return None
        if i == len(candidates):
            return () if remaining == 0 else None
        site = candidates[i]
        if site not in required:
            result = complete(i + 1, remaining, False)
            if result is not None:
                return result
        if not adjacent and site != forbidden:
            result = complete(i + 1, remaining - 1, True)
            if result is not None:
                return (site, *result)
        return None

    bank = complete(0, SPACE, False)
    if bank is None:
        return None
    unnamed = iter(sorted(set(bank) - required))
    sites = [mapping[name] if name in mapping else next(unnamed) for name in range(SPACE + 1)]
    alternate = make_key(deck, 1, sites, move)
    assert replay(alternate, plain, glyphs) == LENGTHS
    return alternate


def landscape(dll, cases):
    rows, data = {}, {}
    for tag, case in cases.items():
        check()
        key = case["key"]
        deck, move, space = key["physical"], key["row"], key["sites"][SPACE]
        t = cpu()
        with Native(dll, case["glyphs"], N, space) as native:
            planted_score = native.score(deck, move)
            assert planted_score == 0
            assert replay(key, case["plain"], case["glyphs"]) == LENGTHS
            scores = sweep(native, deck, move, 1)
            tied = []
            wrong = []
            for index, (score, (a, b)) in enumerate(zip(scores, native.pairs, strict=True)):
                if score < 0:
                    continue
                if score == planted_score:
                    candidate = left(move, a, b)
                    alternate = equivalent(case, candidate)
                    tied.append(dict(index=index, pair=[a, b], move=candidate, equivalent_key=alternate))
                    if alternate is not None:
                        continue
                wrong.append((score, index, a, b))
            best, index, a, b = min(wrong)
            lowest = dict(score=best, index=index, pair=[a, b], move=left(move, a, b))
            levels = {str(d): [native.score(deck, nearby(move, d, space, rng("landscape", tag, d, i)))
                               for i in range(20)] for d in (1, 2, 4, 8, 16)}
            levels["random"] = [native.score(deck, random_move(len(support(move)), space,
                                                                rng("landscape", tag, "random", i)))
                                for i in range(20)]
        assert all(score >= 0 for group in levels.values() for score in group)
        rows[tag] = dict(size=len(support(move)), passed=best > planted_score, planted_score=planted_score,
                         legal_neighbors=sum(s >= 0 for s in scores), ties=len(tied),
                         certified_ties=sum(row["equivalent_key"] is not None for row in tied),
                         lowest_wrong=lowest, medians={label: median(group) for label, group in levels.items()},
                         cpu_s=round(cpu() - t, 6))
        data[tag] = dict(neighbor_scores=scores, shell_scores=levels, ties=tied)
    write(WORK / "stage1/landscape.json", data)
    return rows


def packet(stage, label, role, case, deck, move, joint, budget):
    key = case["key"]
    solver = dict(glyphs=case["glyphs"], space=key["sites"][SPACE], deck=deck, move=move,
                  joint=joint, cpu_budget_s=budget, naming_seed=rng(stage, label, "naming").getrandbits(64))
    return dict(input=solver, answer=case, role=role)


def solve(dll, solver, stem):
    t = cpu()
    limit = t + solver["cpu_budget_s"]
    glyphs, space, deck, move, joint = (solver[k] for k in ("glyphs", "space", "deck", "move", "joint"))
    with Native(dll, glyphs, N, space) as native:
        result = descend(native, deck, move, joint, limit, END)
    score = result["final_score"]
    legal_key = None
    covered_sites = 0
    if score >= 0:
        exact, bank, paths = literal(glyphs, result["deck"], result["move"], space)
        assert exact == score
        lookup = {site: name for name, site in enumerate(bank)}
        covered_sites = sum(site in lookup for row in paths for site in row)
        if covered_sites == CELLS:
            legal_key = make_key(result["deck"], 1, bank, result["move"])
            assert replay(legal_key, [[lookup[s] for s in row] for row in paths], glyphs) == LENGTHS
    remaining = limit - cpu()
    replay_cpu = round(cpu() - t, 6)
    reader = selected = None
    if legal_key is not None and remaining > 0:
        reader = reader_run(stem, glyphs, result["deck"], result["move"], space,
                            solver["naming_seed"], remaining, arm="N")
        selected = named(reader["output"], glyphs, result["deck"], result["move"], space)
    return dict(**result, legal_key=legal_key, selected=selected, reader=reader, coverage=covered_sites,
                replay_cpu_s=replay_cpu, cpu_s=round(replay_cpu + (reader["cpu_s"] if reader else 0), 6))


def grade(spec, output):
    case, role, solver = (spec[k] for k in ("answer", "role", "input"))
    true = case["key"]
    selected = output["selected"]
    mismatches = None
    if selected is not None and "plain" in case:
        assert replay(true, case["plain"], solver["glyphs"]) == LENGTHS
        assert replay(selected["key"], selected["plain"], solver["glyphs"]) == LENGTHS
        mismatches = differences(selected["plain"], case["plain"])
    correct = None if mismatches is None else CELLS - len(mismatches)
    row = dict(role=role, cpu_s=output["cpu_s"], start_score=output["initial_score"], final_score=output["final_score"],
               stop=output["stop"], support=len(support(output["move"])), steps=len(output["path"]),
               accepted_move_edits=sum(p["edit"] == "move" for p in output["path"]),
               evaluations=output["evaluations"], coverage=output["coverage"], terminal=output["terminal"],
               legal_key=output["legal_key"] is not None, correct_chars=correct,
               read=correct is not None and correct >= MIN_CORRECT)
    if "plain" in case:
        row.update(start_move_distance=distance(solver["move"], true["row"]),
                   move_distance=distance(output["move"], true["row"]),
                   wrong_cards=sum(a != b for a, b in zip(output["deck"], true["physical"], strict=True)))
    if row["read"]:
        row["certified_differences"] = mismatches
    return row


def panel(dll, stage, tasks):
    """Commit solver inputs and evaluator answers, then seal before grading."""
    root = WORK / stage.lower()
    solver_dir, evaluator_dir = root / "solver", root / "evaluator"
    solver_dir.mkdir(parents=True, exist_ok=True)
    evaluator_dir.mkdir(exist_ok=True)
    commits = {}
    for label, spec in tasks.items():
        solver_file, evaluator_file = solver_dir / f"{label}.json", evaluator_dir / f"{label}.json"
        write(solver_file, spec["input"])
        write(evaluator_file, {k: v for k, v in spec.items() if k != "input"})
        commits[label] = dict(input=pin(solver_file), answer=pin(evaluator_file))
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BEFORE_RUN", jobs=commits)
    outputs = {}
    for label, commit in commits.items():
        check()
        solver = read(ROOT / verify(commit["input"])["path"])
        solution = solve(dll, solver, solver_dir / f"{label}-naming")
        path = solver_dir / f"{label}-final.json"
        write(path, solution)
        outputs[label] = pin(path)
        print(stage, label, solution["stop"], solution["final_score"], solution["cpu_s"], flush=True)
    checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", jobs=outputs)
    graded = {}
    for label, commit in commits.items():
        answer = read(ROOT / verify(commit["answer"])["path"])
        solver = read(ROOT / verify(commit["input"])["path"])
        solution = read(ROOT / verify(outputs[label])["path"])
        graded[label] = grade(answer | {"input": solver}, solution)
    return graded


def count(rows):
    return dict(n=len(rows), reads=sum(r["read"] for r in rows), legal_keys=sum(r["legal_key"] for r in rows),
                exact_texts=sum(r["correct_chars"] == CELLS for r in rows),
                cpu_s=round(sum(r["cpu_s"] for r in rows), 6),
                cpu_range_s=[min(r["cpu_s"] for r in rows), max(r["cpu_s"] for r in rows)])


def kick(move, rand):
    moved = support(move)
    if len(moved) < 2:
        raise ValueError("Kick needs two supported cards")
    removed = rand.sample(moved, 2)
    incoming = rand.sample([i for i in range(N) if i not in moved], 2)
    renaming = list(range(N))
    for old, new in zip(removed, incoming, strict=True):
        renaming[old], renaming[new] = new, old
    replacement = [renaming[move[renaming[i]]] for i in range(N)]
    assert set(support(replacement)) == (set(moved) - set(removed)) | set(incoming)
    return replacement, removed, incoming


def stage1():
    begin("STAGE1")
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    for spec in stage["builds"]["binaries"]:
        verify(spec)
    dll = load()
    cases = fresh_sheets("stage1", DEV_SIZES)
    plan = dict(dev_sizes=dict(zip(TAGS, DEV_SIZES, strict=True)), seed_namespace=SEED, shell_samples=20,
                pilot_starts_per_sheet={"d4": 2, "d8": 2, "random": 2}, pilot_cpu_s=300,
                kick="One trial on the first lexicographic random-start local minimum if random reads <5/8. "
                     "Conjugate by two disjoint old-support/outside transpositions and keep only if score is no worse.")
    checkpoint("STAGE1_PLAN", status="FROZEN_DEVELOPMENT_SETTINGS", **plan)
    rows = landscape(dll, cases)
    passed = sum(row["passed"] for row in rows.values())
    checkpoint("L3", status="PASS" if passed == 4 else "SCORE_WALL", passed=passed, rows=rows,
               landscape=pin(WORK / "stage1/landscape.json"), sheets=pin(WORK / "stage1/sheets.json"))
    if passed != 4:
        return checkpoint("STAGE1", status="SCORE_WALL", l3_passed=passed, pilot=None, kick=None)
    tasks = {}
    for tag, case in cases.items():
        key = case["key"]
        deck, move, space = key["physical"], key["row"], key["sites"][SPACE]
        for role, shell in (("d4", 4), ("d8", 8), ("random", None)):
            for i in range(2):
                label = f"{tag}-{role}-{i}"
                rand = rng("pilot", label)
                start = nearby(move, shell, space, rand) if shell else random_move(len(support(move)), space, rand)
                tasks[label] = packet("pilot", label, role, case, deck, start, False, 300)
    pilot = panel(dll, "PILOT", tasks)
    summary = {role: count([r for r in pilot.values() if r["role"] == role])
               for role in ("d4", "d8", "random")}
    passed = summary["random"]["reads"] >= 5
    receipt = checkpoint("STAGE1", status="PASS" if passed else "SEARCH_WALL", l3_passed=4,
                         pilot=summary, rows=pilot, kick_required=not passed)
    if passed:
        return receipt
    begin("KICK")
    label = next((label for label, row in sorted(pilot.items())
                  if row["role"] == "random" and not row["read"] and row["stop"] == "local-minimum"), None)
    if label is None:
        return checkpoint("KICK", status="NO_LOCAL_MINIMUM", reason="No failed random start completed a stall sweep")
    before = read(WORK / f"pilot/solver/{label}-final.json")
    spec = tasks[label]
    move, removed, incoming = kick(before["move"], rng("kick", label))
    task = packet("kick", label, "kick", spec["answer"], before["deck"], move, False, 300)
    outcome = panel(dll, "KICK_PANEL", {label: task})[label]
    kept = 0 <= outcome["final_score"] <= before["final_score"]
    return checkpoint("KICK", status="REPORT_ONLY", parent=label, replaced=removed, added=incoming,
                      previous=pilot[label], outcome=outcome, kept=kept)


def retain():
    begin("CLOSEOUT")
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    total = sum(row["bytes"] for row in files)
    assert total < 1 << 30, "Trim own ignored scratch before retaining"
    checkpoint("RETAINED", status="CHECKED", bytes=total, files=files)
    stage = read(OUT / "STAGE1.json")
    kick_result = read(OUT / "KICK.json")
    assert stage["status"] in ("SCORE_WALL", "SEARCH_WALL")
    assert stage["status"] != "SEARCH_WALL" or kick_result is not None
    checkpoint("CLOSEOUT", status=stage["status"], stages_opened=[0, 1],
               stage2=dict(opened=False, rung_a_runs=0, rung_b_runs=0, control_runs=0, cpu_s=0),
               stage3=dict(opened=False, runs=0, cpu_s=0),
               raw_eye_inputs_opened=0, tracked_letters_supplied=0, retained_bytes=total)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "retain"))
    args = parser.parse_args()
    stages = {"stage0": stage0, "stage1": stage1, "retain": retain}
    try:
        stages[args.stage]()
    except (AssertionError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        checkpoint(f"{args.stage.upper()}_ERROR", status="STOP", error=type(exc).__name__, detail=str(exc))
        raise


if __name__ == "__main__":
    main()

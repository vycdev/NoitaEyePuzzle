"""Build pinned readers and audit the truncated forced score against physical replay."""

import ctypes as ct
from itertools import accumulate, chain
import os
from pathlib import Path
from random import Random
import re
import shutil
import time

from br2061_build import marked_replace
from da2046_model import Scorer, bank_options, native, trace, violations
from dh2050_build import FLAGS
from ft1578_runtime import environment
from hd2069_common import (BR, BUILD, DA, FULL, HORIZONS, ND, N, ROOT, SPACE, TAGS, WORK,
                           begin, check, checked_json, checkpoint, git, path_in_work, pin,
                           random_deck, read, run, verify, write)
from sz1996_practice import digest

INTS = ct.POINTER(ct.c_int)
BYTES = ct.POINTER(ct.c_uint8)
HISTORY_HORIZONS = (0, *HORIZONS, FULL)


def build(end):
    BUILD.mkdir(exist_ok=True)
    da = read(DA / "FREEZE.json")
    baseline_path = git("show", "00432cfdf:results/basinreach_2061_20261129/FREEZE.json")
    import json
    baseline = json.loads(baseline_path)
    for spec in baseline["sources"]:
        verify(spec)
    compiler = run(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == da["build"]["compiler"]
    archive = da["build"]["binary"]
    mirror = path_in_work("rebuild")
    (mirror / archive["path"]).parent.mkdir(parents=True, exist_ok=True)
    (mirror / "scripts").mkdir(exist_ok=True)
    shutil.copyfile(ROOT / "scripts/da2046_v1.cpp", mirror / "scripts/da2046_v1.cpp")
    run(da["build"]["command"], end, cwd=mirror)
    exact = [verify(archive, mirror / archive["path"])]
    specs = {Path(p["path"]).name: p for p in baseline["inputs"]}
    archived_reader = next(p for p in baseline["inputs"] if p["path"].endswith("/br2061_reader.cpp"))
    for spec in (archived_reader, specs["nd2059_fixed_scorer.hpp"]):
        dest = BUILD / Path(spec["path"]).name
        shutil.copyfile(ROOT / verify(spec)["path"], dest)
        exact.append(verify(spec, dest))
    reader = BUILD / "br2061_reader.cpp"
    stable = BUILD / "br2061-v1"
    flags = [*FLAGS, "-I", str(BUILD)]
    commands = [[*flags, str(reader), "-o", str(stable)]]
    run(commands[-1], end)
    exact.append(verify(baseline["program"], stable))
    nd = next(p for p in read(ND / "STAGE0.json")["builds"]["task_builds"]
              if p["path"].endswith("/nd2059-score.dylib"))
    fixed = BUILD / "nd2059-score.dylib"
    commands.append([*flags, "-dynamiclib", "-install_name", str(ROOT / nd["path"]),
                     str(ROOT / "scripts/nd2059_score_api.cpp"), "-o", str(fixed)])
    run(commands[-1], end)
    exact.append(verify(nd, fixed))
    source = marked_replace(reader.read_text(), '#include "br2061_entry.hpp"',
                            '#include "br2061_entry.hpp"\n#include "hd2069_entry.hpp"')
    source = marked_replace(source, "br_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                            "if (arm == 'H') hd2069::packet_run(packet, key, seed, start, budget, deadline, limit);\n"
                            "            else br_packet(packet, key, seed, start, budget, deadline, arm, limit);")
    entry = BUILD / "hd2069_reader.cpp"
    entry.write_text(source)
    for name, src, extra in (("hd2069-v1", entry, []),
                             ("hd2069-score.dylib", ROOT / "scripts/hd2069_score.cpp", ["-dynamiclib"])):
        commands.append([*flags, *extra, str(src), "-o", str(BUILD / name)])
        run(commands[-1], end)
    return dict(compiler=compiler, verified=exact, earlier_sources=baseline["sources"],
                commands=[da["build"]["command"], *commands],
                build=list(map(pin, (entry, BUILD / "hd2069-v1", BUILD / "hd2069-score.dylib"))))


def library(name, prefix):
    dll = ct.CDLL(str(BUILD / name))
    create = getattr(dll, prefix + "_create")
    create.argtypes = [ct.c_int] * 4 + [INTS] * 3 + [ct.c_int] * (2 if prefix == "hd_score" else 1)
    create.restype = ct.c_void_p
    destroy = getattr(dll, prefix + "_destroy")
    destroy.argtypes, destroy.restype = [ct.c_void_p], None
    score = dll.hd_score if prefix == "hd_score" else dll.nd_score_deck
    score.argtypes, score.restype = [ct.c_void_p, BYTES, ct.c_int], ct.c_int
    return create, destroy, score, dll


class Fixed:
    def __init__(self, api, glyphs, move, site, readers, horizon=None):
        self.create, self.destroy, self.evaluate, self.dll = api
        self.cards = len(move)
        self.deck_type = ct.c_uint8 * self.cards
        arrays = ([0, *accumulate(map(len, glyphs))], list(chain.from_iterable(glyphs)), move)
        arrays = [(ct.c_int * len(a))(*a) for a in arrays]
        extra = [] if horizon is None else [horizon]
        self.handle = self.create(self.cards, readers, len(glyphs), 20, *arrays, site, *extra)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.destroy(self.handle)

    def score(self, deck, mode=0):
        return self.evaluate(self.handle, self.deck_type(*deck), mode)

    def sweep(self, deck, repeats):
        sweep = self.dll.hd_sweep
        sweep.argtypes = [ct.c_void_p, BYTES, ct.c_int, ct.c_int, INTS]
        sweep.restype = ct.c_double
        minimum = ct.c_int()
        seconds = sweep(self.handle, self.deck_type(*deck), self.cards, repeats, ct.byref(minimum))
        return dict(cpu_s_each=seconds / repeats, repeats=repeats, min_score=minimum.value,
                    evaluations_each=self.cards * (self.cards - 1) // 2)


def physical_score(glyphs, deck, move, site, readers, horizon):
    rows = [row[:horizon] for row in glyphs]
    paths = trace(rows, deck, move, site)
    counts = [0] * len(deck)
    for pos in chain.from_iterable(paths):
        counts[pos] += 1
    forbidden = move.index((site - 1) % len(deck))
    if forbidden == site:
        return -1
    older = previous = [0, *([-1] * (readers - 1))]
    for offset in range(2, len(deck) - 1):
        pos = (site + offset) % len(deck)
        best = previous[:]
        if pos != forbidden:
            for k, value in enumerate(older[:-1], 1):
                if value >= 0:
                    best[k] = max(best[k], value + counts[pos])
        older, previous = previous, best
    weight = previous[-1]
    if weight == -1:
        return -1
    return sum(counts) - counts[site] - weight + violations(paths, site, 20, ())


def verify_decks(hd, nd, rows, move, site, decks, readers, horizons, literal=False):
    with Fixed(nd, rows, move, site, readers) as old:
        expected = [old.score(deck) for deck in decks]
    previous = [0] * len(decks)
    for horizon in horizons:
        with Fixed(hd, rows, move, site, readers, horizon) as prefix:
            current = [prefix.score(deck) for deck in decks]
            if literal:
                assert current == [physical_score(rows, deck, move, site, readers, horizon) for deck in decks]
            if current[0] >= 0:
                assert all(0 <= a <= b for a, b in zip(previous, current, strict=True))
            previous = current
    assert current == expected
    return len(decks) * len(horizons)


def toys(hd, nd, end):
    rng = Random(206900)
    cells = edges = 0
    for trial in range(24):
        check(end)
        cards = (9, 11, 13)[trial % 3]
        readers = 3
        while True:
            move = rng.sample(range(cards), cards)
            options = list(bank_options(move, readers, 1))
            if options:
                site, bank = rng.choice(options)
                break
        deck = rng.sample(range(cards), cards)
        rows = []
        for length in (17, 30 + trial % 5, 51):
            state = deck[:]
            row = []
            prev = False
            for i in range(length):
                choices = sorted(bank - {site}) if prev or i % 6 else [site]
                pos = rng.choice(choices)
                row.append(state[pos])
                state = state[1:] + state[:1]
                prev = pos == site
                if prev:
                    state = [state[p] for p in move]
            rows.append(row)
        variants = [deck]
        for _ in range(7):
            trial_deck = variants[-1][:]
            a, b = rng.sample(range(cards), 2)
            trial_deck[a], trial_deck[b] = trial_deck[b], trial_deck[a]
            variants.append(trial_deck)
        horizons = range(max(map(len, rows)) + 1)
        cells += verify_decks(hd, nd, rows, move, site, variants, readers, horizons, literal=True)
        for horizon in horizons:
            with Fixed(hd, rows, move, site, readers, horizon) as scorer:
                assert scorer.score(deck, 1) == 0
                for candidate in variants[1:]:
                    assert scorer.score(candidate, 2) == physical_score(
                        rows, candidate, move, site, readers, horizon)
                    edges += 1
    return dict(packets=24, cold_checks=cells, incremental_checks=edges)


def deck_from_output(job):
    lines = (ROOT / verify(job["output"])["path"]).read_text().splitlines()
    deck, = (list(map(int, line.split()[1:])) for line in lines if line.startswith("deck "))
    return deck


def archives(hd, nd, end, da_path):
    results = {}
    for root, labels in ((BR, ("PILOT", "STAGE2", "STAGE3_PAIRED_64", "STAGE3_RANDOM_83",
                               "STAGE3_SCRAMBLED_32", "STAGE3_SCRAMBLED_48", "STAGE3_SITE_EN1",
                               "STAGE3_SITE_FI1")),
                         (ND, ("STAGE1", "STAGE2", "STAGE3"))):
        slots = draws = 0
        for label in labels:
            jobs = read(root / f"{label}_SEAL.json")["jobs"]
            commitments = read(root / f"{label}_INPUTS.json") if root == BR else None
            for name, job in jobs.items():
                check(end)
                if root == BR:
                    task = checked_json(commitments["jobs"][name]["evaluator_input"])
                    move, site = task["move"], task["site"]
                    assert digest(task) == job["answer_sha256"]
                else:
                    full = read(root / "generated" / label.lower() / "evaluator" / f"{name}.json")
                    task = full["spec"]
                    assert digest(task) == job["answer_sha256"]
                    move, site = task["supplied"]["row"], task["supplied"]["sites"][SPACE]
                final = deck_from_output(job)
                assert sorted(final) == list(range(N))
                if root == ND:
                    assert final == full["final_deck"]
                slots += verify_decks(hd, nd, task["case"]["glyphs"], move, site,
                                      [task["deck"], final], SPACE + 1, HISTORY_HORIZONS)
                draws += 1
        results[root.name] = dict(archived_runs=draws, decks=draws * 2, score_checks=slots)

    archive = {Path(p["path"]).name: p for p in read(DA / "RETAINED.json")["files"]}
    archive_draws = 0
    dll = native(da_path)
    for i in range(8):
        check(end)
        packet = checked_json(archive[f"case-{i:02}.json"])
        output = checked_json(archive[f"case-{i:02}.sealed.json"])
        rows, move, deck, site = (packet["ciphertext"], packet["move"], output["deck"], output["separator"])
        assert packet["advance"] == 1
        with Scorer(dll, rows, move) as original:
            assert original.score(deck) == (output["score"], site)
        with Fixed(hd, rows, move, site, SPACE + 1, FULL) as full:
            assert full.score(deck) == output["score"]
        archive_draws += verify_decks(hd, nd, rows, move, site, [deck], SPACE + 1, HISTORY_HORIZONS)
    results[DA.name] = dict(archived_runs=8, decks=8, score_checks=archive_draws)
    return results


def dev_checks(hd, nd, end):
    inputs = read(BR / "PILOT_INPUTS.json")["jobs"]
    prices, sheets, scores = {}, {}, 0
    for tag in TAGS:
        check(end)
        name = f"K-scrambled-24-{tag}"
        spec = inputs[name]["evaluator_input"]
        case = checked_json(spec)["case"]
        assert case == checked_json(inputs[f"K-paired-48-{tag}"]["evaluator_input"])["case"] or (
            case["source"] != checked_json(inputs[f"K-paired-48-{tag}"]["evaluator_input"])["case"]["source"])
        key = case["key"]
        rows, move, site = case["glyphs"], key["row"], key["sites"][SPACE]
        deck = key["physical"]
        assert key["advance"] == 1
        decks = [deck, random_deck("price", tag), random_deck("audit", tag)]
        scores += verify_decks(hd, nd, rows, move, site, decks, SPACE + 1, range(FULL + 1), literal=True)
        prices[tag] = {}
        for horizon in range(FULL + 1):
            with Fixed(hd, rows, move, site, SPACE + 1, horizon) as prefix:
                assert prefix.score(deck) == 0
                if horizon in (*HORIZONS, FULL):
                    prices[tag][horizon] = prefix.sweep(decks[1], 6)
        target = path_in_work("dev-sheets") / f"{tag}.json"
        write(target, case)
        sheets[tag] = dict(sheet=pin(target), archive=spec)
    return dict(sheets=sheets, physical_checks=scores, sweep_prices=prices)


def main():
    environment(path_in_work("tmp"))
    end = begin("STAGE0")
    start = time.process_time()
    children = os.times()
    try:
        builds = build(end)
        hd = library("hd2069-score.dylib", "hd_score")
        nd = library("nd2059-score.dylib", "nd")
        toy = toys(hd, nd, end)
        archived = archives(hd, nd, end, ROOT / builds["verified"][0]["path"])
        dev = dev_checks(hd, nd, end)
        pattern = r"curriculum|prefix.*(descent|anneal)|horizon.*(descent|anneal)|early.*forced.replay|step 2039|step 2046|step 2047"
        hits = run(["rg", "-ni", pattern, "notes/IDEAS.md"], end, text=True, capture_output=True).stdout
        (path_in_work("stage0") / "ledger-matches.txt").write_text(hits)
        after = os.times()
        checkpoint("STAGE0", status="PASS", builds=builds, toy=toy, archives=archived, dev=dev,
                   ledger=dict(matches=len(hits.splitlines()), exact_repeat=False, reviewed_predecessors=[2039, 2046, 2047],
                               hits=pin(WORK / "stage0/ledger-matches.txt")),
                   python_cpu_s=time.process_time() - start,
                   child_cpu_s=after.children_user + after.children_system -
                   children.children_user - children.children_system)
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", detail=repr(exc))
        raise


if __name__ == "__main__":
    main()

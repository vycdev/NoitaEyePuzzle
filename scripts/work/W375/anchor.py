"""Compare the canonical local catalogs with the archived anchored traversal."""

import ctypes as C
from itertools import combinations, permutations
import json
from math import gcd
import os
import random
from subprocess import run
import time

from w375_main import (
    BULK, HOLD, INT, PATH, PINS, REPLAY_LIMIT, RESULTS, ROOT, SECONDS, SOURCE, WORD, WORDS,
    bank_file, digest, hex_digest, literal_domains, read_eyes, release_demands, require, utc, words, write,
)


def counts_of_anchors(function, period, ranked_ticks, banks, seconds):
    histogram, visited = (WORD * len(ranked_ticks))(), WORD()
    status = function(period, len(ranked_ticks), words(ranked_ticks, period),
                      bytes(banks), seconds, histogram, C.byref(visited))
    require(status in (0, -1), f"Anchored cross-count failed with code {status}")
    return status, list(histogram), visited.value


def controls(function):
    cases = 0
    variants = 0
    rng = random.Random(37520261208)
    path = BULK / "tiny-reanchor.banks"
    for p, cap in ((3, 1), (4, 3), (5, 2), (5, 3), (6, 5)):
        require(gcd(p, cap) == 1, "Tiny rotation size differs")
        n = p + 2
        for _ in range(4):
            ticks = {label: {rng.randrange(p) for _ in range(rng.randrange(3))} for label in range(n)}
            masks = set()
            anchored = [set() for _ in ticks]
            for coords in combinations(range(p), cap):
                candidate = {sum(1 << ((d + rot) % p) for d in coords) for rot in range(p)}
                representative = min(candidate)
                if representative in masks:
                    continue
                masks.add(representative)
                domains = literal_domains(ticks, p, representative)
                for order in permutations(ticks, p):
                    if all(label in row for label, row in zip(order, domains, strict=True)):
                        variants += 1
                        anchor = min(order)
                        origin = order.index(anchor)
                        rotation = sum(1 << ((d - origin) % p) for d in range(p)
                                       if representative & (1 << d))
                        anchored[anchor].add(rotation)
            bank_file(path, [(mask, 0) for mask in sorted(masks)])
            status, received, visited = counts_of_anchors(function, p, ticks, path, 5)
            require(status == 0 and visited == len(masks) and received == list(map(len, anchored)),
                    f"Brute re-anchor control differs at {p}/{cap}")
            cases += 1
    return dict(cases=cases, feasible_permutation_placements=variants, seed=37520261208)


def replay_charge():
    survey = json.loads((RESULTS / "optimum_splits.json").read_bytes())
    previous = survey["aggregate_replay_cpu_seconds"]
    for filename in ("complement.json", "cardinality.json"):
        path = RESULTS / filename
        if path.exists():
            previous += json.loads(path.read_bytes())["cpu_seconds"]
    return previous


def main():
    report = json.loads((RESULTS / "decision.json").read_bytes())
    prior = ROOT / "results/work/W348"
    require(digest(prior / "clock_resume.json") == PINS["clock_resume.json"], "W348 receipt changed")
    archive = json.loads((prior / "clock_resume.json").read_bytes())
    recipe_file = prior / "clock_resume_recipe.json"
    raw = json.loads(recipe_file.read_bytes())
    recipe = {scope: {int(k): v for k, v in rows.items()} for scope, rows in raw.items()}
    require(hex_digest(recipe) == archive["recipe_sha256"], "W348 proof recipe changed")
    previous = replay_charge()
    available = min(180, REPLAY_LIMIT - previous - 3)
    if available <= 0.1:
        return
    started, start_utc = time.process_time(), utc()
    lib = BULK / "anchor.dylib"
    run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
         str(SOURCE / "anchor.cpp"), "-o", str(lib)], check=True,
        env={**os.environ, "TMPDIR": str(BULK)})
    result = C.CDLL(str(lib)).reanchor
    result.argtypes = [INT, INT, WORDS, PATH, SECONDS, WORDS, WORDS]
    tiny = controls(result)
    _, wire, _ = read_eyes()
    ticks = release_demands(wire, "clock", HOLD, 83)
    checks = []
    for p, cap in ((35, 23), (37, 24), (37, 25)):
        key = f"{p}/{cap}"
        bank_path = BULK / f"p{p}_{cap}.banks"
        original = report["catalog_results"][key]
        require(digest(bank_path) == original["bank_sha256"], "Audited bank file changed")
        seconds = available - (time.process_time() - started)
        if seconds < 0.1:
            checks.append({"period": p, "cap": cap, "status": "not_run"})
            continue
        residues = {label: {tick % p for tick in demand} for label, demand in ticks.items()}
        ranking = sorted(residues, key=lambda label: (-len(residues[label]), label))
        ranked = {r: residues[label] for r, label in enumerate(ranking)}
        start = time.process_time()
        status, observed, visited = counts_of_anchors(result, p, ranked, bank_path, seconds)
        row = dict(period=p, cap=cap, status="checked" if status == 0 else "capped",
                   canonical_banks_visited=visited, cpu_seconds=time.process_time() - start)
        if status == 0:
            expected = [sum(interval[3] for interval in recipe[key].get(r, []))
                        for r in range(len(ranked))]
            require(visited == original["replay_counts"]["banks"] and observed == expected,
                    f"Independent anchored census differs at {key}")
            row.update(per_rank=observed, anchored_supports=sum(observed))
        checks.append(row)
        print(json.dumps({key: value for key, value in row.items() if key != "per_rank"}), flush=True)
    write(RESULTS / "anchor.json", dict(
        start_utc=start_utc, end_utc=utc(), cpu_seconds=time.process_time() - started,
        charged_previous_replay_cpu_seconds=previous, rows=checks, tiny_controls=tiny,
        recipe_sha256=digest(recipe_file),
        source_sha256={path.name: digest(path) for path in (
            SOURCE / "w375_main.py", SOURCE / "anchor.py", SOURCE / "anchor.cpp",
        )},
    ))


if __name__ == "__main__":
    main()

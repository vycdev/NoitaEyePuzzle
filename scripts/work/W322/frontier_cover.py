"""Close trim-four omission proofs using checked negative subset covers."""

import argparse
from itertools import combinations, product
import json
import random
import resource
import time

from frontier import MaskFrontier, audit_pool, retained_mask
from frontier_finish import support
from frontier_retry import ProjectedFrontier
from screen import (ANCHOR, RESULTS, SIZE, all_permutations, eyes, group, incidences,
                    literal_oracle, oracle_masks, save, utc)
from stationary import complete_maps, labels, popcount, replay_maps

CAP = 48
SEED = 2026120432215


def supersets(core, full):
    remainder = full ^ core
    extra = remainder
    while True:
        yield core | extra
        if not extra:
            return
        extra = (extra - 1) & remainder


def proof(rows, physical_rows, size, anchor, need, hint, tick, checkpoint):
    count = len(rows)
    full = (1 << count) - 1
    primary = ProjectedFrontier(rows, size, 1, anchor, tick)
    verifier = MaskFrontier(physical_rows, size, 1, anchor, tick)
    bad = bytearray(1 << count)
    cores = []
    positive = {}
    covered_cases = 0

    def remember(pool):
        occupied = support(physical_rows, pool)
        assert len(pool) == need and (anchor is None or anchor in pool)
        if occupied not in positive:
            positive[occupied] = pool
        return occupied

    def test(selection):
        nonlocal covered_cases
        if bad[selection]:
            covered_cases += 1
            return None
        for sup, pool in positive.items():
            if selection & sup == selection:
                return sup, pool
        found = primary.solve(tuple(labels(selection)), need)
        if found is not None:
            reservoir = list(labels(found))
            assert selection & remember(reservoir) == selection
            return support(physical_rows, reservoir), reservoir
        core = selection
        for i in sorted(labels(selection), key=lambda r: (len(rows[r]), r)):
            sub = core ^ (1 << i)
            if bad[sub] or primary.solve(tuple(labels(sub)), need) is None:
                core = sub
        if not bad[core]:
            assert verifier.solve(tuple(labels(core)), need) is None
            cores.append(core)
            for sup in supersets(core, full):
                bad[sup] = 1
        assert bad[selection]
        return None

    if hint is None:
        assert need > size and test(0) is None
        return None
    mask = remember(hint)
    level = popcount(mask)
    checkpoint.update(kept_at_least=level, witness=hint, retained_mask=mask)

    while True:
        found = {}
        next_case = None
        for chosen in combinations(range(count), level):
            tick()
            subset = retained_mask(chosen)
            good = test(subset)
            if good is not None:
                sup, pool = good
                if popcount(sup) > level:
                    next_case = sup, pool
                    break
                assert sup == subset
                found[subset] = pool
        if next_case is None:
            assert found
            for chosen in combinations(range(count), level + 1):
                tick()
                subset = retained_mask(chosen)
                if any(subset ^ (1 << i) not in found for i in chosen):
                    continue
                good = test(subset)
                if good is not None:
                    next_case = good
                    break
        if next_case is None:
            break
        sup, pool = next_case
        level = popcount(sup)
        checkpoint.update(kept_at_least=level, witness=pool, retained_mask=sup)

    covered = 0
    for chosen in combinations(range(count), level):
        subset = retained_mask(chosen)
        assert bool(bad[subset]) != (subset in found)
        covered += 1
    for chosen in combinations(range(count), level + 1):
        subset = retained_mask(chosen)
        assert bad[subset] or any(subset ^ (1 << i) not in found for i in chosen)
        covered += 1
    for mask, pool in found.items():
        assert support(physical_rows, pool) == mask
        audit_pool(physical_rows, tuple(labels(mask)), sum(1 << x for x in pool), 1, anchor, size, need)
    mask, fixed = next(iter(found.items()))
    picked = sum(1 << x for x in fixed)
    main_rows = [rows[i] for i in labels(mask)]
    alternate = [physical_rows[i] for i in labels(mask)]
    budget = [1] * level
    perms, deleted = complete_maps(main_rows, size, picked, budget)
    replay_maps(alternate, size, picked, budget, perms, deleted)
    return {"kept": level, "omitted": count - level, "maximizers": found,
            "verified_negative_cores": cores, "levels_covered": [level, level + 1],
            "covered_count": covered, "cached_negative_uses": covered_cases,
            "primary": primary.counters, "replay": verifier.counters,
            "representative": {"retained_row_mask": mask, "pool": fixed,
                               "permutations": perms, "removed_offsets": deleted}}


def qualify():
    rng = random.Random(SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    cases = 0
    assert all(set(supersets(m, 31)) == {a for a in range(32) if a & m == m} for m in range(32))
    for i in range(16):
        size = 2 + i % 6
        count = 1 + i % 5
        rows = []
        for _ in range(count):
            n = rng.randrange(size + 1)
            p = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in p for _ in range(rng.randint(1, 3))))
        legal_per = [oracle_masks(r, by_size[size], 1) for r in rows]
        for need, anchor in product((2, 3), (None, 0)):
            legal = set()
            for subset in range(1 << count):
                parts = [legal_per[i] for i in labels(subset)] or [{(1 << size) - 1}]
                capacity = literal_oracle(parts, size, anchor)
                if capacity is not None and capacity >= need:
                    legal.add(subset)
            hint = list(range(need)) if need <= size else None
            answer = proof(rows, rows, size, anchor, need, hint, lambda: None, {})
            if legal:
                highest = max(map(popcount, legal))
                assert answer is not None and answer["kept"] == highest
                assert set(answer["maximizers"]) == {m for m in legal if popcount(m) == highest}
            else:
                assert answer is None
            cases += 1
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, begun = time.process_time(), utc()
    out = {"start_utc": begun, "status": "RUNNING"}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    if args.phase == "qualify":
        out.update(seed=SEED, qualification=qualify(), status="COMPLETE")
        name = "frontier_cover_qualification.json"
    else:
        test = json.loads((RESULTS / "frontier_cover_qualification.json").read_text())
        assert test["qualification"] == 64
        p, arrows, physical, _ = eyes()
        rows = group(p, arrows, 4)
        replay = group(p, physical, 4)
        earlier = json.loads((RESULTS / "frontier_finish_trim4.json").read_text())
        first = json.loads((RESULTS / "frontier_trim4.json").read_text())
        out.update(cases={}, provisional={}, trim_per_end=4)
        try:
            for anchor, need in product((None, ANCHOR), (27, 30)):
                suffix = f"{'anchor' if anchor is not None else 'free'}_{need}"
                if f"1_{suffix}" in earlier["cases"]:
                    continue
                hint = earlier["provisional"].get(suffix, {}).get("witness")
                if hint is None:
                    hint = first["cases"][f"0_{suffix}"]["representative"]["pool"]
                checkpoint = out["provisional"][suffix] = {}
                finished = proof(rows, replay, SIZE, anchor, need, hint, tick, checkpoint)
                out["cases"][f"1_{suffix}"] = finished
                print(suffix, finished["kept"], len(finished["maximizers"]),
                      len(finished["verified_negative_cores"]), flush=True)
            out["status"] = "COMPLETE"
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = "frontier_cover_trim4.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out.get("qualification"), out["cpu_s"], flush=True)


if __name__ == "__main__":
    main()

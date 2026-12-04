"""Look for a 17-bag first-five witness by exact local exchanges of the 18-bag one."""

from argparse import ArgumentParser
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys
import time

import numpy as np

from bags import ARMS, BULK, OUT, csv_bodies, groups_at, physical_bodies, read_json, write_json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from structure import literal_forms


def mask(labels):
    return sum(1 << a for a in labels)


def bits(integer):
    while integer:
        bit = integer & -integer
        yield bit.bit_length() - 1
        integer ^= bit


def solve(labels, catalog, slots, deadline):
    incidence = defaultdict(list)
    for bag in catalog:
        as_mask = mask(bag)
        for a in bag:
            incidence[a].append((as_mask, bag))

    @lru_cache(maxsize=60000)
    def visit(remaining, need):
        if time.process_time() >= deadline:
            raise TimeoutError("local execution cap")
        population = remaining.bit_count()
        if not remaining:
            return () if need == 0 else None
        if not (3 * need <= population <= 5 * need):
            return None
        floor = population - 5 * (need - 1)
        menu = min(([(m, bag) for m, bag in incidence[a]
                     if m & remaining == m and len(bag) >= floor] for a in bits(remaining)), key=len)
        for m, bag in menu:
            child = visit(remaining ^ m, need - 1)
            if child is not None:
                return (bag, *child)
        return None

    return visit(mask(labels), slots)


def run(utc, cpu, resume):
    before = 0
    if resume:
        first = read_json(OUT / "repair_cover_first5.json")
        assert first["grade"] == "UNKNOWN" and first["witness"] is None
        before = first["completed_neighborhoods"]
    start = time.process_time()
    deadline = start + cpu
    arm = "first5"
    old = read_json(OUT / "greedy_first5.json")
    cover = [tuple(bag) for bag, _, _ in old["base_witness"]["bags"]]
    assert len(cover) == 18 and sorted(a for bag in cover for a in bag) == list(range(83))
    base = tuple(i for i, bag in enumerate(cover) if len(bag) < 5)
    extra = tuple(i for i, bag in enumerate(cover) if len(bag) == 5)
    assert len(base) == 3 and sum(len(cover[i]) for i in base) == 8
    data = np.fromfile(BULK / "native_first5_csv_2.bin", dtype=np.uint8).reshape((-1, 6))
    owner = np.zeros(256, dtype=np.uint32)
    for i, bag in enumerate(cover):
        owner[list(bag)] = 1 << i
    footprint = owner[data[:, 1]]
    for j in range(2, 6):
        footprint |= owner[data[:, j]]
    tested = completed = position = 0
    answer = None
    status = "UNKNOWN"
    for extra_count in range(4):
        for chosen in combinations(extra, extra_count):
            position += 1
            if position <= before:
                continue
            if time.process_time() >= deadline:
                break
            removed = {*base, *chosen}
            allowed = np.uint32(((1 << len(cover)) - 1) ^ mask(removed))
            menu = data[((footprint & allowed) == 0) & (data[:, 0] >= 3)]
            columns = [tuple(map(int, row[1:1 + row[0]])) for row in menu]
            tested += 1
            try:
                local = solve([a for i in removed for a in cover[i]],
                              columns, len(removed) - 1, deadline)
            except TimeoutError:
                break
            completed += 1
            if local is not None:
                strict = set(map(tuple, read_json(BULK / f"{arm}_csv_strict.json")))
                witness = [*local, *(bag for i, bag in enumerate(cover) if i not in removed)]
                assert len(witness) == 17
                physical, csv = physical_bodies(), csv_bodies()
                assert physical == csv
                answer = literal_forms(physical, csv, groups_at(physical, ARMS[arm]), witness, strict)
                answer.update(replaced=[cover[i] for i in sorted(removed)],
                              replacements=local, local_columns=len(columns))
                status = "FEASIBLE"
                break
        if answer is not None or time.process_time() >= deadline:
            break
    if status != "FEASIBLE" and before + completed == 576:
        status = "REFUTED_LOCAL_MENU"
    receipt = {"utc": utc, "arm": arm, "witness": answer, "grade": status,
               "tested_neighborhoods": tested, "completed_neighborhoods": completed,
               "completed_before": before,
               "cpu_seconds": time.process_time() - start}
    name = "repair_cover_first5_resume.json" if resume else "repair_cover_first5.json"
    write_json(OUT / name, receipt)
    print(arm, status, tested, completed, receipt["cpu_seconds"], flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True)
    parser.add_argument("--cpu", default=8, type=float)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    run(args.utc, args.cpu, args.resume)


if __name__ == "__main__":
    main()

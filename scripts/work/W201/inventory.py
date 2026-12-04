"""Certify small-inventory bounds for the two fixed step lists without a decoder."""

import json
import os
import random
import subprocess
import time
from collections import Counter
from itertools import accumulate, combinations, permutations, product

import model
import trial


SOLVER = model.ROOT / "scripts/work/W066/union_bound.c"
MODULUS = model.MODULUS
TARGETS = (30, 40)
THRESHOLDS = (30, 34, 38, 40, 42, 44, 46)
STARTS = tuple((index, p) for index, steps in enumerate(model.STEPS) for p in range(len(steps)))
SEED = trial.SEED + 3_000_000


def build():
    binary = model.GENERATED / "union_bound"
    binary.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, TMPDIR=str(model.GENERATED))
    subprocess.run(
        ["cc", "-O3", "-std=c17", "-Wall", "-Wextra", "-Werror", str(SOLVER), "-o", str(binary)],
        check=True, env=env, timeout=60,
    )
    return binary


def native(binary, mode, jobs):
    lines = []
    for modulus, target, shapes in jobs:
        lines.append(f"{modulus} {target} {len(shapes)}")
        for shape in shapes:
            lines.append(" ".join(map(str, (len(shape), *sorted(shape)))))
    if not lines:
        return []
    try:
        output = subprocess.run(
            [str(binary), mode], input="\n".join(lines) + "\n",
            capture_output=True, text=True, timeout=60, check=True,
        ).stdout
    except subprocess.TimeoutExpired as error:
        completed = (error.stdout or b"").splitlines()
        if completed and len(completed[-1].split()) != 2:
            completed.pop()
        results = [tuple(map(int, row.split())) for row in completed]
        assert len(results) <= len(jobs)
        return results + [None] * (len(jobs) - len(results))
    results = [tuple(map(int, row.split())) for row in output.splitlines()]
    assert len(results) == len(jobs)
    return results


def dual(binary, jobs):
    union = native(binary, "union", jobs)
    absence = native(binary, "absence", jobs)
    return tuple(zip(union, absence))


def supports(packet, steps, phase, first):
    shifts = model.rotations(steps, max(map(len, packet)), phase)
    groups = {}
    for body in packet:
        for t in range(first, len(body)):
            groups.setdefault(body[t], set()).add(-shifts[t] % MODULUS)
    rotated = steps[phase:] + steps[:phase]
    walked = [
        (glyph, (-running) % MODULUS)
        for body in packet
        for t, (glyph, running) in enumerate(zip(body, model.stepped(rotated, len(body))))
        if t >= first
    ]
    ordered = sorted({glyph for glyph, _ in walked})
    assert groups == {glyph: {residue for rank, residue in walked if rank == glyph} for glyph in ordered}
    return groups


def ordered_shapes(groups):
    return sorted(groups, key=lambda glyph: (-len(groups[glyph]), glyph))


def partition(ordered, width):
    return [ordered[i:i + width] for i in range(0, len(ordered) - width + 1, width)]


def omit(counts, size):
    return sum(counts) - sum(sorted(counts, reverse=True)[:size])


def fixed_wheel(packet, first):
    records = []
    for (index, steps), sign in product(enumerate(model.STEPS), model.SIGNS):
        boxes = {K: [] for K in TARGETS}
        min_support = []
        for body in packet:
            losses = {K: [] for K in TARGETS}
            support = []
            for phase in range(len(steps)):
                shifts = model.rotations(steps, len(body), phase)
                de_rotated = [(body[t] - sign * shifts[t]) % MODULUS for t in range(first, len(body))]
                counts = Counter(de_rotated)
                iterative = tuple(model.stepped(steps[phase:] + steps[:phase], len(body)))
                independent = [
                    sum(((residue + sign * iterative[t]) % MODULUS == body[t])
                        for t in range(first, len(body)))
                    for residue in range(MODULUS)
                ]
                assert independent == [counts[i] for i in range(MODULUS)]
                support.append(len(counts))
                for K in TARGETS:
                    loss = omit(list(counts.values()), K)
                    assert loss == sum(sorted(independent)[:MODULUS - K])
                    losses[K].append(loss)
            for K in TARGETS:
                boxes[K].append(min(losses[K]))
            min_support.append(min(support))
        records.append({
            "schedule": index,
            "sign": sign,
            "min_body_support": min_support,
            "per_body_omissions": boxes,
            "total_omissions": {K: sum(values) for K, values in boxes.items()},
        })
    return records


def variable_wheel(binary, packet, first, index, phase):
    steps = model.STEPS[index]
    groups = supports(packet, steps, phase, first)
    ordered = ordered_shapes(groups)
    fours = partition(ordered, 4)
    sixes = partition(ordered, 6)
    exact = dual(binary, [(MODULUS, -1, [groups[g] for g in ids]) for ids in fours])
    four_reports = []
    for ids, (forward, backward) in zip(fours, exact):
        if forward is not None and backward is not None:
            assert forward == backward
        lower = forward[0] if forward is not None and backward is not None else max(len(groups[g]) for g in ids)
        four_reports.append({"ranks": ids, "union_lower_bound": lower, "solver_results": (forward, backward)})
    six_reports = [
        {"ranks": ids, "union_lower_bound": max(len(groups[g]) for g in ids), "tests": {}}
        for ids in sixes
    ]
    live = list(range(len(sixes)))
    for threshold in THRESHOLDS:
        jobs = [(MODULUS, threshold, [groups[g] for g in sixes[j]]) for j in live]
        next_live = []
        for j, (forward, backward) in zip(live, dual(binary, jobs)):
            six_reports[j]["tests"][threshold] = (forward, backward)
            status = {x[0] for x in (forward, backward) if x is not None}
            assert not ({0, 1} <= status)
            if status == {0} and forward is not None and backward is not None:
                six_reports[j]["union_lower_bound"] = max(six_reports[j]["union_lower_bound"], threshold + 1)
            if status != {1} or forward is None or backward is None:
                next_live.append(j)
        live = next_live
    edit_bounds = {
        K: [sum(max(0, r["union_lower_bound"] - K) for r in results)
            for results in (four_reports, six_reports)]
        for K in TARGETS
    }
    return {
        "schedule": index,
        "phase": phase,
        "sorted_support_sizes": [(g, len(groups[g])) for g in ordered],
        "minimum_inventory_bound": max(row["union_lower_bound"] for row in four_reports + six_reports),
        "edit_lower_bounds_by_partition": edit_bounds,
        "fours": four_reports,
        "sixes": six_reports,
    }


def tiny_controls(binary, rng):
    jobs = []
    expected = []
    omission_checks = 0
    for i in range(128):
        modulus = 5 if i < 64 else 7
        width = 4 if i % 2 == 0 else min(6, modulus)
        shapes = tuple({v for v in range(modulus) if rng.getrandbits(1)} for _ in range(width))
        exact = min(len({(v + offset) % modulus for s, offset in zip(shapes, perm) for v in s})
                    for perm in permutations(range(modulus), width))
        threshold = rng.randrange(modulus + 1)
        jobs.append((modulus, threshold, shapes))
        expected.append(int(exact <= threshold))
        if width == 4:
            jobs.append((modulus, -1, shapes))
            expected.append(exact)
        counts = tuple(rng.randrange(5) for _ in range(modulus))
        for K in range(1, modulus + 1):
            brute = min(sum(n for j, n in enumerate(counts) if j not in kept)
                        for kept in combinations(range(modulus), K))
            assert brute == omit(counts, K)
            omission_checks += 1
    for (forward, backward), value in zip(dual(binary, jobs), expected):
        assert forward[0] == backward[0] == value
    return len(jobs), omission_checks


def wheel_plant_controls(binary, rng):
    jobs = []
    outcomes = []
    for (index, phase), size in product(STARTS, TARGETS):
        steps = model.STEPS[index]
        clock = tuple(model.stepped(steps[phase:] + steps[:phase], max(model.LENGTHS)))
        palette = rng.sample(range(MODULUS), size)
        inverse = rng.sample(range(MODULUS), MODULUS)
        chart = {rank: label for label, rank in enumerate(inverse)}
        initial = rng.randrange(MODULUS)
        source = tuple(tuple(rng.choice(palette) for _ in range(length)) for length in model.LENGTHS)
        packet = tuple(tuple(chart[(value + initial + clock[t]) % MODULUS] for t, value in enumerate(body))
                       for body in source)
        assert set(palette) == {p for body in source for p in body}
        groups = supports(packet, steps, phase, 0)
        ordered = ordered_shapes(groups)
        witnessed = {c: {(inverse[c] + value) % MODULUS for value in cells} for c, cells in groups.items()}
        assert set().union(*witnessed.values()) == {(p + initial) % MODULUS for p in palette}
        outcomes.append({"schedule": index, "phase": phase, "palette": size})
        jobs.extend(((MODULUS, -1, [groups[g] for g in ordered[:4]]),
                     (MODULUS, size, [groups[g] for g in ordered[:6]])))
    solved = dual(binary, jobs)
    for i, record in enumerate(outcomes):
        exact, decision = solved[2 * i:2 * i + 2]
        assert exact[0] == exact[1] and exact[0] is not None and exact[0][0] <= record["palette"]
        assert all(result is None or result[0] != 0 for result in decision)
        record["exact_four"] = exact
        record["threshold_six"] = decision
    return outcomes


def maximum_gaps(steps, modulus):
    forbidden = set(steps)
    legal = tuple(gap for gap in range(4, modulus + 1) if gap not in forbidden)
    best = [None] * (modulus + 1)
    best[0] = ()
    for n in range(1, modulus + 1):
        fills = (best[n - gap] + (gap,) for gap in legal if gap <= n and best[n - gap] is not None)
        best[n] = max(fills, key=len, default=None)
    return best[modulus]


def reverse_bits(mask, width):
    return sum(1 << (width - 1 - i) for i in range(width) if mask & (1 << i))


def wrap_maximum(steps, modulus):
    """Scan all prefix masks and enforce exact distance bans across the join."""
    width = max(steps)
    assert modulus >= 2 * width
    forbidden = sum(1 << (distance - 1) for distance in steps)
    keep = (1 << width) - 1
    maximum = 0
    for prefix in range(1 << width):
        selected = tuple(i for i in range(width) if prefix & (1 << i))
        if any(b - a in steps for a, b in combinations(selected, 2)):
            continue
        states = {reverse_bits(prefix, width): len(selected)}
        for _ in range(width, modulus):
            next_states = {}
            for last, count in states.items():
                empty = (last << 1) & keep
                next_states[empty] = max(count, next_states.get(empty, -1))
                if last & forbidden == 0:
                    full = empty | 1
                    next_states[full] = max(count + 1, next_states.get(full, -1))
            states = next_states
        invalid_tail = sum(1 << i for i in range(width) if any(1 + i + j in steps for j in selected))
        maximum = max(maximum, *(count for last, count in states.items() if not (last & invalid_tail)))
    return maximum


def universal_controls(rng):
    records = []
    for index, steps in enumerate(model.STEPS):
        gaps = maximum_gaps(steps, MODULUS)
        assert sum(gaps) == MODULUS
        assert len(gaps) == wrap_maximum(steps, MODULUS)
        values = tuple(accumulate((0, *gaps[:-1])))
        assert all((a - b) % MODULUS not in steps for a, b in product(values, repeat=2))
        assert all(len(maximum_gaps(steps, n)) == wrap_maximum(steps, n) for n in range(17, 26))
        for phase, sign in product(range(len(steps)), model.SIGNS):
            clock = tuple(model.stepped(steps[phase:] + steps[:phase], 512))
            text = [rng.choice(values) for _ in clock]
            crypt = [(p + sign * r) % MODULUS for p, r in zip(text, clock)]
            assert model.non_double(crypt)
            text[:2] = (0, (-sign * steps[phase]) % MODULUS)
            assert (text[0] + sign * clock[0]) % MODULUS == (text[1] + sign * clock[1]) % MODULUS
        records.append({"schedule": index, "upper_bound": len(gaps), "gaps_witness": gaps,
                        "palette_witness": values, "safe_and_injected_controls": 2 * len(steps)})
    return records


def main():
    utc = trial.utc()
    start = time.perf_counter()
    rng = random.Random(SEED)
    binary = build()
    tiny_jobs, tiny_omission = tiny_controls(binary, rng)
    plants = wheel_plant_controls(binary, rng)
    universal = universal_controls(rng)
    packet, chart, _ = model.read_eye()
    ranges = {}
    for first in (0, model.PREFIX):
        fixed = fixed_wheel(packet, first)
        flexible = []
        for index, phase in STARTS:
            flexible.append(variable_wheel(binary, packet, first, index, phase))
            print(f"Inventory bounds completed at cell {first}, schedule {index + 1}, phase {phase}", flush=True)
        ranges[first] = {"fixed_wheel": fixed, "variable_wheel": flexible}
    receipt = {
        "utc_start": utc,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - start,
        "seed": SEED,
        "solver_source": model.pin(SOLVER),
        "source_char_edit_budget": 20,
        "tiny_solver_checks": tiny_jobs,
        "tiny_omission_checks": tiny_omission,
        "supplied_unknown_wheel": plants,
        "universal": universal,
        "inventory": ranges,
        "numeric_label_chart": chart,
    }
    print(json.dumps(model.write_json(model.RESULTS / "inventory.json", receipt), ensure_ascii=False))


if __name__ == "__main__":
    main()

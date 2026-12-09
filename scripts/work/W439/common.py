"""Inputs, frozen menus, and the W408 native brancher for W439."""

import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "scripts/work/W408"
REFERENCE = ROOT / "results/work/W408"
OUTPUT = ROOT / "results/work/W439"
GENERATED = ROOT / "generated/work_W439"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
Q, CAP, SEED = 83, 16, 43920261209
ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LONG_NAMES = (
    "east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"
)

sys.path.insert(0, str(SOURCE))
from core import inversion_word, replay_word, star_decomposition
from corpus import triangles
from joint import components


def read(path):
    return json.loads(path.read_bytes())


def write(name, value, directory=OUTPUT):
    path = directory / name
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temp.replace(path)


def digests(paths):
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + children.ru_utime + children.ru_stime


def registered():
    atlas = read(ATLAS)["rows"]
    corpus = read(MESSAGES)["messages"]
    assert tuple(corpus) == LONG_NAMES
    bodies = {}
    for short, name in zip(ORDER, LONG_NAMES):
        body = corpus[name]
        parsed = triangles(body["rows"])
        assert parsed == body["trigrams"]
        values = [entry["value"] for entry in parsed]
        assert values == body["values"]
        bodies[short] = values[1:]
    rows = []
    assert len(atlas) == 18
    for spec in atlas:
        pieces = [bodies[name][lo:hi] for name, (lo, hi) in zip(spec["bodies"], spec["coordinates"])]
        assert len(pieces[0]) == len(pieces[1]) == spec["length"]
        placed = list(zip(*pieces))
        arrows = sorted(set(placed))
        assert arrows == list(map(tuple, spec["forward_map"]))
        assert len({x for x, _ in arrows}) == len({y for _, y in arrows}) == len(arrows)
        assert all(0 <= v < Q for pair in arrows for v in pair)
        rows.append({"id": spec["id"], "bodies": spec["bodies"], "coordinates": spec["coordinates"],
                     "aligned": placed, "arrows": arrows})
    assert len({row["id"] for row in rows}) == 18
    return rows


def complete(q, perm):
    return len(set(perm)) == q and len({(x + y) % q for x, y in enumerate(perm)}) == q


def product(q, perm, a, b):
    """Make rank-at-most-two factors, in evaluation order."""
    projective = tuple((a * x + b) % q for x in range(q)) + (q,)
    residual = [q] * (q + 1)
    for x, y in enumerate(perm):
        residual[projective[x]] = y
    swaps = star_decomposition(q, residual)
    word = inversion_word(q, projective, swaps)
    assert replay_word(q, word) == tuple(perm)
    centers = list(reversed(word["outer_inversions"]))
    factors = []
    for index in range(0, max(1, len(centers)), 2):
        factors.append({"affine": word["affine"] if index == 0 else [1, 0],
                        "inversion_centers": centers[index:index + 2]})
    return {"rank_upper": len(centers), "factors": factors}


def native(q, batch, cpu_limit=140):
    lines = [f"{q} {len(batch)}"]
    for cap, arrows in batch:
        terms = [v for pair in arrows for v in pair]
        lines.append(" ".join(map(str, [cap, len(arrows), *terms])))

    def limit_child():
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit))

    started = total_cpu()
    proc = subprocess.run(
        [GENERATED / "grow_cover"], input="\n".join(lines) + "\n",
        capture_output=True, text=True, preexec_fn=limit_child,
    )
    cpu = total_cpu() - started
    if proc.returncode < 0:
        if len(batch) == 1 and cpu >= cpu_limit - 1:
            return [{"status": "UNKNOWN", "reason": "CPU limit", "cpu_seconds": cpu}]
        raise RuntimeError(f"Native CPU batch interrupted, return code {proc.returncode}, {cpu:.2f} CPU s")
    proc.check_returncode()
    outputs = proc.stdout.splitlines()
    assert len(outputs) == len(batch)
    results = []
    for (cap, arrows), line in zip(batch, outputs):
        status, *raw = line.split()
        nodes, eligible, *rest = map(int, raw)
        assert status in {"SAT", "UNSAT", "UNKNOWN"}
        entry = {"status": status, "nodes": nodes, "eligible_charts": eligible}
        if status == "SAT":
            a, b, cost, *perm = rest
            assert 0 < a < q - 1 and 0 <= b < q and cost <= cap
            assert complete(q, perm) and all(perm[x] == y for x, y in arrows)
            word = product(q, perm, a, b)
            assert word["rank_upper"] == cost
            entry.update(affine=[a, b], permutation=perm, product=word)
        else:
            assert not rest
        results.append(entry)
    if len(batch) == 1:
        results[0]["cpu_seconds"] = cpu
    return results


def raw_affine_grid(q, pairs):
    scores = []
    for a in range(1, q - 1):
        counts = [0] * q
        for x, y in pairs:
            counts[(y - a * x) % q] += 1
        scores.extend(counts)
    return scores


def collisions(q, pairs):
    by_sum = {}
    for x, y in pairs:
        by_sum.setdefault((x + y) % q, []).append((x, y))
    return [(s, arrows) for s, arrows in sorted(by_sum.items()) if len(arrows) > 1]


def cheap(q, pairs, cap=CAP):
    """Agreement first, then compulsory support, then closed residual cycles."""
    d = len(pairs)
    scores = raw_affine_grid(q, pairs)
    min_disagreements = d - max(scores)
    agreement = support = cycle = support_relaxed = 0
    min_support = q + 1
    min_lower_bound = 2 * q + 1
    sum_conflicts = collisions(q, pairs)
    for a in range(1, q - 1):
        ia, ijs = pow(a, -1, q), pow(1 + a, -1, q)
        for b in range(q):
            if d - scores[(a - 1) * q + b] > max(0, cap - 1):
                continue
            agreement += 1
            observed = {x: (y - b) * ia % q for x, y in pairs}
            moved = {x: h for x, h in observed.items() if h != x}
            compulsory = set(moved) | set(moved.values())
            compulsory.update((x + a * h) * ijs % q for x, h in moved.items())
            if any(observed[x] == x for x in compulsory.intersection(observed)):
                continue
            size = len(compulsory)
            min_support = min(min_support, size)
            if size > max(0, cap - 1):
                continue
            support_relaxed += 1
            if sum_conflicts:
                continue
            support += 1
            _, closed = components(moved)
            lower = size + len(closed) + (size > sum(map(len, closed)))
            min_lower_bound = min(min_lower_bound, lower)
            if lower <= cap:
                cycle += 1
    stages = {"agreement": agreement, "support": support, "cycle": cycle}
    first_fail = next((name for name, count in stages.items() if not count), None)
    if first_fail == "support" and sum_conflicts:
        first_fail = "sum_collision"
    return {"stages": stages, "first_fail": first_fail,
            "min_disagreements": min_disagreements, "sum_conflicts": sum_conflicts,
            "support_charts_ignoring_sum_collisions": support_relaxed,
            "min_compulsory_after_agreement": min_support if min_support <= q else None,
            "min_cycle_bound_after_support": min_lower_bound if min_lower_bound <= 2 * q else None}

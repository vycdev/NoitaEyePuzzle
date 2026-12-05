"""Exhaust the start menu with verifiable matching bounds and canonical ties."""

from hashlib import sha256
from itertools import combinations
from math import ceil, fsum, log
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter, process_time

from protocol import BULK, LABELS, LENGTHS, OFFSET, PHASES, PREFIX, RESULTS
from protocol import cut, read, sha, starts, store
from matching350 import assignment, canonical, matching, value

CPU_CAP = 75


class Capped(RuntimeError):
    pass


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def remaining(deadline):
    left = deadline - cpu()
    if left <= 0:
        raise Capped("CPU limit")
    return left


def matrices(panels, period, labels, frame, offset, deadline):
    left = remaining(deadline)

    def limit_child():
        cap = ceil(left)
        resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))

    lines = [f"{period} {labels} {frame} {offset} {len(panels)}"]
    lines.extend(" ".join(map(str, [len(row), *row])) for row in panels)
    completed = subprocess.run([BULK / "weights"], input="\n".join(lines), text=True,
                               capture_output=True, preexec_fn=limit_child)
    if completed.returncode < 0 and cpu() >= deadline:
        raise Capped("edge builder reached CPU limit")
    completed.check_returncode()
    remaining(deadline)
    edges = list(combinations(range(period), 2))
    result = []
    for line in completed.stdout.splitlines():
        weights = list(map(int, line.split()))
        assert len(edges) == len(weights)
        matrix = [[0] * period for _ in range(period)]
        for (a, b), weight in zip(edges, weights):
            matrix[a][b] = matrix[b][a] = weight
        result.append(matrix)
    assert len(result) == 256
    return result, sha256(completed.stdout.encode()).hexdigest()


def row_bound(weights, vertices):
    return sum(max(weights[a][b] for b in vertices if b != a) for a in vertices) // 2


def solve(weights, vertices, deadline):
    induced = [[weights[a][b] for b in vertices] for a in vertices]
    outcome = matching(induced, cpu_cap=remaining(deadline), node_cap=sys.maxsize)
    if outcome["proof"] is None:
        raise Capped("matching CPU limit")
    remaining(deadline)
    pairs = [(vertices[a], vertices[b]) for a, b in outcome["pairs"]]
    return outcome["objective"], pairs, outcome["proof"]


def lex_match(weights, incumbent, target, deadline):
    vertices = tuple(range(len(weights)))
    result, rejections = [], []
    witness = canonical(incumbent)
    while vertices:
        remaining(deadline)
        a = vertices[0]
        assert witness[0][0] == a
        rejected = []
        for b in vertices[1:]:
            tail = tuple(v for v in vertices if v not in (a, b))
            needed = target - weights[a][b]
            if b == witness[0][1]:
                witness = witness[1:]
                break
            if tail and row_bound(weights, tail) < needed:
                rejected.append(["row"])
                continue
            score, new_witness, proof = solve(weights, tail, deadline)
            assert score <= needed
            if score == needed:
                witness = canonical(new_witness)
                break
            rejected.append(["exact", score, proof])
        result.append((a, b))
        rejections.append(rejected)
        vertices, target = tail, needed
    assert target == 0
    return result, rejections


def joint(matrices_by_mask, deadline):
    vertices = tuple(range(len(matrices_by_mask[0])))
    best, winner, witness = None, None, None
    roots = []
    for mask, weights in enumerate(matrices_by_mask):
        remaining(deadline)
        if best is not None:
            if row_bound(weights, vertices) <= best:
                roots.append(["row"])
                continue
            _, u, v = assignment(weights, vertices)
            if (-sum(u) - sum(v)) // 2 <= best:
                roots.append(["dual", u, v])
                continue
        objective, pairs, proof = solve(weights, vertices, deadline)
        roots.append(["exact", objective, pairs, proof])
        if best is None or objective > best:
            winner, best, witness = mask, objective, pairs
    pairs, rejections = lex_match(matrices_by_mask[winner], witness, best, deadline)
    assert value(matrices_by_mask[winner], pairs) == best
    return {"start_mask": winner, "matching": pairs, "objective": best, "roots": roots,
            "lex_rejections": rejections}


def select(prefix, offset):
    began = perf_counter()
    train_path = BULK / f"{prefix}_training.json"
    training = read(train_path)
    rows = []
    for packet in training:
        assert set(packet) == {"id", "panels"}
        assert [len(row) for row in packet["panels"]] == [cut(n) - PREFIX for n in LENGTHS]
        initial = cpu()
        try:
            weights, weight_hash = matrices(packet["panels"], PHASES, LABELS, PREFIX, offset,
                                            initial + CPU_CAP)
            outcome = joint(weights, initial + CPU_CAP)
            outcome["weights_sha256"] = weight_hash
            outcome["status"] = "complete"
        except Capped as error:
            outcome = {"status": "cap", "reason": str(error)}
        outcome.update(id=packet["id"], cpu_seconds=cpu() - initial)
        rows.append(outcome)
    choice_path = BULK / f"{prefix}_selection.json"
    store(choice_path, rows)
    store(RESULTS / f"{prefix}_selection_seal.json",
          {"training_sha256": sha(train_path), "selection_sha256": sha(choice_path),
           "selector_sha256": sha(Path(__file__)), "weight_source_sha256": sha(Path(__file__).with_name("weights.cpp")),
           "offset": offset, "cpu_cap_per_arm": CPU_CAP, "tickets": len(rows),
           "complete": sum(row["status"] == "complete" for row in rows), "seconds": perf_counter() - began,
           "aggregate_cpu_seconds": sum(row["cpu_seconds"] for row in rows)})
    print(f"Sealed {len(rows)} training-only selections")


def histograms(panels, phases, positions):
    counts = [[0] * LABELS for _ in range(PHASES)]
    for panel, start, j in zip(panels, phases, positions):
        for i, glyph in enumerate(panel, j):
            counts[(i - 1 + start) % PHASES][glyph] += 1
    return counts


def probabilities(training, heldout, mask, pairs, offset):
    phases = starts(mask, offset)
    train = histograms(training, phases, [PREFIX] * len(LENGTHS))
    test = histograms(heldout, phases, list(map(cut, LENGTHS)))
    partner = {r: [a, b] for a, b in pairs for r in (a, b)}
    separate = []
    pooled = []
    for r in range(PHASES):
        left, right = partner[r]
        total = sum(train[r])
        pooled_total = sum(train[left]) + sum(train[right])
        for glyph, count in enumerate(test[r]):
            if count:
                separate.append(count * log((train[r][glyph] + 1) / (total + LABELS)))
                pooled.append(count * log((train[left][glyph] + train[right][glyph] + 1)
                                          / (pooled_total + LABELS)))
    return [fsum(separate), fsum(pooled)]


def score(prefix, offset):
    began = perf_counter()
    seal = read(RESULTS / f"{prefix}_selection_seal.json")
    choice_path = BULK / f"{prefix}_selection.json"
    train_path = BULK / f"{prefix}_training.json"
    test_path = BULK / f"{prefix}_holdout.json"
    assert sha(choice_path) == seal["selection_sha256"]
    assert sha(train_path) == seal["training_sha256"]
    assert sha(Path(__file__)) == seal["selector_sha256"]
    assert offset == seal["offset"]
    choices = {row["id"]: row for row in read(choice_path)}
    training = {row["id"]: row["panels"] for row in read(train_path)}
    heldout = read(test_path)
    assert choices.keys() == training.keys() == {row["id"] for row in heldout}
    rows = []
    for packet in heldout:
        token = packet["id"]
        pick = choices[token]
        row = {"id": token, "status": pick["status"]}
        if pick["status"] == "complete":
            row["log_probabilities"] = probabilities(training[token], packet["panels"],
                                                     pick["start_mask"], pick["matching"], offset)
            row["heldout"] = sum(map(len, packet["panels"]))
        rows.append(row)
    path = RESULTS / f"{prefix}_scores.json"
    store(path, rows)
    store(RESULTS / f"{prefix}_score_seal.json",
          {"holdout_sha256": sha(test_path), "selection_sha256": sha(choice_path),
           "scores_sha256": sha(path), "tickets": len(rows), "seconds": perf_counter() - began})
    print(f"Sealed {len(rows)} held-out score rows")


if __name__ == "__main__":
    operation, suite, *args = sys.argv[1:]
    {"select": select, "score": score}[operation](suite, int(args[0]) if args else OFFSET)

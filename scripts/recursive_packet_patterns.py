"""Exact equality-pattern language of the published recursive packet shuffle.

This tests all initial label permutations, not unknown-key recovery.
"""
import argparse
import ast
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/recursive_packet_patterns_v1"


def operation(n, p):
    packets, start, width = [], 0, p + 1
    while start < n:
        end = min(n, start + width)
        packets.append(tuple(range(start, end)))
        start, width = end, width + 1
    return tuple(x for packet in reversed(packets) for x in packet)


def inverses(n, k):
    maps = []
    for p in range(k):
        inverse = [0] * n
        for new, old in enumerate(operation(n, p)):
            inverse[old] = new
        assert inverse[p] == n - 1
        maps.append(tuple(inverse))
    return maps


def canonical(word):
    labels = {}
    return tuple(labels.setdefault(x, len(labels)) for x in word)


def patterns(length, n):
    def extend(prefix):
        if len(prefix) == length:
            yield prefix
        else:
            for x in range(min(n, max(prefix) + 2)):
                if x != prefix[-1]:
                    yield from extend(prefix + (x,))
    yield from extend((0,))


class BudgetExceeded(Exception):
    pass


def witness(pattern, n, k, maps, deadline, node_cap):
    """Return one rank word, exact impossibility, or UNKNOWN on a cap."""
    failed = set()
    nodes = 0

    def search(i, positions):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap or time.monotonic() >= deadline:
            raise BudgetExceeded
        if i == len(pattern):
            return ()
        state = (i, positions)
        if state in failed:
            return None
        symbol = pattern[i]
        if symbol < len(positions):
            choices = (positions[symbol],) if positions[symbol] < k else ()
        else:
            assert symbol == len(positions)
            choices = (p for p in range(k) if p not in positions)
        for p in choices:
            tracked = positions if symbol < len(positions) else positions + (p,)
            next_positions = tuple(maps[p][x] for x in tracked)
            rest = search(i + 1, next_positions)
            if rest is not None:
                return (p,) + rest
        failed.add(state)
        return None

    try:
        tail = search(1, (n - 1,))
        return ("IMPOSSIBLE", None, nodes) if tail is None else ("WITNESS", (0,) + tail, nodes)
    except BudgetExceeded:
        return "UNKNOWN", None, nodes


def source_encoder():
    tree = ast.parse((OUT / "generated/practice_cipher5.py").read_text(encoding="utf-8"))
    fn = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
              and node.name == "recursive_increasing_chunk_reversal")
    namespace = {"Permutation": tuple}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "pinned_shuffle_only", "exec"), namespace)
    source_operation = namespace[fn.name]

    def encode(n, word):
        deck, output = tuple(range(n)), []
        for p in word:
            output.append(deck[p])
            deck = tuple(deck[x] for x in source_operation(n, p))
        return canonical(output)
    return source_operation, encode


def controls(protocol):
    deadline = time.monotonic() + protocol["control_seconds"]
    source_operation, encode = source_encoder()
    word_count = decision_count = operation_count = 0
    for n in protocol["control_sizes"] + [83]:
        for p in range(n - 1):
            assert operation(n, p) == source_operation(n, p)
            operation_count += 1
    for n in protocol["control_sizes"]:
        k = (n + 1) // 2
        maps = inverses(n, k)
        for length in range(1, protocol["control_max_length"] + 1):
            feasible = set()
            for word in itertools.product(range(k), repeat=length):
                feasible.add(encode(n, word))
                word_count += 1
            for pattern in patterns(length, n):
                status, word, _ = witness(pattern, n, k, maps, deadline, protocol["nodes_per_pattern"])
                assert status != "UNKNOWN", "Controls capped: actual tests forbidden."
                assert (status == "WITNESS") == (pattern in feasible)
                if word is not None:
                    assert encode(n, word) == pattern
                decision_count += 1
            assert time.monotonic() < deadline, "Controls capped."
    return {"status": "PASS_LITERAL_WORD_ORACLE", "literal_words": word_count,
            "pattern_decisions": decision_count, "operation_comparisons": operation_count,
            "scope": "All rank words and canonical no-adjacent-repeat patterns at the frozen tiny sizes/lengths; source operation replay. No Eye data."}


def synthetic(protocol, digest):
    receipt = json.loads((OUT / "CONTROLS.json").read_text())
    assert receipt["protocol_sha256"] == digest
    assert receipt["status"] == "PASS_LITERAL_WORD_ORACLE"
    deadline = time.monotonic() + protocol["pattern_seconds"]
    n, k = protocol["n"], protocol["selectors"]
    maps = inverses(n, k)
    _, encode = source_encoder()
    counts, forbidden, unknown = [], [], []
    witness_hash, nodes = hashlib.sha256(), 0
    for length in range(1, protocol["max_length"] + 1):
        tally = {"length": length, "WITNESS": 0, "IMPOSSIBLE": 0, "UNKNOWN": 0}
        for pattern in patterns(length, n):
            status, word, used = witness(pattern, n, k, maps, deadline, protocol["nodes_per_pattern"])
            nodes += used
            tally[status] += 1
            if word is not None:
                assert encode(n, word) == pattern
                witness_hash.update((json.dumps([pattern, word], separators=(",", ":")) + "\n").encode())
            elif status == "IMPOSSIBLE":
                forbidden.append(list(pattern))
            else:
                unknown.append(list(pattern))
        counts.append(tally)
    return {"status": "FORBIDDEN_PATTERNS_FOUND" if forbidden else "NO_FORBIDDEN_PATTERN_PROVED",
            "counts_by_length": counts, "forbidden": forbidden, "unknown": unknown,
            "search_nodes": nodes, "witness_rows_sha256": witness_hash.hexdigest(),
            "eye_access_allowed": bool(forbidden),
            "scope": "Exact infeasibility only for IMPOSSIBLE cases. Witnesses prove compatibility for those equality patterns, not a key or plaintext for the Eye messages. UNKNOWN excludes nothing."}


def actual(protocol, digest):
    deadline = time.monotonic() + protocol["eye_seconds"]
    result = json.loads((OUT / "PATTERNS.json").read_text())
    assert result["protocol_sha256"] == digest and result["eye_access_allowed"]
    forbidden = {tuple(x) for x in result["forbidden"]}
    lengths = sorted({len(x) for x in forbidden})
    raw = (ROOT / protocol["packet_path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["packet_sha256"]
    rows = json.loads(raw)["body_rows"]
    assert len(rows) == 8
    hits, checked = [], 0
    for name, tape in rows:
        assert all(type(c) is int and 0 <= c < 83 for c in tape)
        for length in lengths:
            for start in range(len(tape) - length + 1):
                pattern = canonical(tape[start:start + length])
                checked += 1
                if pattern in forbidden:
                    hits.append({"body": name, "body_start_zero_based": start,
                                 "labels": tape[start:start + length], "pattern": pattern})
        assert time.monotonic() < deadline, "Eye scan capped: result UNKNOWN."
    return {"status": "FAMILY_REJECTED" if hits else "NOT_FALSIFIED",
            "windows_checked": checked, "hits": hits,
            "scope": "All initial decks and all rank strings over0..41 for the frozen recursive packet rule. No key recovery, language inference, mod101 explanation or fresh holdout."}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("controls", "patterns", "eye"))
    args = parser.parse_args()
    raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol, digest = json.loads(raw), hashlib.sha256(raw).hexdigest()
    for path, expected in protocol["source_sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    if args.mode == "controls":
        result, name = controls(protocol), "CONTROLS.json"
    elif args.mode == "patterns":
        result, name = synthetic(protocol, digest), "PATTERNS.json"
    else:
        result, name = actual(protocol, digest), "EYE_RESULT.json"
    result["protocol_sha256"] = digest
    rendered = (json.dumps(result, indent=2) + "\n").encode()
    target = OUT / name
    if target.exists():
        assert target.read_bytes() == rendered, "Preserve historical output."
    else:
        with target.open("xb") as handle:
            handle.write(rendered)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("forbidden", "unknown", "hits")}, indent=2))


if __name__ == "__main__":
    main()

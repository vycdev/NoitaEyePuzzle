"""Pass dense rooted graphs to the native cardinality search."""

import os
import resource
import subprocess
from pathlib import Path

from graph import GENERATED

BINARY = GENERATED / "w193_color"
SOURCE = Path(__file__).with_name("solve.cpp")


def compile_solver():
    GENERATED.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", str(SOURCE), "-o", str(BINARY)],
        check=True, env={**os.environ, "TMPDIR": str(GENERATED)},
    )


def encode(graph, limit, hints):
    assert 0 < len(graph.glyphs) and graph.top not in graph.glyphs
    index = {v: i for i, v in enumerate(graph.vertices)}
    tokens = [len(index), len(graph.edges), limit, index[graph.top], len(graph.glyphs)]
    tokens.extend(index[v] for v in graph.glyphs)
    for a, g, b in graph.edges:
        tokens.extend((index[a], g, index[b]))
    tokens.extend(hints.get(v, -1) for v in graph.vertices)
    return " ".join(map(str, tokens))


def solve_many(cases, mode, seconds, attempts, seed, hard_limit=None):
    entries = [encode(*case) for case in cases]
    request = "\n".join(entries) + "\n"

    def cap():
        resource.setrlimit(resource.RLIMIT_CPU, (hard_limit, hard_limit + 1))

    child = subprocess.run(
        [str(BINARY), mode, str(seconds), str(attempts), str(seed)],
        input=request, capture_output=True, text=True,
        preexec_fn=cap if hard_limit is not None else None,
    )
    if child.returncode:
        assert child.returncode < 0 and hard_limit is not None, child.stderr
        assert child.returncode in {-9, -24}, (child.returncode, child.stderr)
    lines = child.stdout.splitlines()
    assert len(lines) == len(cases) if child.returncode == 0 else len(lines) <= len(cases)
    results = []
    for line, (graph, limit, _) in zip(lines, cases):
        state, trials, steps, merges, best, cpu, *assigned = line.split()
        colors = None
        if state == "SAT":
            assert len(assigned) == len(graph.vertices)
            colors = dict(zip(graph.vertices, map(int, assigned)))
            graph.check(colors, max(limit, len(graph.glyphs)))
            glyphs = set(graph.glyphs)
            assert all(c < limit for v, c in colors.items() if v not in glyphs)
        else:
            assert state in ("EMPTY", "UNKNOWN") and not assigned
        results.append((colors, {"status": state, "attempts": int(trials), "steps": int(steps),
                                 "color_trials": int(merges), "best_order_prefix": int(best),
                                 "native_cpu": float(cpu)}))
    for _ in range(len(cases) - len(results)):
        results.append((None, {"status": "UNKNOWN", "hard_limit": hard_limit}))
    return results


def solve(graph, limit, hints, mode, seconds, attempts, seed, hard_limit=None):
    return solve_many([(graph, limit, hints)], mode, seconds, attempts, seed, hard_limit)[0]

"""A76 Tier1: key-invariant concentration of marginal-balanced transitions.

No key, text, clustering or language-score optimization. Stdlib only.
The existing corrected A17 null is loaded as three exact AST definitions;
its imports, source extraction and main are never executed.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
HEADER = 16
SIZE = 83
SEED = 202610100076
INPUT_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"


def receipt(path):
    raw = path.read_bytes()
    return dict(path=str(path), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8", newline="\n")


def null_helpers(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    wanted = ("lcp", "build_trie", "random_messages")
    definitions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
    assert tuple(n.name for n in definitions) == wanted
    for n in definitions:
        assert not n.decorator_list
        assert not any(isinstance(x, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)) for x in ast.walk(n))
        for x in ast.walk(n):
            if isinstance(x, ast.Attribute):
                assert not x.attr.startswith("__")
    scope = {"HEADER": HEADER}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), scope)
    return {k: scope[k] for k in wanted}


def edge_counts(messages, helpers, distinct):
    counts = [[0] * SIZE for _ in range(SIZE)]
    if distinct:
        nodes, paths, _, _ = helpers["build_trie"](messages)
        for parent, node in enumerate(nodes):
            if node["depth"] < HEADER:
                continue
            for child in node["children"].values():
                counts[node["label"]][nodes[child]["label"]] += 1
    else:
        for body in messages:
            for a, b in zip(body[HEADER:], body[HEADER + 1:]):
                counts[a][b] += 1
    assert all(counts[i][i] == 0 for i in range(SIZE))
    return counts


def concentration(counts):
    """Q=sum(sigma^4)/sum(sigma^2)^2; diagonal structural zeros fitted.

    E_ij=u_i*v_j for i!=j, iteratively matched to row/column marginals.
    B_ij=(N_ij-E_ij)/sqrt((row_i+1)*(col_j+1)). No eigensolver.
    """
    n = len(counts)
    assert all(len(row) == n for row in counts)
    rows = [sum(row) for row in counts]
    cols = [sum(counts[i][j] for i in range(n)) for j in range(n)]
    total = sum(rows)
    if not total:
        return dict(q=0.0, energy=0.0, effective_rank=None, events=0, ipf_iterations=0, marginal_error=0.0)
    v = [1.0 if c else 0.0 for c in cols]
    for iteration in range(1, 1001):
        sv = sum(v)
        u = [r / (sv - v[i]) if r else 0.0 for i, r in enumerate(rows)]
        su = sum(u)
        v = [c / (su - u[j]) if c else 0.0 for j, c in enumerate(cols)]
        sv = sum(v)
        error = max(abs(u[i] * (sv - v[i]) - rows[i]) for i in range(n))
        if error <= 1e-10 * max(1, total):
            break
    else:
        raise ValueError("Marginal fit capped; no usable statistical result")
    residual = [[0.0 if i == j else
                 (counts[i][j] - u[i] * v[j]) / math.sqrt((rows[i] + 1) * (cols[j] + 1))
                 for j in range(n)] for i in range(n)]
    energy = sum(x * x for row in residual for x in row)
    gram_fourth = 0.0
    for i in range(n):
        for j in range(i, n):
            dot = sum(a * b for a, b in zip(residual[i], residual[j]))
            gram_fourth += dot * dot * (1 if i == j else 2)
    q = gram_fourth / (energy * energy) if energy > 1e-28 else 0.0
    assert math.isfinite(q) and -1e-12 <= q <= 1 + 1e-12
    return dict(q=q, energy=energy, effective_rank=1 / q if q else None,
                events=total, ipf_iterations=iteration, marginal_error=error,
                min_row_count=min(rows), max_row_count=max(rows),
                min_column_count=min(cols), max_column_count=max(cols))


def evaluate(messages, helpers):
    diagnostics = [concentration(edge_counts(messages, helpers, distinct)) for distinct in (False, True)]
    return max(d["q"] for d in diagnostics), diagnostics


def fixtures(helpers):
    # Complete four-class balanced circulation versus all off-diagonal edges.
    complete = [[0 if i == j else 1 for j in range(12)] for i in range(12)]
    grouped = [[0 if i == j else (20 if i // 3 == j // 3 else 1)
                for j in range(12)] for i in range(12)]
    a, b = concentration(complete), concentration(grouped)
    assert a["q"] == 0 and b["q"] > 0.1
    permutation = list(reversed(range(12)))
    permuted = [[grouped[permutation[i]][permutation[j]] for j in range(12)] for i in range(12)]
    transposed = list(map(list, zip(*grouped)))
    assert abs(concentration(permuted)["q"] - b["q"]) < 1e-12
    assert abs(concentration(transposed)["q"] - b["q"]) < 1e-12
    assert concentration([[0] * 12 for _ in range(12)])["q"] == 0
    short = [list(range(20)), list(range(18)) + [21, 22]]
    assert sum(map(sum, edge_counts(short, helpers, False))) == 6
    assert sum(map(sum, edge_counts(short, helpers, True))) == 5
    # Fresh synthetic histories: strongly persistent latent groups, not prose.
    # Fixture packet is larger than Eye data, so power is not claimed at Eye length.
    rng = random.Random(SEED + 1000000)
    header = list(range(16))
    groups = [[x for x in range(SIZE) if x // 9 == g] for g in range(10)]
    messages = []
    for index in range(9):
        body = [82 - index] + header[1:]
        current = body[-1]
        for _ in range(300):
            if rng.random() < 0.96:
                choices = [x for x in groups[current // 9] if x != current]
            else:
                choices = [x for x in range(SIZE) if x != current]
            # Keep a generic fallback if a future fixture uses a singleton.
            if not choices:
                choices = [x for x in range(SIZE) if x != current]
            current = rng.choice(choices)
            body.append(current)
        messages.append(body)
    assert set(x for m in messages for x in m) == set(range(SIZE))
    trie = helpers["build_trie"](messages)
    observed, diagnostics = evaluate(messages, helpers)
    controls, attempts = [], 0
    for _ in range(19):
        sampled, tries = helpers["random_messages"](trie, rng)
        value, _ = evaluate(sampled, helpers)
        controls.append(value)
        attempts += tries
    assert observed > max(controls), "Synthetic group-memory detector cannot beat nulls"
    return dict(status="PASS", permutation_and_transpose_invariance=True,
                exact_header_mask_and_prefix_edge_dedup=True,
                analytic_zero_residual_and_zero_events=True,
                synthetic_group_memory_q=observed,
                synthetic_group_memory_diagnostics=diagnostics,
                synthetic_null_count=19, synthetic_null_max=max(controls),
                synthetic_null_mean=sum(controls) / len(controls),
                synthetic_null_attempts=attempts,
                scope="Kernel power sanity check on larger constructed group-memory packet; no natural-language/key/decoder validation.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--nulls", type=int, default=199)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()
    assert args.nulls >= 199
    out = ROOT / "results/tier1_transition_rank_20261010"
    generated = out / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    allowlist = ["notes/IDEAS.md", "data/research-map.json", "REPORT.md", "notes/SOURCES.md",
                 "notes/HOMOPHONIC_LANGUAGE_SEARCH.md", "notes/HOMOPHONIC_LETTERS_LANGUAGE_SEARCH.md",
                 "scripts/tier1_tablet_acrostics.py"]
    previous = {p: receipt(ROOT / p) for p in allowlist}
    helpers = null_helpers(ROOT / "scripts/tier1_tablet_acrostics.py")
    before_eye = fixtures(helpers)
    save(out / "SYNTHETIC.json", before_eye)
    print("A76 synthetic fixtures PASS", flush=True)
    path = ROOT / "data/derived/messages.json"
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == INPUT_SHA
    packet = json.loads(raw)
    names = list(packet["messages"])
    messages = [m["values"] for m in packet["messages"].values()]
    assert len(messages) == 9
    trie = helpers["build_trie"](messages)
    started = time.monotonic()
    actual, actual_rows = evaluate(messages, helpers)
    nulls, null_rows, attempts = [], [], 0
    rng = random.Random(args.seed)
    for trial in range(args.nulls):
        sampled, tries = helpers["random_messages"](trie, rng)
        value, diagnostics = evaluate(sampled, helpers)
        nulls.append(value)
        null_rows.append(diagnostics)
        attempts += tries
        if (trial + 1) % 25 == 0:
            print("A76 nulls", trial + 1, "/", args.nulls, flush=True)
    exceed = sum(n >= actual - 1e-12 for n in nulls)
    p = (1 + exceed) / (1 + args.nulls)
    result = dict(id="A76", date="2026-10-10", tier=1,
                  status="SIGNAL" if p <= 0.01 else "NOTHING",
                  score="Maximum Q over message-weighted/distinct-prefix-edge body transition counts",
                  actual=actual, actual_diagnostics=actual_rows,
                  nulls=args.nulls, exceedances=exceed, p=p,
                  null_mean=sum(nulls) / len(nulls), null_min=min(nulls), null_max=max(nulls),
                  seed=args.seed, seconds=time.monotonic() - started,
                  messages=names, input_labels=sum(map(len, messages)),
                  menu_count=2, header_labels_fixed=16, trie_nodes=len(trie[0]),
                  pairwise_post_marker_lcp=trie[2], null_attempts=attempts,
                  synthetic=before_eye,
                  limits=["All-nine inputs exposed; no fresh holdout or unknown-key recovery.",
                          "Key-invariant: common-label shuffling leaves Q unchanged; A17 random-prefix-trie null used instead.",
                          "Null preserves fixed16 headers, exact lengths/pairwise shared prefixes, no adjacent repeats and all83 labels.",
                          "Nonprefix repeat placements and exact body frequencies are not preserved.",
                          "Fitted row/column marginals do not establish exact count-conditional null inference.",
                          "Low-rank residual concentration is a hypothesis screen, not proof of language or a homophonic cipher.",
                          "Two count conventions/one fixed statistic; no grouping, letter mapping or plaintext optimized.",
                          "Synthetic power demonstrated only on larger strongly persistent group-memory packet."])
    save(generated / "NULL.json", dict(maxima=nulls, diagnostics=null_rows))
    save(generated / "ACTUAL_COUNTS.json", dict(message_weighted=edge_counts(messages, helpers, False),
                                                distinct_prefix_edges=edge_counts(messages, helpers, True)))
    manifest = {p.name: receipt(p) for p in [generated / "NULL.json", generated / "ACTUAL_COUNTS.json"]}
    result["generated_manifest"] = manifest
    save(out / "RESULT.json", result)
    save(out / "INPUTS.json", dict(id="A76", tier=1, previous=previous, messages=receipt(path),
                                   script=receipt(Path(__file__)), synthetic=receipt(out / "SYNTHETIC.json"),
                                   generated_manifest=manifest, dependencies="Python3.12 standard library",
                                   protocol="Body transitions at canonical indices>=16; IPF off-diagonal independence, Laplace1 only in residual denominators; Q=trace((BB^T)^2)/trace(BB^T)^2, two count conventions, conservative1e-12 ties.",
                                   regeneration="python scripts/tier1_transition_rank.py --nulls %s --seed %s" % (args.nulls, args.seed),
                                   null_source="Guarded definitions of A17 corrected post-marker random_messages; no source extraction/main/asset access.",
                                   input_allowlist=allowlist + ["data/derived/messages.json"]))
    print(json.dumps(dict(status=result["status"], q=actual, p=p, exceedances=exceed, seconds=result["seconds"])), flush=True)


if __name__ == "__main__":
    main()

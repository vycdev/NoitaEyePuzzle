"""Exact, bounded tests of arbitrary predecessor-feedback tables.

Unknown F is one value per predecessor symbol, not restricted to a polynomial.
Correspondence tests are conditional on same plaintext in registered windows.
The independent alphabet bound uses all transitions without that assumption.
Neither test covers hidden multi-symbol state or unconstrained action decks.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations
import json
import random
import re

from corpus import ROOT, load
from cipher_models import circular_cover
from wheel_constraints import PATTERNS, find_windows


def reduce_system(rows: list[list[int]], nvars: int, modulus: int):
    m = [row.copy() + [int(i == j) for j in range(len(rows))] for i, row in enumerate(rows)]
    pivots = []
    r = 0
    for col in range(nvars):
        i = next((i for i in range(r, len(m)) if m[i][col] % modulus), None)
        if i is None:
            continue
        m[r], m[i] = m[i], m[r]
        scale = pow(m[r][col] % modulus, -1, modulus)
        m[r] = [(v * scale) % modulus for v in m[r]]
        for i in range(len(m)):
            if i == r:
                continue
            f = m[i][col] % modulus
            if f:
                m[i] = [(a - f * b) % modulus for a, b in zip(m[i], m[r])]
        pivots.append(col)
        r += 1
        if r == len(m):
            break
    return m, pivots


def build_equations(seqs: dict[str, list[int]], windows: list[dict], lag: int, mixed: bool, modulus: int, omit_entry: bool = False):
    nvars = 166 if mixed else 83
    rows, sources = [], []
    if not windows:
        return rows, sources
    first = windows[0]
    for window in windows[1:]:
        for relative in range(lag if omit_entry else 0, len(first["values"])):
            ai, bi = first["start"] + relative, window["start"] + relative
            if min(ai, bi) < lag:
                continue
            aseq, bseq = seqs[first["message"]], seqs[window["message"]]
            ap, bp, ac, bc = aseq[ai - lag], bseq[bi - lag], aseq[ai], bseq[bi]
            row = [0] * (nvars + 1)
            if mixed:
                for index, coefficient in [(ac, 1), (bc, -1), (83 + ap, -1), (83 + bp, 1)]:
                    row[index] = (row[index] + coefficient) % modulus
            else:
                row[ap] = (row[ap] + 1) % modulus
                row[bp] = (row[bp] - 1) % modulus
                row[-1] = (ac - bc) % modulus
            if any(row):
                rows.append(row)
                sources.append({"reference": [first["message"], ai], "other": [window["message"], bi],
                                "previous_symbols": [ap, bp], "current_symbols": [ac, bc]})
    return rows, sources


def certificate(rows: list[list[int]], sources: list[dict], coeffs: list[int], target: list[int], modulus: int) -> dict:
    actual = [sum(c * row[j] for c, row in zip(coeffs, rows)) % modulus for j in range(len(target))]
    if actual != target:
        raise AssertionError("certificate linear combination does not match target")
    return {"terms": [{"equation_index": i, "multiplier": c, "source": sources[i], "equation": rows[i]}
                       for i, c in enumerate(coeffs) if c], "linear_combination": target,
            "independently_checked": True}


def algebra(rows: list[list[int]], sources: list[dict], mixed: bool, modulus: int) -> dict:
    nvars = 166 if mixed else 83
    m, pivots = reduce_system(rows, nvars, modulus)
    inconsistent = next((row for row in m[len(pivots):] if row[nvars]), None)
    result = {"equations": len(rows), "rank": len(pivots), "variables": nvars,
              "inconsistent": inconsistent is not None}
    if inconsistent is not None:
        scale = pow(inconsistent[nvars], -1, modulus)
        coeffs = [(scale * v) % modulus for v in inconsistent[nvars + 1:]]
        result["certificate"] = certificate(rows, sources, coeffs, [0] * nvars + [1], modulus)
    elif mixed:
        free = [i for i in range(nvars) if i not in pivots]
        exprs = [[0] * len(free) for _ in range(nvars)]
        for j, col in enumerate(free):
            exprs[col][j] = 1
        for row, pivot in zip(m, pivots):
            exprs[pivot] = [(-row[col]) % modulus for col in free]
        equalities = [[a, b] for a, b in combinations(range(83), 2) if exprs[a] == exprs[b]]
        result["forced_coordinate_collisions"] = equalities
        if equalities:
            a, b = equalities[0]
            target = [0] * (nvars + 1)
            target[a], target[b] = 1, modulus - 1
            work = target.copy()
            coeffs = [0] * len(rows)
            for row, pivot in zip(m, pivots):
                f = work[pivot]
                work = [(x - f * y) % modulus for x, y in zip(work, row[:nvars + 1])]
                coeffs = [(x + f * y) % modulus for x, y in zip(coeffs, row[nvars + 1:])]
            if any(work):
                raise AssertionError("collision not in row space")
            result["certificate"] = certificate(rows, sources, coeffs, target, modulus)
        result["necessary_condition_only"] = "No forced coordinate collision does not prove a fully distinct assignment exists."
    return result


def alphabet_bound(sequences: list[list[int]], modulus: int, lag: int, message_specific: bool) -> dict:
    neighbors = defaultdict(set)
    for mi, seq in enumerate(sequences):
        for i in range(lag + 1, len(seq)):  # skip marker as input/output
            key = (mi, seq[i - lag]) if message_specific else seq[i - lag]
            neighbors[key].add(seq[i])
    best = None
    for inv_a in range(1, modulus):
        worst = 0
        witness = None
        for key, values in neighbors.items():
            transformed = [(inv_a * v) % modulus for v in values]
            k = circular_cover(transformed, modulus)
            if k > worst:
                worst, witness = k, {"predecessor_state": key, "successor_values": sorted(values),
                                     "scaled_successors": sorted(transformed)}
        if best is None or worst < best["required_contiguous_alphabet_at_least"]:
            best = {"inverse_a": inv_a, "required_contiguous_alphabet_at_least": worst, "witness": witness}
    return {"modulus": modulus, "lag": lag, "message_specific_F": message_specific, **best}


def controls() -> dict:
    rng = random.Random(831001)
    table = list(range(83))
    rng.shuffle(table)
    plaintext = [rng.randrange(27) for _ in range(80)]
    sequences = {}
    windows = []
    for i, first in enumerate([3, 14, 67]):
        s = [first]
        for p in plaintext:
            s.append((p + table[s[-1]]) % 83)
        sequences[str(i)] = s
        windows.append({"message": str(i), "start": 1, "values": s[1:]})
    rows, sources = build_equations(sequences, windows, 1, False, 83)
    assert all(sum(v * table[j] for j, v in enumerate(row[:-1])) % 83 == row[-1] for row in rows)
    assert not algebra(rows, sources, False, 83)["inconsistent"]
    bound = alphabet_bound(list(sequences.values()), 83, 1, False)
    assert bound["required_contiguous_alphabet_at_least"] <= 27
    bad = [[0] * 83 + [1]]
    rejected = algebra(bad, [{"test": "0=1"}], False, 83)
    assert rejected["inconsistent"]
    # Mixed labels on an actual nonlinear numeric feedback table must pass.
    labels = list(range(83))
    rng.shuffle(labels)
    seqs = {n: [labels[v] for v in s] for n, s in sequences.items()}
    wins = [{**w, "values": seqs[w["message"]][1:]} for w in windows]
    rows, sources = build_equations(seqs, wins, 1, True, 83)
    mixed = algebra(rows, sources, True, 83)
    assert not mixed["inconsistent"] and not mixed["forced_coordinate_collisions"]
    # Separate field101 plant keeps every observed value below83 so it fits
    # the exact input domain of the Eye model; no rejection sampling is used.
    table101 = [rng.randrange(55) for _ in range(83)]
    seq101 = {}
    for i, first in enumerate([3, 14, 67]):
        s = [first]
        for p in plaintext:
            s.append((p + table101[s[-1]]) % 101)
        seq101[str(i)] = s
    win101 = [{**w, "values": seq101[w["message"]][1:]} for w in windows]
    rows, sources = build_equations(seq101, win101, 1, False, 101)
    assert not algebra(rows, sources, False, 101)["inconsistent"]
    mapped101 = {n: [labels[v] for v in s] for n, s in seq101.items()}
    wins101 = [{**w, "values": mapped101[w["message"]][1:]} for w in windows]
    rows, sources = build_equations(mapped101, wins101, 1, True, 101)
    check101 = algebra(rows, sources, True, 101)
    assert not check101["inconsistent"] and not check101["forced_coordinate_collisions"]
    bound101 = alphabet_bound(list(seq101.values()), 101, 1, False)
    assert bound101["required_contiguous_alphabet_at_least"] <= 27
    return {"arbitrary_nonlinear_table_passes": True, "mixed_label_control_passes": True,
            "contradiction_certificate_verified": True, "27_symbol_bound_control": bound["required_contiguous_alphabet_at_least"],
            "field101_raw_and_mixed_controls_pass": True,
            "field101_27_symbol_bound_control": bound101["required_contiguous_alphabet_at_least"]}


def main() -> None:
    seqs = {n: m["values"] for n, m in load().items()}
    families = {n: find_windows(seqs, pattern) for n, pattern in PATTERNS.items()}
    families["last_phase1_17"] = [{"message": n, "start": i, "values": seqs[n][i:i + 17]}
                                   for n, i in zip(["east4", "west4", "east5"], [48, 50, 49])]
    families["last_phase2_30"] = [{"message": n, "start": i, "values": seqs[n][i:i + 30]}
                                   for n, i in zip(["east4", "west4", "east5"], [68, 71, 69])]
    summaries = []
    boundary_sensitivity = []
    for modulus in [83, 101]:
        for lag in range(1, 5):
            for mixed in [False, True]:
                combined_rows, combined_sources = [], []
                for name, windows in families.items():
                    rows, sources = build_equations(seqs, windows, lag, mixed, modulus)
                    combined_rows.extend(rows)
                    combined_sources.extend(sources)
                    summaries.append({"family": name, "lag": lag, "mixed_ciphertext_coordinates": mixed,
                                      "modulus": modulus, "audit": algebra(rows, sources, mixed, modulus)})
                summaries.append({"family": "combined", "lag": lag, "mixed_ciphertext_coordinates": mixed,
                                  "modulus": modulus, "audit": algebra(combined_rows, combined_sources, mixed, modulus)})
                internal_rows, internal_sources = [], []
                for name, windows in families.items():
                    rows, sources = build_equations(seqs, windows, lag, mixed, modulus, omit_entry=True)
                    internal_rows.extend(rows)
                    internal_sources.extend(sources)
                    boundary_sensitivity.append({"family": name, "lag": lag, "mixed_ciphertext_coordinates": mixed,
                                                 "modulus": modulus, "omit_first_positions": lag,
                                                 "audit": algebra(rows, sources, mixed, modulus)})
                boundary_sensitivity.append({"family": "combined", "lag": lag, "mixed_ciphertext_coordinates": mixed,
                                             "modulus": modulus, "omit_first_positions": lag,
                                             "audit": algebra(internal_rows, internal_sources, mixed, modulus)})
    bounds = [alphabet_bound(list(seqs.values()), modulus, lag, specific)
              for modulus in [83, 101] for lag in range(1, 5) for specific in [False, True]]
    result = {"status": "BOUNDED NONLINEAR FEEDBACK TEST; not a plaintext",
              "models": {"raw": "c_i = a*p_i + F(c_(i-lag)) mod m; arbitrary common F; same plaintext across registered contexts",
                         "mixed": "x[c_i] = a*p_i + F(c_(i-lag)) mod m; arbitrary common F and pairwise-distinct x[0..82]",
                         "alphabet_bound": "raw numeric model; consecutive plaintext codes; arbitrary shared or message-specific F; no motif assumption"},
              "controls": controls(), "registered_contexts": families, "correspondence_audits": summaries,
              "entry_reset_sensitivity": boundary_sensitivity,
              "alphabet_bounds": bounds,
              "limits": ["Correspondence contradictions reject cipher AND identical-plaintext assumptions together.",
                         "Does not cover independent F per message in the correspondence algebra (bounds do).",
                         "Does not cover hidden position/deck state, multiple-predecessor table, homophony or arbitrary plaintext code spacing.",
                         "A passing necessary condition is not a recovered key or a solution."]}
    encoded = json.dumps(result, indent=2)
    # Keep dense integer certificate vectors on one line without changing the
    # parsed data. Expanding their many zero entries obscures the actual proof.
    encoded = re.sub(r"\[\s+(-?\d+(?:,\s+-?\d+)*)\s+\]",
                     lambda match: "[" + ", ".join(re.findall(r"-?\d+", match[1])) + "]",
                     encoded)
    (ROOT / "results/nonlinear_feedback.json").write_text(encoded + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"controls": result["controls"], "combined": [{k: r[k] for k in ["modulus", "lag", "mixed_ciphertext_coordinates"]} | {"inconsistent": r["audit"]["inconsistent"], "forced_collisions": len(r["audit"].get("forced_coordinate_collisions", []))} for r in summaries if r["family"] == "combined"],
                      "alphabet_bounds": [{k: r[k] for k in ["modulus", "lag", "message_specific_F", "required_contiguous_alphabet_at_least"]} for r in bounds]}, indent=2))


if __name__ == "__main__":
    main()

"""Exact reverse-body pair-feedback reductions, with explicit capacity limits.

No equal-plaintext motif assumption is used. The last two visible body values
are observed boundary seeds; all other body values are constrained outputs.
Z3 is optional and is loaded only from a caller-specified isolated directory.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import permutations
import hashlib
import json
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def rotate(mask: int, shift: int, modulus: int) -> int:
    shift %= modulus
    full = (1 << modulus) - 1
    return ((mask << shift) | (mask >> (modulus - shift))) & full


def members(mask: int):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def center_mask(values, scale: int, width: int, modulus: int) -> int:
    result = (1 << modulus) - 1
    base = (1 << width) - 1
    for value in values:
        result &= rotate(base, scale * value - width + 1, modulus)
    return result


def observations(seqs: dict[str, list[int]], maps=None) -> dict:
    result = defaultdict(lambda: defaultdict(list))
    for name, seq in seqs.items():
        symbol_map = maps[name] if maps is not None else list(range(83))
        for i in range(1, len(seq) - 2):
            state = (symbol_map[seq[i + 1]], symbol_map[seq[i + 2]])
            result[state][name].append((seq[i], i))
    return dict(result)


def finite_additive(obs: dict, modulus: int, width: int, scale: int,
                    node_limit: int = 100000) -> dict:
    """Exact finite message-shift CSP; arbitrary shared pair table eliminated."""
    names = sorted({n for groups in obs.values() for n in groups})
    full = (1 << modulus) - 1
    centers, sources = {}, defaultdict(list)
    relations = {}
    for state, groups in obs.items():
        masks = {n: center_mask([v for v, _ in items], scale, width, modulus)
                 for n, items in groups.items()}
        centers[state] = masks
        if any(not value for value in masks.values()):
            n = next(n for n, value in masks.items() if not value)
            return {"status": "unsat", "local_successor_contradiction": {
                "state": list(state), "message": n, "outputs": groups[n]}, "nodes": 0}
        group_names = sorted(groups)
        for ai, a in enumerate(group_names):
            for b in group_names[ai + 1:]:
                allowed = 0
                for left in members(masks[a]):
                    allowed |= rotate(masks[b], -left, modulus)
                key = (a, b)
                relations[key] = relations.get(key, full) & allowed
                sources[key].append((state, allowed))
    empty = next((key for key, mask in relations.items() if not mask), None)
    if empty is not None:
        core = list(sources[empty])
        for index in range(len(core) - 1, -1, -1):
            other = full
            for j, (_, mask) in enumerate(core):
                if j != index:
                    other &= mask
            if not other:
                core.pop(index)
        return {"status": "unsat", "empty_message_key_difference": list(empty),
                "difference_certificate": [{"state": list(state),
                    "allowed_scaled_key_differences": list(members(mask)),
                    "outputs": {n: obs[state][n] for n in empty}}
                    for state, mask in core], "nodes": 0}
    directed = {}
    neighbors = defaultdict(set)
    for (a, b), mask in relations.items():
        directed[a, b] = mask
        directed[b, a] = sum(1 << (-v % modulus) for v in members(mask))
        neighbors[a].add(b)
        neighbors[b].add(a)
    domains = {n: full for n in names}
    # Each disconnected graph component has its own additive table gauge.
    unseen = set(names)
    while unseen:
        first = min(unseen)
        domains[first] = 1
        todo, component = [first], set()
        while todo:
            n = todo.pop()
            if n in component:
                continue
            component.add(n)
            todo.extend(neighbors[n] - component)
        unseen -= component
    nodes = 0
    limited = False

    def propagate(domain):
        changed = True
        while changed:
            changed = False
            for (a, b), allowed in directed.items():
                new = sum(1 << value for value in members(domain[a])
                          if rotate(allowed, value, modulus) & domain[b])
                if not new:
                    return False
                if new != domain[a]:
                    changed = True
                    domain[a] = new
        return True

    def search(domain):
        nonlocal nodes, limited
        nodes += 1
        if nodes > node_limit:
            limited = True
            return None
        if not propagate(domain):
            return None
        choices = [n for n in names if domain[n].bit_count() > 1]
        if not choices:
            assignment = {n: next(members(domain[n])) for n in names}
            table = {}
            for state, masks in centers.items():
                feasible = full
                for n, mask in masks.items():
                    feasible &= rotate(mask, -assignment[n], modulus)
                if not feasible:
                    return None
                table[state] = next(members(feasible))
            return assignment, table
        n = min(choices, key=lambda name: (domain[name].bit_count(), -len(neighbors[name]), name))
        for value in members(domain[n]):
            child = dict(domain)
            child[n] = 1 << value
            answer = search(child)
            if answer is not None:
                return answer
            if limited:
                return None
        return None

    answer = search(domains)
    if answer is None:
        return {"status": "unknown_node_limit" if limited else "unsat", "nodes": nodes,
                "message_relation_count": len(relations)}
    shifts, table = answer
    ranks = {}
    for state, groups in obs.items():
        for n, values in groups.items():
            for c, pos in values:
                p = (scale * c - shifts[n] - table[state]) % modulus
                assert p < width
                ranks[n, pos] = p
    return {"status": "sat", "nodes": nodes, "scaled_message_shifts": shifts,
            "observed_shared_table_entries": len(table),
            "rank_support": sorted(set(ranks.values())),
            "rank_zero_count": sum(p == 0 for p in ranks.values()),
            "replayed_output_count": len(ranks),
            "message_relation_count": len(relations),
            "table": [{"state": list(q), "scaled_F": value} for q, value in sorted(table.items())],
            "rank_outputs_original_order": {n: [ranks[n, i] for i in sorted(pos for name, pos in ranks if name == n)]
                                             for n in names}}


def additive_family(obs, modulus, width, include_witness=True):
    trials = []
    for scale in range(1, modulus):
        row = finite_additive(obs, modulus, width, scale)
        trials.append({"inverse_scale": scale, **row})
        if row["status"] == "sat":
            return {"modulus": modulus, "alphabet_width": width, "status": "sat",
                    "scale_trials": len(trials), "winning_inverse_scale": scale,
                    "witness": row if include_witness else {k: v for k, v in row.items()
                                                          if k not in ("table", "rank_outputs_original_order")}}
    return {"modulus": modulus, "alphabet_width": width,
            "status": "unknown" if any(r["status"].startswith("unknown") for r in trials) else "unsat",
            "scale_trials": trials}


def finite_affine(obs, modulus, width, node_limit=100000):
    """Finite affine-key CSP, eliminating F and retaining only message keys.

    Every binary constraint retains exact possible b_b-b_a for each pair of
    inverse scales. Search checks full common-center intersections at its leaves.
    """
    names = sorted({n for g in obs.values() for n in g})
    full = (1 << modulus) - 1
    centers = {q: {n: {s: center_mask([c for c, _ in items], s, width, modulus)
                       for s in range(1, modulus)} for n, items in g.items()}
               for q, g in obs.items()}
    scales = {n: [s for s in range(1, modulus)
                   if all(c[n][s] for c in centers.values() if n in c)] for n in names}
    if any(not s for s in scales.values()):
        return {"status": "unsat", "local_message_scale_contradiction": True}
    pair_states = defaultdict(list)
    for q, groups in obs.items():
        group_names = sorted(groups)
        for i, a in enumerate(group_names):
            for b in group_names[i + 1:]:
                pair_states[a, b].append(q)
    relations = {}
    neighbors = defaultdict(set)
    for (a, b), states in pair_states.items():
        matrix = {}
        for sa in scales[a]:
            for sb in scales[b]:
                allowed = full
                for q in states:
                    ma, mb = centers[q][a][sa], centers[q][b][sb]
                    possible = 0
                    for left in members(ma):
                        possible |= rotate(mb, -left, modulus)
                    allowed &= possible
                    if not allowed:
                        break
                matrix[sa, sb] = allowed
        relations[a, b] = matrix
        relations[b, a] = {(sb, sa): sum(1 << (-v % modulus) for v in members(mask))
                            for (sa, sb), mask in matrix.items()}
        neighbors[a].add(b)
        neighbors[b].add(a)
    domains = {n: {s: full for s in scales[n]} for n in names}
    # Anchor b, rather than s, once per connected component (additive gauge).
    unseen = set(names)
    while unseen:
        anchor = min(unseen, key=lambda n: (len(scales[n]), -len(neighbors[n]), n))
        domains[anchor] = {s: 1 for s in scales[anchor]}
        todo, component = [anchor], set()
        while todo:
            n = todo.pop()
            if n not in component:
                component.add(n)
                todo.extend(neighbors[n] - component)
        unseen -= component
    nodes, limited = 0, False

    def search(domain, assignment):
        nonlocal nodes, limited
        nodes += 1
        if nodes > node_limit:
            limited = True
            return None
        if len(assignment) == len(names):
            table = {}
            for q, group in centers.items():
                mask = full
                for n, by_scale in group.items():
                    s, b = assignment[n]
                    mask &= rotate(by_scale[s], -b, modulus)
                if not mask:
                    return None
                table[q] = next(members(mask))
            return dict(assignment), table
        n = min((n for n in names if n not in assignment),
                key=lambda n: (sum(m.bit_count() for m in domain[n].values()),
                               -len(neighbors[n]), n))
        for s, mask in domain[n].items():
            for b in members(mask):
                child = {m: dict(d) for m, d in domain.items()}
                possible = True
                for other in neighbors[n] - assignment.keys():
                    relation = relations[n, other]
                    child[other] = {t: dm & rotate(relation[s, t], b, modulus)
                                    for t, dm in child[other].items()}
                    child[other] = {t: dm for t, dm in child[other].items() if dm}
                    if not child[other]:
                        possible = False
                        break
                if not possible:
                    continue
                assignment[n] = (s, b)
                answer = search(child, assignment)
                assignment.pop(n)
                if answer is not None:
                    return answer
                if limited:
                    return None
        return None

    answer = search(domains, {})
    result = {"modulus": modulus, "alphabet_width": width, "nodes": nodes,
              "local_allowed_scale_counts": {n: len(s) for n, s in scales.items()},
              "message_relation_count": len(pair_states), "node_limit": node_limit}
    if answer is None:
        return {**result, "status": "unknown_node_limit" if limited else "unsat"}
    keys, table = answer
    ranks = {}
    for q, groups in obs.items():
        for n, items in groups.items():
            s, b = keys[n]
            for c, pos in items:
                p = (s * c - b - table[q]) % modulus
                assert p < width
                assert pow(s, -1, modulus) * (p + b + table[q]) % modulus == c
                ranks[n, pos] = p
    return {**result, "status": "sat", "message_keys": keys,
            "replayed_output_count": len(ranks), "rank_support": sorted(set(ranks.values())),
            "table": [{"state": list(q), "normalized_F": v} for q, v in sorted(table.items())],
            "rank_outputs_original_order": {n: [ranks[n, i] for i in sorted(pos for m, pos in ranks if m == n)]
                                             for n in names}}


def header_maps(headers: dict) -> dict:
    perms = list(permutations(range(6)))
    rank = {p: i for i, p in enumerate(perms)}

    def compose(a, b):
        return tuple(a[b[i]] for i in range(6))

    result = {}
    for action in ("left", "right", "conjugate"):
        for invert in (False, True):
            maps = {}
            for n in NAMES:
                h = tuple(headers[n]["permutation"])
                hi = tuple(h.index(i) for i in range(6))
                if invert:
                    h, hi = hi, h
                outputs = []
                for p in perms[:83]:
                    image = compose(h, p) if action == "left" else compose(p, h)
                    if action == "conjugate":
                        image = compose(compose(h, p), hi)
                    outputs.append(rank[image])
                assert len(set(outputs)) == 83
                maps[n] = outputs
            result[action + ("_inverse" if invert else "")] = maps
    return result


def table_interval_bound(obs, modulus):
    best = None
    for scale in range(1, modulus):
        worst = 1
        for groups in obs.values():
            vals = sorted({scale * c % modulus for items in groups.values() for c, _ in items})
            width = min(max((v - left) % modulus for v in vals) + 1 for left in vals)
            worst = max(worst, width)
        if best is None or worst < best["minimum_alphabet_width"]:
            best = {"minimum_alphabet_width": worst, "inverse_scale": scale}
    return {"modulus": modulus, "observed_states": len(obs),
            "states_with_multiple_observation_groups": sum(len(g) > 1 for g in obs.values()), **best}


def z3_solve(seqs, obs, modulus, width, model, affine_keys, timeout_ms, fixed_keys=None):
    import z3
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    names = sorted(seqs)
    slopes = {n: z3.Int(f"s_{n}") for n in names} if affine_keys else {n: z3.Int("s_common") for n in names}
    shifts = {n: z3.Int(f"b_{n}") for n in names}
    for slope in set(slopes.values()):
        solver.add(slope >= 1, slope < modulus)
    for b in shifts.values():
        solver.add(b >= 0, b < modulus)
    solver.add(shifts[names[0]] == 0)
    if fixed_keys is not None:
        for n in names:
            solver.add(slopes[n] == fixed_keys[n][0], shifts[n] == fixed_keys[n][1])
    active = {}
    if model == "pair":
        # Singleton occurrences can always be completed; retain them in replay.
        active = {q: z3.Int(f"F_{q[0]}_{q[1]}") for q, groups in obs.items()
                  if sum(len(set(c for c, _ in items)) for items in groups.values()) > 1}
        for value in active.values():
            solver.add(value >= 0, value < modulus)
        state_value = lambda q: active.get(q)
    elif model == "separable":
        u = [z3.Int(f"U_{i}") for i in range(83)]
        v = [z3.Int(f"V_{i}") for i in range(83)]
        for value in u + v:
            solver.add(value >= 0, value < modulus)
        solver.add(u[0] == 0)
        state_value = lambda q: u[q[0]] + v[q[1]]
    elif model == "bilinear":
        coeffs = [z3.Int(f"k_{i}") for i in range(4)]
        for value in coeffs:
            solver.add(value >= 0, value < modulus)
        state_value = lambda q: coeffs[0] + coeffs[1] * q[0] + coeffs[2] * q[1] + coeffs[3] * q[0] * q[1]
    else:
        raise ValueError(model)
    constrained = 0
    for q, groups in obs.items():
        f = state_value(q)
        if f is None:
            continue
        for n, items in groups.items():
            for c in sorted(set(c for c, _ in items)):
                solver.add((slopes[n] * c - shifts[n] - f) % modulus < width)
                constrained += 1
    begin = time.monotonic()
    status = solver.check()
    result = {"modulus": modulus, "alphabet_width": width, "table_model": model,
              "message_affine_scales": affine_keys, "status": str(status),
              "elapsed_seconds": round(time.monotonic() - begin, 3),
              "constraint_count": constrained, "timeout_ms": timeout_ms}
    if status == z3.unknown:
        result["reason_unknown"] = solver.reason_unknown()
        return result
    if status != z3.sat:
        return result
    assignment = solver.model()
    number = lambda x: assignment.eval(x, model_completion=True).as_long() % modulus
    scale_values = {n: number(slopes[n]) for n in names}
    shift_values = {n: number(shifts[n]) for n in names}
    table, ranks = {}, {}
    for q, groups in obs.items():
        expression = state_value(q)
        if expression is None:
            n = next(iter(groups))
            expression = (scale_values[n] * groups[n][0][0] - shift_values[n]) % modulus
        f = number(expression) if not isinstance(expression, int) else expression
        table[q] = f
        for n, items in groups.items():
            for c, pos in items:
                p = (scale_values[n] * c - shift_values[n] - f) % modulus
                assert p < width
                # Independent encryption replay uses ordinary Python integers.
                assert (pow(scale_values[n], -1, modulus) * (p + shift_values[n] + f)) % modulus == c
                ranks[n, pos] = p
    result.update({"inverse_scales": scale_values, "scaled_shifts": shift_values,
                   "replayed_output_count": len(ranks), "rank_support": sorted(set(ranks.values())),
                   "rank_zero_count": sum(v == 0 for v in ranks.values()),
                   "observed_table_entries": len(table),
                   "table": [{"state": list(q), "normalized_F": v} for q, v in sorted(table.items())],
                   "rank_outputs_original_order": {n: [ranks[n, i] for i in range(1, len(seqs[n]) - 2)]
                                                    for n in names}})
    if model == "separable":
        result["U"] = [number(x) for x in u]
        result["V"] = [number(x) for x in v]
    elif model == "bilinear":
        result["coefficients"] = [number(x) for x in coeffs]
    return result


def planted(modulus, rng):
    scale = 7 if modulus == 83 else 1
    a = pow(scale, -1, modulus)
    table, seqs, plaintext = {}, {}, {}
    for mi, name in enumerate(NAMES):
        b = 2 * mi
        # The marker is independent. Reverse-body boundary seeds are known.
        reverse = [rng.randrange(83), rng.randrange(83)]
        plain = []
        for _ in range(70):
            q = (reverse[-1], reverse[-2])
            if q not in table:
                table[q] = rng.randrange(modulus if modulus == 83 else 40)
            p = rng.randrange(27)
            c = (a * p + table[q] + b) % modulus
            assert c < 83
            reverse.append(c)
            plain.append(p)
        seqs[name] = [rng.randrange(83)] + list(reversed(reverse))
        plaintext[name] = list(reversed(plain))
    return seqs, plaintext


def tiny_exhaustive_controls():
    """Cross-check eliminated CSPs against explicit key/F enumeration."""
    rng = random.Random(1707227655636660075)
    checked = 0
    for modulus in (5, 7):
        for width in (2, 3):
            for _ in range(12):
                obs = {(q, q + 1): {n: [(rng.randrange(modulus), i)
                                         for i in range(rng.randrange(1, 3))]
                                    for n in ("a", "b")}
                       for q in range(3)}
                def explicit(sa, sb, b):
                    return all(any(all((sa * c - f) % modulus < width
                                       for c, _ in group["a"])
                                   and all((sb * c - b - f) % modulus < width
                                           for c, _ in group["b"])
                                   for f in range(modulus)) for group in obs.values())
                scalar = any(explicit(s, s, b)
                             for s in range(1, modulus) for b in range(modulus))
                affine = any(explicit(sa, sb, b) for sa in range(1, modulus)
                             for sb in range(1, modulus) for b in range(modulus))
                actual_scalar = any(finite_additive(obs, modulus, width, s)["status"] == "sat"
                                    for s in range(1, modulus))
                actual_affine = finite_affine(obs, modulus, width)["status"] == "sat"
                assert (scalar, affine) == (actual_scalar, actual_affine)
                checked += 1
    return checked


def controls(z3_available, timeout_ms):
    rng = random.Random(20261001)
    output = {"tiny_explicit_enumeration_scalar_and_affine_cases": tiny_exhaustive_controls()}
    for modulus in (83, 101):
        seqs, _ = planted(modulus, rng)
        obs = observations(seqs)
        row = finite_additive(obs, modulus, 27, 7 if modulus == 83 else 1)
        assert row["status"] == "sat" and row["replayed_output_count"] == 630
        output[f"nonlinear_shared_pair_plus_scalar_{modulus}"] = True
        row = finite_affine(obs, modulus, 27)
        assert row["status"] == "sat" and row["replayed_output_count"] == 630
        output[f"nonlinear_shared_pair_plus_affine_{modulus}"] = True
        if z3_available:
            s = 7 if modulus == 83 else 1
            keys = {name: (s, s * 2 * mi % modulus) for mi, name in enumerate(NAMES)}
            solved = z3_solve(seqs, obs, modulus, 27, "pair", True, timeout_ms, keys)
            assert solved["status"] == "sat" and solved["replayed_output_count"] == 630
            output[f"affine_pair_solver_plant_{modulus}"] = True
    for modulus in (83, 101):
        bad = {(1, 2): {"a": [(0, 0), (26, 1)], "b": [(1, 0), (27, 1)]},
               (3, 4): {"a": [(0, 2), (26, 3)], "b": [(2, 2), (28, 3)]}}
        row = finite_additive(bad, modulus, 27, 1)
        assert row["status"] == "unsat" and len(row["difference_certificate"]) == 2
        assert [r["allowed_scaled_key_differences"] for r in row["difference_certificate"]] == [[1], [2]]
        output[f"contradictory_scalar_key_certificate_{modulus}"] = True
    return output


def validate_saved_witnesses(seqs, result):
    checked = 0
    witnesses = []
    for row in result["additive_key_tests"]:
        if row["status"] == "sat":
            s, witness = row["winning_inverse_scale"], row["witness"]
            keys = {n: (s, witness["scaled_message_shifts"][n]) for n in NAMES}
            witnesses.append((row["modulus"], keys, witness))
    for row in result["affine_key_tests"]:
        if row["status"] == "sat":
            witnesses.append((row["modulus"], row["message_keys"], row))
    for modulus, keys, witness in witnesses:
        table = {tuple(t["state"]): t.get("scaled_F", t.get("normalized_F"))
                 for t in witness["table"]}
        for n, seq in seqs.items():
            s, b = keys[n]
            for i, p in enumerate(witness["rank_outputs_original_order"][n], 1):
                encrypted = pow(s, -1, modulus) * (p + b + table[seq[i + 1], seq[i + 2]]) % modulus
                assert encrypted == seq[i]
                checked += 1
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deps", type=Path)
    parser.add_argument("--timeout-ms", type=int, default=5000)
    parser.add_argument("--output", type=Path, default=ROOT / "results/reverse_pair_probe.json")
    parser.add_argument("--solver-output", type=Path, default=ROOT / "results/reverse_pair_solver.json")
    args = parser.parse_args()
    z3_available = False
    if args.deps:
        sys.path.insert(0, str(args.deps.resolve()))
        import z3
        z3_available = hasattr(z3, "Solver")
        if not z3_available:
            raise RuntimeError("Z3 directory is unreadable; use authorized native execution context")
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    corpus = json.loads(raw)["messages"]
    seqs = {n: corpus[n]["values"] for n in NAMES}
    obs = observations(seqs)
    result = {"status": "BOUNDED REVERSE PAIR FEEDBACK; no decoder or plaintext claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "controls": controls(False, args.timeout_ms),
              "models": {"additive": "p_i = s*c_i - b_m - F(c_(i+1),c_(i+2)) mod M; shared inverse scale s",
                         "affine": "p_i = s_m*c_i - b_m - F(c_(i+1),c_(i+2)) mod M; independent nonzero message inverse scales",
                         "separable": "F(u,v)=U(u)+V(v); two shared 83-entry tables",
                         "bilinear": "F(u,v)=k0+k1*u+k2*v+k3*u*v; four shared coefficients"},
              "output_count": sum(len(s) - 3 for s in seqs.values()),
              "observed_pair_states": len(obs),
              "singleton_pair_states": sum(sum(len(set(c for c, _ in rows)) for rows in groups.values()) == 1
                                            for groups in obs.values()),
              "additive_key_tests": [], "affine_key_tests": [], "exact_thresholds": [],
              "header_action_bounds": [],
              "limits": ["No motif/equal-plaintext correspondence assumption is used.",
                         "The marker is excluded, and each reverse body's first two visible symbols are boundary seeds.",
                         "A table completion with an arbitrary small rank stream is a capacity witness, not decipherment.",
                         "Alphabet-width bounds concern contiguous ranks 0..K-1, not arbitrary small symbol subsets.",
                         "Unknown/timeout is never a negative result.",
                         "No arbitrary message affine key is attributed to a developer or header.",
                         "The normalized affine model couples plaintext and feedback output scale; independent feedback scales remain untested.",
                         "Header actions change only feedback input labels, not ciphertext output labels; these six group actions are conditional choices."]}
    for modulus in (83, 101):
        additive_by_width = {}
        for width in range(27, 43):
            row = additive_family(obs, modulus, width)
            additive_by_width[width] = row
            print(json.dumps({"finite_additive": {k: v for k, v in row.items() if k not in ("scale_trials", "witness")}}), flush=True)
            if row["status"] == "sat":
                exact = width > 27 and all(r["status"] == "unsat"
                                           for k, r in additive_by_width.items() if k < width)
                result["exact_thresholds"].append({"model": "shared_pair_plus_message_shift",
                    "modulus": modulus,
                    "minimum_alphabet_width" if exact else "alphabet_width_upper_bound": width,
                    "previous_width_exhaustively_unsat": width - 1 if exact else None})
                break
        result["additive_key_tests"].extend(additive_by_width.values())
        affine_by_width = []
        for width in range(27, 43):
            row = finite_affine(obs, modulus, width)
            affine_by_width.append(row)
            result["affine_key_tests"].append(row)
            print(json.dumps({"finite_affine": {k: v for k, v in row.items()
                                               if k not in ("table", "rank_outputs_original_order")}}), flush=True)
            args.output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")
            if row["status"] == "sat":
                exact = width > 27 and all(r["status"] == "unsat" for r in affine_by_width[:-1])
                result["exact_thresholds"].append({"model": "shared_pair_plus_message_affine_keys",
                    "modulus": modulus,
                    "minimum_alphabet_width" if exact else "alphabet_width_upper_bound": width,
                    "previous_width_exhaustively_unsat": width - 1 if exact else None})
                break
    headers = json.loads((ROOT / "results/headers.json").read_text("utf-8"))["headers"]
    for action, maps in header_maps(headers).items():
        mapped_obs = observations(seqs, maps)
        for modulus in (83, 101):
            row = {"conditional_header_action": action, "state_domain": "lexicographic S6 ranks; subset of 0..119",
                   **table_interval_bound(mapped_obs, modulus)}
            result["header_action_bounds"].append(row)
    if z3_available:
        optional = {"status": "OPTIONAL SMT RESEARCH; timeouts give no exclusion",
                    "corpus_sha256": result["corpus_sha256"],
                    "z3_version": z3.get_version_string(),
                    "controls": controls(True, args.timeout_ms), "trials": []}
        for modulus in (83, 101):
            for model in ("pair", "separable", "bilinear"):
                for affine in (False, True):
                    for width in (27, 29, 32, 42):
                        row = z3_solve(seqs, obs, modulus, width, model, affine, args.timeout_ms)
                        optional["trials"].append(row)
                        print(json.dumps({"z3": {k: v for k, v in row.items()
                            if k not in ("table", "rank_outputs_original_order", "U", "V", "coefficients")}}), flush=True)
                        args.solver_output.write_text(json.dumps(optional, indent=2) + "\n", "utf-8", newline="\n")
    result["controls"]["saved_witness_independent_reencryption_outputs"] = validate_saved_witnesses(seqs, result)
    result["derived_exclusions"] = [{"modulus": row["modulus"],
         "model": "shared_separable_or_bilinear_F_plus_normalized_message_affine_keys",
         "contiguous_rank_widths_excluded_through": row["minimum_alphabet_width"] - 1,
         "reason": "Every separable or bilinear F is contained in the arbitrary shared pair-table model."}
        for row in result["exact_thresholds"]
        if row["model"] == "shared_pair_plus_message_affine_keys" and "minimum_alphabet_width" in row]
    args.output.write_text(json.dumps(result, indent=2) + "\n", "utf-8", newline="\n")


if __name__ == "__main__":
    main()

"""Sound finite relaxation of period4 adjacent-plaintext sum plus collision fix.

Forward bodies, numeric F83 coordinates. Correction epsilon can be1 only when
the output equals previous output+1. Prefix e=-sum((-1)^j*epsilon_j) ranges
[-even opportunities,+odd opportunities], excluding epsilon0 absorbed by a
free message shift. Arbitrary common positional keys strengthen the superset.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import product
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
MODULUS = 83


def rotate(mask, shift, modulus):
    shift %= modulus
    return ((mask << shift) | (mask >> (modulus - shift))) & ((1 << modulus) - 1)


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def prefix_rows(seq, modulus):
    integral, odd, even = 0, 0, 0
    rows, opportunities = [], []
    for i, c in enumerate(seq):
        sign = 1 if i % 2 == 0 else -1
        integral = (integral + sign * c) % modulus
        if i and c == (seq[i - 1] + 1) % modulus:
            if i % 2:
                odd += 1
            else:
                even += 1
            opportunities.append(i)
        rows.append({"body_position": i, "integral": integral, "sign": sign,
                     "e_min": -even, "e_max": odd})
    return rows, opportunities


def allowed_center(row, scale, width, modulus):
    # s*(r+e)-sign*p, for all rank codes and the independently relaxed prefix e.
    if row["sign"] == 1:
        base = rotate((1 << width) - 1, scale * row["integral"] - width + 1, modulus)
    else:
        base = rotate((1 << width) - 1, scale * row["integral"], modulus)
    result = 0
    for e in range(row["e_min"], row["e_max"] + 1):
        result |= rotate(base, scale * e, modulus)
    return result


def finite_shifts(rows_by_name, scale, width, modulus, node_limit=100000):
    names = sorted(rows_by_name)
    full = (1 << modulus) - 1
    centers, relations, evidence = {}, {}, defaultdict(list)
    for i in range(max(map(len, rows_by_name.values()))):
        group = {n: allowed_center(rows[i], scale, width, modulus)
                 for n, rows in rows_by_name.items() if i < len(rows)}
        centers[i] = group
        for ai, a in enumerate(sorted(group)):
            for b in sorted(group)[ai + 1:]:
                difference = 0
                for ca in members(group[a]):
                    difference |= rotate(group[b], -ca, modulus)
                key = (a, b)
                relations[key] = relations.get(key, full) & difference
                evidence[key].append((i, difference))
    bad = next((key for key, mask in relations.items() if not mask), None)
    if bad is not None:
        core = list(evidence[bad])
        for index in range(len(core) - 1, -1, -1):
            test = full
            for j, (_, mask) in enumerate(core):
                if index != j:
                    test &= mask
            if not test:
                core.pop(index)
        return {"status": "unsat", "nodes": 0, "messages": list(bad),
                "empty_shift_difference_certificate": [{"body_position": i,
                    "allowed_shift_differences": list(members(mask)),
                    "prefix_data": {n: rows_by_name[n][i] for n in bad}}
                    for i, mask in core]}
    directed, neighbors = {}, defaultdict(set)
    for (a, b), mask in relations.items():
        directed[a, b] = mask
        directed[b, a] = sum(1 << (-d % modulus) for d in members(mask))
        neighbors[a].add(b)
        neighbors[b].add(a)
    domains = {n: full for n in names}
    unseen = set(names)
    while unseen:
        anchor = min(unseen)
        domains[anchor] = 1
        todo, component = [anchor], set()
        while todo:
            n = todo.pop()
            if n not in component:
                component.add(n)
                todo.extend(neighbors[n] - component)
        unseen -= component
    nodes, limited = 0, False
    def search(domain):
        nonlocal nodes, limited
        nodes += 1
        if nodes > node_limit:
            limited = True
            return None
        changed = True
        while changed:
            changed = False
            for (a, b), possible in directed.items():
                kept = sum(1 << x for x in members(domain[a])
                           if rotate(possible, x, modulus) & domain[b])
                if not kept:
                    return None
                if kept != domain[a]:
                    changed, domain[a] = True, kept
            fixed = {n: next(members(mask)) for n, mask in domain.items() if mask.bit_count() == 1}
            if len(fixed) >= 2:
                # Intersections from assigned keys are stronger than binary
                # consistency when several messages share a position. Apply
                # those exact necessary supports before reaching a leaf.
                for group in centers.values():
                    anchored = [(n, mask) for n, mask in group.items() if n in fixed]
                    if len(anchored) < 2:
                        continue
                    common = full
                    for n, mask in anchored:
                        common &= rotate(mask, -fixed[n], modulus)
                    if not common:
                        return None
                    for n, mask in group.items():
                        if n in fixed:
                            continue
                        kept = sum(1 << x for x in members(domain[n])
                                   if rotate(mask, -x, modulus) & common)
                        if not kept:
                            return None
                        if kept != domain[n]:
                            changed, domain[n] = True, kept
        undecided = [n for n in names if domain[n].bit_count() > 1]
        if not undecided:
            shifts = {n: next(members(domain[n])) for n in names}
            table = {}
            for i, group in centers.items():
                feasible = full
                for n, mask in group.items():
                    feasible &= rotate(mask, -shifts[n], modulus)
                if not feasible:
                    return None
                table[i] = next(members(feasible))
            return shifts, table
        n = min(undecided, key=lambda n: (domain[n].bit_count(), -len(neighbors[n]), n))
        for x in members(domain[n]):
            child = dict(domain)
            child[n] = 1 << x
            result = search(child)
            if result is not None:
                return result
            if limited:
                return None
        return None
    answer = search(domains)
    if answer is None:
        return {"status": "unknown_node_limit" if limited else "unsat", "nodes": nodes,
                "node_limit": node_limit}
    shifts, table = answer
    witness = {}
    for n, rows in rows_by_name.items():
        decoded = []
        for i, row in enumerate(rows):
            center = (shifts[n] + table[i]) % modulus
            found = None
            for e in range(row["e_min"], row["e_max"] + 1):
                p = row["sign"] * (scale * (row["integral"] + e) - center) % modulus
                if p < width:
                    found = [p, e]
                    break
            assert found is not None
            decoded.append(found)
        witness[n] = decoded
    return {"status": "sat_relaxation_only", "nodes": nodes,
            "message_center_shifts": shifts, "common_position_centers": table,
            "rank_and_independently_relaxed_prefix_e": witness,
            "witness_output_count": sum(map(len, rows_by_name.values()))}


def family(rows_by_name, width, modulus, node_limit):
    trials = []
    for scale in range(1, modulus):
        row = finite_shifts(rows_by_name, scale, width, modulus, node_limit)
        trials.append({"inverse_scale": scale, **row})
        if row["status"] == "sat_relaxation_only":
            return {"alphabet_width": width, "status": "sat_relaxation_only", "trials": trials,
                    "winning_inverse_scale": scale}
    return {"alphabet_width": width,
            "status": "unknown" if any(t["status"].startswith("unknown") for t in trials) else "unsat",
            "trials": trials}


def encode(plain, scale, key4, initial_plain, initial_cipher, modulus):
    prev_plain, prev_cipher = initial_plain, initial_cipher
    cipher, epsilon = [], []
    for i, p in enumerate(plain):
        raw = (scale * (p + prev_plain) + key4[i % 4]) % modulus
        correction = int(raw == prev_cipher)
        c = (raw + correction) % modulus
        assert c != prev_cipher
        cipher.append(c)
        epsilon.append(correction)
        prev_plain, prev_cipher = p, c
    return cipher, epsilon


def verify_certificate(trial, rows_by_name, width, modulus):
    names = trial["messages"]
    available = set(range(modulus))
    for item in trial["empty_shift_difference_certificate"]:
        i = item["body_position"]
        direct = []
        for n in names:
            row = rows_by_name[n][i]
            assert row == item["prefix_data"][n]
            direct.append({(trial["inverse_scale"] * (row["integral"] + e) - row["sign"] * p) % modulus
                           for e in range(row["e_min"], row["e_max"] + 1) for p in range(width)})
        differences = {(b - a) % modulus for a in direct[0] for b in direct[1]}
        assert differences == set(item["allowed_shift_differences"])
        available &= differences
    assert not available


def controls(lengths, node_limit):
    rng = random.Random(8304001)
    records = []
    for a in (1, 2, 12, 82):
        key = [rng.randrange(83) for _ in range(4)]
        rows_by_name, actual = {}, {}
        corrections = 0
        for index, n in enumerate(NAMES):
            plain = [rng.randrange(27) for _ in range(lengths[n])]
            previous_plain = rng.randrange(27)
            previous_cipher = (a * (plain[0] + previous_plain) + key[0]) % 83 if index % 3 == 0 else rng.randrange(83)
            cipher, eps = encode(plain, a, key, previous_plain, previous_cipher, 83)
            rows, opportunities = prefix_rows(cipher, 83)
            rows_by_name[n] = rows
            s = pow(a, -1, 83)
            shift = (previous_plain + s * eps[0]) % 83
            position_center, e = 0, 0
            for i, row in enumerate(rows):
                position_center = (position_center + row["sign"] * s * key[i % 4]) % 83
                if i:
                    e -= row["sign"] * eps[i]
                assert row["e_min"] <= e <= row["e_max"]
                assert (s * (row["integral"] + e) - row["sign"] * plain[i]) % 83 == (shift + position_center) % 83
                assert allowed_center(row, s, 27, 83) >> ((shift + position_center) % 83) & 1
            corrections += sum(eps)
            actual[n] = {"initial_plain": previous_plain, "epsilon0": eps[0], "correction_count": sum(eps)}
        row = finite_shifts(rows_by_name, pow(a, -1, 83), 27, 83, node_limit)
        if row["status"] != "sat_relaxation_only":
            raise AssertionError(f"planted a={a}: {row['status']},nodes={row['nodes']}")
        records.append({"plaintext_scale": a, "inverse_scale": pow(a, -1, 83), "period4_key": key,
                        "actual_output_count": sum(lengths.values()), "actual_collision_count": corrections,
                        "known_true_prefix_centers_checked": True, "finite_relaxation_status": row["status"],
                        "finite_nodes": row["nodes"], "initial_controls": actual})
    explicit_paths, center_checks = 0, 0
    for modulus in (5, 7):
        for _ in range(24):
            cipher = [rng.randrange(modulus)]
            for _ in range(6):
                cipher.append(rng.choice([c for c in range(modulus) if c != cipher[-1]]))
            rows, opportunities = prefix_rows(cipher, modulus)
            prefix_values = [set() for _ in cipher]
            for choices in product((0, 1), repeat=len(opportunities)):
                selected = dict(zip(opportunities, choices))
                e = 0
                for i, row in enumerate(rows):
                    if i:
                        e -= row["sign"] * selected.get(i, 0)
                    prefix_values[i].add(e)
                explicit_paths += 1
            for i, row in enumerate(rows):
                assert prefix_values[i] == set(range(row["e_min"], row["e_max"] + 1))
                for s in range(1, modulus):
                    direct = {(s * (row["integral"] + e) - row["sign"] * p) % modulus
                              for e in prefix_values[i] for p in range(3)}
                    assert direct == set(members(allowed_center(row, s, 3, modulus)))
                    center_checks += 1
    # Check the actual key CSP, including its higher-order propagation, against
    # exhaustive ordinary-set enumeration of all two free message shifts.
    tiny_rng = random.Random(8304002)
    csp_cases, csp_sat, csp_unsat = 0, 0, 0
    for modulus in (5, 7):
        for case in range(24):
            tiny_rows = {}
            for name in ("a", "b", "c"):
                cipher = [tiny_rng.randrange(modulus)]
                for _ in range(4):
                    cipher.append(tiny_rng.choice([c for c in range(modulus) if c != cipher[-1]]))
                tiny_rows[name] = prefix_rows(cipher, modulus)[0]
            width = 1 + case % 3
            for scale in range(1, modulus):
                ordinary = {name: [{(scale * (row["integral"] + e) - row["sign"] * p) % modulus
                                    for e in range(row["e_min"], row["e_max"] + 1) for p in range(width)}
                                   for row in rows] for name, rows in tiny_rows.items()}
                feasible = False
                for b, c in product(range(modulus), repeat=2):
                    if all(ordinary["a"][i] & {(x - b) % modulus for x in ordinary["b"][i]}
                           & {(x - c) % modulus for x in ordinary["c"][i]} for i in range(5)):
                        feasible = True
                        break
                trial = finite_shifts(tiny_rows, scale, width, modulus, node_limit)
                assert trial["status"] == ("sat_relaxation_only" if feasible else "unsat")
                if feasible:
                    shifts, centers = trial["message_center_shifts"], trial["common_position_centers"]
                    for name in tiny_rows:
                        for i in range(5):
                            assert (shifts[name] + centers[i]) % modulus in ordinary[name][i]
                    csp_sat += 1
                else:
                    csp_unsat += 1
                csp_cases += 1
    return {"seed": 8304001, "actual_nine_message_period4_collision_positives": records,
            "tiny_explicit_correction_paths": explicit_paths, "tiny_signed_center_checks": center_checks,
            "tiny_finite_csp_seed": 8304002, "tiny_finite_csp_exhaustive_cases": csp_cases,
            "tiny_finite_csp_sat_cases": csp_sat, "tiny_finite_csp_unsat_cases": csp_unsat}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/collision_period_probe.json")
    parser.add_argument("--node-limit", type=int, default=100000)
    parser.add_argument("--minimum", action="store_true", help="Optional slower sweep after27 until first pass")
    args = parser.parse_args()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    data = json.loads(raw)["messages"]
    seqs = {n: data[n]["values"][1:] for n in NAMES}
    rows, opportunities = {}, {}
    for n, seq in seqs.items():
        rows[n], opportunities[n] = prefix_rows(seq, 83)
    result = {"status": "SOUND COLLISION/POSITION-KEY RELAXATION; no Eye decoder claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "tested_source_rule": "c=(a*(p_i+p_prev)+k[i%4])mod83; ifraw==previouscipher emitraw+1mod83",
              "relaxations": ["Arbitrary common key at every position, including all period4 keys.",
                              "Each message's initial plaintext and first epsilon enter a free shift.",
                              "Each prefix independently chooses e in[-even,+odd], ignoring correction-path consistency."],
              "body_output_count": sum(map(len, seqs.values())), "marker_policy": "separate;forwardbody",
              "collision_opportunity_body_positions": opportunities,
              "controls": controls({n: len(s) for n, s in seqs.items()}, args.node_limit), "eye_width_tests": []}
    for width in range(27, 84) if args.minimum else (27, 39):
        test = family(rows, width, 83, args.node_limit)
        verified = 0
        for trial in test["trials"]:
            if "empty_shift_difference_certificate" in trial:
                verify_certificate(trial, rows, width, 83)
                verified += 1
        test["independent_difference_certificates_verified"] = verified
        result["eye_width_tests"].append(test)
        print(json.dumps({"alphabet_width": width, "status": test["status"], "scale_trials": len(test["trials"]),
                          "verified_certificates": verified}), flush=True)
        if test["status"] != "unsat":
            break
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

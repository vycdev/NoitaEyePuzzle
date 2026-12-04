"""Audit short-word slope filters and advance core-free affine choices."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
import os
import subprocess
from time import monotonic

from augmented import agreement_triangles
from batch import decode, grouped_choices
from certificates import mask_for, tiny_oracle
from inputs import GENERATED, HERE, IDS, RESULTS, Packet, f83_packets, input_csv, tiny_packets
from repair import Budget, Native
from slope_words import audit_rule, census, primitive, rule_passes
from w220 import save


def verified_bank(packet, retained, budget):
    rules, visited = census(packet, retained, budget.check)
    for condition, supports in rules.items():
        for rule in supports:
            audit_rule(packet, rule, condition)
    return rules, visited


def fitting_f5_slopes(packet, retained):
    result = set()
    for chart in permutations(range(5)):
        domains = []
        for i in IDS:
            relevant = [(x, y) for j, (m, x, y) in enumerate(packet.types)
                        if j in retained and i == m]
            domains.append([a for a in range(1, 5)
                            if len({(chart[y] - a * chart[x]) % 5 for x, y in relevant}) <= 1])
        result.update(product(*domains))
    return result


def controls(budget):
    metrics = Counter()
    for packet in tiny_packets():
        if any(len({x for m, x, _ in packet.types if m == i}) != len(
                {pair for pair in packet.types if pair[0] == i}) or
               len({y for m, _, y in packet.types if m == i}) != len(
                   {pair for pair in packet.types if pair[0] == i}) for i in IDS):
            oracle = tiny_oracle(packet, 3)
            if not oracle:
                metrics["F5_source_clash_without_oracle_repair"] += 1
                continue
            omitted = min(oracle, key=lambda a: (bin(a).count("1"), a))
        else:
            omitted = 0
        kept = {j for j in range(len(packet.types)) if not omitted & (1 << j)}
        rules, words = verified_bank(packet, kept, budget)
        _, powers = primitive(5)
        slopes = fitting_f5_slopes(packet, kept)
        assert all(rule_passes(5, powers, a, rule) for a in slopes for rule in rules)
        metrics["F5_checked_packets"] += 1
        metrics["F5_fitting_slope_profiles_checked"] += len(slopes)
        metrics["F5_words"] += words
    _, powers = primitive(83)
    for clean, corrupt, supplied, injected, _ in f83_packets():
        cuts = {corrupt.by_arrow[arrow] for arrow in injected}
        a = tuple(supplied["params"][i][0] for i in IDS)
        for packet, omitted in ((clean, set()), (corrupt, cuts)):
            kept = set(range(len(packet.types))) - omitted
            rules, words = verified_bank(packet, kept, budget)
            assert all(rule_passes(83, powers, a, rule) for rule in rules)
            metrics["F83_supplied_profiles_checked"] += 1
            metrics["F83_words"] += words
    return metrics


def encode(identifier, packet, omitted, rules, triangle):
    maps = {i: [(x, y) for j, (m, x, y) in enumerate(packet.types)
                if i == m and j not in omitted] for i in IDS}
    header = [(identifier, packet.p, len(rules), int(triangle))]
    header.extend((len(row), *(v for pair in row for v in pair)) for row in maps.values())
    header.extend((*powers, len(allowed), *allowed) for powers, allowed in rules)
    return "\n".join(" ".join(map(str, row)) for row in header) + "\n"


def literal_triangles(packet, omitted):
    kept = set(range(len(packet.types))) - set(omitted)
    anchors = agreement_triangles(packet, kept)
    assert len(anchors) >= 2
    from certificates import path
    for first, _, _ in anchors[:2]:
        x = packet.types[first][1]
        assert path(packet, kept, (8, 14), x)[0] == path(packet, kept, (10,), x)[0]
    return True


def selected_for(rules, omitted):
    missing = mask_for(omitted)
    result = []
    for (sig, orders), supports in rules.items():
        equivalent = ((sig[0] + sig[1]) % 82, (sig[2] + sig[1]) % 82, sig[3])
        if not any(equivalent) and 0 in orders:
            continue
        if any(not rule["mask"] & missing for rule in supports):
            result.append((sig, orders))
    return tuple(sorted(result))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", required=True, type=float)
    parser.add_argument("--solve-calls", default=0, type=int)
    args = parser.parse_args()
    start = monotonic()
    budget = Budget(args.cpu)
    binary = GENERATED / "filtered"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "filtered.cpp"), "-o", str(binary)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(20))
    calibration = controls(budget)
    print("Slope filter controls", calibration, round(budget.used, 3), flush=True)
    physical, digest = input_csv()
    packet = Packet(83, physical)
    bank, words = verified_bank(packet, set(range(len(packet.types))), budget)
    candidates = grouped_choices()
    all_choices = sorted({omitted for pair, cuts in candidates.items()
                          for omitted in (pair, *(tuple(sorted((*pair, k))) for k in cuts))},
                         key=lambda omit: (len(omit), omit))
    rule_menus = {}
    membership = []
    for omitted in all_choices:
        assert literal_triangles(packet, omitted)
        eligible_rules = selected_for(bank, omitted)
        if eligible_rules not in rule_menus:
            rule_menus[eligible_rules] = (f"menu{len(rule_menus)}", omitted)
        membership.append((omitted, rule_menus[eligible_rules][0]))
    tokens = "".join(encode(name, packet, omitted, rules, True)
                     for rules, (name, omitted) in rule_menus.items())
    cap = min(max(0.01, budget.remaining - 2), 120)
    out = subprocess.run([str(binary), str(cap), "menu-only"], input=tokens, text=True,
                         capture_output=True, preexec_fn=Native.watchdog(cap))
    assert not out.returncode, out.stderr
    counts = {}
    for line in out.stdout.splitlines():
        stage, identifier, possible, allowed = line.split()
        assert stage == "F" and int(possible) == 82 ** 3
        counts[identifier] = int(allowed)
    assert set(counts) == {name for name, _ in rule_menus.values()}
    print("Slope menus", Counter(counts[k] for _, k in membership), "rules", len(bank), flush=True)
    receipt = {"census": counts, "membership": membership, "path_words_visited": words,
               "controls": calibration, "csv_hash": digest,
               "rules": [{"coefficients": key[0], "allowed_exponents": key[1],
                          "supports": supports} for key, supports in sorted(bank.items())]}
    receipt["time_cpu_seconds"] = budget.used
    receipt["time_wall_seconds"] = monotonic() - start
    save("slopes", receipt)
    if not args.solve_calls:
        return
    results = []
    for omitted, identifier in sorted(membership, key=lambda item: (len(item[0]), counts[item[1]], item[0])):
        if len(results) >= args.solve_calls or budget.remaining < 5:
            break
        if counts[identifier] in (0, 82 ** 3):
            continue
        tokens = encode("slopes", packet, omitted, selected_for(bank, omitted), True)
        cap = min(90, budget.remaining - 2)
        out = subprocess.run([str(binary), str(cap)], input=tokens, text=True,
                             capture_output=True, preexec_fn=Native.watchdog(cap))
        assert not out.returncode, out.stderr
        summary, native, *other = out.stdout.splitlines()
        _, _, possible, allowed = summary.split()
        assert (int(possible), int(allowed)) == (82 ** 3, counts[identifier])
        _, _, status, menu, *cells = native.split()
        assert int(menu) == counts[identifier]
        replayed = None
        if other:
            line, = other
            _, _, family, route, *numbers = line.split()
            # Reuse the joint replay parser with one option and explicit counts.
            replay = f"B slopes {menu} {menu} 0\nR slopes_-1 0 0 0 1\n"
            replay += f"W slopes_-1 {family} {route} {' '.join(numbers)}\n"
            replayed = decode(replay, {"slopes": (packet, omitted)})["slopes"]["choices"][-1]
        results.append({"omitted": omitted, "status": status, "counts": list(map(int, cells)),
                        "total_slopes": int(menu), "replayed": replayed})
        print("Slope native", omitted, status, cells, flush=True)
    receipt["solved"] = results
    receipt["time_cpu_seconds"] = budget.used
    receipt["time_wall_seconds"] = monotonic() - start
    save("slopes", receipt)


if __name__ == "__main__":
    main()

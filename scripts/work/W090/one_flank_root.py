"""Population bounds with either rooted flank supplied, and an optimistic root-free bound."""

import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from quartet_screen import TreeBank, digest, protocol_digest, save, utc
from replay import Reference
from root_census import fraction_value


MODES = ("left_root_supplied", "right_root_supplied", "root_free_equal_signatures_allowed")


def event_masses(names, signatures, links, mode, graph_replay=False):
    member_counts = Counter(signatures.values())
    if mode == "left_root_supplied":
        def observable(a, b):
            return a, signatures[b]

        def all_root_pairs(event):
            return member_counts[event[1]]
    elif mode == "right_root_supplied":
        def observable(a, b):
            return signatures[a], b

        def all_root_pairs(event):
            return member_counts[event[0]]
    else:
        def observable(a, b):
            return signatures[a], signatures[b]

        def all_root_pairs(event):
            return member_counts[event[0]] * member_counts[event[1]]

    different_required = mode != "root_free_equal_signatures_allowed"
    moves = defaultdict(Counter)
    far = Counter()
    eligible = 0
    for a in names:
        allowed = links[a]
        for b in (names if graph_replay else allowed):
            if different_required and signatures[a] == signatures[b]:
                continue
            eligible += 1
            key = observable(a, b)
            if b in allowed:
                moves[key][len(allowed)] += 1
            elif a != b:
                far[key] += 1
    for key, counts in moves.items():
        same = member_counts[key[0]] if key[0] == key[1] else 0
        count = all_root_pairs(key) - sum(counts.values()) - same
        if graph_replay:
            assert far[key] == count
        else:
            far[key] = count
    pairs = len(names) ** 2 if not different_required else (
        len(names) ** 2 - sum(n ** 2 for n in member_counts.values()))
    if graph_replay:
        assert eligible == pairs
    return moves, {key: far[key] for key in moves}, pairs


def optimal_tradeoff(rates):
    ordered = sorted(rates, key=lambda x: (x[1] == 0, x[0] / x[1] if x[1] else 0), reverse=True)
    need = Fraction(3, 4)
    budget = Fraction(1, 8)
    min_false = Fraction()
    max_true = Fraction()
    for p, q in ordered:
        take = min(need, p)
        min_false += q * take / p
        need -= take
        max_true += p if q <= budget else p * budget / q
        budget -= min(q, budget)
    assert not need
    return dict(min_distant_at_75pct_true=fraction_value(min_false),
                max_true_at_12_5pct_distant=fraction_value(max_true))


def main():
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    ref = Reference()
    names = bank.names
    signatures = dict(zip(names, bank.signatures))
    assert signatures == ref.signatures
    links = {a: {names[j] for j in adjacent} for a, adjacent in zip(names, bank.moves)}
    distant = len(names) * (len(names) - 1) - sum(map(len, links.values()))
    rows = {}
    for mode in MODES:
        weights, far, pairs = event_masses(names, signatures, links, mode)
        independent = event_masses(list(ref.names), ref.signatures, ref.moves, mode, graph_replay=True)
        assert (weights, far, pairs) == independent
        masses = [(sum(Fraction(n, len(names) * degree) for degree, n in by_degree.items()),
                   Fraction(far[key], distant)) for key, by_degree in weights.items()]
        rows[mode] = dict(ordered_eligible_pairs=pairs, move_compatible_observation_cells=len(weights),
                          existential_true=fraction_value(sum(p for p, _ in masses)),
                          existential_distant=fraction_value(sum(q for _, q in masses)),
                          **optimal_tradeoff(masses))
    result = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                  protocol_sha256=protocol_digest("Follow-up 7 — Grant the exact root on just one flank"),
                  script_sha256=digest(Path(__file__)), ordered_root_pairs=len(names) ** 2, rows=rows)
    save("one_flank_root.json", result)
    print(json.dumps({mode: {k: v["decimal"] for k, v in row.items() if isinstance(v, dict)}
                      for mode, row in rows.items()}, indent=2))


if __name__ == "__main__":
    main()

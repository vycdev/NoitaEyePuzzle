"""Count the latent rooted pair classes behind each observed quartet pair."""

import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

from quartet_screen import RESULT, TreeBank, digest, protocol_digest, save, utc
from replay import Reference


def finite_counts(bank):
    groups = Counter(bank.signatures)
    true_edges = Counter()
    positive_weights = defaultdict(Counter)
    for i, moves in enumerate(bank.moves):
        for j in moves:
            pair = bank.signatures[i], bank.signatures[j]
            true_edges[pair] += 1
            positive_weights[pair][len(moves)] += 1
    far = {(a, b): groups[a] * groups[b] - true_edges[a, b] - (groups[a] if a == b else 0)
           for a in groups for b in groups}
    total = sum(far.values())
    positive = {pair: sum((Fraction(n, len(bank.trees) * degree) for degree, n in terms.items()),
                         Fraction()) for pair, terms in positive_weights.items()}
    return true_edges, far, positive, total


def reference_counts(reference):
    far, true_edges = Counter(), Counter()
    degrees = defaultdict(Counter)
    for a in reference.names:
        for b in reference.names:
            if a == b:
                continue
            pair = reference.signatures[a], reference.signatures[b]
            if b in reference.moves[a]:
                true_edges[pair] += 1
                degrees[pair][len(reference.moves[a])] += 1
            else:
                far[pair] += 1
    positive = {pair: sum((Fraction(n, len(reference.names) * d) for d, n in counts.items()),
                         Fraction()) for pair, counts in degrees.items()}
    return true_edges, far, positive


def fraction_value(value):
    return dict(exact=str(value), decimal=float(value))


def rate_frontier(positive, far, total):
    entries = [(p, Fraction(far[pair], total)) for pair, p in positive.items() if pair[0] != pair[1]]
    entries.sort(key=lambda pq: (pq[1] == 0, pq[0] / pq[1] if pq[1] else 0), reverse=True)

    def cost_at_goal(goal, swap=False):
        value = Fraction()
        for true_rate, far_rate in entries:
            budget, gain = (far_rate, true_rate) if swap else (true_rate, far_rate)
            if budget > goal:
                value += gain * goal / budget
                goal = Fraction()
                break
            goal -= budget
            value += gain
        return value if swap or not goal else None

    min_false = cost_at_goal(Fraction(3, 4))
    max_true = cost_at_goal(Fraction(1, 8), swap=True)
    assert min_false is None or min_false >= 0
    return dict(min_distant_at_75pct_true=None if min_false is None else fraction_value(min_false),
                max_true_at_12_5pct_distant=fraction_value(max_true),
                dense_existential_true=fraction_value(sum(p for p, _ in entries)),
                dense_existential_distant=fraction_value(sum(q for _, q in entries)))


def packet_diagnoses(bank, far):
    payload = json.loads((RESULT / "qualification.json").read_text())
    index = {name: i for i, name in enumerate(bank.names)}
    rows = {}
    for arm, packets in payload["packets"].items():
        rows[arm] = []
        for run, packet in enumerate(packets, 1):
            a, b = [index[name] for name in packet["truth"]]
            signature_a, signature_b = bank.signatures[a], bank.signatures[b]
            rooted_same = a == b
            unrooted_same = signature_a == signature_b
            witness = packet["result"]["witness"]
            matches = None
            if witness is not None:
                matches = [bank.signatures[index[witness["left"]]] == signature_a,
                           bank.signatures[index[witness["right"]]] == signature_b]
            rows[arm].append(dict(packet=run, generating_roots=packet["truth"],
                                  planted_quartet_differences=sum(x != y for x, y in
                                                                  zip(signature_a, signature_b)),
                                  rooted_same=rooted_same, unrooted_same=unrooted_same,
                                  status=bool(witness), witness=witness, witness_matches_topologies=matches,
                                  legal_distant_rootings_of_truth=far[signature_a, signature_b]))
    return rows


def main():
    started = utc()
    clock = time.perf_counter()
    bank = TreeBank()
    reference = Reference()
    edges, far, positive, total = finite_counts(bank)
    ref_edges, ref_far, ref_positive = reference_counts(reference)
    assert edges == ref_edges and positive == ref_positive
    assert all(value == ref_far[pair] for pair, value in far.items())
    assert total == sum(ref_far.values())
    assert sum(positive.values()) == 1
    off_diagonal = [(a, b) for a, b in edges if a != b]
    mixed = [pair for pair in off_diagonal if far[pair]]
    assert len({tuple(sorted(pair)) for pair in mixed}) * 2 == len(mixed)
    shape_histogram = Counter(Counter(bank.signatures).values())
    result = dict(
        started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
        protocol_sha256=protocol_digest("Follow-up 1 — Exact census of rooted ambiguity"),
        script_sha256=digest(Path(__file__)), directed_rooted_pairs=len(bank.trees) ** 2,
        true_move_pairs=sum(edges.values()), distant_rooted_pairs=total,
        rooting_count_histogram=dict(shape_histogram), ordered_distinct_signature_pairs=105 * 104,
        ordered_distinct_signature_pairs_with_move=len(off_diagonal),
        ordered_distinct_signature_pairs_with_move_and_distant=len(mixed),
        move_rootings_per_distinct_move_compatible_pair=dict(sorted(Counter(edges[pair]
                                                                           for pair in off_diagonal).items())),
        true_move_with_unchanged_signature=fraction_value(sum(p for (a, b), p in positive.items() if a == b)),
        unchanged_signature_true_move_pairs=sum(edges[a, a] for a in set(bank.signatures)),
        oracle=rate_frontier(positive, far, total), packet_diagnoses=packet_diagnoses(bank, far),
        independent_pair_census=True,
    )
    save("root_census.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "packet_diagnoses"}, indent=2))


if __name__ == "__main__":
    main()

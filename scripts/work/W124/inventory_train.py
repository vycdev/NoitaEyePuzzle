"""Fit an 83-pair inventory on repeat-supported contexts in development runes."""

import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import audit
import prepare
from ceiling import section_hash
from dose import overlap, timing
from prepare import RESULTS, ROOT, digest, utc, write_json


HEADING = "### Follow-up 7 — Train an 83-pair inventory for repeat-supported contexts"
SEED = 124041
PACKETS = 768
ATTEMPTS = 64
MAX_EXCHANGES = 64
MODEL = RESULTS / "inventory_training.json"


def packets_from(primary, oracle, primary_rng, audit_rng):
    assert len(primary) == len(oracle)
    for candidate, (loc, text) in zip(primary, oracle):
        assert candidate.location == list(loc)
        assert list(candidate.pairs) == text
    for _ in range(PACKETS):
        chosen = []
        used = set()
        for _ in range(9):
            for attempt in range(1, ATTEMPTS + 1):
                selected = primary_rng.choice(primary)
                if all(not overlap(selected.location, old.location) for old in chosen):
                    break
            else:
                raise RuntimeError("Frozen 64-attempt development rejection limit")
            for _ in range(attempt):
                loc, truth = oracle[audit_rng.randrange(len(oracle))]
                conflict = any(line in used for line in range(loc[1], loc[2] + 1))
                if not conflict:
                    break
            assert not conflict and selected.location == list(loc)
            assert list(selected.pairs) == truth
            used.update(range(loc[1], loc[2] + 1))
            chosen.append(selected)
        yield [item.pairs for item in chosen]


def objective_edges(draws):
    weights = Counter()
    all_starts = retained = 0
    for rows in draws:
        counts = Counter(pair for span in rows[:6] for pair in set(span))
        support = {p for p, n in counts.items() if n >= 2}
        for stream in rows[6:]:
            all_starts += len(stream) - 2
            local = Counter(map(frozenset, zip(stream, stream[1:], stream[2:])))
            weights.update({edge: n for edge, n in local.items() if edge <= support})
            equivalent = sum(
                min(counts[stream[i]], counts[stream[i + 1]], counts[stream[i + 2]]) >= 2
                for i in range(len(stream) - 2)
            )
            assert equivalent == sum(n for edge, n in local.items() if edge <= support)
            retained += equivalent
    assert sum(weights.values()) == retained
    return weights, all_starts


def score(inventory, edges):
    return sum(weight for edge, weight in edges.items() if edge <= inventory)


def neighborhood(inventory, available, edges):
    removed_cost = Counter()
    added_reward = Counter()
    joint_cost = Counter()
    for edge, weight in edges.items():
        missing = edge - inventory
        if not missing:
            for p in edge:
                removed_cost[p] += weight
        elif len(missing) == 1:
            p = next(iter(missing))
            added_reward[p] += weight
            for already in edge & inventory:
                joint_cost[already, p] += weight
    return min(
        (-added_reward[new] + removed_cost[old] + joint_cost[old, new], old, new)
        for old in inventory for new in available - inventory
    )


def audit_final_neighborhood(inventory, available, edges):
    indexed = defaultdict(set)
    terms = list(edges.items())
    for j, (edge, _) in enumerate(terms):
        for pair in edge:
            indexed[pair].add(j)
    active = {j for j, (edge, _) in enumerate(terms) if edge <= inventory}
    expense = {
        old: sum(terms[j][1] for j in indexed[old] & active)
        for old in inventory
    }
    results = []
    for new in available - inventory:
        can_enter = {
            j for j in indexed[new] if terms[j][0].issubset(inventory | {new})
        }
        for old in inventory:
            gain = sum(terms[j][1] for j in can_enter - indexed[old])
            results.append((expense[old] - gain, old, new))
    return min(results), len(results)


def learn(initial, counts, edges):
    selected = set(initial)
    before = step_score = score(selected, edges)
    changes = []
    available = set(counts)
    for _ in range(MAX_EXCHANGES):
        loss, old, new = neighborhood(selected, available, edges)
        if loss >= 0:
            break
        selected.remove(old)
        selected.add(new)
        assert score(selected, edges) == step_score - loss
        step_score -= loss
        changes.append({"removed": old, "added": new, "increase": -loss, "score": step_score})
    optimum = neighborhood(selected, available, edges)
    audited, audits = audit_final_neighborhood(selected, available, edges)
    assert optimum == audited
    return {
        "inventories": {"top83": initial, "context83": sorted(selected, key=lambda p: (-counts[p], p))},
        "top83_score": before, "context83_score": step_score, "path": changes,
        "final_best_gain": -optimum[0], "final_neighbors_audited": audits,
        "single_exchange_local_optimum": optimum[0] >= 0,
    }


def main():
    started, tick = utc(), time.monotonic()
    source_rng, audit_rng = random.Random(SEED), random.Random(SEED)
    w072 = prepare.load_w072()
    books, sources = {}, {}
    for language, path in w072.W012.CORPORA.items():
        primary = prepare.verse_lines(w072, language, path, sources)
        independently = audit.verse_lines(ROOT / path, language)
        original, counts = prepare.inventory(primary)
        oracle_top, oracle_counts = audit.book_inventory(independently)
        assert original == oracle_top and counts == oracle_counts
        # Both passage walkers take their supplied half at keys 26–50.
        eligible = list(prepare.passages({i + 25: primary[i] for i in range(1, 26)}))
        oracle_eligible = audit.candidate_passages({i + 25: independently[i] for i in range(1, 26)})
        draws = packets_from(eligible, oracle_eligible, source_rng, audit_rng)
        objective, starts = objective_edges(draws)
        books[language] = {
            **learn(original, counts, objective),
            "candidate_starts": len(eligible), "development_context_starts": starts,
            "all_repeat_supported_contexts": sum(objective.values()),
            "distinct_weighted_edges": len(objective),
        }
    receipt = {
        **timing(started, tick), "books": books, "protocol_sha256": section_hash(HEADING),
        "script_sha256": digest(Path(__file__)), "sources": sources, "seed": SEED,
        "development_packets_per_edition": PACKETS, "rejection_cap_per_body": ATTEMPTS,
        "exchange_cap": MAX_EXCHANGES,
        "command": "python3 -B scripts/work/W124/inventory_train.py",
    }
    write_json(MODEL, receipt)
    print({lang: [row["top83_score"], row["context83_score"], len(row["path"])]
           for lang, row in books.items()})


if __name__ == "__main__":
    main()

"""Measure what the 11-slot bound adds to sparse crib-based folding."""

from collections import Counter
from itertools import permutations, product as grid
import random
from time import perf_counter

from fixed_degree import graph_quotient, solve, trace_search
from reader_returns import (
    GENERATED, RESULTS, SCAN_CAP, chronological_image, deck_reads, digest,
    folded_graph, graph_endpoint, inverse, project_rune, read, sample_key, utc, windows, write,
)
from replay import product


FRESH = range(20261203082101, 20261203082109)
NODES = 20_000
CLOCK_SECONDS = 540


def replay_fact(word, key):
    """Physically push labelled cards through positive and inverse moves."""
    cards = list(range(len(key[0])))
    for label in word:
        action = key[label if label >= 0 else ~label]
        if label >= 0:
            after = [None] * len(cards)
            for position in range(len(cards)):
                after[action[position]] = cards[position]
            cards = after
        else:
            cards = [cards[destination] for destination in action]
    return cards[0] == 0


def check_counterkey(positive, negative, witness):
    degree = len(witness[0])
    assert len(witness) == 4 and all(sorted(p) == list(range(degree)) for p in witness)
    assert all(replay_fact(word, witness) for word in positive)
    assert not any(replay_fact(word, witness) for word in negative)


def tiny_oracle():
    """Exhaust action pairs independently over all labeled tables on 2–4 slots."""
    rng = random.Random(20261203082201)
    counts = Counter()
    for degree in (2, 3, 4):
        identity = tuple(range(degree))
        arrangements = list(permutations(identity))
        keys = [(*key, identity, identity) for key in grid(arrangements, repeat=2)]
        known_law = (0,) * {2: 2, 3: 6, 4: 12}[degree]
        cases = [((), (known_law,)), (((0,),), ((0,),)), ((), ((),))]
        for trial in range(48):
            words = [tuple(rng.choice((0, 1, -1, -2)) for _ in range(rng.randint(1, 6)))
                     for _ in range(2 + trial % 7)]
            if trial % 3 == 0:
                truth_key = rng.choice(keys)
                outcomes = [replay_fact(word, truth_key) for word in words]
            else:
                outcomes = [rng.randrange(2) for _ in words]
            positive = tuple(word for word, result in zip(words, outcomes) if result)
            negative = tuple(word for word, result in zip(words, outcomes) if not result)
            cases.append((positive, negative))
        for positive, negative in cases:
            expected = any(all(replay_fact(word, key) for word in positive)
                           and not any(replay_fact(word, key) for word in negative)
                           for key in keys)
            for method in (graph_quotient, trace_search):
                status, witness, _ = solve(method, positive, negative, degree, NODES, perf_counter() + 10)
                assert status == ("SAT" if expected else "UNSAT")
                if witness:
                    check_counterkey(positive, negative, witness)
                counts["search_checks"] += 1
            counts["cases"] += 1
            counts["sat" if expected else "unsat"] += 1
        counts["labelled_key_pairs"] += len(keys)
    return dict(counts)


def fresh_packet(source, seed):
    key = sample_key(seed, degree=11)
    emits = deck_reads(source, key)
    positive = {}
    negative = {}
    boundary = 0
    training_scans = 0
    heldout_scans = 0
    for left, end, word in windows(source, 0, len(source)):
        training_scans += 1
        boundary = max(boundary, end)
        is_return = emits[left] == emits[end]
        if is_return and len(positive) < 12:
            positive.setdefault(word, (left, end))
        if not is_return and len(negative) < 16:
            negative.setdefault(word, (left, end))
        if (len(positive) == 12 and len(negative) == 16) or training_scans == SCAN_CAP:
            break

    heldout = {}
    if len(positive) == 12 and len(negative) == 16:
        for left, end, word in windows(source, boundary, len(source)):
            if training_scans + heldout_scans >= SCAN_CAP:
                break
            heldout_scans += 1
            if word not in positive and word not in negative:
                heldout.setdefault(word, (left, end))
            if len(heldout) == 48:
                break

    truth = [emits[left] == emits[end] for left, end in heldout.values()]
    assert all(product(word, key)[0] == 0 for word in positive)
    assert all(product(word, key)[0] != 0 for word in negative)
    assert truth == [product(word, key)[0] == 0 for word in heldout]
    return ({"seed": seed, "positive": list(positive), "negative": list(negative),
             "holdout": list(heldout), "scans": [training_scans, heldout_scans], "boundary": boundary},
            {"truth": truth, "key": key})


def baseline_packets():
    received = read(GENERATED / "primary_inputs.json")
    references = read(GENERATED / "primary_answers.json")
    packets = []
    answers = []
    for packet, reference in zip(received, references):
        assert packet["seed"] == reference["seed"]
        holdout = [tuple(row[2]) for row in packet["holdout"]]
        truth = [product(word, reference["actions"])[0] == 0 for word in holdout]
        assert truth == [a == b for a, b in reference["withheld_endpoints"]]
        packets.append({"seed": packet["seed"], "positive": [tuple(row[2]) for row in packet["training"]],
                        "negative": [], "holdout": holdout, "scans": packet["scanned"],
                        "boundary": packet["holdout_start"]})
        answers.append({"truth": truth, "key": reference["actions"]})
    return packets, answers


def search_arm(positive, negative, holdout, deadline):
    graph = folded_graph(positive)
    known_keys = []
    independent_checks = 0
    rows = []
    for word in holdout:
        if graph_endpoint(graph, word) == 0:
            rows.append({"conclusion": "FOLD"})
            continue

        facts = (*negative, word)
        assert word not in positive and inverse(word) not in positive
        witness_index = next((index for index, key in enumerate(known_keys)
                              if chronological_image(word, key) != 0), None)
        if witness_index is None:
            status, witness, nodes = solve(graph_quotient, positive, facts, 11, NODES, deadline)
            if witness is not None:
                witness_index = len(known_keys)
                known_keys.append(witness)
        else:
            status, nodes = "SAT", 0
        if status == "SAT":
            check_counterkey(positive, facts, known_keys[witness_index])

        audit_status, audit_nodes, audit_key = None, 0, None
        if independent_checks < 8 or status == "UNSAT":
            independent_checks += 1
            audit_status, audit_key, audit_nodes = solve(trace_search, positive, facts, 11, NODES, deadline)
            if audit_key is not None:
                check_counterkey(positive, facts, audit_key)
            if status != "UNKNOWN" and audit_status != "UNKNOWN":
                assert status == audit_status

        if "SAT" in (status, audit_status):
            conclusion = "COUNTERMODEL"
        elif status == audit_status == "UNSAT":
            conclusion = "NEW_FORCED_EQUALITY"
        else:
            conclusion = "UNKNOWN"
        rows.append({"conclusion": conclusion, "graph_status": status, "graph_nodes": nodes,
                     "graph_witness_index": witness_index, "audit_status": audit_status,
                     "audit_nodes": audit_nodes, "audit_key": audit_key})
    return {"conclusions": rows, "counterkeys": known_keys}


def summarize(packets, outcomes, answers):
    aggregate = Counter()
    by_packet = []
    for packet, outcome, answer in zip(packets, outcomes, answers):
        labels = outcome["conclusions"]
        assert len(labels) == len(packet["holdout"]) == len(answer["truth"])
        assert all(replay_fact(word, answer["key"]) for word in packet["positive"])
        assert not any(replay_fact(word, answer["key"]) for word in packet["negative"])
        counts = Counter()
        for row, true in zip(labels, answer["truth"]):
            conclusion = row["conclusion"]
            assert true or conclusion not in ("FOLD", "NEW_FORCED_EQUALITY")
            counts[conclusion] += 1
            counts["heldout_actual_returns"] += true
            counts["heldout_words"] += 1
            if conclusion == "FOLD":
                continue
            counts["graph_nodes"] += row["graph_nodes"]
            counts["audit_nodes"] += row["audit_nodes"]
            counts["audit_checks"] += row["audit_status"] is not None
            if row["graph_status"] == "UNSAT":
                counts["graph_unsat"] += 1
            if row["graph_status"] == "UNKNOWN":
                counts["graph_unknown"] += 1
            if row["audit_status"] == "UNSAT":
                counts["audit_unsat"] += 1
            if row["audit_status"] == "UNKNOWN":
                counts["audit_unknown"] += 1
            if row["graph_witness_index"] is not None and row["graph_nodes"] == 0:
                counts["reused_countermodels"] += 1
        by_packet.append({"seed": packet["seed"], "counts": dict(counts)})
        aggregate.update(counts)
    return {"aggregate": dict(aggregate), "packets": by_packet}


def main():
    start = perf_counter()
    oracle = tiny_oracle()
    print("tiny oracle", oracle, flush=True)
    source = project_rune()
    primary, primary_answers = baseline_packets()
    fresh, fresh_answers = map(list, zip(*(fresh_packet(source, seed) for seed in FRESH)))
    assert all(len(p["positive"]) == 12 and len(p["negative"]) == 16 and len(p["holdout"]) == 48
               for p in fresh)
    deadline = perf_counter() + CLOCK_SECONDS

    arms = (("primary", primary, primary_answers, False),
            ("fresh_returns", fresh, fresh_answers, False),
            ("fresh_with_nonreturns", fresh, fresh_answers, True))
    details = {}
    summary = {}
    for name, packets, answers, use_negative in arms:
        outcomes = []
        for packet in packets:
            negative = packet["negative"] if use_negative else ()
            outcomes.append(search_arm(packet["positive"], negative, packet["holdout"], deadline))
            print(name, packet["seed"], Counter(row["conclusion"] for row in outcomes[-1]["conclusions"]),
                  flush=True)
        summary[name] = summarize(packets, outcomes, answers)
        details[name] = {"packets": packets, "outcomes": outcomes, "answers": answers}
    output = GENERATED / "fixed_degree_full.json"
    write(output, details)
    receipt = {"written_utc": utc(), "seconds": perf_counter() - start, "node_cap": NODES,
               "max_search_seconds": CLOCK_SECONDS, "detail_sha256": digest(output),
               "oracle": oracle, "arms": summary}
    write(RESULTS / "fixed_degree.json", receipt)


if __name__ == "__main__":
    main()

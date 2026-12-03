"""Generate the three fresh training doses and seal stable-class holdout invariants."""

import argparse
import itertools
import random
import time
from collections import defaultdict

from common import BOOK, GENERATED, NOTE, PACKETS, RESULTS, digest, dump, load, utc
from generate import build_packets, cribs, read_book, source_windows, split_packets, top_contexts

DOSES = (1, 2, 3)


def disjoint_triples(text):
    return [triple for triple in itertools.combinations(cribs(text, 24), 3)
            if all(before[1] < after[0] for before, after in zip(triple, triple[1:]))]


def prepare():
    start = utc()
    started = time.process_time()
    previous = load(GENERATED / "primary_answers.json")
    occupied = defaultdict(list)
    for packet in previous["pairs"]:
        for body in packet["bodies"]:
            rune, left, right = body["location"]
            occupied[rune].append((left, right))
    book = read_book(BOOK)
    contexts = top_contexts(book)
    windows = source_windows(book)
    filtered = [window for window in windows if disjoint_triples(window[3])]
    packets, identifiers, failures = build_packets(filtered, contexts, 168200, PACKETS, occupied=occupied)
    span_rng = random.Random(168208)
    spans = {}
    for packet in packets:
        lists = []
        for body in packet["bodies"][:4]:
            triple = list(span_rng.choice(disjoint_triples(body["text"])))
            span_rng.shuffle(triple)
            lists.append(triple)
        spans[packet["pair"]] = lists
    meta = {"start": start, "end": utc(), "seed": 168200, "book": digest(BOOK),
            "protocol": digest(NOTE), "windows": len(filtered), "failures": failures,
            "generation_cpu_seconds": time.process_time() - started}
    for dose in DOSES:
        selected = {pair: [triple[:dose] for triple in by_body] for pair, by_body in spans.items()}
        split_packets(f"dose{dose}", packets, identifiers, contexts, meta, spans=selected)
    print("triple-eligible source starts", len(filtered), "completed pairs", len(packets), "failures", failures)


def violations(selected, bodies):
    boundaries = adjacency = doubles = 0
    for body in bodies:
        boundaries += (body[0] in selected) + (body[-1] in selected)
        adjacency += sum(left in selected and right in selected for left, right in zip(body, body[1:]))
        retained = [glyph for glyph in body if glyph not in selected]
        doubles += sum(left == right for left, right in zip(retained, retained[1:]))
    return {"selected_endpoints": boundaries, "adjacent_selected": adjacency, "post_delete_doubles": doubles}


def lock(dose):
    prefix = f"dose{dose}"
    start = utc()
    started = time.process_time()
    training_fits = load(GENERATED / f"{prefix}_fits.json")["fits"]
    decisions = load(GENERATED / f"{prefix}_sealed.json")["decisions"]
    rows = {}
    for packet in load(GENERATED / f"{prefix}_holdout.json")["packets"]:
        ident = packet["id"]
        fit = training_fits[ident]
        if fit["status"] != "complete":
            rows[ident] = {"status": "UNKNOWN", "qualified": False}
            continue
        bad = violations(set(fit["forced"]), packet["bodies"])
        rows[ident] = {"status": "complete", **bad,
                       "qualified": decisions[ident]["qualified"] and not any(bad.values())}
    dump(GENERATED / f"{prefix}_invariants_seal.json", {
        "start": start, "end": utc(), "cpu_seconds": time.process_time() - started,
        "base_decision_seal": digest(GENERATED / f"{prefix}_sealed.json"), "rows": rows,
    })


def retained_index_replay(selected, bodies):
    retained_doubles = border_hits = touching = 0
    for body in bodies:
        dropped = {index for index, label in enumerate(body) if label in selected}
        border_hits += len({0, len(body) - 1} & dropped)
        touching += len(dropped.intersection(index + 1 for index in dropped))
        keep = sorted(set(range(len(body))) - dropped)
        retained_doubles += sum(body[left] == body[right] for left, right in zip(keep, keep[1:]))
    return border_hits, touching, retained_doubles


def grade_invariants():
    start = utc()
    started = time.process_time()
    results = {}
    seals = {}
    replayed = 0
    for dose in DOSES:
        prefix = f"dose{dose}"
        base = load(RESULTS / f"{prefix}.json")
        sealed_path = GENERATED / f"{prefix}_invariants_seal.json"
        sealed = load(sealed_path)
        assert sealed["end"] <= base["answer_reveal"]
        assert sealed["base_decision_seal"] == base["inputs"]["sealed"]
        seals[prefix] = digest(sealed_path)
        holdouts = {packet["id"]: packet["bodies"]
                    for packet in load(GENERATED / f"{prefix}_holdout.json")["packets"]}
        new = {}
        for arm, rows in base["rows"].items():
            reports = []
            for row in rows:
                ident = row["id"]
                report = sealed["rows"][ident]
                if row["fit_status"] == "complete":
                    a, b, c = retained_index_replay(set(row["forced"]), holdouts[ident])
                    assert report["selected_endpoints"] == a
                    assert report["adjacent_selected"] == b
                    assert report["post_delete_doubles"] == c
                    assert report["qualified"] == (row["decision"]["qualified"] and a + b + c == 0)
                    if arm != "drift":
                        assert a + b + c == 0
                else:
                    assert report == {"status": "UNKNOWN", "qualified": False}
                replayed += 1
                reports.append({"pair": row["pair"], **report})
            new[arm] = reports
        results[prefix] = new
    dump(RESULTS / "invariants.json", {
        "start": start, "end": utc(), "cpu_seconds": time.process_time() - started,
        "classifications_replayed": replayed, "seals": seals, "rows": results,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prepare", "seal", "grade"))
    parser.add_argument("--dose", type=int, choices=DOSES)
    args = parser.parse_args()
    if args.stage == "prepare":
        prepare()
    elif args.stage == "seal":
        if args.dose is None:
            parser.error("--dose is required with seal")
        lock(args.dose)
    else:
        grade_invariants()


if __name__ == "__main__":
    main()

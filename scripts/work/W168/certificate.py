"""Find necessary held-out contradictions from fully observed ordinary banks."""

import argparse
import itertools
import time
from collections import Counter, defaultdict

from common import GENERATED, NOTE, RESULTS, WIDTHS, digest, dump, load, utc
from continuity import bank_prefix, holdout_indices, literal_bank
from infer import Budget, Capped, solve
from replay import replay_fit

PREFIXES = ("dose1", "dose2", "dose3", "dense", "lexicon")


def key_for(path):
    return tuple(tuple(dropped) for dropped in path["drops"])


def capture_ladder(prefix, strategy, phase_budget):
    packet_budget = 8
    started = time.process_time()
    start = utc()
    train_path = GENERATED / f"{prefix}_training.json"
    baseline_path = GENERATED / f"{prefix}_fits.json"
    training = load(train_path)
    baseline = load(baseline_path)["fits"]
    outputs = {}
    cache = {}
    for packet in training["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        fingerprint = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if fingerprint not in cache:
            rows = []
            budget = Budget(packet_budget, started + phase_budget)
            try:
                budget.check()
                if strategy == "forward":
                    def collect(drops, roles, successors):
                        rows.append({"drops": [list(path) for path in drops],
                                     "roles": sorted(roles.items()), "successors": sorted(successors.items())})

                    fit = solve(cribs, training["contexts"], budget, observe=collect)
                else:
                    def collect(drops, ordinary, muted, history):
                        rows.append({"drops": [list(path) for path in drops],
                                     "ordinary": sorted(ordinary.items()), "reserved": sorted(muted),
                                     "history": {char: [sorted(cluster.items()) for cluster in groups]
                                                 for char, groups in history.items()}})

                    fit = replay_fit(cribs, training["contexts"], budget, observe=collect)
                budget.check()
                assert len(rows) == fit["solutions"]
                if baseline[ident]["status"] == "complete":
                    assert all(fit[field] == baseline[ident][field]
                               for field in ("forced", "possible", "solutions", "context_solutions"))
                cache[fingerprint] = {"status": "complete", "paths": rows}
            except Capped:
                cache[fingerprint] = {"status": "cap"}
        outputs[ident] = cache[fingerprint]
    return {"start": start, "end": utc(), "training": digest(train_path), "baseline": digest(baseline_path),
            "fits": outputs, "cpu_seconds": time.process_time() - started}


def full_banks_forward(path):
    roles = defaultdict(list)
    for label, char in path["roles"]:
        if char is not None:
            roles[char].append(label)
    succ = dict(path["successors"])
    result = {}
    for char, labels in roles.items():
        if len(labels) != WIDTHS[char]:
            continue
        result[char] = [
            bank for bank in itertools.permutations(sorted(labels))
            if all(succ.get(a, b) == b for a, b in zip(bank, bank[1:] + bank[:1]))
        ]
        assert result[char]
    return result


def full_banks_reverse(path):
    by_letter = defaultdict(list)
    for label, char in path["ordinary"]:
        by_letter[char].append(label)
    result = {}
    for char, labels in by_letter.items():
        width = WIDTHS[char]
        if len(labels) != width:
            continue
        choices = []
        for bank in itertools.permutations(sorted(labels)):
            positions = {label: rank for rank, label in enumerate(bank)}
            if all(len({(positions[label] - tag) % width for label, tag in grouping}) == 1
                   for grouping in path["history"][char]):
                choices.append(bank)
        assert choices
        result[char] = choices
    return result


def first_failure(bank, tapes, count_only=False):
    bank_set = set(bank)
    for body_index, body in enumerate(tapes):
        projection = [glyph for glyph in body if glyph in bank_set]
        expected = list(itertools.islice(itertools.cycle(bank), len(projection)))
        if count_only:
            observed = [projection.count(glyph) for glyph in bank]
            wanted = [expected.count(glyph) for glyph in bank]
            if observed != wanted:
                return {"body": body_index, "observed_counts": observed, "cycle_counts": wanted}
        else:
            for i, (found, wanted) in enumerate(zip(projection, expected)):
                if found != wanted:
                    return {"body": body_index, "projection_index": i, "observed": found, "expected": wanted}
    return None


def account(fit_a, fit_b, tapes, budget, checks):
    if fit_a["status"] != "complete" or fit_b["status"] != "complete":
        return {"status": "UNKNOWN"}
    paths_a = {key_for(row): row for row in fit_a["paths"]}
    paths_b = {key_for(row): row for row in fit_b["paths"]}
    assert paths_a.keys() == paths_b.keys()
    indices = holdout_indices(tapes, range(83))
    histograms = [Counter(tape) for tape in tapes]
    bad_counts = []
    bad_cycles = []
    minimum_banks = None
    for signature in sorted(paths_a):
        budget.visit()
        forward = full_banks_forward(paths_a[signature])
        reverse = full_banks_reverse(paths_b[signature])
        assert forward == reverse
        minimum_banks = len(forward) if minimum_banks is None else min(minimum_banks, len(forward))
        count_failed = []
        cycle_failed = []
        for char, choices in sorted(forward.items()):
            counted = []
            ordered = []
            for bank in choices:
                count_witness = first_failure(bank, tapes, True)
                order_witness = first_failure(bank, tapes)
                expected_count_pass = True
                for histogram in histograms:
                    rounds, tail = divmod(sum(histogram[label] for label in bank), len(bank))
                    if any(histogram[label] != rounds + (index < tail) for index, label in enumerate(bank)):
                        expected_count_pass = False
                        break
                assert (count_witness is None) == expected_count_pass
                assert (order_witness is None) == bank_prefix(bank, indices) == literal_bank(bank, tapes)
                counted.append({"bank": bank, "failure": count_witness})
                ordered.append({"bank": bank, "failure": order_witness})
                checks["ordered_banks"] += 1
            if all(row["failure"] is not None for row in counted):
                count_failed.append((char, counted))
            if all(row["failure"] is not None for row in ordered):
                cycle_failed.append((char, ordered))
        assert {char for char, _ in count_failed} <= {char for char, _ in cycle_failed}
        bad_counts.append(count_failed)
        bad_cycles.append(cycle_failed)
        checks["training_alignments"] += 1
    count_reject = bool(bad_counts) and all(bad_counts)
    order_reject = bool(bad_cycles) and all(bad_cycles)
    assert not count_reject or order_reject
    return {
        "status": "complete", "paths": len(paths_a), "min_full_banks": minimum_banks,
        "count_reject": bool(count_reject), "order_reject": bool(order_reject),
        "example_count": bad_counts[0][0] if count_reject else None,
        "example_order": bad_cycles[0][0] if order_reject else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("capture", "check"))
    parser.add_argument("--strategy", choices=("forward", "reverse"), default="forward")
    args = parser.parse_args()
    if args.stage == "capture":
        began = time.process_time()
        for prefix in PREFIXES[:3]:
            output = capture_ladder(prefix, args.strategy, 55 - (time.process_time() - began))
            dump(GENERATED / f"{prefix}_certificate_{args.strategy}.json", output)
        return
    start = utc()
    began = time.process_time()
    checks = Counter()
    budget = Budget(80)
    receipts = {}
    digests = {}
    for prefix in PREFIXES:
        suffix = "certificate" if prefix.startswith("dose") else "fit"
        paths = {part: GENERATED / f"{prefix}_{part}.json" for part in
                 (f"{suffix}_forward", f"{suffix}_reverse", "holdout", "answers")}
        items = {part: load(path) for part, path in paths.items()}
        digests[prefix] = {part: digest(path) for part, path in paths.items()}
        outputs = defaultdict(list)
        for packet in items["holdout"]["packets"]:
            ident, tapes = packet["id"], packet["bodies"]
            if prefix == "lexicon":
                group, pair, arm = items["answers"]["ids"][ident]
                partition = f"{group}:{arm}"
            else:
                pair, arm = items["answers"]["ids"][ident]
                partition = arm
            try:
                budget.check()
                row = account(items[f"{suffix}_forward"]["fits"][ident],
                              items[f"{suffix}_reverse"]["fits"][ident], tapes, budget, checks)
            except Capped:
                row = {"status": "UNKNOWN"}
            outputs[partition].append({"pair": pair, "id": ident, **row})
            checks["packet_queries"] += 1
        for partition, rows in outputs.items():
            if partition.endswith("drift"):
                continue
            assert not any(row.get("count_reject") or row.get("order_reject") for row in rows)
        receipts[prefix] = outputs
    summary = {prefix: {arm: {criterion: sum(row.get(criterion, False) for row in rows)
                              for criterion in ("count_reject", "order_reject")}
                        for arm, rows in partitions.items()} for prefix, partitions in receipts.items()}
    path = RESULTS / "certificate.json"
    dump(path, {"start": start, "end": utc(), "checks": dict(checks), "summary": summary,
                "inputs": digests, "protocol": digest(NOTE), "rows": receipts,
                "cpu_seconds": time.process_time() - began})
    print({prefix: {arm: row for arm, row in partitions.items() if arm.endswith("drift")}
           for prefix, partitions in summary.items()})


if __name__ == "__main__":
    main()

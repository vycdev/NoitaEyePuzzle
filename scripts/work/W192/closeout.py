"""Rebuild the corpus clock and audit proof coverage without a numerical solver."""

from collections import Counter
from copy import deepcopy
import csv
from itertools import combinations
import json
import resource
import time

from common import LENGTHS, MENU, ROOT, digest, guard, placement, read, write

from audit import csv_times
from replay import QuartetAccess, rows_used


def invert_csv():
    messages = [f"{side}{n}" for n in range(1, 5) for side in ("east", "west")]
    panels = {name: [] for name in messages}
    path = ROOT / "data/derived/trigrams.csv"
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            name = row["message"]
            if name in panels:
                values = panels[name]
                code = int(row["digits_base5"], 5)
                if int(row["value"]) != code or int(row["index"]) != len(values) or not 0 <= code < 83:
                    raise ValueError(f"CSV frame is inconsistent at {name}")
                values.append(code)
    held = 66
    recovered = {card: set() for card in range(83) if card != held}
    lengths = []
    for panel in panels.values():
        if len(panel) < 3 or panel[1] != held:
            raise ValueError("CSV panel does not match the fixed framing")
        # Track the initial card currently known to occupy the held position and
        # map each emitted glyph directly to its current rotating-frame address.
        positions = dict(enumerate(range(83)))
        held_card = held
        for tick, emitted in enumerate(panel[2:]):
            address = positions[emitted]
            if address == held or held_card == emitted:
                raise ValueError("CSV selects the fixed hold")
            recovered[address].add(tick)
            positions[emitted] = held
            positions[held_card] = address
            held_card = emitted
        lengths.append(len(panel) - 2)
    if (held, recovered, lengths) != csv_times():
        raise ValueError("Inverse-position and literal-deck frames disagree")
    if len(recovered) != 82 or sum(lengths) != 906 or any(
        not any(tick % 2 for tick in ticks) for ticks in recovered.values()
    ):
        raise ValueError("The fixed menu's framing or short-cycle premise changed")
    return recovered, lengths


def local_floors(times, deadline):
    results = []
    for index, length in enumerate(LENGTHS):
        source = ROOT / f"results/work/W173/one_side_{index}.json"
        receipt = json.loads(source.read_text())
        budgets = placement.MENU[index]
        arm, = (row for row in receipt["arms"] if row["retained_length"] == length)
        if arm["status"] != "INFEASIBLE_PROJECTION" or budgets[index] != 15:
            raise ValueError("Prior local floor does not apply")
        proof = arm["proof"]
        if "cut" not in proof:
            raise ValueError("Expected a root contradiction for the local floor")
        for kind, group, *_ in rows_used(proof):
            if kind in {"disjoint", "fix"} or (kind != "box" and group != index):
                raise ValueError("Prior local certificate depends on a competing group")
        counter = Counter()
        checker = QuartetAccess(times, sorted(times), budgets, deadline)
        checker.verify(proof, {}, counter)
        results.append({"length": length, "minimum": 16, "rows": dict(counter),
                        "receipt_sha256": placement.sha(source)})
    return results


def witness_counts(checker, witness, deadline):
    old = checker.witness(witness)
    checked = []
    for group, labels in enumerate(witness):
        indices = tuple(sorted(checker.labels.index(label) for label in labels))
        count = 0
        for part in combinations(indices, 4):
            if count % 128 == 0:
                guard(deadline)
            if checker.literal[group].exhaust(part, checker.budgets[group]) is None:
                raise ValueError("Receipt membership fails an exact quartet")
            count += 1
        checked.append(count)
    return {"pairs_and_triples": old, "quartet_counts": checked}


def reject(check):
    try:
        check()
    except ValueError:
        return True
    raise ValueError("Replay accepted a corrupted input")


def main():
    start = time.process_time()
    prior = [read(f"split_{index}") for index in range(len(MENU))]
    qualification = read("qualification")
    spent = sum(row["cpu_seconds"] for row in prior) + qualification["quartet_cpu_seconds"]
    cap = min(180, 2400 - spent)
    if cap < 1:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 1, int(cap) + 1))
    deadline = start + cap
    result = {"splits": [], "status": "UNKNOWN", "quartet_cpu_before_replay": spent}
    try:
        times, result["frame_lengths"] = invert_csv()
        sha = digest({label: sorted(ticks) for label, ticks in times.items()})
        result["frame_sha256"] = sha
        result["prior_local_floors"] = local_floors(times, deadline)
        if [(a, 35 - a) for a in range(16, 20)] != list(MENU):
            raise ValueError("Primary menu does not cover the total-45 frontier")
        for split, (row, budgets) in enumerate(zip(prior, MENU, strict=True)):
            if row["split"] != split or row["ceilings"] != [10, *budgets] or row["frame"]["time_sets_sha256"] != sha:
                raise ValueError("Split receipt differs from the frozen menu")
            counts = {"ceilings": row["ceilings"], "status": row["status"]}
            checker = QuartetAccess(times, sorted(times), budgets, deadline)
            if row["status"] == "INFEASIBLE_PROJECTION":
                logged = row["integer_replay"]
                proof = logged["proof"]
                tally = Counter()
                checker.verify(proof, {}, tally)
                if digest(proof) != logged["sha256"] or dict(tally) != logged["rows"]:
                    raise ValueError("Exact proof does not match its split receipt")
                bad = deepcopy(proof)
                leaf = bad
                while "cut" not in leaf:
                    leaf = leaf["children"][0]
                leaf["cut"]["rows"][0][0] = -1
                counts.update(rows=dict(tally), literal_conflicts=dict(checker.checked),
                              corrupt_multiplier_rejected=reject(lambda: checker.verify(bad, {}, Counter())))
            elif row["status"] == "FEASIBLE_QUARTET_PROJECTION":
                counts.update(witness_counts(checker, row["witness"], deadline))
                bad = deepcopy(row["witness"])
                bad[0][0] = bad[0][1]
                counts["duplicate_label_rejected"] = reject(lambda: checker.witness(bad))
            result["splits"].append(counts)
        guard(deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start)
    write("closeout", result)


if __name__ == "__main__":
    main()

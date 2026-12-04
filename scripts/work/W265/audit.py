"""Independently replay full score vectors and restore the frozen score model."""

import json
import sys
from collections import Counter
from itertools import permutations
from time import perf_counter, process_time

import gate
import replay
import solver


ORDERS = tuple(permutations((0, 1, 2, 3, 4)))
SIZE = len(replay.LETTERS)


def literal_rails(ciphertext):
    """All even and odd clear rails, reconstructed from emitted block slices."""
    images = []
    for parity in (0, 1):
        bodies = []
        for observed in ciphertext:
            blocks = []
            for start in range(0, len(observed), 10):
                emitted = observed[start + parity:min(start + 10, len(observed)):2]
                clock = range(start + parity, start + parity + 2 * len(emitted), 2)
                blocks.append(tuple((symbol - i) % 83 for symbol, i in zip(emitted, clock)))
            bodies.append(blocks)
        orders = []
        for order in ORDERS:
            layout = []
            for blocks in bodies:
                output = bytearray()
                for block in blocks:
                    slots = [0] * len(block)
                    present = [column for column in order if column < len(block)]
                    for column, symbol in zip(present, block):
                        slots[column] = symbol
                    output.extend(slots)
                layout.append(bytes(output))
            orders.append(tuple(layout))
        images.append(orders)
    return images


def illegal_cells(ciphertext):
    return [[body, i, rank] for body, row in enumerate(ciphertext) for i, rank in enumerate(row)
            if rank not in {(i + value) % 83 for value in range(SIZE)}]


def literal_scores(images, tables, cpu_start):
    even, odd = images
    tables = [table.__getitem__ for table in tables]
    totals = [[], []]
    for even_rows in even:
        if process_time() - cpu_start >= 120:
            raise TimeoutError("Independent exhaustive score audit")
        for odd_rows in odd:
            en = fi = 0
            for x, y in zip(even_rows, odd_rows):
                even_grams = [(a * SIZE + b) * SIZE + c for a, b, c in zip(x, y, x[1:])]
                odd_grams = [(a * SIZE + b) * SIZE + c for a, b, c in zip(y, x[1:], y[1:])]
                keys = even_grams + odd_grams
                en += sum(map(tables[0], keys))
                fi += sum(map(tables[1], keys))
            totals[0].append(en)
            totals[1].append(fi)
    return totals


def rail_distances(images, original):
    return [[sum(a != b for body, part in zip(original, rails)
                 for a, b in zip(body[parity::2], part)) for rails in orders]
            for parity, orders in enumerate(images)]


def distance_counts(images, original):
    even, odd = rail_distances(images, original)
    all_pairs = Counter(a + b for a in even for b in odd)
    distinct_even = dict(zip(images[0], even)).values()
    distinct_odd = dict(zip(images[1], odd)).values()
    distinct_pairs = Counter(a + b for a in distinct_even for b in distinct_odd)
    return all_pairs, distinct_pairs


def literal_distances(ciphertext, original, cpu_start):
    counts = Counter()
    for even in ORDERS:
        if process_time() - cpu_start >= 120:
            raise TimeoutError("Independent exhaustive distance audit")
        for odd in ORDERS:
            distance = 0
            for observed, true_text in zip(ciphertext, original):
                alternative = replay.inverse(observed, (even, odd))
                distance += sum(a != b for a, b in zip(true_text, alternative))
            counts[distance] += 1
    return counts


def audit_packet(packet, observed, model):
    start = process_time()
    ciphertext = packet["ciphertext"]
    illegal = illegal_cells(ciphertext)
    if illegal:
        assert observed["status"] == "no_legal_route" and observed["illegal_cells"] == len(illegal)
        assert observed["scoreable"] == 0 and observed["menu"] == len(ORDERS)**2
        return {"verdict": "agrees", "illegal": len(illegal), "first_illegal_cell": illegal[0],
                "cpu_seconds": process_time() - start}
    assert observed["scoreable"] == len(ORDERS)**2 and observed["illegal_cells"] == 0
    languages = ("EN", "FI")
    tables = [model["tables"][language] for language in languages]
    images = literal_rails(ciphertext)
    direct = literal_scores(images, tables, start)
    grouped = solver.all_scores(tuple(map(solver.declock, ciphertext)), tables)
    assert direct == grouped
    distinct = [len(set(rail)) for rail in images]
    assert observed["distinct_by_rail"] == distinct and observed["distinct_plaintexts"] == distinct[0] * distinct[1]
    margins = []
    for language, scores in zip(languages, direct):
        best = observed["best"][language]
        top = max(scores)
        winner = scores.index(top)
        even, odd = divmod(winner, len(ORDERS))
        order = (ORDERS[even], ORDERS[odd])
        assert tuple(map(tuple, best["key"])) == order and best["score"] == top
        assert best["top_ties"] == scores.count(top)
        assert best["runner_up"] == max(scores[:winner] + scores[winner + 1:])
        assert [replay.inverse(row, order) for row in ciphertext] == best["plaintext"]
        margins.append(top - model["thresholds"][language])
        assert margins[-1] == best["margin"]
    winner = languages[margins.index(max(margins))] if max(margins) >= 0 else None
    assert observed["selected"] == winner
    assert observed["status"] == ("selected" if winner else "abstained")
    return {"verdict": "agrees", "score_vectors_sha256": gate.digest(gate.serialize(direct)),
            "scores_compared": 2 * len(ORDERS)**2, "distinct_by_rail": distinct,
            "cpu_seconds": process_time() - start}


def restore(entry, record):
    path = gate.ROOT / entry["path"]
    assert gate.pin(path, gate.serialize(record)) == entry
    if path.exists():
        gate.checked(entry)
    else:
        assert gate.write(path, record) == entry


def restore_model():
    freeze = json.loads((gate.RESULT / "freeze.json").read_bytes())
    for entry in freeze["files"]:
        assert gate.pin(gate.ROOT / entry["path"]) == entry
    model = {"thresholds": freeze["thresholds"], "tables": {
        language: replay.trigram_table(gate.Book(language).training_sections())
        for language in solver.LANGUAGES
    }}
    gate.BULK.mkdir(parents=True, exist_ok=True)
    ignore = gate.BULK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    entry = freeze["score_model"]
    restore(entry, model)
    print(json.dumps({"utc": gate.now(), "score_model": entry}))


def restore_fresh():
    """Regenerate the opened synthetic artifacts using only compact receipts."""
    restore_model()
    _, model, books = gate.check_freeze()
    receipt = json.loads((gate.RESULT / "receipt.json").read_bytes())
    release = json.loads((gate.RESULT / "release.json").read_bytes())
    seal = json.loads((gate.RESULT / "selection_seal.json").read_bytes())
    statuses = {case["id"]: case["status"] for case in receipt["cases"]}
    seed = receipt["master_seed"]
    cases = gate.make_cohort(books, seed, development=False)
    answers = {"master_seed": seed, "cases": cases}
    assert gate.digest(gate.serialize(answers)) == release["answers_sha256"]
    for case in cases:
        case_id = case["id"]
        if "ciphertext" in case:
            packet = gate.packet(case)
            restore(release["inputs"][case_id], packet)
        status = statuses[case_id]
        if status in ("cap", "construction_failed"):
            selection = {"status": status, "best": {}, "selected": None}
        else:
            selection = solver.fit(packet, model)
        restore(seal["selections"][case_id]["artifact"], selection)
    restore(receipt["answers"], answers)
    print(json.dumps({"utc": gate.now(), "restored": len(cases)}, sort_keys=True))


def audit_cohort(stage):
    _, model, _ = gate.check_freeze()
    path = gate.BULK / stage
    receipts = {}
    start = perf_counter()
    if stage == "fresh":
        seal = json.loads((gate.RESULT / "selection_seal.json").read_bytes())
        release = json.loads((gate.RESULT / "release.json").read_bytes())
        inputs = release["inputs"]
        selections = {case_id: value["artifact"] for case_id, value in seal["selections"].items()}
    else:
        known = json.loads((gate.RESULT / "development.json").read_bytes())
        selections = {case["id"]: gate.pin(path / "selections" / f"{case['id']}.json") for case in known["cases"]}
        inputs = {case_id: gate.pin(path / "inputs" / f"{case_id}.json") for case_id in selections}
    for case_id, selection_pin in selections.items():
        selection = gate.checked(selection_pin)
        if case_id not in inputs or selection["status"] == "cap":
            receipts[case_id] = {"verdict": "not_qualifiable", "primary_status": selection["status"]}
            continue
        try:
            receipts[case_id] = audit_packet(gate.checked(inputs[case_id]), selection, model)
        except TimeoutError as error:
            receipts[case_id] = {"verdict": "cap", "cause": str(error)}
    receipt = {"utc": gate.now(), "stage": stage, "cases": receipts, "wall_seconds": perf_counter() - start}
    gate.write(gate.RESULT / f"{stage}_route_audit.json", receipt)
    print(json.dumps({"utc": receipt["utc"], "stage": stage,
                      "verdicts": dict(Counter(item["verdict"] for item in receipts.values())),
                      "wall_seconds": receipt["wall_seconds"]}), flush=True)


if __name__ == "__main__":
    stage = sys.argv[1]
    if stage == "restore-model":
        restore_model()
    elif stage == "restore-fresh":
        restore_fresh()
    elif stage in ("development", "fresh"):
        audit_cohort(stage)
    else:
        raise ValueError(stage)

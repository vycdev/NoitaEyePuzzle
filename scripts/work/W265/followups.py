"""Synthetic-only equivalence and local-order stress tests for W265."""

import json
import random
from collections import Counter
from time import perf_counter, process_time

import audit
import gate
import replay
import solver


PATH = gate.BULK / "followups"
NATURAL_SEED = 20261203266
LOCAL_SEED = 20261203267
NATURAL_PER_BAND = 6
LOCAL_DENOMINATORS = (4, 2, 1)
LOCAL_BLOCK_CAP = 128
LOCAL_BODY_CAP = 8192
RESIDUAL_LIMIT = sum(solver.LENGTHS) - gate.MINIMUM_CORRECT


def load_known():
    records = json.loads((gate.BULK / "development" / "answers.json").read_bytes())
    return sorted((case for case in records if case["arm"] == "plant"),
                  key=lambda case: (case["language"], case["plant_number"]))


def distance_summary(ciphertext, true_text, literal=False):
    start = process_time()
    images = audit.literal_rails(ciphertext)
    original = [bytes(map(solver.RANK.__getitem__, row)) for row in true_text]
    key_counts, text_counts = audit.distance_counts(images, original)
    if literal:
        assert key_counts == audit.literal_distances(ciphertext, true_text, start)
    rail_distances = audit.rail_distances(images, original)
    best = tuple(values.index(min(values)) for values in rail_distances)
    best_key = (audit.ORDERS[best[0]], audit.ORDERS[best[1]])
    nearest = [replay.inverse(body, best_key) for body in ciphertext]
    replay.verify(ciphertext, nearest, best_key)
    assert len(gate.differences(true_text, nearest)) == min(key_counts)
    return {
        "minimum": min(key_counts),
        "nearest_different": min((d for d in text_counts if d), default=None),
        "orders_at_zero": key_counts[0],
        "texts_within_20": sum(count for d, count in text_counts.items() if d <= RESIDUAL_LIMIT),
        "orders_within_20": sum(count for d, count in key_counts.items() if d <= RESIDUAL_LIMIT),
        "distinct_texts": sum(text_counts.values()),
        "spectrum_sha256": gate.digest(gate.serialize([dict(key_counts), dict(text_counts)])),
        "closest_key": best_key,
        "cpu_seconds": process_time() - start,
    }


def score(label, rows, true_text, freeze, model):
    input_path = PATH / "inputs" / f"{label}.json"
    input_pin = gate.write(input_path, {"id": label, "ciphertext": rows})
    output = gate.solve(input_path, gate.ROOT / freeze["score_model"]["path"])
    selection = output["selection"]
    selection_pin = gate.write(PATH / "selections" / f"{label}.json", selection)
    gate.verify_best(rows, selection, model)
    result = {"input": input_pin, "selection": selection_pin, "status": selection["status"],
              "selected": selection["selected"], "cpu_seconds": output.get("cpu_seconds"),
              "top_scores": {lang: item["score"] for lang, item in selection["best"].items()},
              "best_route_errors": {lang: len(gate.differences(true_text, item["plaintext"]))
                                    for lang, item in selection["best"].items()}}
    if language := selection["selected"]:
        result["selected_errors"] = result["best_route_errors"][language]
    return result


def natural(books, freeze, model, known):
    start = perf_counter()
    master = random.Random(NATURAL_SEED)
    results = []
    parents = []
    for language, book in books.items():
        used = [origin for case in known if case["language"] == language for origin in case["origins"]]
        lo, hi = book.splits["develop"]
        band_edges = [lo + (hi - lo) * i // 4 for i in range(5)]
        for band, (left, right) in enumerate(zip(band_edges, band_edges[1:]), 1):
            split = f"supplement_{band}"
            book.splits[split] = (left, right)
            windows = gate.Windows(book, split)
            for case_index in range(1, NATURAL_PER_BAND + 1):
                label = f"natural_{language}_{band}_{case_index}"
                label_fields = {"id": label, "language": language, "band": band, "case": case_index}
                streams = [random.Random(master.getrandbits(128)) for _ in range(2)]
                try:
                    case = gate.draw_plant(windows, used, *streams)
                except gate.ConstructionFailure as error:
                    failed = {**label_fields, "failure": str(error)}
                    results.append(failed)
                    parents.append(failed)
                    continue
                parents.append({**label_fields, **case})
                ciphertext = case["ciphertext"]
                text = case["plaintext"]
                replay.verify(ciphertext, text, case["key"])
                distance = distance_summary(ciphertext, text)
                result = score(label, ciphertext, text, freeze, model)
                results.append({**label_fields, **gate.case_summary(case), **result, "distances": distance})
            print(f"Natural panel {language} band {band} complete.", flush=True)
    exact = sum(item.get("selected_errors") == 0 for item in results)
    gate.write(PATH / "natural_parents.json", parents)
    gate.write(gate.RESULT / "natural_distances.json",
               {"utc": gate.now(), "cases": results, "seed": NATURAL_SEED, "planned": 48,
                "exact": exact, "qualified": exact >= 44, "wall_seconds": perf_counter() - start})
    return parents


def equalize_pairs(parent, exceptions):
    plain = parent["plaintext"]
    key = parent["key"]
    even = list(key[0])
    a, b = even[1:3]
    even[1], even[2] = b, a
    alternative = (even, key[1])
    modified = []
    exceptions_left = exceptions
    for original, observed in zip(plain, parent["ciphertext"]):
        row = list(original)
        for block_start in range(0, len(row), 10):
            first, second = block_start + 2 * a, block_start + 2 * b
            if max(first, second) >= len(row):
                continue
            x, y = row[first], row[second]
            if exceptions_left and x != y:
                exceptions_left -= 1
                continue
            present = [column for column in key[0] if block_start + 2 * column < len(row)]
            clocks = [block_start + 2 * present.index(column) for column in (a, b)]
            for letter in dict.fromkeys(x + y + replay.LETTERS):
                rank = replay.LETTERS.index(letter)
                if all((rank + clock) % 83 != observed[neighbor] for clock in clocks
                       for neighbor in (clock - 1, clock + 1) if 0 <= neighbor < len(observed)):
                    row[first] = row[second] = letter
                    break
            else:
                raise ValueError("More exclusions than palette ranks")
        modified.append("".join(row))
    assert exceptions_left == 0
    ciphertext = [replay.emit(row, key) for row in modified]
    assert all(gate.no_doubles(row) for row in ciphertext)
    rival = [replay.inverse(row, alternative) for row in ciphertext]
    residuals = gate.differences(modified, rival)
    assert len(residuals) == 2 * exceptions
    replay.verify(ciphertext, modified, key)
    replay.verify(ciphertext, rival, alternative)
    return modified, alternative, ciphertext, residuals


def equivalence(known, freeze, model):
    start = perf_counter()
    baseline = []
    examples = []
    for plant in known:
        identity = f"{plant['language']}_{plant['plant_number']}"
        distance = distance_summary(plant["ciphertext"], plant["plaintext"], literal=True)
        baseline.append({"id": plant["id"], "label": identity, **distance})
        for exceptions in (0, 1, 5, 10, 11):
            label = f"equiv_{identity}_{exceptions}"
            text, rival_key, rows, residuals = equalize_pairs(plant, exceptions)
            distance = distance_summary(rows, text)
            output = score(label, rows, text, freeze, model)
            examples.append({"label": label, "planted_key": plant["key"], "rival_key": rival_key,
                             "true_text_sha256": gate.digest(gate.serialize(text)),
                             "edit_distance_from_natural": len(gate.differences(plant["plaintext"], text)),
                             "certified_rival_differences": residuals, "distances": distance, **output})
        print(f"Equivalence examples from {identity} complete.", flush=True)
    gate.write(gate.RESULT / "equivalence.json", {"utc": gate.now(), "natural_baselines": baseline,
                                                  "constructed": examples, "wall_seconds": perf_counter() - start})


def body_control(original, denominator, rng):
    observed = original.copy()
    eligible = []
    for start in range(30, len(observed), 10):
        block = observed[start:start + 10]
        ranks = [(symbol - start - i) % 83 for i, symbol in enumerate(block)]
        if len(block) >= 4 and any(len(set(ranks[parity::2])) > 1 for parity in (0, 1)):
            eligible.append(start)
    count = (len(eligible) + denominator - 1) // denominator
    changed = sorted(rng.sample(eligible, count))
    proposals = 0
    for start in changed:
        block = original[start:start + 10]
        stop = start + len(block)
        for _ in range(LOCAL_BLOCK_CAP):
            proposals += 1
            if proposals > LOCAL_BODY_CAP:
                raise gate.ConstructionFailure(f"Body proposal cap at block {start // 10}")
            proposal = []
            for parity in range(2):
                rail = [(symbol - start - parity - 2 * i) % 83 for i, symbol in enumerate(block[parity::2])]
                order = rng.choice(solver.ORDERS)
                proposal.append([rail[i] for i in order if i < len(rail)])
            mixed = [0] * len(block)
            mixed[::2], mixed[1::2] = proposal
            mixed = [(start + i + rank) % 83 for i, rank in enumerate(mixed)]
            if mixed == block:
                continue
            local = observed[max(0, start - 1):start] + mixed + observed[stop:stop + 1]
            if gate.no_doubles(local):
                observed[start:stop] = mixed
                break
        else:
            raise gate.ConstructionFailure(f"Block proposal cap at block {start // 10}")
    return observed, changed, proposals


def check_local(original, control, expected_blocks, denominator):
    assert original[:30] == control[:30] and len(original) == len(control) and gate.no_doubles(control)
    changed = []
    eligible = 0
    for front in range(0, len(original), 10):
        left, right = original[front:front + 10], control[front:front + 10]
        if left != right:
            changed.append(front)
        nonconstant = False
        for parity in (0, 1):
            indices = range(front + parity, front + len(left), 2)
            original_rail = Counter((original[i] - i) % 83 for i in indices)
            assert original_rail == Counter((control[i] - i) % 83 for i in indices)
            nonconstant |= len(original_rail) > 1
        eligible += front >= 30 and len(left) >= 4 and nonconstant
    assert changed == expected_blocks and len(changed) == (eligible + denominator - 1) // denominator


def local(people, freeze, model):
    start = perf_counter()
    master = random.Random(LOCAL_SEED)
    results = []
    for plant in people:
        if plant["band"] > 3 or plant["case"] > 2:
            continue
        for denominator in LOCAL_DENOMINATORS:
            rng = random.Random(master.getrandbits(128))
            label = f"local_{plant['language']}_{plant['band']}_{plant['case']}_{denominator}"
            entry = {"label": label, "fraction": 1 / denominator, "parent": plant["id"]}
            if "failure" in plant:
                results.append({**entry, "failure": "Missing parent"})
                continue
            try:
                rows, changed, proposals = map(list, zip(*(body_control(row, denominator, rng)
                                                          for row in plant["ciphertext"])))
            except gate.ConstructionFailure as error:
                results.append({**entry, "failure": str(error)})
                continue
            for left, right, blocks in zip(plant["ciphertext"], rows, changed):
                check_local(left, right, blocks, denominator)
            distances = distance_summary(rows, plant["plaintext"])
            output = score(label, rows, plant["plaintext"], freeze, model)
            results.append({**entry, "changed_blocks": changed, "proposals": proposals,
                            "distances": distances, **output})
        print(f"Local controls for {plant['id']} complete.", flush=True)
    counts = {str(1 / denom): sum(item.get("status") == "selected" and item["distances"]["minimum"] > 0
                                 for item in results if item["fraction"] == 1 / denom)
              for denom in LOCAL_DENOMINATORS}
    gate.write(gate.RESULT / "local_order_controls.json", {"utc": gate.now(), "seed": LOCAL_SEED,
                                                           "selected_incompatible": counts, "cases": results,
                                                           "wall_seconds": perf_counter() - start})


if __name__ == "__main__":
    freeze, model, books = gate.check_freeze()
    known = load_known()
    parents = natural(books, freeze, model, known)
    equivalence(known, freeze, model)
    local(parents, freeze, model)

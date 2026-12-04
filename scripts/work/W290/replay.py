"""Rebuild W290 from row geometry and replay by finite-field elimination."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import csv
import json
from pathlib import Path
import random
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W290"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
JSON = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PERIODS = (17, 34)
ARMS = ("plant", "false_copy", "independent_origin")
ZERO = (0,) * 9
FIELD = 83


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def digest(payload):
    return sha256(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def read_receipt(name):
    return json.loads((OUT / (name + ".json")).read_text())


def canonical(value):
    return json.loads(json.dumps(value))


def passages():
    rows = {}
    for entry in ATLAS.read_text().split("## Passage table")[1].split("## Context termination")[0].splitlines():
        columns = [field.strip() for field in entry.split("|")]
        if len(columns) < 6 or not columns[1].startswith("P"):
            continue
        row = int(columns[1][1:])
        windows = []
        for window in columns[2].split(" / "):
            name, bounds = window.split()
            lo, hi = map(int, bounds[1:-1].split(","))
            windows.append([(PANELS.index(name), cell) for cell in range(lo, hi)])
        assert windows[1][0][1] - windows[0][0][1] == int(columns[3])
        assert all(len(window) == int(columns[4]) for window in windows)
        rows[row] = list(zip(*windows))
    assert set(rows) == set(range(1, 19))
    return rows


def registration(rows):
    observed = {}
    for row, coordinates in rows.items():
        for left, right in coordinates:
            assert left[0] < right[0]
            key = left, right
            observed.setdefault(key, []).append(row)
    return [(left, right, tuple(provenance)) for (left, right), provenance in observed.items()]


def layouts():
    rows = passages()
    train = registration({row: pairs for row, pairs in rows.items() if row <= 9})
    touched = {cell for left, right, _ in train for cell in (left, right)}
    held = registration({row: [(a, b) for a, b in pairs if a not in touched and b not in touched]
                         for row, pairs in rows.items() if row > 9})
    return rows, train, held, registration(rows)


def reconstruct_eye():
    archive = json.loads(JSON.read_text())["messages"]
    with CSV.open(newline="") as stream:
        expected = {(row["message"], int(row["index"])): row for row in csv.DictReader(stream)}
    result = []
    eye_count = 0
    coordinate_lookup = {}
    for panel_index, panel in enumerate(PANELS):
        key = ("east" if panel[0] == "E" else "west") + panel[1:]
        message = archive[key]
        body = []
        rows = message["rows"]
        used_coordinates = set()
        for row in range(0, len(rows), 2):
            top, bottom = rows[row:row+2]
            for col in range(0, max(len(top), len(bottom)), 3):
                candidates = (
                    ("up", ((row, col), (row, col+1), (row+1, col))),
                    ("down", ((row+1, col+2), (row+1, col+1), (row, col+2))),
                )
                for kind, coords in candidates:
                    present = [(r, c) for r, c in coords if c < len(rows[r])]
                    if not present:
                        continue
                    assert len(present) == 3 and not used_coordinates.intersection(present)
                    used_coordinates.update(present)
                    digits = "".join(str(rows[r][c]) for r, c in present)
                    value = int(digits, 5)
                    index = len(body)
                    record = expected.pop((key, index))
                    assert record["type"] == kind and int(record["row_pair"]) == row // 2
                    assert record["digits_base5"] == digits and int(record["value"]) == value
                    assert message["trigrams"][index]["coordinates"] == canonical(coords)
                    assert message["values"][index] == value
                    body.append(value)
                    if index > 0:
                        coordinate_lookup[(panel_index, index - 1)] = coords
        eye_count += len(used_coordinates)
        assert len(used_coordinates) == sum(map(len, rows))
        assert body[1] == 66 and len(body[1:]) == LENGTHS[panel_index]
        result.append(tuple(body[1:]))
    assert not expected and eye_count == 3108
    return tuple(result), coordinate_lookup


def observations(bodies, pairs):
    result = []
    for a, b, provenance in pairs:
        glyph_a, glyph_b = bodies[a[0]][a[1]], bodies[b[0]][b[1]]
        result.append(((a, b, provenance), glyph_a, glyph_b))
    return result


def coefficients(left, right, modulus=FIELD):
    return {} if left == right else {left: modulus - 1, right: 1}


class Elimination:
    """Streaming modular row reduction, with arbitrary sparse coefficients."""

    def __init__(self, modulus=FIELD):
        self.modulus = modulus
        self.rows = {}

    def reduce(self, row, rhs):
        free = {}
        while row:
            pivot = min(row)
            coefficient = row.pop(pivot)
            ordinary = self.rows.get(pivot)
            if ordinary is None:
                free[pivot] = coefficient
                continue
            terms, shift = ordinary
            rhs -= coefficient * shift
            for column, value in terms.items():
                updated = (row.get(column, 0) - coefficient * value) % self.modulus
                if updated:
                    row[column] = updated
                else:
                    row.pop(column, None)
        return free, rhs % self.modulus

    def add(self, row, rhs):
        free, remainder = self.reduce(row, rhs)
        if not free:
            return False, remainder
        pivot = min(free)
        pivot_inverse = pow(free.pop(pivot), -1, self.modulus)
        normalized = {k: v * pivot_inverse % self.modulus for k, v in free.items()}
        self.rows[pivot] = normalized, remainder * pivot_inverse % self.modulus
        return True, 0


def residue(cell, period, origins):
    return (cell[1] + origins[cell[0]]) % period


def equation(reading, period, origins):
    (a, b, _), glyph_a, glyph_b = reading
    return residue(a, period, origins), residue(b, period, origins), (glyph_b - glyph_a) % FIELD


def check_system(entries, period, origins):
    checked = Elimination()
    seen, independent, failures = set(), [], []
    for i, reading in enumerate(entries):
        a, b, difference = equation(reading, period, origins)
        seen.update((a, b))
        grows, residual = checked.add(coefficients(a, b), difference)
        if grows:
            independent.append(i)
        if residual:
            failures.append((i, residual))
    return checked, seen, independent, failures


def evaluate(train, held, origins):
    periods = {}
    choices = []
    for period in PERIODS:
        solver, seen, independent, failures = check_system(train, period, origins)
        groups, predictions = Counter(), []
        for i, entry in enumerate(held):
            left, right, observed = equation(entry, period, origins)
            if not {left, right}.issubset(seen):
                continue
            free, reduced = solver.reduce(coefficients(left, right), 0)
            if free:
                continue
            (a, b, _), _, _ = entry
            groups[PANELS[a[0]] + "/" + PANELS[b[0]]] += 1
            if not failures:
                predictions.append([i, (-reduced) % FIELD, observed])
        predicted = len(predictions)
        agreed = sum(p == o for _, p, o in predictions)
        eligible = predicted >= 12 and len(groups) >= 2 and predicted == agreed
        if eligible:
            choices.append((predicted, len(groups), -period))
        periods[str(period)] = {
            "train": {"rank": len(independent), "seen": len(seen),
                      "cycles": len(train) - len(independent), "nonzero": len(failures)},
            "hold": {"connected": sum(groups.values()), "groups": dict(groups),
                     "predicted": predicted, "agreed": agreed, "eligible": eligible},
        }
    score = max(choices, default=(-1, -1, 0))
    return {"periods": periods, "selected": -score[2] or None, "score": list(score[:2])}


def random_stream(purpose, index):
    return random.Random("W290|primary-v1|{}|{}".format(purpose, index))


def null_replay(train, held, index, observed, reference, vector_digest):
    rng = random_stream("null", index)
    vectors = [tuple(rng.randint(0, 33) for _ in range(9)) for _ in range(199)]
    assert digest(vectors) == vector_digest
    runs = [evaluate(train, held, origins) for origins in vectors]
    inclusive = 1 + sum(row["score"] >= observed["score"] for row in runs)
    counts = Counter(tuple(row["score"]) for row in runs)
    assert canonical(sorted(counts.items())) == reference["score_histogram"]
    assert Counter(str(row["selected"]) for row in runs) == reference["nominations"]
    assert [inclusive, 200] == reference["tail"]
    assert (observed["selected"] is not None and inclusive <= 10) == reference["lead"]


def regenerate(pooled, case, saved):
    p = 17 if case < 12 else 34
    mask = random_stream("mask", case).sample(range(FIELD), p)
    generator = random_stream("origin", case)
    origins = tuple(generator.randint(0, p-1) for _ in PANELS)
    assert saved["period"] == p and saved["mask"] == mask and saved["origins"] == list(origins)

    copiers = defaultdict(set)
    for left, right, _ in pooled:
        copiers[left].add(right)
        copiers[right].add(left)
    generator = random_stream("source", case)
    plaintext = {}
    components = 0
    cells = [(panel, at) for panel, length in enumerate(LENGTHS) for at in range(length)]
    for cell in cells:
        if cell in plaintext:
            continue
        components += 1
        members = {cell}
        expansion = [cell]
        while expansion:
            current = expansion.pop()
            unseen = copiers[current] - members
            members.update(unseen)
            expansion.extend(unseen)
        blocked = set()
        for panel, at in members:
            for neighbor in ((panel, at - 1), (panel, at + 1)):
                if neighbor in plaintext:
                    for offset in (ZERO[panel], origins[panel]):
                        candidate = plaintext[neighbor] + mask[(neighbor[1]+offset) % p] - mask[(at+offset) % p]
                        blocked.add(candidate % FIELD)
        rank = generator.choice(sorted(set(range(FIELD)) - blocked))
        plaintext.update((member, rank) for member in members)

    assert components == saved["source_components"]
    assert digest([plaintext[cell] for cell in cells]) == saved["source_sha256"]
    result = {}
    for arm, offset in (("plant", ZERO), ("independent_origin", origins)):
        result[arm] = tuple(tuple((plaintext[(panel, at)] + mask[(at+offset[panel]) % p]) % FIELD
                                  for at in range(length)) for panel, length in enumerate(LENGTHS))

    changes = random_stream("relabel", case)
    result["false_copy"] = []
    for aligned in result["plant"]:
        images = changes.sample(list(range(FIELD)), FIELD)
        false = tuple(images[rank] for rank in aligned)
        assert len(set(zip(aligned, false))) == len(set(aligned)) == len(set(false))
        result["false_copy"].append(false)

    for arm, frame in result.items():
        assert digest(frame) == saved["frames_sha256"][arm]
        assert all(all(a != b for a, b in zip(body, body[1:])) for body in frame)
    for arm, offsets in (("plant", ZERO), ("independent_origin", origins)):
        for panel, at in cells:
            assert (result[arm][panel][at] - mask[(at + offsets[panel]) % p]) % FIELD == plaintext[(panel, at)]
    false_rows = observations(result["false_copy"], pooled)
    assert sum((b - mask[c[1] % p] - a + mask[d[1] % p]) % FIELD == 0
               for (d, c, _), a, b in false_rows) == saved["false_equal_pairs"]
    return result


def witness_check(period, witness, entries, coordinates, failing_edge):
    balance = Counter()
    accumulated = 0
    assert witness["terms"][0][0] == failing_edge
    steps = []
    for i, sign, stamped, entry in witness["terms"]:
        assert sign in (-1, 1)
        assert entry == canonical(entries[i])
        left, right, difference = equation(entries[i], period, ZERO)
        assert stamped == [left, right, difference]
        balance[left] -= sign
        balance[right] += sign
        accumulated += sign * difference
        a, b, _ = entries[i][0]
        steps.append([i, sign, coordinates[a], coordinates[b]])
    assert all(value == 0 for value in balance.values())
    assert accumulated % FIELD == witness["residue"] != 0
    return steps


def verify_deletions(raw, bodies, receipt):
    for period in PERIODS:
        for scope, size in (("training", 9), ("all_atlas", 18)):
            indexed = receipt["deletions"][str(period)][scope]
            original = registration({row: raw[row] for row in range(1, size+1)})
            original_order = {(a, b): index for index, (a, b, _) in enumerate(original)}
            cursor = 0
            for removed_n in range(3):
                for removed in combinations(range(1, size+1), removed_n):
                    subset = {row: raw[row] for row in range(1, size+1) if row not in removed}
                    retained = observations(bodies, registration(subset))
                    _, _, basis, failures = check_system(retained, period, ZERO)
                    expected = [list(removed), len(retained), len(basis)]
                    assert indexed[cursor][:3] == expected
                    # A different surviving first provenance can reorder the same equations.
                    # Check consistency independently of order, then reproduce the reported count.
                    assert bool(indexed[cursor][3]) == bool(failures)
                    ordered = sorted(retained, key=lambda reading: original_order[reading[0][:2]])
                    _, _, ordered_basis, ordered_failures = check_system(ordered, period, ZERO)
                    assert len(ordered_basis) == len(basis) and len(ordered_failures) == indexed[cursor][3]
                    cursor += 1
            assert cursor == len(indexed)


def tiny_oracle():
    from periodic import forest

    rng = random.Random("W290|tiny-elimination-v1")
    counts = Counter()
    for _ in range(256):
        p = rng.randint(2, 4)
        true = [rng.randrange(5) for _ in range(p)]
        consistent = rng.choice((False, True))
        edges = [(a, b, (true[b] - true[a]) % 5 if consistent else rng.randrange(5))
                 for a, b in ((rng.randrange(p), rng.randrange(p)) for _ in range(rng.randrange(12)))]
        brute = [k for k in product(range(5), repeat=p)
                 if all((k[b] - k[a]) % 5 == d for a, b, d in edges)]
        partition = forest(p, edges, 5)
        reducer = Elimination(5)
        failures = [reducer.add(coefficients(a, b, 5), rhs)[1] for a, b, rhs in edges]
        assert bool(partition.residuals) == bool(any(failures)) == (not brute)
        counts["cases"] += 1
        if brute:
            assert len(brute) == 5 ** (p - len(partition.tree))
            for a, b in product(range(p), repeat=2):
                allowed = {(k[b] - k[a]) % 5 for k in brute}
                free, rhs = reducer.reduce(coefficients(a, b, 5), 0)
                assert allowed == (set(range(5)) if free else {(-rhs) % 5})
                counts["queries"] += 1
    return dict(counts)


def replay(stage):
    started = time.monotonic()
    raw, train_pairs, held_pairs, pooled = layouts()
    calibration = read_receipt("calibration")
    assert checksum(ATLAS) == calibration["atlas"]
    assert digest((train_pairs, held_pairs, pooled)) == calibration["layout"]["pairs_sha256"]
    if stage == "calibration":
        for case, saved in enumerate(calibration["cases"]):
            frames = regenerate(pooled, case, saved)
            for name in ARMS:
                train, held = (observations(frames[name], pairs) for pairs in (train_pairs, held_pairs))
                observed = evaluate(train, held, ZERO)
                assert observed == saved["arms"][name]["observed"]
                null_replay(train, held, case, observed, saved["arms"][name]["null"], saved["null_vectors_sha256"])
        result = {
            "tiny": tiny_oracle(), "packets": 72, "shifted_packets": 72 * 199,
            "checking_sha256": checksum(OUT / "calibration.json"),
        }
    else:
        saved = read_receipt("eye")
        sealed = read_receipt("eye_train_seal")
        assert checksum(OUT / "eye_train_seal.json") == saved["training_seal_sha256"]
        assert {file.name: checksum(file) for file in (JSON, CSV, ATLAS)} == sealed["input_sha256"]
        bodies, coordinates = reconstruct_eye()
        train, held, all_observations = (observations(bodies, pairs) for pairs in (train_pairs, held_pairs, pooled))
        assert digest(train) == sealed["training_sha256"]
        assert digest(held) == saved["held_sha256"]
        assert digest(all_observations) == saved["pool_sha256"]
        observed = evaluate(train, held, ZERO)
        witness_coordinates = {}
        for period in PERIODS:
            period_key = str(period)
            expected = saved["observed"]["periods"][period_key]
            training = dict(expected["train"])
            assert training == sealed["periods"][period_key]
            proof, tree = training.pop("witness"), training.pop("tree")
            _, _, independent, failures = check_system(train, period, ZERO)
            assert independent == tree
            if failures:
                assert failures[0][1] == proof["residue"]
                witness_coordinates[period_key] = witness_check(
                    period, proof, train, coordinates, failures[0][0]
                )
            else:
                assert proof is None
            expected_hold = dict(expected["hold"])
            comparisons = expected_hold.pop("comparisons")
            assert len(comparisons) == expected_hold["predicted"]
            assert observed["periods"][period_key] == {"train": training, "hold": expected_hold}
        assert observed["selected"] == saved["observed"]["selected"]
        assert observed["score"] == saved["observed"]["score"]
        null_replay(train, held, "eye", observed, saved["null"], saved["null_vectors_sha256"])
        verify_deletions(raw, bodies, saved)
        result = {
            "deletion_decisions": 436, "shifted_packets": 199,
            "physical_triangles": 1036, "physical_body_sites": len(coordinates),
            "signed_cycle_triangles": witness_coordinates, "checking_sha256": checksum(OUT / "eye.json"),
        }
    result["elapsed_seconds"] = time.monotonic() - started
    result["finished"] = utc()
    (OUT / ("replay_" + stage + ".json")).write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "eye"))
    replay(parser.parse_args().stage)

"""Reveal only against a seal, then replay labels, likelihoods and physical decks."""

import argparse
from collections import Counter
import itertools
import math
import random
import statistics
import time

from experiment import (
    ALPHABETS, ARMS, BULK, CASES, DENOMINATOR, EPSILON, LENGTHS, RESULTS, apply_key, bodies,
    dump, first_difference, historical, load, pin, seed, stamp,
)
from verify_main import counts, parse, replay_window

SCORES = ("short", "mixed")


class LiteralModel:
    def __init__(self, blocks, alphabet):
        self.alphabet = alphabet
        self.counts = {size: Counter() for size in (2, 3, 5, 6)}
        for block in blocks:
            for size, table in self.counts.items():
                # Context counts exclude the final occurrence if it has no successor.
                stop = len(block) - size + (size in (3, 6))
                table.update(block[start:start + size] for start in range(stop))

    def logits(self, before, symbol):
        two = before[-2:]
        short = (self.counts[3][two + symbol] + 1) / (self.counts[2][two] + len(self.alphabet))
        long = short
        if len(before) >= 5:
            five = before[-5:]
            long = (self.counts[6][five + symbol] + 1) / (self.counts[5][five] + len(self.alphabet))
        return math.log(short), math.log(0.5 * short + 0.5 * long)

    def positions(self, body):
        return [(0.0, 0.0), (0.0, 0.0)] + [self.logits(body[:i], body[i]) for i in range(2, len(body))]

    def record(self, packet):
        table = [self.positions(body) for body in packet]
        scores = [math.fsum(pos[i] for body in table for pos in body) for i in range(2)]
        masks = []
        for body in table:
            mask = 0
            for i, (short, mixed) in enumerate(body):
                if mixed - short > EPSILON:
                    mask |= 1 << i
            masks.append(f"{mask:x}")
        return {"scores": scores, "positive": masks}

    def predictions(self, before):
        if len(before) < 2:
            return [[], []]
        rows = [self.logits(before, c) for c in self.alphabet]
        return [[self.alphabet[i] for i, row in enumerate(rows) if max(col) - row[k] <= EPSILON]
                for k, col in enumerate(zip(*rows))]


def expected_selection(records, cutoffs):
    report = {}
    for i, name in enumerate(SCORES):
        vals = [row["scores"][i] for row in records]
        top = sorted(vals, reverse=True)[0] if vals else -math.inf
        report[name] = {"winners": [j for j, v in enumerate(vals) if abs(v - top) <= EPSILON],
                        "accepted": [j for j, v in enumerate(vals) if v >= cutoffs[i] * DENOMINATOR]}
    return report


def replay(book, cal):
    alpha = ALPHABETS[book]
    blocks, digest = parse(book)
    assert digest == cal["book_sha256"]
    blocks = [" ".join("".join(c if c in alpha else " " for c in rune).split()) for rune in blocks]
    model = LiteralModel(blocks[:20], alpha)
    rng = random.Random(seed(book, 0))
    occupied = [set() for _ in range(5)]
    means = []
    for row in cal["samples"]:
        packet = replay_source(blocks[20:25], occupied, row["offsets"], rng, 21)
        means.append([value / DENOMINATOR for value in model.record(packet)["scores"]])
        assert means[-1] == row["means"]
    assert [sorted(column)[6] for column in zip(*means)] == cal["threshold"]
    return blocks, model


def replay_source(blocks, occupied, offsets, rng, offset_base):
    packet = []
    for width, observed in zip(LENGTHS, offsets):
        rune, start, size = replay_window(blocks, occupied, width, rng)
        assert [rune + offset_base, start, size] == observed
        packet.append(blocks[rune][start:start + width])
    return packet


def decode_physical(ring, ciphertext):
    initial = [None] * 83
    for card, site in enumerate(ring["phi"]):
        initial[site] = card
    assert None not in initial
    found = bytearray()
    for message in ciphertext:
        deck = initial.copy()
        for card in message:
            site = deck.index(card)
            if not ring["bank"][site]:
                return None
            found.append(site)
            deck.insert(0, deck.pop())
            a, b = ring["x"][site], ring["y"][site]
            if a >= 0:
                deck[a], deck[b] = deck[b], deck[a]
    return found.hex()


def verify_rings(row, originals, alpha, helpers):
    ring = row["ring"]
    ciphertext = row["ciphertext"]
    vector = bytes.fromhex(row["original_vector"])
    assert helpers["ring_legal"](ring)
    assert helpers["encrypt_ring"](ring, list(bodies(vector))) == ciphertext
    assert decode_physical(ring, ciphertext) == vector.hex()
    names = {site: alpha[i] for site, i in enumerate(ring["lambda_"]) if i >= 0}
    assert ["".join(names[site] for site in body) for body in bodies(vector)] == originals
    audits = Counter(planted=1)
    for kind, witness, emitted in row["proposals"]:
        assert witness[0][0] != witness[1][0]
        for site, first, second in witness:
            assert ring["bank"][site] and (first, second) != (ring["x"][site], ring["y"][site])
        for i, swap in enumerate(witness):
            alone = apply_key(ring, [swap])
            assert helpers["ring_legal"](alone)
            one = decode_physical(alone, ciphertext)
            assert one is not None
            assert (one != vector.hex()) == (i == 0 or kind == 0)
        changed = apply_key(ring, witness)
        assert helpers["ring_legal"](changed)
        independent = decode_physical(changed, ciphertext)
        assert (independent or "-") == emitted
        audits["pairs"] += 1
        if independent is not None:
            assert helpers["encrypt_ring"](changed, list(bodies(bytes.fromhex(independent)))) == ciphertext
            audits["reencodings"] += 1
    return audits


def verify_matching(row, model, alpha):
    ring = row["ring"]
    original_tokens = bytes.fromhex(row["original_vector"])
    names = {site: alpha[i] for site, i in enumerate(ring["lambda_"]) if i >= 0}
    found = {}
    original_score = model.record(row["original"])["scores"][0]
    for i, (_, _, emitted) in enumerate(row["proposals"]):
        if emitted == "-" or emitted == row["original_vector"] or emitted in found:
            continue
        tokens = bytes.fromhex(emitted)
        decoded = ["".join(names[site] for site in body) for body in bodies(tokens)]
        margin = model.record(decoded)["scores"][0] - original_score
        distance = sum(a != b for a, b in zip(original_tokens, tokens))
        found[emitted] = (abs(margin), distance, i, margin, decoded)
    bank = sorted(found.values(), key=lambda entry: entry[:3])
    matched = [entry for entry in bank if entry[0] <= 2.0 + EPSILON][:8]
    assert len(matched) == row["stats"]["matched"]
    assert len(row["alternatives"]) == len(matched or bank[:1])
    for observed, (_, distance, draw, margin, decoded) in zip(row["alternatives"], matched or bank[:1]):
        assert (observed["distance"], observed["draw"], observed["text"]) == (distance, draw, decoded)
        assert abs(observed["margin"] - margin) <= EPSILON
    return len(bank)


def verify_controls(parents, controls, condition, mode):
    if not controls:
        assert condition is None or condition["bounds"] is None
        return None
    assert len(controls) == len(parents) == 2
    b, start, end = condition["body"], *condition["bounds"]
    distances = []
    for original, control in zip(parents, controls):
        assert control not in parents
        assert original[:b] == control[:b] and original[b + 1:] == control[b + 1:]
        a, c = original[b], control[b]
        assert a[:start + 2] == c[:start + 2] and a[end - 2:] == c[end - 2:]
        assert all(counts(a, order) == counts(c, order) for order in (1, 2, 3))
        if mode == "word":
            assert counts("\n".join(sorted(a[start:end].split())), 1) == counts("\n".join(sorted(c[start:end].split())), 1)
            assert sorted(a[start:end].split()) == sorted(c[start:end].split())
        distances.append(sum(x != y for x, y in zip(a, c)))
    assert controls[0] != controls[1]
    return distances


def localized(model, parents):
    a, b, e = first_difference(*parents)
    left, right = parents[0][a], parents[1][a]
    all_positions = [[model.positions(body) for body in packet] for packet in parents]

    def contrast(coords):
        coords = list(coords)
        return [math.fsum(all_positions[0][body][pos][arm] - all_positions[1][body][pos][arm]
                          for body, pos in coords) for arm in range(2)]

    primary = contrast((a, pos) for pos in range(b, e))
    after = contrast((a, pos) for pos in range(e, min(e + 5, len(left))))
    total = contrast((body, pos) for body, text in enumerate(parents[0]) for pos in range(len(text)))
    predictors = [model.predictions(body[:b]) for body in (left, right)]
    unseen = [sum(i >= 5 and not model.counts[6][text[i - 5:i + 1]] for i in range(b, e)) for text in (left, right)]
    return dict(body=a, first=b, end=e, first_margins=primary, downstream=after, total=total,
                added_first=primary[1] - primary[0], added_total=total[1] - total[0],
                labels=[left[b], right[b]], predictions=predictors, unseen=unseen)


def grade(row, shuffled, sealed, cutoffs, model, helpers):
    assert row["case"] == shuffled["case"] == sealed["case"]
    stats = row["stats"]
    legal = [row["original"], *(alternative["text"] for alternative in row["alternatives"])]
    if not stats["matched"]:
        legal = legal[:1]
    result = dict(case=row["case"], offsets=row["offsets"], construction=stats, menus={},
                  rivals=[{k: value for k, value in item.items() if k != "text"} for item in row["alternatives"]])
    possible = legal[:2]
    for mode, menu in shuffled["menus"].items():
        order = row["orders"][mode]
        ordered = [menu[order.index(i)] for i in range(len(menu))]
        assert sorted(order) == list(range(len(menu)))
        distances = None
        if mode == "legal":
            assert ordered == legal
        elif mode == "diagnostic":
            assert ordered == ([row["original"], row["alternatives"][0]["text"]]
                               if row["alternatives"] and not stats["matched"] else [])
        else:
            distances = verify_controls(possible, ordered, row["paired"].get(mode), mode)
        replayed = [model.record(candidate) for candidate in menu]
        recorded = sealed["menus"][mode]
        assert replayed == recorded["records"]
        selection = expected_selection(replayed, cutoffs)
        assert selection == recorded["selection"]
        truth = order.index(0) if order and mode in ("legal", "diagnostic") else None
        by_arm = {}
        for name, entry in selection.items():
            wins = entry["winners"]
            accepted = entry["accepted"]
            by_arm[name] = dict(tied=len(wins) > 1, exact=len(menu) > 1 and truth is not None and wins == [truth],
                                accepted_truth=truth in accepted, accepted_best=any(i in accepted for i in wins),
                                winners=wins)
        result["menus"][mode] = dict(size=len(menu), arms=by_arm, scores=[entry["scores"] for entry in replayed],
                                     distances=distances, origin=truth, pairing=row["paired"].get(mode))
    if len(possible) == 2:
        result["local"] = localized(model, possible)
        result["closest_null_local"] = {}
        for mode in ("word", "euler"):
            if shuffled["menus"][mode]:
                order = row["orders"][mode]
                control = shuffled["menus"][mode][order.index(0)]
                result["closest_null_local"][mode] = localized(model, [possible[0], control])
    alpha = ALPHABETS[row["language"]]
    result["physical"] = verify_rings(row, legal[0], alpha, helpers)
    assert result["construction"].get("distinct", 0) == verify_matching(row, model, alpha)
    return result


def summarize(rows, cutoff):
    cells = {}
    for mode in ("legal", "word", "euler", "diagnostic"):
        menus = [row["menus"][mode] for row in rows]
        cells[mode] = {"available": sum(m["size"] > 1 for m in menus), "candidates": sum(m["size"] for m in menus),
                       "arms": {arm: {k: sum(m["arms"][arm][k] for m in menus)
                                     for k in ("tied", "exact", "accepted_truth", "accepted_best")}
                                for arm in SCORES}}
    original = cells["legal"]["arms"]
    exact, net = original["mixed"]["exact"], original["mixed"]["exact"] - original["short"]["exact"]
    available = min(cells[mode]["available"] for mode in ARMS)
    false = [cells[mode]["arms"]["mixed"]["accepted_best"] for mode in ("word", "euler")]
    caps = sum("cap" in row["construction"] for row in rows) + sum(
        (row["menus"][mode]["pairing"] or {}).get("caps", 0) for row in rows for mode in ("word", "euler"))
    coverage_ok = available >= 20 and original["mixed"]["accepted_truth"] >= 18 and not caps
    passed = coverage_ok and exact >= 18 and net >= 6 and max(false) <= 2
    changes = {f"{a}_only": sum(row["menus"]["legal"]["arms"][a]["exact"] and
                                not row["menus"]["legal"]["arms"][b]["exact"] for row in rows)
               for a, b in (SCORES, SCORES[::-1])}
    local = [row["local"] for row in rows if "local" in row]
    by_gain = {}
    for label, sequence in (("all", local), ("local_match", [r for r in local if abs(r["first_margins"][0]) <= 0.5])):
        by_gain[label] = dict(cases=len(sequence), helps=sum(r["added_first"] > EPSILON for r in sequence),
                             hurts=sum(r["added_first"] < -EPSILON for r in sequence),
                             median_first_gain=statistics.median(r["added_first"] for r in sequence) if sequence else None,
                             median_total_gain=statistics.median(r["added_total"] for r in sequence) if sequence else None,
                             original_first_hit=[sum(r["predictions"][0][m] == [r["labels"][0]] for r in sequence) for m in range(2)],
                             rival_first_hit=[sum(r["predictions"][1][m] == [r["labels"][1]] for r in sequence) for m in range(2)],
                             unseen_first_run=[sum(r["unseen"][i] for r in sequence) for i in range(2)])
    construction, audit = Counter(), Counter()
    retained_exact = [sum(row["menus"]["legal"]["arms"][arm]["exact"] and
                          row["menus"]["legal"]["arms"][arm]["accepted_truth"] for row in rows) for arm in SCORES]
    for row in rows:
        construction.update({key: value for key, value in row["construction"].items()
                             if isinstance(value, (int, float))})
        audit.update(row["physical"])
    return dict(menus=cells, cutoffs=cutoff, construction=dict(construction), audit=dict(audit),
                switches=changes, local=by_gain, false_alarms=false, resource_caps=caps,
                exact_and_retained=retained_exact, adequate=coverage_ok, passes=passed)


def reveal(expected_seal):
    started = time.monotonic()
    seal = BULK / "seal.json"
    assert pin(seal)["sha256"] == expected_seal
    frozen = load(BULK / "freeze.json")
    # The note is intentionally extended after the run. The complete frozen copy is kept separately.
    for record in frozen["inputs"]:
        if record["path"] != "notes/work/WORK_W188.md":
            assert pin(BULK.parent.parent / record["path"]) == record
    sealed = load(seal)
    assert sealed["input"] == pin(BULK / "inputs.json")
    answers = load(BULK / "evaluator.json")
    helpers = historical()
    calibration = load(BULK / "calibration.json")
    editions = {c["language"]: c for c in calibration["editions"]}
    state = {}
    for book, cal in editions.items():
        runes, model = replay(book, cal)
        state[book] = dict(model=model, windows=runes[25:49], occupied=[set() for _ in runes[25:49]],
                           rng=random.Random(seed(book, 1)), keys=random.Random(seed(book, 2)),
                           orders=random.Random(seed(book, 6)), cutoff=cal["threshold"], rows=[])
    inputs = load(BULK / "inputs.json")
    assert len(inputs) == len(answers) == len(sealed["rows"]) == 2 * CASES
    for answer, displayed, scores in zip(answers, inputs, sealed["rows"]):
        edition = state[displayed["language"]]
        assert answer["language"] == displayed["language"]
        original = replay_source(edition["windows"], edition["occupied"], answer["offsets"], edition["rng"], 26)
        assert original == answer["original"]
        alpha = ALPHABETS[answer["language"]]
        ordinary = helpers["single83"](edition["keys"], len(alpha))
        assert helpers["ring_key"](ordinary) == answer["ring"]
        assert helpers["physical"](ordinary, [[alpha.index(c) for c in text] for text in original]) == answer["ciphertext"]
        for order in answer["orders"].values():
            independent = list(range(len(order)))
            edition["orders"].shuffle(independent)
            assert independent == order
        rows = edition["rows"]
        rows.append(grade(answer, displayed, scores, edition["cutoff"], edition["model"], helpers))
    summary = {k: summarize(v["rows"], v["cutoff"]) for k, v in state.items()}
    receipt = dict(utc=stamp(), verify_wall_seconds=time.monotonic() - started,
                   phases={"prepare": load(BULK / "preparation.json")["wall_seconds"],
                           "calibrate": calibration["wall_seconds"], "score": sealed["wall_seconds"]},
                   pins=[pin(BULK / f"{name}.json") for name in ("freeze", "calibration", "inputs", "evaluator", "seal")],
                   summary=summary, rows={k: v["rows"] for k, v in state.items()})
    dump(RESULTS / "primary.json", receipt)
    for k, v in summary.items():
        print(k, v)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("seal_sha256")
    reveal(parser.parse_args().seal_sha256)

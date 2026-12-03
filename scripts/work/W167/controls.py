"""Audit the cutoff and challenge it with tag-valid synthetic controls."""

import itertools
import math
import random
import re
import sys
import unicodedata
from collections import Counter

import gate
import replay
import solver


ARMS = ("natural", "spaces_fixed", "trigrams_fixed")
SEED = 167031
COUNT = 8
AUDIT = gate.BULK / "followup_readability.json"
STATE = gate.BULK / "followup_state.json"
TEXTS = gate.BULK / "followup_anonymous_outputs.json"


def audit_cutoff():
    raw = gate.BOOK.read_text(encoding="utf-8-sig").split("\nRUNE I.\n", 1)[1]
    raw = raw.split("\nEPILOGUE\n", 1)[0].replace("\nBOOK II\n", "\n")
    sections = re.split(r"^RUNE [IVXL]+\.\n", raw, flags=re.MULTILINE)
    texts = [
        " ".join(re.findall("[A-Z]+", unicodedata.normalize("NFC", section.split("\n", 1)[1]).upper()))
        for section in sections
    ]
    assert texts == gate.runes()
    triples, contexts = Counter(), Counter()
    for section in texts[:15]:
        triples.update(section[i:i + 3] for i in range(len(section) - 2))
        contexts.update(section[i:i + 2] for i in range(len(section) - 2))
    alphabet = solver.ALPHABET
    lookup = {
        a + b + c: math.log((triples[a + b + c] + 1) / (contexts[a + b] + len(alphabet)))
        for a, b, c in itertools.product(alphabet, repeat=3)
    }
    artifact = gate.load(gate.SCORE)
    assert list(lookup.values()) == artifact["table"]
    # Explicitly index every legal starting cell, independent of cumulative lookup.
    views = {
        length: [(i, offset) for i in range(15, 20) for offset in range(len(texts[i]) - length + 1)]
        for length in solver.LENGTHS
    }
    rng = random.Random(gate.CALIBRATION_SEED)
    scores = []
    for _ in range(gate.CALIBRATION_DRAWS):
        used, packet = set(), []
        for length in solver.LENGTHS:
            for _ in range(gate.WINDOW_CAP):
                view = views[length]
                rune, start = view[rng.randrange(len(view))]
                positions = {(rune, i) for i in range(start, start + length)}
                if positions.isdisjoint(used):
                    used.update(positions)
                    packet.append(texts[rune][start:start + length])
                    break
            else:
                raise RuntimeError("Independent calibration rejected all window proposals")
        terms = [lookup[text[i:i + 3]] for text in packet for i in range(len(text) - 2)]
        scores.append(math.fsum(terms) / len(terms))
    threshold = sorted(scores)[204]
    assert threshold == artifact["threshold"]
    record = {
        "utc": gate.now(), "runes_checked": len(texts), "table_cells": len(lookup),
        "calibration_packets": len(scores), "threshold": threshold,
        "strictly_below": sum(value < threshold for value in scores),
        "equal": sum(value == threshold for value in scores),
    }
    gate.seal(gate.RESULT / "cutoff_audit.json", record)
    print(record, flush=True)


def scramble_spaces(text, rng):
    letters = [letter for letter in text if letter != " "]
    rng.shuffle(letters)
    tape = iter(letters)
    return "".join(" " if letter == " " else next(tape) for letter in text)


def scramble_trigrams(text, rng):
    alphabet = solver.ALPHABET
    base = len(alphabet)
    index = {symbol: i for i, symbol in enumerate(alphabet)}
    bigrams = [base * index[a] + index[b] for a, b in zip(text, text[1:])]
    shuffled = gate.euler_walk(bigrams, rng)
    return text[0] + "".join(alphabet[code % base] for code in shuffled)


def draw_control(original, key, scramble, rng):
    for attempt in range(1, gate.WINDOW_CAP + 1):
        changed = scramble(original, rng)
        differences = sum(a != b for a, b in zip(original, changed))
        if 4 * differences < len(original):
            continue
        rank_body = gate.source_encode(changed, key)
        if gate.no_doubles(rank_body):
            return changed, rank_body, differences, attempt
    raise RuntimeError(f"No matched control for {scramble.__name__} within the frozen cap")


def trigrams(text):
    return Counter(zip(text, text[1:], text[2:]))


def matched_arms(plant, ranks, control_rng, id_rng):
    key, texts = plant["key"], plant["plaintext"]
    arms, packets = {}, []
    for arm, scramble in zip(ARMS, (None, scramble_spaces, scramble_trigrams)):
        identifier = f"{id_rng.getrandbits(96):024x}"
        if scramble is None:
            comparison, differences, attempts = texts, [0] * len(texts), [0] * len(texts)
            ciphertext = ranks
        else:
            draws = [draw_control(original, key, scramble, random.Random(control_rng.getrandbits(256)))
                     for original in texts]
            comparison, ciphertext, differences, attempts = map(list, zip(*draws))
        for source, altered, original_body, modified_body in zip(texts, comparison, ranks, ciphertext):
            assert Counter(original_body) == Counter(modified_body)
            assert replay.encode(altered, key) == modified_body and gate.no_doubles(modified_body)
            if arm == "spaces_fixed":
                assert [i for i, c in enumerate(source) if c == " "] == [
                    i for i, c in enumerate(altered) if c == " "
                ]
            if arm == "trigrams_fixed":
                assert (source[:2], source[-2:]) == (altered[:2], altered[-2:])
                assert trigrams(altered) == trigrams(source)
        arms[arm] = {"id": identifier, "text": comparison,
                     "differences_by_body": differences, "draws_by_body": attempts}
        packets.append({"id": identifier, "ciphertext": ciphertext})
    return arms, packets


def build():
    timing_case = gate.load(gate.BULK / "development.json")["case"]
    used = [(row["rune"] - 1, row["start"], row["end"]) for row in timing_case["source_windows"]]
    windows = gate.Windows(gate.runes(), 20, 23)
    base = random.Random(SEED)
    rngs = [random.Random(base.getrandbits(256)) for _ in range(5)]
    key_rng, source_rng, control_rng, id_rng, assignment_rng = rngs
    cases, packets = [], []
    for i in range(COUNT):
        width = 5 if i < COUNT // 2 else 6
        try:
            plant, ranks = gate.draw_plant(width, windows, used, key_rng, source_rng)
            arms, trio = matched_arms(plant, ranks, control_rng, id_rng)
        except RuntimeError as error:
            cases.append({"width": width, "construction_failure": str(error)})
            continue
        cases.append({"width": width, "key": plant["key"],
                      "source_windows": plant["source_windows"], "arms": arms})
        packets.extend(trio)
    assert len({packet["id"] for packet in packets}) == len(packets)
    assignment_rng.shuffle(packets)
    return cases, packets


def run():
    cases, packets = build()
    artifact = gate.load(gate.SCORE)
    outputs = {}
    for order, packet in enumerate(packets, 1):
        output, timing = gate.solve(packet)
        verification = gate.verify_packet(packet, output, artifact)
        outputs[packet["id"]] = {"selection": output, "timing": timing, "verification": verification}
        print(order, "of", len(packets), packet["id"], output["status"], flush=True)
    gate.seal(STATE, {"cases": cases, "outputs": outputs})
    gate.seal(TEXTS, [{"id": identifier, "text": row["selection"].get("plaintext")}
                      for identifier, row in outputs.items()])


def grade():
    bank = gate.load(STATE)
    read = gate.load(AUDIT)
    audit = {row["id"]: row["readable_bodies"] for row in read["outputs"]}
    assert read["anonymous_outputs"] == gate.pin(TEXTS)
    assert len(audit) == len(read["outputs"]) and set(audit) == set(bank["outputs"])
    artifact = gate.load(gate.SCORE)
    rows = []
    for case in bank["cases"]:
        if "construction_failure" in case:
            rows.append({**case, "qualifies": False})
            continue
        graded = {}
        for arm in ARMS:
            detail = case["arms"][arm]
            output = bank["outputs"][detail["id"]]
            selected = output["selection"]
            readable = audit[detail["id"]]
            assert readable == sorted(set(readable)) and all(body in range(1, 10) for body in readable)
            assert not readable or "plaintext" in selected
            graded[arm] = {
                "id": detail["id"], "status": selected["status"], "score": selected.get("score"),
                "own_score": replay.score(detail["text"], artifact["table"]),
                "exact_legal_text": detail["text"] == selected.get("plaintext"),
                "unique_text": output["verification"].get("legal_plaintexts") == 1,
                "verified": output["verification"]["pass"], "timing": output["timing"],
                "readable_bodies": readable, "differences_by_body": detail["differences_by_body"],
                "draws_by_body": detail["draws_by_body"],
            }
        a, b, c = (graded[arm] for arm in ARMS)
        assert c["own_score"] == a["own_score"]
        qualifies = (a["status"], b["status"], c["status"]) == ("selected", "abstained", "selected")
        qualifies &= all(row["verified"] and row["exact_legal_text"] for row in graded.values())
        rows.append({"width": case["width"], "qualifies": qualifies, "key": case["key"],
                     "source_windows": case["source_windows"], "arms": graded})
    qualified = sum(row["qualifies"] for row in rows)
    gate.seal(gate.RESULT / "tag_valid_controls.json", {
        "utc": gate.now(), "seed": SEED, "qualified": qualified, "contrast_qualified": qualified >= 6,
        "readability": gate.pin(AUDIT), "anonymous_outputs": gate.pin(TEXTS), "cases": rows,
    })
    print(qualified, "matched triples qualified", flush=True)


if __name__ == "__main__":
    {"cutoff": audit_cutoff, "run": run, "grade": grade}[sys.argv[1]]()

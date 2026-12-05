"""Diagnostic head-masked scoring on the same legal candidates as the gate."""

from collections import Counter, defaultdict
from itertools import product
import math
import sys
from time import process_time

import replay
import samples
import selector
from model import (
    BULK, DEVELOPMENT, LENGTHS, OUT, PACKET_DRAWS, PALETTES, TERMS, encrypt,
    hamming, read, rng_for, utc, write,
)

ARMS = (("control", 0), *product(("head", "interior"), range(26, 29)))
LIMIT = 720
MASKED_TERMS = TERMS - len(LENGTHS)


class NovelStarts(samples.Starts):
    def __init__(self, runos, band, forbidden):
        super().__init__(runos, band)
        self.forbidden = forbidden

    def window(self, head, length, used, rng):
        return super().window(head, length, self.forbidden + used, rng)


def altered(parent, base, arm, rank, starts, seed):
    for proposal in range(1, PACKET_DRAWS + 1):
        lead = rank if arm == "head" else 0
        key = (*base, lead)
        plain = [[lead, *body[1:]] for body in parent["plain"]]
        if arm == "interior":
            for body in plain:
                body[24] = rank
        wire = [encrypt(body, key) for body in plain]
        if samples.full(wire):
            return key, plain, wire, proposal
        if proposal < PACKET_DRAWS:
            parent = samples.plant(starts, (*seed, arm, rank, "retry", proposal), base=base)
    raise samples.Exhausted("Perturbation full-palette proposal cap")


def rate_by_tables(text, tables):
    scores = {}
    tails = [body[1:] for body in text]
    maximum = max(map(max, tails))
    tokens = [quad for row in tails for quad in zip(row, row[1:], row[2:], row[3:])]
    assert len(tokens) == MASKED_TERMS
    for language, size in PALETTES.items():
        if maximum < size:
            table, unseen = tables[language]
            probabilities = [table.get(token, table.get(token[:3], unseen)) for token in tokens]
            scores[language] = math.fsum(probabilities) / MASKED_TERMS
    return scores


def rate_direct(text, counts):
    scores = {}
    for language, size in PALETTES.items():
        if any(rank >= size for body in text for rank in body[1:]):
            continue
        quads, prefixes = counts[language]
        all_terms = []
        for body in text:
            for index in range(1, len(body) - 3):
                word = tuple(body[index:index + 4])
                all_terms.append(math.log((quads[word] + 1) / (size + prefixes[word[:3]])))
        assert len(all_terms) == MASKED_TERMS
        scores[language] = math.fsum(all_terms) / MASKED_TERMS
    return scores


def masked_decision(census, tables, counts):
    classes = {}
    for key, text in sorted(census.items()):
        fingerprint = tuple(map(bytes, text))
        if fingerprint not in classes:
            scores = rate_by_tables(text, tables)
            assert scores == rate_direct(text, counts)
            language = max(scores, key=scores.get)
            classes[fingerprint] = {"key": key, "text": text, "score": scores[language],
                                    "language": language}
    ranked = list(classes.values())
    decision, offer = selector.decide(ranked)
    winner = sorted(ranked, key=lambda row: row["score"], reverse=True)
    if not winner:
        assert decision == "empty"
    elif len(winner) > 1 and winner[0]["score"] == winner[1]["score"]:
        assert decision == "tie" and offer is None
    else:
        assert decision == "selected" and offer == winner[0]
    return decision, offer


def run(language):
    begin = process_time()
    head_receipt = read(OUT / f"head_pressure_{language}.json")
    bank = [(k, a, b) for a, b, offsets in head_receipt["bank"] for k in offsets]
    assert len(bank) == len(set(bank)) == 108
    books = samples.load_books()
    raw_counts = samples.counts_for(books)
    tables, counts = selector.tables_for(raw_counts), replay.model_for(raw_counts)
    development = read(BULK / "development.json")
    intervals = [interval for i, plant in enumerate(development)
                 if (i < 2) == (language == "EN") for interval in plant["windows"]]
    report = defaultdict(Counter)
    changes = defaultdict(Counter)
    evidence = []
    cap = False
    for band in DEVELOPMENT:
        starts = NovelStarts(books[language], band, intervals)
        for base in bank:
            if process_time() - begin >= LIMIT:
                cap = True
                break
            seed = ("masked-score-diagnostic", language, band.start, base)
            parent = None
            try:
                parent = samples.plant(starts, seed, base=base)
            except samples.Exhausted:
                pass
            for arm, rank in ARMS:
                label = f"{band.start}-{arm}-{rank}"
                row = report[label]
                row["attempted"] += 1
                if parent is None:
                    row["source_cap"] += 1
                    continue
                try:
                    key, text, wire, _ = altered(parent, base, arm, rank, starts, seed)
                except samples.Exhausted:
                    row["source_cap"] += 1
                    continue
                frozen = selector.solve(wire, tables)
                if frozen["decision"] == "cap":
                    row["solve_cap"] += 1
                    continue
                census = replay.check(wire, frozen, counts)
                assert census[key] == text
                decision, other = masked_decision(census, tables, counts)
                if other is not None:
                    assert [replay.emit(body, other["key"]) for body in other["text"]] == wire
                row["complete"] += 1
                errors = []
                for rule, offer, outcome in (("original", frozen["offer"], frozen["decision"]),
                                              ("masked", other, decision)):
                    row[f"{rule}_{outcome}"] += 1
                    if offer is None:
                        errors.append(None)
                        continue
                    distance = hamming(text, offer["text"])
                    row[f"{rule}_exact"] += int(distance == 0)
                    row[f"{rule}_wrong_head"] += int(offer["key"][-1] != key[-1])
                    row[f"{rule}_selected_{offer['language']}"] += 1
                    errors.append(distance)
                changes[label][tuple(errors)] += 1
                if errors[0] == 0 and errors[1] != 0:
                    evidence.append({"band": band.start, "base": base, "arm": arm, "rank": rank,
                                     "from_exact_to": errors[1]})
        if cap:
            break
        print(f"{language}: score comparison through runo {band.stop - 1}", flush=True)
    write(OUT / f"masked_score_{language}.json", {
        "utc": utc(), "cpu_seconds": process_time() - begin, "capped": cap,
        "masked_terms": MASKED_TERMS, "counts": dict(report),
        "paired_distance": {label: sorted(rows.items(), key=lambda row: str(row[0]))
                            for label, rows in changes.items()},
        "lost_exact_examples": evidence[:12],
    })


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in PALETTES:
        raise SystemExit("Supply EN or FI.")
    run(sys.argv[1])

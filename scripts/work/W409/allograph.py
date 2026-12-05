"""Compare a two-letter edge abbreviation with a one-letter contextual allograph."""

import argparse
from collections import Counter, defaultdict
from itertools import accumulate
import json
from pathlib import Path
from time import perf_counter

from power import BULK, decide, hash_file, protocol_hash, read, save


HEADER = "### Follow-up 2 — Test edge allographs as a rival explanation"
SPLITS = ((6, 3), (6, 6))
STAGE = "allograph"
OUT = BULK.parents[1] / "results/work/W409"


def build():
    from audit import seeded
    from generate import load_words, transmit

    protocol = protocol_hash(HEADER)
    power = read("power_answers")
    power_views = read("power_views")
    lookup = {tuple(keys): ticket for ticket, keys in power["lookup"].items()}
    bank = []
    for edition, record in power["editions"].items():
        corpus, _ = load_words(edition)
        for packet, truth in enumerate(record["packets"]):
            encoded = []
            for (runo, lo, _), body in zip(truth["roots"], truth["doses"]["50"]):
                words = [list(word) for word in corpus[runo][lo:lo + body["words"]]]
                for index, start, tag in body["edge"]:
                    words[index][start + (tag[0] == "S")] = tag
                encoded.append(transmit(words, truth["naming"]))
            bank.append(((edition, packet, "compressed"), power_views[lookup[edition, packet, 50, "edge"]]))
            bank.append(((edition, packet, "allograph"), encoded))
    seeded(STAGE, "tickets").shuffle(bank)
    views, names = {}, {}
    for index, (conditions, tape) in enumerate(bank):
        ticket = f"t{index:03d}"
        views[ticket] = tape
        names[ticket] = conditions
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "protocol_sha256": protocol})
    print(f"wrote {len(views)} paired abbreviation/allograph tickets")


def score():
    views = read(f"{STAGE}_views")
    rows = {ticket: [decide(tape, train, test) for train, test in SPLITS] for ticket, tape in views.items()}
    checksum = save(f"{STAGE}_scores", rows)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(rows)})
    print(f"sealed {len(rows)} predictions: {checksum}")


def finish():
    from audit import actual_score, alternate_ranks, seeded, source, word_slices
    from power_audit import checksums, tally_side

    start = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    view, scores = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    annotations = read(f"{STAGE}_answers")
    power = read("power_answers")
    assert annotations["protocol_sha256"] == protocol_hash(HEADER)
    inventory = {tuple(parts): ticket for ticket, parts in annotations["lookup"].items()}
    order = [(ed, i, arm) for ed in ("EN", "FI") for i in range(16) for arm in ("compressed", "allograph")]
    seeded(STAGE, "tickets").shuffle(order)
    assert list(inventory) == order
    rows, counts = [], defaultdict(Counter)
    for edition, record in power["editions"].items():
        corpus, pin = source(edition)
        assert pin == record["sha256"]
        vocabulary = {word for section in range(1, 17) for word in corpus[section]}
        original_types, shortened_types = set(), set()
        for packet, truth in enumerate(record["packets"]):
            mapping = truth["naming"]
            inverse = {label: tag for tag, label in mapping.items()}
            expansions = {f"{side}{i}": pair for side, pairs in zip("PS", record["inventory"])
                          for i, (pair, _) in enumerate(pairs)}
            single = {tag: pair[tag[0] == "S"] for tag, pair in expansions.items()}
            tapes = {arm: view[inventory[edition, packet, arm]] for arm in ("compressed", "allograph")}
            for body, (runo, lo, _) in enumerate(truth["roots"]):
                annotations_body = truth["doses"]["50"][body]
                raw = corpus[runo][lo:lo + annotations_body["words"]]
                compressed, allographed = (word_slices(tapes[arm][body]) for arm in ("compressed", "allograph"))
                local = defaultdict(list)
                for i, offset, tag in annotations_body["edge"]:
                    local[i].append((offset, tag))
                assert tapes["allograph"][body][1] == list(accumulate(map(len, raw)))
                assert len(raw) == len(compressed) == len(allographed)
                for index, (word, abbreviated, rival) in enumerate(zip(raw, compressed, allographed)):
                    counter = counts[edition]
                    decoded_abbreviation = [inverse[label] for label in abbreviated]
                    decoded_rival = [inverse[label] for label in rival]
                    assert "".join(expansions.get(label, label) for label in decoded_abbreviation) == word
                    assert "".join(single.get(label, label) for label in decoded_rival) == word
                    scheduled = {tag: offset + (tag[0] == "S") for offset, tag in local[index]}
                    assert {label: pos for pos, label in enumerate(decoded_rival) if label in single} == scheduled
                    omitted = {offset + (tag[0] == "P") for offset, tag in local[index]}
                    short = "".join(ch for pos, ch in enumerate(word) if pos not in omitted)
                    shorten_then_recode = [label for pos, label in enumerate(rival) if pos not in omitted]
                    assert shorten_then_recode == abbreviated
                    assert "".join(single.get(label, label) for label in decoded_abbreviation) == short
                    counter.update({"compared_words": 1, "marks": len(scheduled), "compressed_tokens": len(abbreviated),
                                    "allograph_tokens": len(rival), "compared_marked_words": bool(scheduled)})
                    if scheduled:
                        counter.update({"original_vocab_hits": word in vocabulary, "shortened_vocab_hits": short in vocabulary})
                        original_types.add(word)
                        shortened_types.add(short)
            gold = [[value for key, value in mapping.items() if key in expansions and key[0] == side] for side in "PS"]
            for arm, tape in tapes.items():
                ticket = inventory[edition, packet, arm]
                parsed = [word_slices(frame) for frame in tape]
                for split, recorded in zip(SPLITS, scores[ticket]):
                    train, test = split
                    training = [word for body in parsed[:train] for word in body]
                    testing = [word for body in parsed[train:train + test] for word in body]
                    independent = [actual_score(testing, alternate_ranks(training, first), first) for first in (True, False)]
                    assert independent == recorded
                    rows.append({"edition": edition, "packet": packet, "arm": arm, "split": split,
                                 "sides": [tally_side(side, labels) for side, labels in zip(recorded, gold)]})
        counts[edition].update({"original_types": len(original_types), "original_types_in_vocab": len(original_types & vocabulary),
                                "shortened_types": len(shortened_types), "shortened_types_in_vocab": len(shortened_types & vocabulary)})
    summary = []
    for edition in ("EN", "FI"):
        for split in SPLITS:
            for arm in ("compressed", "allograph"):
                group = [row for row in rows if (row["edition"], row["split"], row["arm"]) == (edition, split, arm)]
                result = [sum(row["sides"][i]["call"] for row in group) for i in range(2)]
                result.append(sum(all(side["call"] for side in row["sides"]) for row in group))
                supported = sum(all(side["call"] and side["true_hits"] for side in row["sides"]) for row in group)
                summary.append({"edition": edition, "arm": arm, "split": split, "calls": result, "truth_supported_joint": supported})
                print(edition, split, arm, result, supported)
    report = {"seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "protocol_sha256": annotations["protocol_sha256"], "lexical_and_replay_counts": counts,
              "summary": summary, "rows": rows, "replayed_tickets": len(view), "audit_seconds": perf_counter() - start}
    (OUT / f"{STAGE}.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print("finite lexical census", dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": finish}[parser.parse_args().stage]()

"""Frozen transfer of the marked-edge assay into two pinned Grimm texts."""

import argparse
from itertools import groupby, product
import json
from pathlib import Path
import random
import re
import sys
from time import perf_counter
import unicodedata

from power import ARMS, BULK, decide, hash_file, plan_body, protocol_hash, read, save


ROOT = BULK.parents[1]
OUT = ROOT / "results/work/W409"
STAGE = "prose"
HEADER = "### Follow-up 6 — Transfer the fixed 6/6 rule from epic verse to prose"
REGIMES = ("epic", "prose")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113, 98, 102, 117)
SOURCE_FILES = {"EN": (BULK / "prose_pg2591.txt", 560164, "377ebb8ca06cd8bc0b1015ddb54766c44f50dece731c53bb030f1cc00f54092a"),
                "FI": (ROOT / "data/raw/gutenberg_45046_finnish.txt", 539923, "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2")}


def rng(*parts):
    return random.Random(":".join(str(item) for item in (20261203409, STAGE) + parts))


def read_corpus(edition):
    path, size, pin = SOURCE_FILES[edition]
    assert (path.stat().st_size, hash_file(path)) == (size, pin)
    return path.read_text(encoding="utf-8-sig"), pin


def generate_source(edition):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W363"))
    from local_corpus import english_tales, finnish_tales

    raw, pin = read_corpus(edition)
    parser = english_tales if edition == "EN" else finnish_tales
    return {i: paragraph.split() for i, paragraph in enumerate(parser(raw.splitlines()), 1)}, pin


def build():
    from generate import codebook, inventory, load_words, named_map, sample_envelopes

    freeze = protocol_hash(HEADER)
    rows, records = [], {regime: {} for regime in REGIMES}
    for edition in ("EN", "FI"):
        stories, pin = generate_source(edition)
        roots = sample_envelopes(stories, rng("roots", edition), 16 * len(LENGTHS),
                                 runos=range(17, len(stories) + 1), letters=172)
        inventories = {"epic": inventory(load_words(edition)[0]), "prose": inventory(stories)}
        for regime in REGIMES:
            records[regime][edition] = {"sha256": pin, "inventory": inventories[regime], "packets": []}
        for packet in range(16):
            anchors = roots[packet * len(LENGTHS):(packet + 1) * len(LENGTHS)]
            for regime in REGIMES:
                code = codebook(inventories[regime])
                naming = named_map(stories, code, rng(regime, "naming", edition, packet))
                info = {"roots": anchors, "naming": naming, "doses": {50: []}}
                records[regime][edition]["packets"].append(info)
                tapes = {arm: [] for arm in ARMS}
                for body, (nominal, (chapter, lo, hi)) in enumerate(zip(LENGTHS, anchors)):
                    frames, item = plan_body(stories[chapter][lo:hi], edition, packet, body, 50, nominal, code, naming,
                                             draw=lambda *args: rng(regime, *args))
                    info["doses"][50].append(item)
                    for arm, frame in frames.items():
                        tapes[arm].append(frame)
                rows.extend(((edition, packet, regime, arm), tapes[arm]) for arm in ARMS)
    rng("tickets").shuffle(rows)
    views, names = {}, {}
    for i, (conditions, tape) in enumerate(rows):
        name = f"t{i:03d}"
        views[name] = tape
        names[name] = conditions
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "records": records, "protocol_sha256": freeze})
    print(f"wrote {len(views)} opaque prose packets")


def score():
    views = read(f"{STAGE}_views")
    scores = {ticket: decide(tape, 6, 6) for ticket, tape in views.items()}
    checksum = save(f"{STAGE}_scores", scores)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": checksum,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(scores)})
    print(f"sealed {len(scores)} predictions: {checksum}")


def independent_prose(edition):
    raw, pin = read_corpus(edition)
    sections = []
    if edition == "EN":
        lines = raw.splitlines()
        for line in lines[lines.index("THE GOLDEN BIRD"):]:
            if line.startswith("*** END OF THE PROJECT GUTENBERG"):
                break
            if line in {"FIRST STORY", "SECOND STORY"} or line.startswith(("1. HOW ", "2. HOW ", "3. HOW ")):
                continue
            if line and line[0].isalpha() and line.isupper():
                sections.append([])
            elif sections:
                sections[-1].append(line)
        assert len(sections) == 62
    else:
        main = raw.split("End of Project Gutenberg's ", 1)[0]
        fields = re.split(r"(?m)^(\d+)\.$", main)
        assert [int(number) for number in fields[1::2]] == list(range(1, 51))
        sections = [re.split(r"\n[ \t]*\n", tail.strip(), maxsplit=1)[1].splitlines() for tail in fields[2::2]]
    words = {}
    for number, lines in enumerate(sections, 1):
        normalized = unicodedata.normalize("NFC", "\n".join(lines)).upper()
        words[number] = ["".join(chunk) for alpha, chunk in groupby(normalized, str.isalpha) if alpha]
        assert words[number]
    return words, pin


def audit():
    from audit import actual_score, alternate_ranks, ranked_units, replay_sources, seeded, source, word_slices
    from power_audit import checksums, tally_side

    begin = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    views, scores = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    answers = read(f"{STAGE}_answers")
    assert protocol_hash(HEADER) == answers["protocol_sha256"]
    sequence = list(product(("EN", "FI"), range(16), REGIMES, ARMS))
    seeded(STAGE, "tickets").shuffle(sequence)
    assert [tuple(items) for items in answers["lookup"].values()] == sequence
    recounts = {}
    for regime in REGIMES:
        rows = { (edition, packet, 50, arm): ticket for ticket, (edition, packet, name, arm) in answers["lookup"].items()
                 if regime == name }
        counters = replay_sources(answers["records"][regime], rows, views, stage=f"{STAGE}:{regime}",
                                  root_stage=STAGE, body_lengths=LENGTHS, doses=(50,), natural=True, minimum=172,
                                  corpus_loader=independent_prose, inventory_loader=(
                                      (lambda edition: ranked_units(source(edition)[0])) if regime == "epic" else None))
        recounts[regime] = {edition: result for (edition, _), result in counters.items()}
    tickets = []
    for ticket, (edition, packet, regime, arm) in answers["lookup"].items():
        truth = answers["records"][regime][edition]["packets"][packet]
        other = answers["records"][REGIMES[1 - REGIMES.index(regime)]][edition]["packets"][packet]
        assert truth["roots"] == other["roots"]
        training = [word for body in views[ticket][:6] for word in word_slices(body)]
        testing = [word for body in views[ticket][6:] for word in word_slices(body)]
        independent = [actual_score(testing, alternate_ranks(training, first), first) for first in (True, False)]
        assert scores[ticket] == independent
        gold = [{symbol for key, symbol in truth["naming"].items() if len(key) > 1 and key[0] == side} for side in "PS"]
        sides = [tally_side(score, labels) for score, labels in zip(independent, gold)]
        available = [sum(label in labels for word in testing for label in word) for labels in gold]
        tickets.append({"edition": edition, "packet": packet, "regime": regime, "arm": arm, "sides": sides, "potential_hits": available})
    summary = []
    for edition, regime in product(("EN", "FI"), REGIMES):
        arms = {}
        for arm in ARMS:
            active = [ticket for ticket in tickets if (ticket["edition"], ticket["regime"], ticket["arm"]) == (edition, regime, arm)]
            counts = {"calls": [sum(item["sides"][i]["call"] for item in active) for i in range(2)],
                      "joint": sum(all(side["call"] for side in row["sides"]) for row in active),
                      "supported": sum(all(side["call"] and side["true_hits"] for side in row["sides"]) for row in active),
                      "potential_hits": [sum(row["potential_hits"][i] for row in active) for i in range(2)]}
            arms[arm] = counts
        passed = arms["edge"]["supported"] >= 12 and all(arms[arm]["joint"] <= 2 for arm in ARMS[1:])
        record = {"edition": edition, "regime": regime, "arms": arms, "scope_pass": passed}
        summary.append(record)
        print(edition, regime, arms["edge"], [arms[arm]["joint"] for arm in ARMS[1:]], passed)
    report = {"seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "protocol_sha256": answers["protocol_sha256"], "replayed_tickets": len(tickets), "audited_bodies": 12 * len(tickets),
              "source_counts": recounts, "source_pins": {ed: {"bytes": item[1], "sha256": item[2]} for ed, item in SOURCE_FILES.items()},
              "inventories": {regime: {ed: item["inventory"] for ed, item in reg.items()} for regime, reg in answers["records"].items()},
              "summary": summary, "rows": tickets, "audit_seconds": perf_counter() - begin}
    (OUT / f"{STAGE}.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": audit}[parser.parse_args().stage]()

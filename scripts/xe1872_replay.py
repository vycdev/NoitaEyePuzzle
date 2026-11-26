"""Replay archived practice scores before admitting any Eye score."""
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from time import process_time
from unittest.mock import patch

import vd1852_setup
from cf1856_setup import digest as digest_bytes
from el1774_model import Practice
from fd1847_setup import book_for, digest, has_trailer, make_packet, source_inputs
from nj1775_model import bank
from sa1800_model import emitted_destination, full_moves
from sa1800_sources import read_book, split_book
from sa1800_stat import placement
from vd1852_run import score_packet
from vd1852_setup import Sources, practice_deck
from xe1872_runtime import OUT, check_time, read, write
from xe1872_scoring import (
    COUNT, FORK, FORK_OLD, MEMBER, RESIDUE, RETURN, VALUE, WINDOW,
    count_design, countfield, fork_design, forkdrift, residue, residue_design,
    residue_result, return_design, return_result, tail, value_design,
)

LANGUAGES = ("en", "fi")
SCRATCH = OUT / "generated"


def replay_fork():
    _, geometry, design = fork_design()
    specs, books = source_inputs()
    practice = Practice(geometry["frame"], books)
    columns = ("count", "tail", "critical_count", "exceedances")
    old = read(f"{FORK_OLD}/DEVELOPMENT.json")
    parent = read("forkdrift_1847_20261126/PILOT.json")
    fresh = read(f"{FORK}/PILOT.json")
    rows = []
    for step, cohort, receipt, sources in (
        (1848, "old_pilot", old["records"], parent["fresh_source_records"]),
        (1850, None, fresh["records"], fresh["fresh_sources"]),
    ):
        for lang in LANGUAGES:
            source = next(r for r in sources if r["lang"] == lang and r["index"] == 0)
            expected = next(r for r in receipt if r["lang"] == lang and r["index"] == 0
                            and r["law"] == "L1249" and r.get("cohort") == cohort)
            spec = book_for(specs, lang, 0)
            seeds = source["seeds"]
            text, offsets = practice.source(spec, seeds["text"])
            assert spec["id"] == source["book"] and offsets == source["offset"]
            assert digest(text) == source["source_sha256"]
            readers = bank("no-adjacent", seeds["readers"])
            trailer = seeds["trailer"] if has_trailer(0) else None
            deck, audit = make_packet(text, practice, readers, "L1249", seeds["key"], trailer, check_time)
            assert audit["glyph_sha256"] == expected["glyph_sha256"]
            assert audit["key_sha256"] in source["key_sha256s"]
            observed = forkdrift.score(deck, design)
            expected_score = expected["scores"][forkdrift.SELECTED] if step == 1848 else expected["score"]
            assert observed == expected_score
            rows.append(dict(step=step, case=f"L1249/{lang}/0", glyph_sha256=audit["glyph_sha256"],
                             score={key: observed[key] for key in columns},
                             histogram_sha256=digest(observed["null_histogram"])))
    return rows


def replay_value():
    protocol, maxima, frame, menu, scan = value_design()
    pilot = read(f"{VALUE}/PILOT.json")
    source = Sources(frame, protocol["pilot_books"])
    rows = []
    for lang in LANGUAGES:
        label = f"fresh_ordered/{lang}/L1249/0"
        archived = next(row for row in pilot["records"] if row["tag"] == label)
        with patch.object(vd1852_setup, "check", check_time):
            text, provenance = source.packet(label, lang, 0, unique=True)
            assert provenance == archived["source"]
            bodies, meta = practice_deck(text, label, "L1249", frame, menu, ordered=True)
        assert meta["ciphertext_sha256"] == archived["ciphertext_sha256"]
        depth = protocol["k"]
        observed = score_packet(scan, bodies, (depth,), meta,
                                audit=bool(archived["score"][str(depth)]["audit_cells"]))[depth]
        assert observed == archived["score"][str(depth)]
        assert tail(observed["maximum"], maxima) == archived["tail"]
        rows.append(dict(case=label, ciphertext_sha256=meta["ciphertext_sha256"],
                         score=observed, tail=archived["tail"]))
    return rows


def replay_residue():
    pairs, column, archive, refs = residue_design()
    practice = residue.Practice()
    pilot = read(f"{RESIDUE}/STAGE2.json")
    rows = []
    for lang in LANGUAGES:
        case, cell = f"pilot/{lang}/0/L1249", f"{lang}/L1249"
        seal = next(row for row in pilot["pilot_seals"] if row["tag"] == case)
        label, _ = case.rsplit("/", 1)
        text, offsets = practice.source(label, seal["book"])
        assert offsets == seal["offsets"] and residue.digest_rows(text) == seal["text_sha256"]
        bodies, _ = practice.plant("L1249", text, case)
        assert residue.digest_rows(bodies) == seal["cipher_sha256"]
        observed = residue_result(bodies, pairs, refs, column)
        assert [observed["agreeing"], observed["pairs"]] == list(archive["pilot"][cell][0][column])
        assert observed["flag"] == pilot["grades"][str(WINDOW)]["calls"][cell][0]
        rows.append(dict(case=case, ciphertext_sha256=seal["cipher_sha256"], **observed))
    return rows


@cache
def return_practice(stage):
    books = read(f"{RETURN}/SOURCES.json")["selected"]
    sources = {spec["id"]: split_book(read_book(spec, SCRATCH), stage)
               for lang in LANGUAGES for spec in books[lang]}
    frame = read("commtrim_1761_20261125/PROTOCOL.json")["framing"]
    return Practice(frame, sources), books


def return_seed(*parts):
    label = "/".join(("SITEANCHOR1800", *map(str, parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def return_deck(stage, lang, index, layout):
    # Use step 1800's accepted_member/member_draw seed schedule and first
    # zero-double rule. The historical runner writes to its old work directory
    # on import, so use the same model here under our own task path.
    practice, books = return_practice(stage)
    spec = books[lang][index % len(books[lang])]
    text, offsets = practice.source(spec, return_seed(stage, lang, index, "prose"))
    for attempt in range(4096):
        check_time()
        readers = bank(layout, return_seed(stage, lang, layout, index, attempt, "bank"))
        destinations = [emitted_destination(MEMBER, r) for r in readers]
        if any(destinations[a] == readers[b] for body in text for a, b in zip(body, body[1:])):
            continue
        reset = Random(return_seed(stage, lang, index, attempt, "naming")).sample(range(83), 83)
        bodies = practice.replay(text, reset, full_moves(MEMBER, readers), readers)
        assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
        return bodies, attempt + 1, dict(book=spec["id"], offsets=offsets)
    raise RuntimeError(f"No zero-double deck after 4096 attempts for {stage}/{lang}/{index}")


def replay_return():
    spec, possible, controls = return_design()
    pilot = read(f"{RETURN}/STAGE2.json")
    rows = []
    for lang in LANGUAGES:
        expected = next(row for row in pilot["cases"]
                        if (row["member"], row["language"], row["index"]) == (MEMBER, lang, 0))
        deck, attempts, source = return_deck(2, lang, 0, spec["layout"])
        assert attempts == expected["key_attempts"] and source == expected["source"]
        counts, value = return_result(deck, spec, possible)
        assert counts == expected["plant"]["profile"] and value == expected["plant"]["score"]
        comparisons = {law: placement(value, controls[f"{lang}/{law}"]) for law in ("L1249", "W4")}
        assert comparisons == expected["plant"]["comparisons"]
        rows.append(dict(case=f"{MEMBER}/{lang}/0", score=value, comparisons=comparisons,
                         ciphertext_sha256=digest(deck), key_attempts=attempts))
    return rows


def return_bank():
    spec, possible, _ = return_design()
    cells = {}
    for lang in LANGUAGES:
        scores, attempts, profiles = [], [], []
        for index in range(200):
            deck, tries, _ = return_deck(3, lang, index, spec["layout"])
            counts, value = return_result(deck, spec, possible)
            profiles.append(counts)
            scores.append(value)
            attempts.append(tries)
        cells[lang] = dict(scores=scores, attempts=attempts, profiles_sha256=sha256(
            json.dumps(profiles, separators=(",", ":")).encode()).hexdigest())
    write("return_bank", dict(member=MEMBER, stage=3, decks_per_language=200,
                              seed_namespace="SITEANCHOR1800", cells=cells))


def replay_count():
    protocol = read(f"{COUNT}/PROTOCOL.json")
    menu = read(f"{COUNT}/MENU.json")
    pilot = read(f"{COUNT}/PILOT.json")
    reference = read(f"{COUNT}/STAGE1.json")
    frame = read(f"{COUNT}/STAGE0.json")
    rules, selectors, histogram = count_design()

    def packets(pin):
        path = Path(pin["path"])
        payload = path.read_bytes()
        assert len(payload) == pin["bytes"] and digest_bytes(payload) == pin["sha256"]
        return [json.loads(line) for line in payload.splitlines()]

    builder = countfield.Passages(protocol, frame["forks"])
    for row in packets(reference["book_receipt"]):
        builder.used.update(identity for _, identity in row["source_draws"])
    assert len(builder.used) == reference["distinct_book_fragments"]
    original = {row["label"]: row for row in packets(pilot["packet_receipt"])}
    options = {row["id"]: row for row in menu["templates"]}
    rows = []
    for index in range(2):
        packet = builder.packet("A", index, options)
        label = packet["label"]
        assert json.loads(json.dumps(packet)) == original[label]
        observed = countfield.evaluate(rules, selectors, histogram, packet)
        assert observed == next(row for row in pilot["records"] if row["label"] == label)
        rows.append(dict(case=label, score=observed["maximum"], tails=observed["tests"],
                         packet_sha256=digest(packet)))
    return rows


if __name__ == "__main__":
    import argparse
    import resource
    import traceback

    parser = argparse.ArgumentParser()
    parser.add_argument("score", choices=("fork", "value", "residue", "return", "count"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (450, 460))
    replay = {"fork": replay_fork, "value": replay_value, "residue": replay_residue,
              "return": replay_return, "count": replay_count}[args.score]
    try:
        rows = replay()
        if args.score == "return":
            return_bank()
    except Exception:
        traceback.print_exc()
        raise
    write(f"replay_{args.score}", dict(status="EXACT", rows=rows, cpu_seconds=process_time()))

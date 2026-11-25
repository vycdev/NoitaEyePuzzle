"""Soundness checks and archived regression on public-source practice packets."""

from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, pin, read, verify, write
import lw1780_data as generator
from lw1780_layout import physical
from s83_1739_work import proposal_inputs
from sc1409_replay_io import text_hash
from se1731_panel import checked
import wr1784_rule as rule
from wr1784_runtime import CUTS, PRIOR, PRIOR_WORK, begin, checkpoint, export_root, wait, worker

FLOOR = ROOT / "results/sealw4840_1777_20261125"
PANEL = ROOT / "results/hiddenw4_1772_20261125/SEALED_INPUTS.json"
DIAGNOSTIC = PRIOR / "STAGE3.json"
ARCHIVED = {
    "en-A": (PRIOR, PRIOR_WORK, "en-A"),
    "fi-A": (PRIOR, PRIOR_WORK, "fi-A"),
    "en-A-shuffle": (PRIOR, PRIOR_WORK, "en-A-shuffle"),
    "en1": (FLOOR, ROOT / "generated/sealw4840_1777", "en1"),
}


def archive(tag):
    results, _, case = ARCHIVED[tag]
    decision = read(results / f"DECISION_{case}.json")
    assert decision["fixed_starts_completed"] == 19
    origin = "en-A" if tag == "en-A-shuffle" else tag
    book_results, _, source_tag = ARCHIVED[origin]
    source_decision = read(book_results / f"DECISION_{source_tag}.json")
    starts = read(checked(source_decision["state"]))["starts"]
    assert len(starts) == 19
    candidates = [checked(row["proposal"]) for _, row in sorted(starts.items(), key=lambda v: int(v[0]))]
    return decision, checked(decision["packet"]), candidates


def truth(tag):
    if tag != "en1":
        return read(checked(read(PRIOR / "INTAKE.json")["answers"][tag]))
    # The earlier evaluator remains locked. Its opened replay published the
    # physical witness and every difference from the planted plaintext.
    record = read(DIAGNOSTIC)
    witness = read(checked(record["output"]))["key"]
    text = [row.copy() for row in witness["plaintext"]]
    assert text_hash(text) == record["certificate"]["text_sha256"]
    for m, i, planted, found in record["certificate"]["residuals"]:
        assert text[m][i] == found
        text[m][i] = planted
    assert sum(map(len, text)) == 1027
    return {"plaintext": text}


def grade(packet, key, answer):
    replay = physical(packet, key, frozen_law=False)
    if "T" in answer:
        physical(packet, answer, frozen_law=False)
    residuals = [[m, i, want, got]
                 for m, (planted, found) in enumerate(zip(answer["plaintext"], key["plaintext"], strict=True))
                 for i, (want, got) in enumerate(zip(planted, found, strict=True)) if want != got]
    correct = 1027 - len(residuals)
    return dict(**replay, correct=correct, qualifies=correct >= 1007, residuals=residuals,
                ciphertext_equivalent=True, text_sha256=text_hash(key["plaintext"]))


def derive(master, label):
    digest = sha256(f"W4REPAIR_1784/{master}/{label}".encode()).digest()[:16]
    return (1 << 128) | int.from_bytes(digest, "big")


def draw(model, book, seed, layout="no-adjacent"):
    from nj1775_model import bank

    with patch.multiple(generator, derive=derive, bank=lambda _, s: bank(layout, s)):
        return generator.draw(model, book, seed, CUTS)


def check_clauses(packet, truth, coverage):
    # Exercise the same clause producer used by the SAT reader. A recording
    # formula checks the actual generated clause under the planted assignment.
    from types import SimpleNamespace

    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    rows = truth["T"]
    false = -1
    arc_ids = {(x, y): 2 + x*a + y for x in range(a) for y in range(a)}
    actual = {arc_ids[x, y] for x in range(a) for y in range(a)
              if (rows[x][sites[y]] + 1) % n == sites[x]}
    old = [SimpleNamespace(inverse=[{} for _ in range(n)]) for _ in range(a)]
    for (x, y), lit in arc_ids.items():
        old[x].inverse[sites[y]][sites[x]] = lit
    pool = SimpleNamespace(moves=old, readers=sites, false=false)
    forced = rule.bans(packet["crib"], packet["ciphertext"], a)
    for x, row in enumerate(rows):
        assert rule.row_legal(row, x, sites, n, forced[x])
        coverage["planted_rows_admitted"] += 1
        coverage["old_rejected_rows"] += any(arc_ids[x, y] in actual for y in range(a))
        coverage["supplied_unequal_pair_types"] += len(forced[x])
    for crib, text, glyphs in zip(packet["crib"], truth["plaintext"], packet["ciphertext"], strict=True):
        for (known_x, known_y, x, y, left, right) in zip(crib, crib[1:], text, text[1:], glyphs, glyphs[1:]):
            assert ((left == right) == (arc_ids[x, y] in actual))
            if known_y is not None or left == right:
                continue
            before = {x: 1} if known_x is not None else {k: 1000 + k for k in range(a)}
            after = {k: 2000 + k for k in range(a)}
            values = actual | {before[x], after[y]}

            def add(*literals):
                assert any(abs(lit) in values if lit > 0 else -lit not in values for lit in literals)

            pool.formula = SimpleNamespace(add=add)
            coverage["hidden_conditional_clauses"] += rule.conditional_pairs(pool, before, after)
            coverage["planted_hidden_successors_admitted"] += 1
            coverage["first_hidden_successors_admitted"] += known_x is not None


def soundness():
    books = read(PRIOR / "BOOKS.json")["books"]
    model = generator.practice(books)
    counts = {}
    controls = {}
    for layout, size in (("no-adjacent", 30), ("floor", 10)):
        for lang in ("en", "fi"):
            coverage = Counter()
            for i in range(size // 2):
                seed = 17840000 + i + 100 * (lang == "fi") + 1000 * (layout == "floor")
                packet, key, evidence = draw(model, books[lang], seed, layout)
                assert evidence["stats"]["doubles"] == 0
                check_clauses(packet, key, coverage)
                coverage["decks"] += 1
                if i == 0 and layout == "no-adjacent":
                    data = rule.WORK / "inputs" / f"round-trip-{lang}.json"
                    write(data, packet)
                    controls[lang] = dict(seed=seed, packet=pin(data), **physical(packet, key, frozen_law=False))
            counts[f"{layout}/{lang}"] = dict(coverage)
    return dict(counts=counts, known_key_controls=controls, rule_violations=0)


def old_regression():
    from fp1737_checks import pre_read

    record, packet, _ = archive("en-A")
    original = read(checked(record["phased_trials"][0]["output"]))
    root, root_timing = export_root("en-A-old", packet, old=True)
    old_root = checked(read(PRIOR / "INTAKE.json")["inputs"]["en-A"]["root"])
    assert root.read_bytes() == old_root.read_bytes()
    proposal, soft = (checked(record["selection"][field]) for field in ("proposal", "soft"))
    output = rule.WORK / "solve" / "en-A.old-repair.json"
    timing = wait(worker("en-A-old-repair", "old-repair", 360,
                         ("B", packet, root, proposal, soft, output, awake() + 720, os.getpid())))
    actual = read(output)

    def stable(row):
        return ({k: v for k, v in row.items() if k not in {"awake_seconds", "events"}} |
                {"events": [{k: v for k, v in e.items() if k not in {"awake_seconds", "query_seconds"}}
                            for e in row["events"]]})

    expected, observed = (rule.WORK / "solve" / f"en-A.old-{name}.json" for name in ("expected", "observed"))
    write(expected, stable(original))
    write(observed, stable(actual))
    assert expected.read_bytes() == observed.read_bytes()
    key = actual["key"]
    assert key == read(checked(record["witness"]))
    previous_decision = PRIOR / "DECISION_en-A.json"
    replay = physical(read(packet), key) | {"text_sha256": text_hash(key["plaintext"])}
    original_guess = read(proposal)
    regenerated = record | dict(status="CERTIFIED", replay=replay,
                                pre_read=pre_read(read(packet), original_guess),
                                supplied_replay=original_guess["prefix_hits"],
                                letters_proposed=replay["letters"],
                                hidden_letters_proposed=replay["letters"]-original_guess["prefix_hits"])
    copy = rule.WORK / "solve" / "en-A.old-decision.json"
    write(copy, regenerated)
    assert copy.read_bytes() == previous_decision.read_bytes()
    return dict(status="PASS", root_bytes_equal=True, non_timing_reader_bytes_equal=True,
                reported_decision_bytes_equal_with_archived_metadata=True,
                root_cpu_seconds=root_timing["cpu_seconds"], reader_cpu_seconds=timing["cpu_seconds"],
                stable_reader=pin(observed), archived_decision=pin(previous_decision))


def stage0_base():
    if not (rule.OUT / "RULE_CHECKS.json").exists():
        checkpoint("RULE_CHECKS", status="PASS", **soundness())
    if not (rule.OUT / "OLD_REGRESSION.json").exists():
        checkpoint("OLD_REGRESSION", **old_regression())

"""Seal the optional fresh E+P puzzle panel before solving and grading."""
from pathlib import Path
import sys

from ep1490_grade import grade_panel
from ep1490_run import (
    MINIMUM, PREFIXES, load_case, prepare_roots, publish, solve_panel, verify_freeze, assert_published,
)
from ep1490_watch import OUT, WORK, checkpoint, remaining, setup
from ds1484_packets import replay
from fg1389_run import match_null, model_source
from lf1458_family import make_context
from pf1474_archives import json_hash
from pf1474_panel import audit, fetch
import pf1474_panel as sources
from pf1474_select import save_case, paths
from cl1466_engine import LayoutCase
from sc1409_replay_io import pin, read, verify

BOOKS = OUT / "FRESH_BOOKS.json"
PLAN = OUT / "FRESH_PLAN.json"
PACKETS = OUT / "FRESH_PACKETS.json"
FRESH = WORK / "fresh"
SAMPLER = Path("results/freshgate716c_1412_20261118/GENERATION_FREEZE.json")
PLANTS = ("fresh_en0", "fresh_en1", "fresh_fi0", "fresh_fi1")
CONTROL = "null_fresh_en"
ORDER = (PLANTS[0], PLANTS[2], PLANTS[1], PLANTS[3], CONTROL)
READERS = [29 * x // 27 for x in range(27)]


def admissible():
    verify_freeze()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"


def prepare():
    admissible()
    checkpoint("STAGE3_START", status="SOURCES", labels=ORDER)
    sources.PANEL = FRESH
    books = [fetch(book) for book in read(BOOKS)["books"]]
    assert [book["language"] for book in books] == ["en", "en", "fi", "fi"]
    audit_receipt = audit(books)
    protocol = read(SAMPLER)
    for spec in protocol["source_model_pins"]:
        verify(spec)
    framing = dict(protocol["framing"], known_prefixes=list(PREFIXES), known_characters=385)
    cases = [dict(tag=tag, book=book, source_seed=1_490_003_000_000 + i, key_seed=11_490_003_000_000 + i)
             for i, (tag, book) in enumerate(zip(PLANTS, books, strict=True))]
    checkpoint("FRESH_PLAN", status="FROZEN", freeze=pin(OUT / "FREEZE.json"), generator=pin(SAMPLER), driver=pin(Path(__file__)),
                     framing=framing, readers=READERS, alias_audit=audit_receipt, cases=cases,
                     null=dict(label=CONTROL, parent=PLANTS[0], seed=1_490_005_000),
                     min_correct=MINIMUM, min_C1_passes=3, exact_messages=9,
                     require_silent_shuffle=True, solver_seconds=1200, max_certificates=400)
    publish([BOOKS, PLAN, OUT / "STAGE2.json", OUT / "STAGE3_START.json"],
            "Freeze E+P fresh puzzle source and grading plan")


def draw(plan):
    sampling = model_source(plan["framing"])
    keyring = make_context(plan["readers"])
    packets, keys, offsets = {}, {}, {}
    for case in plan["cases"]:
        tag, book = case["tag"], case["book"]
        prose = Path(verify(book["body"])["path"]).read_text()
        plaintext, offsets[tag] = sampling["source"](prose, case["source_seed"])
        key, _ = keyring["keygen"](case["key_seed"], 29)
        ciphertext = keyring["encrypt"](plaintext, key, 29)
        assert all(x != y for message in ciphertext for x, y in zip(message, message[1:]))
        crib = [line[:length] + [None] * (len(line) - length)
                for line, length in zip(plaintext, PREFIXES, strict=True)]
        packets[tag] = dict(ciphertext=ciphertext, crib=crib, readers=READERS, language=book["language"])
        keys[tag] = dict(key, plaintext=plaintext)
        assert len(replay(dict(packets[tag], n=29, a=27), keys[tag])) == 1027
    null = plan["null"]
    packets[CONTROL], attempts = match_null(packets[null["parent"]], null["seed"])
    return packets, keys, offsets, attempts


def seal():
    admissible()
    assert_published(PLAN)
    plan = read(PLAN)
    packets, keys, offsets, attempts = draw(plan)
    checkpoint("FRESH_PACKETS", status="SEALED", plan=pin(PLAN), cases=packets, answer_sha256={tag: json_hash(key) for tag, key in keys.items()},
                        offsets=offsets, null_attempts=attempts)
    publish([PACKETS], "Seal E+P fresh practice puzzle givens")


def handoff():
    note = OUT / "FRESH_HANDOFF.md"
    note.write_text("# E+P fresh synthetic handoff\n\n"
                    "The five solver-ready puzzle givens and opaque answer digests are committed in "
                    "FRESH_PACKETS.json. FRESH_PLAN.json freezes the public sources, original generator, "
                    "frame and threshold. Copy the pinned public source bodies when transferring clones. "
                    "Run ep1490_fresh.py solve with a new lane-local awake clock and all frozen engine and "
                    "scoring pins verified. Commit and push the solver outputs and selection commitments "
                    "before replaying the source seeds for grading.\n")
    checkpoint("STAGE3", status="SEALED_HANDOFF", packets_generated=5, solver_calls=0, handoff=pin(note))
    publish([note, OUT / "STAGE3.json"], "Hand off the sealed four-plant E+P puzzle panel")


def solve():
    admissible()
    assert_published(PACKETS)
    if remaining() < 4_350:
        handoff()
        return
    checkpoint("FRESH_RUN_START", status="RUNNING")
    sealed = read(PACKETS)
    entries = {}
    for tag, packet in sealed["cases"].items():
        path = WORK / "inputs" / f"{tag}.json"
        case = LayoutCase(29, 27, {}, {0: list(range(29))}, packet["ciphertext"], packet["crib"],
                          *paths(packet["language"]), packet["readers"])
        save_case(case, path)
        assert load_case(path) == case
        entries[tag] = dict(clause=pin(path))
    prepare_roots(entries, "FRESH_ROOTS")
    seals = solve_panel("fresh", ORDER, 1200, entries)
    publish([OUT / "FRESH_RUN_START.json", OUT / "FRESH_ROOTS.json", OUT / "FRESH_SEAL.json"],
            "Seal E+P fresh puzzle solver outputs")

    def reveal():
        publish([OUT / "FRESH_DECISIONS.json"], "Seal E+P fresh puzzle selections before grading")
        packets, keys, offsets, attempts = draw(read(verify(sealed["plan"])["path"]))
        assert (packets, offsets, attempts) == (sealed["cases"], sealed["offsets"], sealed["null_attempts"])
        assert {tag: json_hash(value) for tag, value in keys.items()} == sealed["answer_sha256"]
        return keys

    grades = grade_panel("fresh", entries, seals, use_proofs=True, answers=reveal)
    passes = sum(grades[tag]["C1"] is not None
                 and grades[tag]["C1"]["correct"] >= MINIMUM for tag in PLANTS)
    silent = grades[CONTROL]["null_silent"]
    checkpoint("STAGE3", status="PASS" if passes >= 3 and silent else "FAIL",
               packets_generated=5, solver_calls=5, cases=grades, c1_passes=passes, null_silent=silent)


if __name__ == "__main__":
    setup()
    {"prepare": prepare, "seal": seal, "solve": solve}[sys.argv[1]]()

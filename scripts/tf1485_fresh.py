"""Freeze, seal and grade the optional fresh synthetic puzzle panel."""
from itertools import batched
import json

import pf1474_panel as public_sources
from fg1389_run import match_null, model_source
from lf1458_family import make_context
from pf1474_archives import json_hash
from pf1474_common import remaining, supervise, verify_key, write
from tf1485_panels import search_and_select
from tf1485_run import OUT, ROOT, WORK, baseline, checkpoint, load, path, pin, publish, published, setup

FRESH = WORK / "fresh"
BOOKS = OUT / "FRESH_BOOKS.json"
PLAN = OUT / "FRESH_PLAN.json"
INPUTS = OUT / "FRESH_PACKETS.json"
SEAL = OUT / "FRESH_OUTPUTS.json"
PLANTS = ("en0", "en1", "fi0", "fi1")
SHUFFLE = "en_shuffle"
SAMPLER = ROOT / "results/freshgate716c_1412_20261118/GENERATION_FREEZE.json"


def freeze_sources():
    assert load(OUT / "STAGE2.json")["status"] == "PASS"
    assert published(OUT / "FREEZE.json")
    checkpoint("STAGE3_START", status="SOURCES", cases=PLANTS, shuffle=SHUFFLE)
    public_sources.PANEL = FRESH
    books = [public_sources.fetch(book) for book in load(BOOKS)["books"]]
    assert tuple(row["case"] for row in books) == PLANTS
    audit = public_sources.audit(books)
    sample = load(SAMPLER)
    for spec in sample["source_model_pins"]:
        path(spec)
    framing = dict(sample["framing"], known_prefixes=list(baseline.PREFIXES), known_characters=385)
    cases = [dict(case=tag, book=book, source_seed=1_485_003_000_000 + i,
                  key_seed=11_485_003_000_000 + i, search_seed=1_485_004_000 + i)
             for i, (tag, book) in enumerate(zip(PLANTS, books, strict=True))]
    write(PLAN, dict(arm=pin(OUT / "FREEZE.json"), generator=pin(SAMPLER), framing=framing,
                     cases=cases, readers=list(baseline.READERS), alias_audit=audit,
                     null=dict(case=SHUFFLE, parent="en0", seed=1_485_005_000, search_seed=1_485_004_004),
                     minimum_correct=1007, minimum_C1=3, exact_messages=9, nulls=1,
                     outputs_sealed_before_reveal=True, synthetic_only=True))
    publish([BOOKS, PLAN, OUT / "STAGE2.json", OUT / "STAGE3_START.json"],
            "Freeze TEXTFIRST38 fresh practice inputs")


def draw(plan):
    assert published(PLAN)
    sampling = model_source(plan["framing"])
    keyring = make_context(plan["readers"])
    packets, keys, offsets = {}, {}, {}
    for case in plan["cases"]:
        tag = case["case"]
        plaintext, intervals = sampling["source"](path(case["book"]["body"]).read_text(), case["source_seed"])
        key, rejected = keyring["keygen"](case["key_seed"], 29)
        ciphertext = keyring["encrypt"](plaintext, key, 29)
        assert keyring["decrypt"](ciphertext, key, 29) == plaintext
        assert all(x != y for message in ciphertext for x, y in zip(message, message[1:]))
        crib = [message[:length] + [None] * (len(message) - length)
                for message, length in zip(plaintext, baseline.PREFIXES, strict=True)]
        packets[tag] = dict(ciphertext=ciphertext, crib=crib, readers=plan["readers"],
                            language=case["book"]["language"])
        keys[tag] = dict(key, readers=plan["readers"], plaintext=plaintext, rejected=rejected)
        offsets[tag] = intervals
    null = plan["null"]
    packets[SHUFFLE], attempts = match_null(packets[null["parent"]], null["seed"])
    return packets, keys, offsets, attempts


def seal_inputs():
    plan = load(PLAN)
    packets, keys, offsets, attempts = draw(plan)
    seeds = {case["case"]: case["search_seed"] for case in [*plan["cases"], plan["null"]]}
    frames = {tag: baseline.frame(tag, packet, FRESH / "inputs", seeds[tag]) for tag, packet in packets.items()}
    for tag in PLANTS:
        from cl1466_engine import load_case

        assert len(verify_key(load_case(path(frames[tag]["clause"])), keys[tag])) == 1027
    # The portable packet has puzzle givens only. The keys are regenerated
    # after the output seal using the separately committed plan.
    write(INPUTS, dict(plan=pin(PLAN), packets=packets, native=frames, offsets=offsets,
                       answer_sha256={tag: json_hash(key) for tag, key in keys.items()},
                       null_attempts=attempts))
    publish([INPUTS], "Seal TEXTFIRST38 fresh practice packets")


def handoff(completed=()):
    note = OUT / "FRESH_HANDOFF.md"
    note.write_text("# TEXTFIRST38 fresh synthetic panel\n\n"
                    "The published FRESH_PLAN and FRESH_PACKETS receipts freeze all four plants and the matched shuffle. "
                    "The stage uses the published arm T, 1,200 seconds and 400 texts per case, C1 and C1-P, "
                    "and requires at least three C1 returns with 1,007 correct letters and a silent shuffle. "
                    "Copy only the pinned puzzle givens when moving to lane 3. Build or verify the published arm, "
                    "then call the solve action. Grade only after the output commitments reach origin.\n")
    checkpoint("STAGE3", status="SEALED_HANDOFF", packets_generated=5,
               solver_calls=len(completed), completed=list(completed), handoff=pin(note))
    publish([note, OUT / "STAGE3.json"], "Hand off sealed TEXTFIRST38 fresh panel")


def solve():
    assert published(INPUTS) and load(OUT / "STAGE2.json")["status"] == "PASS"
    specification = load(OUT / "FREEZE.json")
    receipt = load(INPUTS)
    plan = load(path(receipt["plan"]))
    intake = receipt["native"]
    for row in intake.values():
        for name in ("input", "native", "readers", "clause"):
            path(row[name])
    for spec in [specification["binary"], specification["source"], *specification["implementation"]]:
        path(spec)
    if remaining() < 4500:
        handoff()
        return
    runs = {}
    for batch in batched((PLANTS[0], PLANTS[2], PLANTS[1], PLANTS[3], SHUFFLE), 2):
        if remaining() < specification["panel_seconds"] + 303:
            handoff(runs)
            return
        checkpoint(f"FRESH_START_{batch[0].upper()}", cases=batch)
        found = supervise(*(search_and_select(tag, intake[tag], FRESH / "search",
                            specification["panel_seconds"], texts=specification["panel_texts"], proof=True)
                            for tag in batch))
        runs.update(zip(batch, found, strict=True))
        checkpoint(f"FRESH_DONE_{batch[0].upper()}", cases={tag: run[0] for tag, run in zip(batch, found, strict=True)})
    write(SEAL, dict(cases={tag: run[0] for tag, run in runs.items()}, inputs=pin(INPUTS), freeze=pin(PLAN)))
    publish([SEAL], "Seal TEXTFIRST38 fresh puzzle outputs")
    assert published(SEAL)
    packets, keys, offsets, attempts = draw(plan)
    assert json.dumps(packets, sort_keys=True) == json.dumps(receipt["packets"], sort_keys=True)
    assert json.dumps(offsets, sort_keys=True) == json.dumps(receipt["offsets"], sort_keys=True)
    assert attempts == receipt["null_attempts"]
    assert {tag: json_hash(key) for tag, key in keys.items()} == receipt["answer_sha256"]
    grades = {tag: baseline.grade_case(seal, pool, keys.get(tag))
              for tag, (seal, pool, _) in runs.items()}
    passes = sum(baseline.passes(grades[tag], "C1") for tag in PLANTS)
    silent = baseline.silent(grades[SHUFFLE]) and grades[SHUFFLE]["C1"] is None
    checkpoint("STAGE3", status="PASS" if passes >= 3 and silent else "FAIL", cases=grades,
               C1_passes=passes, shuffle_silent=silent, packets_generated=5, solver_calls=5)


if __name__ == "__main__":
    import sys

    setup()
    {"freeze": freeze_sources, "seal": seal_inputs, "solve": solve}[sys.argv[1]]()

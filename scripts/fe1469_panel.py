"""Generate and grade fresh structured-reader practice after the pilot rule."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import random
import shutil

import fg1389_run as gate
from fg1412_common import LENGTHS, PREFIXES, RECEIPTS as GATE
from fg1412_sources import audit_null, inventory, serialize
from lb1394_common import parse_packet
from lf1458_family import family, make_context
from rv1454_grade import verify
import ld1460_grade

import fe1469_run as run
from fe1469_stages import ARMS, BIN

PANEL = run.WORK / "panel"
SOLVER = PANEL / "solver"
EVALUATOR = PANEL / "evaluator"
SOURCE_CLONE = run.ROOT.parent / "NoitaEyePuzzle-lane3"
FAMILY_FILE = run.ROOT / "results/layoutfam_1458_20261119/FAMILY.json"
LAYOUT_SEED = 146920261119
SOURCE_BASE = 1_469_003_000_000
KEY_BASE = 11_469_003_000_000
SEARCH_BASE = 1_469_004_000
NULL_SEED = 1_469_005_000
ORDER = ("null_en0", "en0", "fi0", "fi1", "en1")
SIZE = sum(LENGTHS)


@dataclass
class Puzzle:
    case: str
    layout: dict
    runtime: Path
    sites: Path
    answer: bytes | None
    source_receipt: dict

    @property
    def directory(self):
        return SOLVER / self.case


def plan():
    spec = run.load(GATE / "GENERATION_FREEZE.json")
    origin = run.load(GATE / "FRESH_CHOICE.json")
    for item in [spec["choices"], *spec["source_model_pins"]]:
        run.verify_pin(item)
    assert spec["framing"]["lengths"] == list(LENGTHS) and spec["framing"]["known_prefixes"] == list(PREFIXES)
    layouts = run.load(FAMILY_FILE)["29"]
    assert layouts == [dict(row, readers=list(row["readers"])) for row in family(29, 27)]
    eligible = [layout for layout in layouts if layout["row_zero_legal"] and "floor-00" not in layout["aliases"]]
    assert len(eligible) == 5
    seeded = random.Random(LAYOUT_SEED)
    cases = []
    aliases = []
    for i, (book, prior) in enumerate(zip(origin["books"], spec["cases"], strict=True)):
        assert book["id"] == prior["id"] and book["tag"] == prior["case"]
        evidence = inventory.evidence_record(book)
        for previous in aliases:
            assert not evidence["ids"] & previous["ids"]
            assert not evidence["hashes"] & previous["hashes"]
            assert not (inventory.title_keys(evidence["titles"]) & inventory.title_keys(previous["titles"]))
            assert not ({inventory.norm(name) for name in evidence["authors"]} &
                        {inventory.norm(name) for name in previous["authors"]})
        aliases.append(evidence)
        for field in ("raw", "body"):
            expected = book[field]
            original = SOURCE_CLONE / expected["path"]
            if not original.is_file():
                original = run.ROOT / expected["path"]
            run.verify_pin(expected, original)
            copy = PANEL / "sources" / original.name
            copy.parent.mkdir(parents=True, exist_ok=True)
            if not copy.exists():
                shutil.copyfile(original, copy)
            run.verify_pin(expected, copy)
        cases.append(dict(case=book["tag"], id=book["id"], language=book["language"],
                          body=run.pin(PANEL / "sources" / (book["tag"] + "_body.txt")),
                          layout=seeded.choice(eligible),
                          source_seed=SOURCE_BASE + 1000*i, avoid_seed=prior["source_seed"],
                          key_seed=KEY_BASE+i, search_seed=SEARCH_BASE+i))
    result = dict(generation=run.pin(GATE / "GENERATION_FREEZE.json"), family=run.pin(FAMILY_FILE),
                  fresh_passage_rule="First of 1000 successive source seeds with no overlapping raw normalized draw windows against the earlier 1412 draw or one another. The four works retain their verified edition and aliases.",
                  layout_seed=LAYOUT_SEED, uniform_legal_layout_ids=[row["id"] for row in eligible],
                  null=dict(case="null_en0", matched_to="en0", seed=NULL_SEED, search_seed=SEARCH_BASE+4),
                  cases=cases, alias_checked=True, freeze=run.pin(run.OUT / "FREEZE.json"))
    path = run.OUT / "PANEL_PLAN.json"
    if path.exists():
        assert run.load(path) == result
    else:
        run.write(path, result)
    return result, spec["framing"]


def pick_passages(body, row, model):
    _, old = model["source"](body, row["avoid_seed"])
    width = max(LENGTHS)

    def disjoint(offsets):
        return (all(abs(i - j) >= width for i in offsets for j in old) and
                all(y - x >= width for x, y in zip(sorted(offsets), sorted(offsets)[1:])))

    for attempt in range(1000):
        seed = row["source_seed"] + attempt
        text, draws = model["source"](body, seed)
        if disjoint(draws):
            return text, dict(source_seed=seed, source_rejections=attempt, new_offsets=draws,
                              prior_offsets=old, reserved_width=width)
    raise RuntimeError(f"Disjoint passages unavailable in the pinned pool for {row['case']}")


def package(case, editable, layout, search_seed, answer, source_receipt):
    readers = layout["readers"]
    directory = SOLVER / case
    packets = PANEL / "packets"
    packets.mkdir(parents=True, exist_ok=True)
    packet = packets / f"{case}.txt"
    parsed = serialize(packet, editable, search_seed)
    # Use the same layout-specific graph builder as the opened trials.
    layout_run = run.prior.lf1458_run
    layout_run.PACKETS = packets
    native, sites = layout_run.runtime(case, readers, run.CAP, directory)
    records = native.read_text().splitlines()
    records[-6] = str(run.prior.ASSETS / f"lm_{parsed['language']}.bin")
    records[-3] = str(run.prior.ASSETS / f"S_{parsed['language']}.bin")
    native.write_text("\n".join(records) + "\n")
    assert records[-1] == "- 0 frequent"
    return Puzzle(case, layout, native, sites, answer, source_receipt)


def prepare():
    panel, framing = plan()
    model = gate.model_source(framing)
    prepared = {}
    for row in panel["cases"]:
        readers = row["layout"]["readers"]
        source = run.ROOT / run.verify_pin(row["body"])["path"]
        text, provenance = pick_passages(source.read_text(), row, model)
        scope = make_context(readers)
        key, tries = scope["keygen"](row["key_seed"], 29)
        ciphertext = scope["encrypt"](text, key, 29)
        assert text == scope["decrypt"](ciphertext, key, 29)
        assert all(x != y for body in ciphertext for x, y in zip(body, body[1:]))
        editable = dict(ciphertext=ciphertext, language=row["language"], readers=readers,
                        crib=[body[:p] + [None] * (len(body) - p) for body, p in zip(text, PREFIXES, strict=True)])
        witness = dict(key, plaintext=text, readers=readers, source_id=row["id"],
                       draw_offsets=provenance["new_offsets"], row_rejections=tries)
        opaque = (json.dumps(witness, sort_keys=True, separators=(",", ":")) + "\n").encode()
        case = row["case"]
        prepared[case] = package(case, editable, row["layout"], row["search_seed"], opaque, provenance)
        parsed = parse_packet(PANEL / "packets" / f"{case}.txt")
        assert len(verify(witness, parsed, "clamped")) == SIZE
        if case == panel["null"]["matched_to"]:
            ctrl, attempts = gate.match_null(editable, NULL_SEED)
            name = panel["null"]["case"]
            prepared[name] = package(name, ctrl, row["layout"], panel["null"]["search_seed"], None,
                                     dict(matched_to=case, shuffle_attempts=attempts))
            audit_null(parsed, parse_packet(PANEL / "packets" / f"{name}.txt"), NULL_SEED)
    return prepared


def selection(row):
    selected = row["selected"]
    return row["C1"], selected["text_sha256"] if selected is not None else None


def run_panel(prepared, cases, arm):
    completed = {}
    old_root = run.guard.ROOT
    run.guard.ROOT = SOLVER
    try:
        for i in range(0, len(cases), 2):
            active = []
            try:
                for case in cases[i:i+2]:
                    job = prepared[case]
                    native = job.directory / "native.json"
                    active.append(run.guard.start_child(
                        [BIN, job.runtime, native, "--reader-layout", job.sites, *ARMS[arm]],
                        job.directory, run.CAP + 3))
            finally:
                outcomes = run.guard.wait_children(active)
            for directory, child in outcomes.items():
                run.prior.check_child(child)
                if child["returncode"] != 0:
                    raise RuntimeError(f"Native child failed in {directory}")
                completed[directory.name] = child
    finally:
        run.guard.ROOT = old_root
    return completed


def stage3():
    pilot = run.load(run.OUT / "STAGE2.json")
    assert pilot["status"] == "GO"
    arm = pilot["selected_arm"]
    freeze = run.load(run.OUT / "FREEZE.json")
    for item in [*freeze["pins"], freeze["build"]["binary"]]:
        run.verify_pin(item)
    run.guard.checkpoint("STAGE3_START", arm=arm)
    prepared = prepare()
    available = run.LIMIT - run.guard.elapsed() - 720
    # en1 drops first. Run the null in the first batch regardless of available slots.
    batch_count = min(3, math.floor(available / (run.CAP + 3)))
    assert batch_count > 0, "Fewer than 1,203 seconds remain for the required null plus closeout"
    scheduled = ORDER[:2 * batch_count]
    run.guard.checkpoint(
        "PANEL_INPUTS", plan=run.pin(run.OUT / "PANEL_PLAN.json"), scheduled=scheduled,
        in_memory_answers=True, rows=[
            dict(case=case, layout=job.layout["id"], provenance=job.source_receipt,
                 packet=run.pin(PANEL / "packets" / f"{case}.txt"),
                 runtime=run.pin(job.runtime), readers=run.pin(job.sites),
                 answer_sha256=sha256(job.answer).hexdigest() if job.answer is not None else None)
            for case, job in prepared.items()])
    completed = run_panel(prepared, scheduled, arm)
    EVALUATOR.mkdir(mode=0o700, exist_ok=True)
    ld1460_grade.PACKETS = PANEL / "packets"
    ld1460_grade.ANSWERS = EVALUATOR
    sealed = {}
    for case in completed:
        job = prepared[case]
        assert not (EVALUATOR / f"{case}.json").exists()
        native = job.directory / "native.json"
        index = EVALUATOR / f"{case}.blind.json"
        ld1460_grade.grade(case, "fg", native, job.layout["readers"], run.CAP, index)
        grade = run.load(index)["summary"]
        sealed[case] = dict(streams=[run.pin(path) for path in sorted(job.directory.glob("native.json*"))],
                            blind_grade=run.pin(index), C1=grade["C1"], selected_sha256=selection(grade)[1])
    seal = run.guard.checkpoint("PANEL_OUTPUTS", arm=arm, answers_released=False,
                                inputs=run.pin(run.OUT / "PANEL_INPUTS.json"), cases=sealed)
    assert all(not (EVALUATOR / f"{case}.json").exists() for case in prepared)
    result = {}
    for case, child in completed.items():
        job = prepared[case]
        if job.answer is not None:
            with (EVALUATOR / f"{case}.json").open("xb", opener=secure_open) as stream:
                stream.write(job.answer)
        assert all(run.verify_pin(item) for item in seal["cases"][case]["streams"])
        graded = EVALUATOR / f"{case}.graded.json"
        ld1460_grade.grade(case, "fg", job.directory / "native.json", job.layout["readers"], run.CAP, graded)
        summary = run.load(graded)["summary"]
        assert selection(summary) == (sealed[case]["C1"], sealed[case]["selected_sha256"])
        native = run.load(job.directory / "native.json")
        result[case] = dict(layout=job.layout["id"], grade=summary, child=child, index=run.pin(graded),
                            native={key: native[key] for key in ("status", "expanded", "elapsed_seconds",
                                                                 "shallow_expansions", "beam_pruned")})
    passes = sum(row["grade"]["passes"] for case, row in result.items() if case != "null_en0")
    null = result["null_en0"]["grade"]
    clean_null = null["C1"] == "abstain" and null["selected"] is None
    handoff = len(completed) == 5 and passes >= 3 and clean_null
    run.guard.checkpoint("STAGE3", status="PASS" if handoff else "COMPLETE_BELOW_TARGET",
                         arm=arm, plants_passed=passes, plants_attempted=len(completed)-1,
                         clean_null=clean_null, cases=result, handoff=handoff,
                         omitted=[case for case in ORDER if case not in completed])
    if handoff:
        (run.OUT / "HANDOFF.md").write_text(
            "# Structured-reader 7/16 gate handoff\n\n"
            f"Arm {arm} passed {passes}/4 new L1249 practice plants with a clean matched null. "
            "Use the frozen frontier and C1, 29 cards, unknown names, family F except floor-00, "
            "the true reader layout supplied, and 1,200 awake seconds per case. "
            "Use new held-out passages and keys. Freeze the packet and settings, seal outputs "
            "before reveal, and require 3/4 at 1,007/1,027 with legal exact re-encryption "
            "and no readable null. This handoff records practice evidence for lane 3.\n")


def secure_open(path, flags):
    return os.open(path, flags, 0o600)


if __name__ == "__main__":
    run.setup()
    stage3()

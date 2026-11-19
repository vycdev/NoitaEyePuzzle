"""Freeze, generate, solve, seal, and grade fresh synthetic readers-off puzzles."""
import json
import os
from pathlib import Path
from random import Random
from secrets import randbits
import sys

import ro1475_pipeline as pipe
from fg1389_run import match_null
from fg1412_sources import audit_null
from lb1394_common import LENGTHS, PREFIXES
from ro1475_opened import LABELS, layouts
from ro1475_runtime import (
    OUT, ROOT, WORK, checked, checkpoint, committed, pin, read, remaining, setup, supervise, write,
)
from se1468_packets import replay
from sg1470_packets import materialize, normalized_hash, scope

PROTOCOL = OUT / "PROTOCOL.json"
SOURCES = OUT / "SOURCES.json"
INPUT_SEAL = OUT / "INPUT_SEAL.json"
OUTPUT_SEAL = OUT / "OUTPUT_SEAL.json"
DECISION_SEAL = OUT / "DECISION_SEAL.json"
SECRET = WORK / "evaluator/seed.json"
NULL = "null_en0"
CASES = (*LABELS, NULL)


def freeze():
    from ro1475_sources import select_sources

    assert read(OUT / "STAGE1.json")["status"] == "ADVANCE"
    assert not PROTOCOL.exists()
    checkpoint("STAGE2_START", status="VERIFYING_UNUSED_WORKS")
    source_audit = select_sources(LABELS)
    write(SOURCES, source_audit)
    SECRET.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    seed = dict(layout=randbits(64), draws=randbits(64), null=randbits(64))
    with open(SECRET, "x", opener=lambda f, flags: os.open(f, flags, 0o600)) as stream:
        json.dump(seed, stream, sort_keys=True)
        stream.write("\n")
    legal = [row for row in layouts() if row["row_zero_legal"]]
    menu = [row for row in legal if "floor-00" not in row["aliases"]]
    assert len(legal) == 6 and len(menu) == 5
    write(PROTOCOL, dict(
        sources=pin(SOURCES),
        framing=dict(cards=29, alphabet=27, lengths=LENGTHS, known_prefixes=PREFIXES, known=449, total=1027),
        frozen_seed_sha256=pin(SECRET)["sha256"],
        layouts=dict(family_size=82, legal_all=[r["id"] for r in legal],
                     draw_menu=[r["id"] for r in menu], draw="Random(seed.layout).sample(menu, 4)",
                     interpretation="Non-floor excludes the reference floor-00 coordinates. Only two legal stride layouts exist."),
        null=dict(case=NULL, parent="en0", shuffle="Frozen 1412 suffix recipe with unchanged prefix and no adjacent repeats"),
        budget=dict(per_survivor_awake_seconds=pipe.CAP, text_limit=pipe.LIMIT, layout_limit=pipe.MAX_SURVIVORS,
                    workers=2, memory_bytes=4*pipe.GIB, launch_disk_bytes=6*pipe.GIB,
                    drop_order=["third survivors", "null second survivor"],
                    required="Every other retained layout up to rank 3 and the null itself"),
        rules=dict(primary="C2", secondary="C1", minimum=1007, passing_plants=3,
                   equivalence="Every selected key exactly re-encrypts all nine synthetic messages",
                   null="Neither selector returns text",
                   truth_removed="Delete all certificates with 1007 or more correct and require C2 abstention",
                   supplied_layout="Select C2 from the true layout pool alone after the output and decision seal",
                   count="A success needs the 4-plant run, legal re-encryption, clean null and truth-removed controls"),
        solver_order=list(CASES),
        revision_pins=pin(OUT / "PINS.json"),
        framing_source=pin(ROOT / "results/freshgate716c_1412_20261118/GENERATION_FREEZE.json"),
        code=[pin(path) for path in sorted((ROOT / "scripts").glob("ro1475_*.py"))],
        process_separation=("Generator writes withheld solver packets and only answer digests. "
                            "It stores no plaintext or answers. Search children run from their own isolated directories "
                            "with absolute paths for the pinned binaries, code and scores. "
                            "Grade regenerates answers after the two blind seals."),
        synthetic_only=True,
    ))
    checkpoint("STAGE2_FROZEN", status="READY_TO_COMMIT_PROTOCOL", protocol=pin(PROTOCOL))


def seed():
    data = read(SECRET)
    assert pin(SECRET)["sha256"] == read(PROTOCOL)["frozen_seed_sha256"]
    return data


def generate_rows():
    config = read(PROTOCOL)
    books = read(checked(config["sources"]))["books"]
    saved = seed()
    family = {row["id"]: row for row in layouts()}
    chosen = Random(saved["layout"]).sample(config["layouts"]["draw_menu"], 4)
    assert len(set(chosen)) == 4
    known_model, _ = scope()
    rng = Random(saved["draws"])
    result = {}
    for case, layout, book in zip(LABELS, chosen, books, strict=True):
        row = dict(case=case, layout=layout, readers=family[layout]["readers"],
                   source_seed=rng.getrandbits(64), key_seed=rng.getrandbits(64))
        assert case == book["case"]
        packet, solver, answer, offsets, tries, _ = materialize(row, book, known_model)
        assert len(replay(packet, answer)) == 1027
        assert solver.pop("sites") == row["readers"]
        sealed_answer = dict(layout=layout, answer=answer, offsets=offsets, row_rejections=tries)
        result[case] = dict(input=solver, sealed_answer=sealed_answer, source=book["id"])
        if case == "en0":
            null, attempts = match_null(packet, saved["null"])

            def tuple_rows(value):
                return dict(value, ciphertext=[tuple(line) for line in value["ciphertext"]])

            audit_null(tuple_rows(packet), tuple_rows(null), saved["null"])
            result[NULL] = dict(input=dict(solver, ciphertext=null["ciphertext"]), shuffle_attempts=attempts)
    return result


def generate():
    assert not INPUT_SEAL.exists()
    revision = committed(PROTOCOL, "origin/main")
    for spec in read(PROTOCOL)["code"]:
        checked(spec)
    checkpoint("STAGE2_GENERATION_START", status="GENERATING_WITHHELD_INPUTS", protocol_commit=revision)
    source = generate_rows()
    directory = WORK / "fresh/inputs"
    directory.mkdir(parents=True)
    entries = {}
    for case in CASES:
        row = source[case]
        target = directory / f"{case}.json"
        write(target, row["input"])
        pipe.withheld(target)
        entries[case] = dict(input=pin(target))
        if case in LABELS:
            entries[case].update(answer_sha256=normalized_hash(row["sealed_answer"]),
                                 source_id=row["source"], planted_message_replays=9)
        else:
            entries[case].update(shuffles_verified=len(row["shuffle_attempts"]))
    write(INPUT_SEAL, dict(cases=entries, protocol=pin(PROTOCOL), protocol_commit=revision,
                           reader_positions_absent=True, answers_on_disk=False))
    checkpoint("STAGE2_INPUTS", status="READY_TO_COMMIT_INPUT_SEAL", input_seal=pin(INPUT_SEAL))


def scanner(tags, cases, menu, base):
    output = {}
    for tag in tags:
        output[tag] = yield from pipe.refute(cases[tag], menu, base / tag / "refute")
        checkpoint(f"FRESH_REFUTE_{tag.upper()}", status="REAPED",
                   survivors=output[tag]["survivors"], total_layouts=len(output[tag]["rows"]),
                   evidence=pin(base / tag / "refute/summary.json"))
    return output


def engine_lane(jobs, cases, indexed, base):
    for tag, layout, completed in jobs:
        completed[layout] = yield from pipe.solve(cases[tag], indexed[layout], base / tag / layout)
        write(base / tag / layout / "result.json", completed[layout])
        print(tag, layout, completed[layout]["state"], completed[layout]["certificates"], flush=True)


def run_batch(jobs, cases, indexed, base):
    active = [engine_lane(lane, cases, indexed, base) for lane in jobs if lane]
    if active:
        supervise(*active)


def solve():
    assert not OUTPUT_SEAL.exists() and not DECISION_SEAL.exists()
    protocol_revision = committed(PROTOCOL, "origin/main")
    input_revision = committed(INPUT_SEAL, "origin/main")
    for spec in read(PROTOCOL)["code"]:
        checked(spec)
    inputs = read(INPUT_SEAL)
    assert inputs["protocol_commit"] == protocol_revision
    data = {tag: pipe.withheld(checked(inputs["cases"][tag]["input"])) for tag in CASES}
    checkpoint("STAGE2_SOLVE_START", status="SOLVING_WITHHELD", input_commit=input_revision)
    base = WORK / "fresh/solve"
    menu = layouts()
    indexed = {row["id"]: row for row in menu}
    coverage = [(NULL, "en1", "fi1"), ("en0", "fi0")]
    a, b = supervise(*(scanner(lane, data, menu, base) for lane in coverage))
    scans = a | b
    planned = {tag: scans[tag]["survivors"][:pipe.MAX_SURVIVORS] for tag in CASES}
    omitted = {tag: {layout: "survivor limit" for layout in scans[tag]["survivors"][pipe.MAX_SURVIVORS:]}
               for tag in CASES}
    completed = {tag: {} for tag in CASES}

    # The first null layout is mandatory and starts first. A case's survivors
    # are always run in refuter order. Allocate only upper-bound time slots.
    mandatory = {tag: [(tag, layout, completed[tag])
                       for layout in planned[tag][:1 if tag == NULL else 2]] for tag in CASES}
    lanes = [[], []]
    for tag in (NULL, "en0", "en1", "fi0", "fi1"):
        lane = min(lanes, key=len)
        lane.extend(mandatory[tag])
    checkpoint("STAGE2_REFUTE", status="REAPED", planned=planned,
               upper_bound_awake_seconds=max(map(len, lanes)) * (pipe.CAP + 90))
    run_batch(lanes, data, indexed, base)

    thirds = [(tag, planned[tag][2], completed[tag]) for tag in CASES if len(planned[tag]) >= 3]
    second = [(NULL, planned[NULL][1], completed[NULL])] if len(planned[NULL]) >= 2 else []
    capacity = max(0, int((remaining() - 540) // (pipe.CAP + 90)))
    while True:
        optional = [second.copy(), []]
        for item in thirds:
            lane = optional[0] if item[0] == NULL else min(optional, key=len)
            lane.append(item)
        if max(map(len, optional)) <= capacity:
            break
        tag, layout, _ = (thirds or second).pop()
        omitted[tag][layout] = "awake time drop order"
    checkpoint("STAGE2_OPTIONAL", status="SCHEDULED", omissions=omitted)
    run_batch(optional, data, indexed, base)

    outputs, decisions = {}, {}
    for tag in CASES:
        pools = {label: pipe.layout_pool(data[tag], indexed[label], payload)
                 for label, payload in completed[tag].items()}
        union = pipe.union(data[tag], pools)
        choices = dict(union=pipe.select(union), per_layout={label: pipe.select(pool) for label, pool in pools.items()})
        bundle = dict(refutation=scans[tag], results=completed[tag], omitted=omitted[tag],
                      decisions=choices, union_size=len(union.records))
        full = base / tag / "result.json"
        write(full, bundle)
        outputs[tag] = dict(bundle=pin(full), refuter=pin(base / tag / "refute/summary.json"),
                            survivors=scans[tag]["survivors"], omissions=omitted[tag], union=len(union.records),
                            layouts={name: dict(state=row["state"], certificates=row["certificates"],
                                                native=pin(Path(row["output"])) if row["output"] else None)
                                     for name, row in completed[tag].items()})
        decisions[tag] = choices
    write(OUTPUT_SEAL, dict(cases=outputs, inputs=pin(INPUT_SEAL), input_commit=input_revision))
    write(DECISION_SEAL, dict(cases=decisions, outputs=pin(OUTPUT_SEAL), answers_revealed=False))
    checkpoint("STAGE2_SOLVED", status="READY_TO_COMMIT_OUTPUTS_AND_DECISIONS",
               outputs=pin(OUTPUT_SEAL), decisions=pin(DECISION_SEAL))


def grade():
    from ro1475_grade import MINIMUM, grade_case

    output_revision = committed(OUTPUT_SEAL, "origin/main")
    assert output_revision == committed(DECISION_SEAL, "origin/main")
    checkpoint("STAGE2_GRADE_START", status="REVEALING_AFTER_SEAL", seal_commit=output_revision)
    shapes = generate_rows()
    inputs, outputs, choices = read(INPUT_SEAL)["cases"], read(OUTPUT_SEAL)["cases"], read(DECISION_SEAL)["cases"]
    all_layouts = {row["id"]: row for row in layouts()}
    grades = {}
    for tag in CASES:
        path = checked(inputs[tag]["input"])
        assert read(path) == shapes[tag]["input"]
        case = pipe.withheld(path)
        archived = read(checked(outputs[tag]["bundle"]))
        for item in outputs[tag]["layouts"].values():
            if item["native"]:
                checked(item["native"])
        pools = {name: pipe.layout_pool(case, all_layouts[name], item) for name, item in archived["results"].items()}
        combined = pipe.union(case, pools)
        assert choices[tag] == archived["decisions"] == dict(
            union=pipe.select(combined), per_layout={name: pipe.select(pool) for name, pool in pools.items()})
        if tag == NULL:
            grades[tag] = grade_case(archived, pools, combined)
            continue
        answer = shapes[tag]["sealed_answer"]
        assert normalized_hash(answer) == inputs[tag]["answer_sha256"]
        name = answer["layout"]
        text = replay(pipe.packet_for_scores(pipe.clamped(case, all_layouts[name])), answer["answer"])
        grades[tag] = grade_case(archived, pools, combined, text, name, truth_removed=True)
        assert name in archived["refutation"]["survivors"], (tag, "frozen refuter removed a legal layout")
    passes = {selector: sum(bool(grades[tag]["union"][selector]
                                 and grades[tag]["union"][selector]["correct"] >= MINIMUM) for tag in LABELS)
              for selector in ("C2", "C1")}
    null_clean = all(grades[NULL]["union"][selector] is None for selector in ("C2", "C1"))
    control_clean = all(grades[tag]["truth_removed"]["C2"] is None for tag in LABELS)
    completed = all(not any(name in row["omissions"] for name in row["survivors"][:1])
                    for row in grades.values())
    passed = passes["C2"] >= 3 and null_clean and control_clean and completed
    checkpoint("STAGE2", status="PASS" if passed else "FAIL", cases=grades, passes=passes,
               null_clean=null_clean, truth_removed_C2_clean=control_clean,
               required_first_layouts_completed=completed, published_before_reveal=output_revision,
               seed=seed(), null_shuffles=shapes[NULL]["shuffle_attempts"])


if __name__ == "__main__":
    setup()
    {"freeze": freeze, "generate": generate, "solve": solve, "grade": grade}[sys.argv[1]]()

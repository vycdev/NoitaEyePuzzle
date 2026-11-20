"""Run the frozen 1525 Noita practice pipeline on the 1530 Finnish panel."""
import argparse
from pathlib import Path
import secrets
import shutil

import fd1530_plants as plants
import k391_1525_pins as pins
import k391_1525_run as frozen
from ds1484_packets import replay
from fg1389_run import match_null
from lb1394_common import LENGTHS, READERS
from sc1409_replay_io import pin, read, verify, write

WORK, OUT, ARCHIVE = plants.WORK, plants.OUT, plants.BASE
SOLVER = (WORK / "solver").resolve()
PLAN = OUT / "PLAN.json"
HISTORY = Path("results/known391f_1528_20261120/GRADE.json")
CONTROL = frozen.BASE / "CONTROL_INPUTS.json"
PLANTS = ("P1", "P2", "P3", "P4")
NULL = "shuffle"
NEW_TAGS = {"P3": "fresh_fi2", "P4": "fresh_fi3"}
RUNGS = (385, 360, 342)
WRAPPER = Path("scripts/fd1530_run.py")
BUILDER = Path("scripts/fd1530_plants.py")
run, watch, sampler, previous = frozen.run, frozen.watch, frozen.generator, frozen.previous


def lengths(total):
    """Floor the scaled counts and assign the remainder by fractional part."""
    shares = [divmod(n * total, sum(frozen.EXPECTED_PREFIXES)) for n in frozen.EXPECTED_PREFIXES]
    out = [whole for whole, _ in shares]
    order = sorted(range(len(out)), key=lambda i: (-shares[i][1], i))
    for i in order[:total - sum(out)]:
        out[i] += 1
    assert sum(out) == total
    return out


def configure(prefixes, labels, solver=SOLVER):
    frozen.PREFIXES = tuple(prefixes)
    frozen.inputs.PREFIXES = run.PREFIXES = frozen.PREFIXES
    sampler.ORDER, sampler.SOLVER = tuple(labels), solver
    frozen.SOLVER = solver


def setup(start="START.json"):
    frozen.WORK, frozen.OUT, frozen.SOLVER = WORK, OUT, SOLVER
    pins.WORK, pins.OUT = WORK, OUT
    previous.start = lambda: read(OUT / start)
    frozen.setup()
    run.STAGE0_DEADLINE = 25 * 60
    # The frozen pin adapter delegates publication to this wrapper. Development
    # retains its local seals and publishes the full set together at closeout.
    frozen.publish = lambda names, _message: [pin(OUT / (name + ".json")) for name in names]


def stage(name, **fields):
    frozen.stage(name, **fields)


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def reframe(packet, prefixes):
    crib = [row[:n] + [None] * (len(row) - n)
            for row, n in zip(packet["crib"], prefixes, strict=True)]
    assert [row.index(None) for row in crib] == list(prefixes)
    return dict(packet, crib=crib)


def opened():
    """Regenerate only the opened Finnish plants from the published 1528 grade."""
    source_plan = read(ARCHIVE / "FRESH_PLAN.json")
    sealed = read(ARCHIVE / "FRESH_PACKETS.json")
    seeds = read(ARCHIVE / "STAGE3.json")["revealed_seeds"]
    aliases = dict(P1="fresh_fi0", P2="fresh_fi1")
    tags = tuple(aliases.values())
    (packets, keys, offsets, _), _ = plants.build(
        {tag: source_plan["cases"][tag] for tag in tags},
        {tag: seeds[tag] for tag in (*tags, sampler.NULL)},
        frozen.EXPECTED_PREFIXES, sampler.NULL, tags[0], WORK / "answers" / "opened_seeds.json")
    for tag in tags:
        assert packets[tag] == sealed["cases"][tag]
        assert sampler.digest(keys[tag]) == sealed["answer_sha256"][tag]
    archived_pick = read(HISTORY)["cases"]["fresh_fi0"]["after_pins_pick"]
    selected = read(ARCHIVE / "FRESH_DECISIONS.json")["cases"]["fresh_fi0"]["C1"]
    cert = read(verify(selected["witness"])["path"])
    assert archived_pick["text_sha256"] == selected["text_sha256"]
    assert replay(packets[tags[0]], cert) == replay(packets[tags[0]], keys[tags[0]])
    return ({name: packets[tag] for name, tag in aliases.items()},
            {name: keys[tag] for name, tag in aliases.items()},
            {name: offsets[tag] for name, tag in aliases.items()}, selected["witness"])


def precheck():
    stage("DEPENDENCY_CHECK", archive=str(ARCHIVE))
    for path in (ARCHIVE / "FRESH_PLAN.json", ARCHIVE / "FRESH_PACKETS.json", HISTORY):
        run.published(path)
    runtime = read(ARCHIVE / "FRESH_PLAN.json")["dependencies"]
    for spec in runtime:
        verify(spec)
    frozen.verify_frozen()
    control = read(CONTROL)
    pins.verify_frozen(control)
    return control, runtime


def publish(paths, message):
    assert not run.git("diff", "--cached", "--name-only").strip(), "Unexpected staged files"
    run.publish(paths, message)
    for path in paths:
        run.published(path)
    return run.git("rev-parse", "HEAD").decode().strip()


def stage0():
    stage("STAGE0", controls="Both roots, exhaustive seven-card toys, wrong legal row and archived FI0")
    control, runtime = precheck()
    packets, keys, offsets, archive_cert = opened()
    book_receipt = OUT / "SOURCE_RESERVATION.json"
    if not book_receipt.exists():
        plants.reserve(NEW_TAGS, book_receipt, WORK, 15300029)
    books = read(book_receipt)["books"]
    new_seeds = {tag: dict(source_seed=secrets.randbits(80), key_seed=secrets.randbits(80))
                 for tag in NEW_TAGS}
    shuffle_seed = secrets.randbits(80)
    (new, new_keys, new_offsets, _), _ = plants.build(
        {tag: books[label] for tag, label in NEW_TAGS.items()},
        dict(new_seeds, shuffle=shuffle_seed), frozen.EXPECTED_PREFIXES, NULL, "P3",
        WORK / "answers" / "dev_seeds.json")
    packets.update({tag: new[tag] for tag in NEW_TAGS})
    keys.update(new_keys)
    offsets.update(new_offsets)
    answer_specs = {}
    for tag, key in keys.items():
        assert len(replay(packets[tag], key)) == sum(LENGTHS)
        path = WORK / "answers" / f"{tag}.json"
        write(path, key)
        answer_specs[tag] = dict(answer=pin(path))

    rung_inputs, all_entries, all_answers = {}, {}, {}
    for known in RUNGS:
        prefixes = lengths(known)
        cases = {tag: reframe(packet, prefixes) for tag, packet in packets.items()}
        cases[NULL], attempts = match_null(cases["P3"], shuffle_seed)
        cases = {f"{tag}_{known}": packet for tag, packet in cases.items()}
        configure(prefixes, cases)
        frozen.check_shuffle(cases[f"P3_{known}"], cases[f"{NULL}_{known}"])
        path = WORK / "inputs" / f"rung_{known}.json"
        write(path, cases)
        entries = frozen.prepare_roots(f"R{known}", cases, tuple(cases), control, WORK / "root_export",
                                       precheck=True)
        all_entries.update(entries)
        all_answers.update({f"{tag}_{known}": spec for tag, spec in answer_specs.items()})
        rung_inputs[known] = dict(packets=pin(path), shuffle_attempts=attempts,
                                  roots=pin(OUT / f"R{known}_ROOTS.json"))
    checks = WORK / "checks.json"
    write(checks, dict(cases=all_entries, answers=all_answers))

    def job(name, cap, *args):
        return watch.Job(name, cap, lambda _: [watch.PYTHON, "-B", frozen.CHECKS, run.output(name), checks, *args],
                         deadline=watch.started() + run.STAGE0_DEADLINE)

    jobs = [job("toys", 120, "toys"), job("wrong_row", 200, "wrong")]
    jobs += [job(f"known_{tag}_{arm}", 210, "plant", tag, arm)
             for tag in all_answers for arm in run.ENGINES]
    timing = run.batch(jobs)
    tests = {j.name: read(run.output(j.name)) for j in jobs}
    assert all(row["reaped"] and row["watchdog"] is None for row in timing.values())
    assert tests["toys"]["status"] == tests["wrong_row"]["status"] == "PASS"
    assert all(tests[j.name]["status"] == "SAT" and tests[j.name]["messages"] == 9 for j in jobs[2:])
    checkpoint("STAGE0", status="PASS", checks=tests, timing=timing, answer_files=answer_specs,
               archived_FI0=dict(exact_messages=9, correct=1027, witness=archive_cert))
    assert not PLAN.exists() and not (OUT / "STAGE1_START.json").exists()
    historical_specs = {tag: pin(ARCHIVE / name) for tag, name in
                        dict(pipeline="FRESH_PLAN.json", packets="FRESH_PACKETS.json",
                             grade="STAGE3.json", freeze="FREEZE.json", adapter="FREEZE_ADAPTER.json").items()}
    checkpoint("PLAN", status="FROZEN", synthetic_only=True, law="L1249", cards=29,
               floor_readers=READERS, supplied_card_names=0, message_lengths=LENGTHS,
               archived=historical_specs, checked_frozen_dependencies=len(runtime),
               source_audit=pin(book_receipt), panel=dict(P1="opened step 1528 FI0", P2="opened step 1528 FI1",
                   P3=books[NEW_TAGS["P3"]]["id"], P4=books[NEW_TAGS["P4"]]["id"]),
               dev_seeds=new_seeds, shuffle_seed=shuffle_seed, source_offsets=offsets,
               answer_sha256={tag: sampler.digest(key) for tag, key in keys.items()},
               rung_rule="Floor each original prefix times target / 391, then allocate the deficit by largest fractional remainder, tied by message order.",
               rungs={known: dict(prefixes=lengths(known), **rung_inputs[known]) for known in RUNGS},
               shuffle_rule="P3, one fixed seed, apply suffix shuffle at the rung's boundary.",
               pilot_rule="P1 at 360; a qualifying C1 or after-pins pick selects 360, otherwise use 385.",
               main_rule="At least 3 of 4 at >=1007/1027 with legal exact nine-message replay, zero wrong picks, and a silent evaluable shuffle.",
               short_rung_rule="If main passes with >=3000 awake seconds left, try 342 in order P1, P3, P2, P4. A passing 342 also requires its matched shuffle.",
               miss_rule="Selection if a replay-verified >=1007 candidate exists but is not chosen; otherwise search. Distinguish empty pools from sub-threshold certificates.",
               union=dict(seconds=1200, texts=400, selector="C1", admission="1498"),
               pins=dict(seconds=900, texts=2000, eligibility="C1 abstains with nonempty admitted pool"),
               worker_limit=2, disk_floor_bytes=6*watch.GIB, rss_watchdog_bytes=4*watch.GIB,
               launcher=pin(WRAPPER), plant_builder=pin(BUILDER))
    publish([WRAPPER, BUILDER, PLAN, book_receipt, OUT / "START.json", OUT / "STAGE0_START.json",
             OUT / "DEPENDENCY_CHECK_START.json", OUT / "STAGE0.json", *(OUT / f"R{n}_ROOTS.json" for n in RUNGS)],
            "Freeze and verify the step 1530 Finnish Noita descent panel")


def keys():
    return {tag: read(verify(spec["answer"])["path"])
            for tag, spec in read(OUT / "STAGE0.json")["answer_files"].items()}


def solve_case(known, tag, key=None, entries=None):
    label = f"{tag}_{known}"
    phase = f"R{known}_{tag.upper()}"
    grading = OUT / f"{phase}_GRADE.json"
    if (key is not None or tag == NULL) and grading.is_file():
        return read(grading)
    stage(phase, tag=tag, known=known)
    if entries is None:
        spec = read(PLAN)["rungs"][str(known)]
        entries = read(verify(spec["roots"])["path"])["cases"]
    configure(lengths(known), (label,), frozen.SOLVER)
    seal, _ = frozen.search(phase, (label,), entries)
    decisions = read(OUT / f"{phase}_DECISIONS.json")["cases"]
    repair = pins.panel(phase, entries, seal, decisions, frozen.SOLVER)
    if key is None and tag != NULL:
        return
    sampler.PLANTS, sampler.NULL = (label,), f"{NULL}_{known}"
    answers = {label: key} if key is not None else {}
    union = frozen.grade(phase, seal, entries, answers, shuffle=label if tag == NULL else None,
                         minimum_passes=1)
    fixed = repair.grade(answers)
    _, _, silent, combined = frozen.result_after_pins(union, fixed)
    base, repaired = union["cases"][label], fixed.get(label)
    row = combined.get(label)
    if row:
        for chosen in (base["C1"], row["pick"]):
            if chosen:
                assert chosen["residuals_certified"] == 1027 - chosen["correct"]
                chosen["exact_messages"] = 9
        if row["miss"] == "search":
            row["search_detail"] = "subthreshold" if row["best"] is not None else "empty"
    return checkpoint(f"{phase}_GRADE", status="GRADED", tag=tag, known=known,
                      union=base, pins=repaired, result=row, shuffle_silent=silent,
                      shuffle_wrong_pick=bool(tag == NULL and (base["C1"] or (repaired and repaired["pick"]))))


def can_start_case():
    return previous.remaining() >= frozen.CAP + pins.CAP + watch.RESERVE + 45


def rung(known, order, *, retain_shuffle):
    stage(f"PANEL{known}", order=order, retain_shuffle=retain_shuffle)
    answers = keys()
    rows, skipped = {}, []
    if retain_shuffle:
        order = [*order[:-1], NULL, order[-1]]
    for tag in order:
        path = OUT / f"R{known}_{tag.upper()}_GRADE.json"
        if not path.is_file() and not can_start_case():
            skipped.append(tag)
            continue
        rows[tag] = solve_case(known, tag, answers.get(tag))
    successes = sum(row["result"]["passed"] for tag, row in rows.items() if tag != NULL)
    wrong = sum(row["result"]["wrong_pick"] if tag != NULL else row["shuffle_wrong_pick"]
                for tag, row in rows.items())
    if not retain_shuffle and successes >= 3 and not wrong and can_start_case():
        rows[NULL] = solve_case(known, NULL)
        wrong += rows[NULL]["shuffle_wrong_pick"]
    silent = rows.get(NULL, {}).get("shuffle_silent")
    passing = not skipped and successes >= 3 and not wrong and silent is True
    status = "PASS" if passing else ("INCOMPLETE" if skipped or
                                     (successes >= 3 and not wrong and silent is None) else "FAIL")
    return checkpoint(f"PANEL{known}", status=status, known=known, selected_passes=successes,
                      wrong_picks=wrong, shuffle_silent=silent, skipped_for_awake_limit=skipped,
                      grades={tag: pin(OUT / f"R{known}_{tag.upper()}_GRADE.json") for tag in rows})


def run_dev():
    if not PLAN.exists():
        stage0()
    run.published(PLAN)
    stage("STAGE1", case="P1", known=360, plan=pin(PLAN))
    pilot = solve_case(360, "P1", keys()["P1"])
    known = 360 if pilot["result"]["passed"] else 385
    checkpoint("STAGE1", status="COMPLETE", main_rung=known, pilot=pin(OUT / "R360_P1_GRADE.json"))
    stage("STAGE2", main_rung=known)
    main = rung(known, list(PLANTS), retain_shuffle=True)
    shorter = None
    if main["status"] == "PASS" and previous.remaining() >= 3000:
        shorter = rung(342, ["P1", "P3", "P2", "P4"], retain_shuffle=False)
    winner = 342 if shorter and shorter["status"] == "PASS" else known if main["status"] == "PASS" else None
    checkpoint("STAGE2", status="COMPLETE", main_rung=known, lowest_passing_rung=winner,
               main=pin(OUT / f"PANEL{known}.json"),
               shorter=pin(OUT / "PANEL342.json") if shorter else None)
    if winner is not None:
        from fd1530_handoff import seal
        seal(winner)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage0", "run"))
    args = parser.parse_args()
    setup()
    try:
        with previous.deadline(previous.remaining() - 25):
            (stage0 if args.action == "stage0" else run_dev)()
    except (Exception, KeyboardInterrupt) as error:
        checkpoint("ERROR", status="ERROR", action=args.action, error=repr(error))
        raise

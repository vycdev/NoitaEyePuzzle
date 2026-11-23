"""Run the frozen 43-card puzzle practice pipeline and its sealed fallback."""
import argparse
import os
from pathlib import Path
import shutil

from fm1577_common import legal
from nj1606_common import grade, replay
from sc1409_replay_io import text_hash
from ss1686_moves import (ITERATIONS, RANDOM_SEED, SMOOTH_SEED, frequency, load_native, load_ranks,
                          prefix_hits, random_key, used_rows, write_native)
from ss1691_packets import answer_path, build, select_sources
from ss1691_preflight import OPENED, ORIGIN, PRIOR
from ss1691_runtime import (NATIVE, OUT, ROOT, RUNS, STOCK, TIMER, TMP, awake, boundary, checkpoint,
                            child, committed, external, longjob, pin, read, seal, setup, status,
                            success, utc, verify, write)

MIN_CORRECT = 1007
PHY = dict(messages=9, letters=1027, forward=True, decoded=True, reverse=True)
ARM_43 = (("P", 8, 900), ("R", 6, 900))
ARM_37 = (("P", 8, 120), ("P", 6, 120), ("P", 4, 120), ("R", 6, 1920))
ARMS = {43: ARM_43, 37: ARM_37}
SMOOTH = {43: 600, 37: 120}
CASE_CAP = 2400
STOCK_CAP = 1800
DRAFT_RESERVE = 420
LABELS = ("en0", "en1", "fi0", "fi1")
FREEZE = OUT / "FREEZE.json"


def freeze():
    if FREEZE.exists():
        verify_pipeline()
        return
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    script_names = (
        "ss1691_runtime.py", "ss1691_packets.py", "ss1691_preflight.py", "ss1691_run.py",
        "hp1668_packets.py", "hp1668_sources.py", "dt1568_prepare.py", "cr1413_common.py",
        "cr1413_prepare.py", "cr1558_rules.py", "lf1458_family.py", "eg1279_generator.py",
        "nj1606_prepare.py", "nj1606_common.py", "cs1464_engine.py", "h43_1607_packets.py",
        "sn1674_replay.py", "sn1674_worker.py", "fm1577_common.py", "fm1577_encoding.py",
        "sp1665_search.py", "sc1409_replay_sat.py", "sc1409_sat.py", "ft1578_runtime.py",
        "ft1578_worker.py", "ss1686_checks.py",
    )
    paths = [ROOT / "scripts" / name for name in script_names]
    checked = stage["inherited"]
    pins = {row["path"]: row for row in [*checked, *(pin(p) for p in paths),
            pin(PRIOR), pin(ORIGIN), pin(STOCK), pin(OUT / "PILOT_SOURCES.json"), pin(OUT / "STAGE0.json")]}
    for row in pins.values():
        verify(row)
    write(FREEZE, dict(status="FROZEN_BEFORE_TIMED_SEARCH", utc=utc(), dependencies=pins,
                      cards=[43, 37], supplied=960, source="1668 builder, seeded fresh synthetic works",
                      first_read="First legal replay in arm order. Each arm stops at its first legal replay.",
                      budget=dict(smoother=SMOOTH, arms=ARMS, case_ceiling=CASE_CAP, stock=STOCK_CAP,
                                  random_arms=ARM_43, draft_reserve=DRAFT_RESERVE,
                                  smoother_43_reserve_for_native=12,
                                  panel_policy="Four fresh pairs in EN0 EN1 FI0 FI1 order, alternating plant "
                                  "and shuffle. Reserve one quarter of search time for stock (up to 7200 s). "
                                  "Each phase divides remaining phase time by remaining cases. Clip the 43-card "
                                  "pin arm to half remaining case time when both 900 s arms cannot fit. "
                                  "Retain a 45 s grading and sealing reserve."),
                      pins="Most frequent variable rows in the supplied prefixes, ties by letter index",
                      smoother=dict(seed=SMOOTH_SEED, restart_seeds=[1283, 1284, 1285],
                                    max_iterations=ITERATIONS, native_menu="L1249", kept_ranks=8),
                      random_seed=RANDOM_SEED,
                      opened_gate="Both first replays correct at >=1007/1027 and certified equivalent; "
                                  "both random arms exhaust with zero prefix keys.",
                      sealed_gate="At least three of four first legal plant readings correct at >=1007/1027 "
                                  "and certified equivalent. Zero shuffle full replays. A confirmed pass "
                                  "also requires four silent shuffles (each restricted arm and stock exhaust).",
                      input_scope="Allowlisted synthetic practice files only"))
    seal([*paths[:4], OUT / "START.json", OUT / "STAGE0_START.json", OUT / "STAGE0.json",
          OUT / "PILOT_SOURCES.json", FREEZE], "Freeze the 43-card smoother and replay finishers")


def verify_pipeline():
    committed(FREEZE)
    frozen = read(FREEZE)
    for spec in frozen["dependencies"].values():
        verify(spec)
    return frozen


def prepare_proposal(path, end, directory, timings, *, random=False):
    packet = read(path)
    cards, alphabet = packet["n"], packet["a"]
    target = directory / "proposal.json"
    if random:
        key, stats, ranks = random_key(packet), None, []
    else:
        soft, warm, rank_file = (directory / name for name in ("soft.txt", "warm.txt", "rank.txt"))
        if cards == 43:
            end = min(end, awake() + SMOOTH[43])
            seconds = min(SMOOTH[43], end - awake() - 12)
            cap = min(seconds + 8, end - awake())
        else:
            seconds = SMOOTH[37]
            cap = min(seconds + 8, end - awake())
        timings["smoother"] = child("ss1686_worker.py", ("smooth", path, soft, seconds),
                                    "smoother", cap, directory)
        success(timings["smoother"])
        for mode, dest in (("round", warm), ("rank", rank_file)):
            timings[mode] = external((NATIVE, f"--{mode}", soft, dest), mode, min(25, end-awake()), directory)
            success(timings[mode])
        stats = read(soft.with_suffix(".json"))
        key, ranks = load_native(warm, cards, alphabet), load_ranks(rank_file)
        assert [row["top"][0]["row"] for row in ranks] == key["T"]
    assert sorted(key["q"]) == list(range(cards))
    assert all(legal(row, letter, packet["sites"], "L1249", cards) for letter, row in enumerate(key["T"]))
    write(target, key | dict(frequent=frequency(packet)[0], ranks=ranks, stats=stats,
                             prefix_hits=prefix_hits(packet, key), random=random))
    return target


def compact_grade(packet, truth, witness):
    result = grade(packet, truth, witness, "L1249")
    assert all(result[field] == value for field, value in PHY.items())
    return {field: value for field, value in result.items() if field not in ("reset_edits", "move_edits")}


def proposal_ranks(path, proposal, truth, directory, end):
    packet, proposed = read(path), read(proposal)
    true_key = directory / "opened-key.txt"
    true_ranks = directory / "opened-ranks.txt"
    write_native(truth, true_key)
    try:
        timing = external((NATIVE, "--rank", directory / "soft.txt", true_ranks, true_key),
                          "opened-ranks", min(25, end-awake()), directory)
        success(timing)
    finally:
        true_key.unlink()
    ranks = load_ranks(true_ranks)
    used = used_rows(packet)
    wrong = {str(j): row["true_rank"] for j, row in enumerate(ranks) if proposed["T"][j] != truth["T"][j]}
    assert all((row["true_rank"] > 1) == (str(j) in wrong) for j, row in enumerate(ranks))
    return dict(wrong_rows=wrong, wrong_used_rows={j: rank for j, rank in wrong.items() if int(j) in used},
                frequent_true_ranks={str(j): ranks[j]["true_rank"] for j in proposed["frequent"][:8]},
                used_rows=len(used), reset_names_correct=sum(a == b for a, b in
                zip(proposed["q"], truth["q"], strict=True)), receipt=pin(true_ranks), timing=timing)


def call_arm(path, root, proposal, arm, width, cap, directory):
    name = f"{arm}{width}"
    output = directory / f"{name}.json"
    timing = child("ss1686_worker.py",
                   lambda started: ("finish", path, root, proposal, TIMER, STOCK, output,
                                    arm, width, started, cap, os.getpid()),
                   name, cap, directory)
    raw = read(output) or {}
    counts = {k: raw[k] for k in ("elapsed", "build_seconds", "prefix_models", "suffix_clauses", "pins", "sat")
              if k in raw}
    result = dict(status=status(raw, timing), timing=timing, snapshot=pin(output) if raw else None, **counts)
    if result["status"] == "REPLAY":
        cert = raw["certificate"]
        phy = replay(read(path), cert["witness"], "L1249")
        result.update(physical=phy, first_replay_seconds=cert["seconds"],
                      text_sha256=text_hash(cert["witness"]["plaintext"]))
        print("Readable synthetic practice replay", directory.name, name, flush=True)
    return result


def case_run(tag, path, root, end, *, random=False):
    cards = read(path)["n"]
    directory = RUNS / tag
    directory.mkdir(exist_ok=True)
    began = awake()
    end = min(end, began + CASE_CAP)
    timings, attempts = {}, {}
    proposal, selected, error = None, None, None
    try:
        proposal = prepare_proposal(path, end, directory, timings, random=random)
        for arm, width, nominal in ARMS[cards]:
            left = end - awake()
            if arm == "P" and selected:
                row = dict(status="SKIPPED_AFTER_PIN_REPLAY")
            elif left < 5:
                row = dict(status="NOT_RUN_TIME_LIMIT")
            else:
                # Preserve the radius arm when the shared deadline clips the 43-card ceilings.
                fair = left / 2 if cards == 43 and arm == "P" and left < 1800 else left
                row = call_arm(path, root, proposal, arm, width, min(nominal, fair), directory)
            name = f"{arm}{width}"
            attempts[name] = row
            if not selected and row["status"] == "REPLAY":
                selected = name
            write(directory / "decision.json", dict(status="RUNNING", attempts=attempts,
                                                    proposal=pin(proposal), selected=selected))
    except (RuntimeError, TimeoutError) as exc:
        error = str(exc)
    states = {row["status"] for row in attempts.values()}
    if selected:
        outcome = "REPLAY"
    elif "ERROR" in states or (error and awake() < end-3):
        outcome = "ERROR"
    elif error or states & {"TIME_CAP", "NOT_RUN_TIME_LIMIT"}:
        outcome = "TIME_CAP"
    else:
        outcome = "RESTRICTED_EXHAUSTED"
    stats = read(proposal) if proposal else {}
    row = dict(tag=tag, status=outcome, elapsed=awake()-began, case_budget=max(0, end-began),
               attempts=attempts, selected=selected, proposal=pin(proposal) if proposal else None,
               timings=timings, prefix_hits=stats.get("prefix_hits"), smoother=stats.get("stats"),
               error=error)
    write(directory / "decision.json", row)
    print(tag, outcome, round(row["elapsed"], 2), flush=True)
    return row


def readings(decision, path, truth=None):
    grouped = {}
    arms = decision["attempts"] | ({"stock": decision["stock"]} if "stock" in decision else {})
    for arm, row in arms.items():
        if row["status"] != "REPLAY":
            continue
        cert = read(ROOT / verify(row["snapshot"])["path"])["certificate"]
        witness = cert["witness"]
        digest = text_hash(witness["plaintext"])
        assert digest == row["text_sha256"]
        if digest not in grouped:
            score = compact_grade(read(path), truth, witness) if truth is not None else row["physical"]
            grouped[digest] = dict(arms=[], witness_files=[], grade=score)
        grouped[digest]["arms"].append(arm)
        grouped[digest]["witness_files"].append(row["snapshot"])
    return grouped


def first_grade(decision, distinct):
    arm = decision["selected"]
    return distinct[decision["attempts"][arm]["text_sha256"]]["grade"] if arm else None


def qualifies(witness):
    return bool(witness and witness.get("correct", 0) >= MIN_CORRECT
                and witness["ciphertext_equivalent"] and all(witness[k] == v for k, v in PHY.items()))


def exhaustion(decision):
    states = {"RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT"}
    return bool(decision["attempts"] and all(row["status"] in states for row in decision["attempts"].values()))


def pilot():
    protected = verify_pipeline()
    end = boundary("STAGE1")
    pre = read(OUT / "STAGE0.json")
    cases = {}
    for tag in (*OPENED, "43-en-random"):
        random = tag.endswith("-random")
        origin = OPENED[1] if random else tag
        known = pre["inputs"][origin]
        path, root = (ROOT / verify(known[field])["path"] for field in ("packet", "root"))
        row = case_run(tag, path, root, min(end-30, awake()+1800) if random else end-30, random=random)
        if not random:
            truth_commitment = (known["answer"] if "answer" in known else
                                pre["english_builder"]["answer_commitments"][tag])
            truth = read(ROOT / verify(truth_commitment)["path"])
            distinct = readings(row, path, truth)
            row.update(distinct_readings=distinct, first_grade=first_grade(row, distinct))
            if row["proposal"]:
                row["opened_ranks"] = proposal_ranks(path, ROOT / row["proposal"]["path"],
                                                     truth, RUNS / tag, end)
        cases[tag] = row
        write(TMP / "pilot-progress.json", cases)
    random = cases["43-en-random"]
    silent = exhaustion(random) and set(random["attempts"]) == {"P8", "R6"} and all(
        row.get("prefix_models", 0) == 0 for row in random["attempts"].values())
    passed = silent and all(qualifies(cases[tag]["first_grade"]) for tag in OPENED)
    checkpoint("STAGE1", status="PASS" if passed else "DID_NOT_PASS", random_silent=silent,
               cases=cases, freeze_utc=protected["utc"])
    longjob()
    return passed


def stock(path, root, end, directory):
    output = directory / "stock.json"
    clauses = directory / "stock-clauses.jsonl"
    cap = min(STOCK_CAP, end-awake())
    if cap < 5:
        return dict(status="NOT_RUN_TIME_LIMIT")
    timing = child("sn1674_worker.py",
                   lambda started: (path, root, STOCK, TIMER, output, clauses, started,
                                    cap, os.getpid(), 960), "stock", cap, directory)
    raw = read(output) or {}
    receipt = dict(status=status(raw, timing), timing=timing, snapshot=pin(output) if raw else None,
                   clause_log=pin(clauses) if clauses.exists() else None,
                   **{k: raw[k] for k in ("root_total", "root_open", "prefix_models", "elapsed") if k in raw})
    if receipt["status"] == "REPLAY":
        witness = raw["certificate"]["witness"]
        receipt.update(physical=replay(read(path), witness, "L1249"), text_sha256=text_hash(witness["plaintext"]))
    return receipt


def panel_paths(cards):
    return (OUT / f"SEALED{cards}_SOURCES.json", OUT / f"SEALED{cards}_INPUTS.json",
            OUT / f"SEALED{cards}_DECISIONS.json")


def prepare_panel(cards):
    verify_pipeline()
    stage = "STAGE2" if cards == 43 else "STAGE3_PANEL"
    end = boundary(stage) - (0 if cards == 43 else DRAFT_RESERVE)
    sources, manifest, _ = panel_paths(cards)
    if cards == 37:
        checkpoint("STAGE2", status="SKIPPED", reason="Opened 43-card power gate did not pass")
    if not sources.exists():
        timing = child("ss1691_packets.py", ("sources", sources, *LABELS), f"sources-{cards}",
                       min(240, end-awake()-30))
        success(timing)
    if not manifest.exists():
        build(cards, sources, manifest, end-45, matched=True)
    stages = [OUT / "STAGE1_START.json", OUT / "STAGE1.json", OUT / f"{stage}_START.json"]
    stages += [OUT / "STAGE2.json"] if cards == 37 else []
    seal([*stages, sources, manifest], f"Seal all eight {cards}-card practice input hashes")


def panel(cards):
    verify_pipeline()
    stage = "STAGE2" if cards == 43 else "STAGE3_PANEL"
    end = boundary(f"{stage}_SEARCH") - (0 if cards == 43 else DRAFT_RESERVE)
    _, manifest, decision = panel_paths(cards)
    input_commit = committed(manifest)
    prepared = read(manifest)
    plant_tags = [f"{cards}-{label}-960" for label in LABELS]
    tags = [tag + suffix for tag in plant_tags for suffix in ("", "-shuffle")]
    assert set(tags) == set(prepared["inputs"])
    solver_end = end-45
    pipeline_end = solver_end - min(4 * STOCK_CAP, max(0, (solver_end-awake()) * .25))

    def pair(tag):
        return tuple(ROOT / verify(prepared["inputs"][tag][field])["path"] for field in ("packet", "root"))

    rows = {}
    for index, tag in enumerate(tags):
        share = max(0, (pipeline_end-awake()) / (len(tags)-index))
        rows[tag] = case_run(tag, *pair(tag), awake()+min(CASE_CAP, share))
        write(TMP / f"sealed{cards}-progress.json", rows)
    shuffles = tags[1::2]
    for index, tag in enumerate(shuffles):
        share = max(0, (solver_end-awake()) / (len(shuffles)-index))
        rows[tag]["stock"] = stock(*pair(tag), awake()+min(STOCK_CAP, share), RUNS / tag)
        write(RUNS / tag / "decision.json", rows[tag])
        write(TMP / f"sealed{cards}-progress.json", rows)

    write(decision, dict(status="SEALED_BEFORE_ANSWERS", utc=utc(), input_commit=input_commit, cases=rows))
    decision_commit = seal([decision], f"Commit blind {cards}-card decisions before grading")
    grades = {}
    for tag, row in read(decision)["cases"].items():
        path, _ = pair(tag)
        if tag in shuffles:
            distinct = readings(row, path)
            grades[tag] = dict(silent=exhaustion(row) and row["stock"]["status"] == "PREFIX_EXHAUSTED",
                               pipeline=row["status"], stock=row["stock"]["status"], distinct_readings=distinct)
        else:
            truth = read(ROOT / verify(prepared["answer_commitments"][tag])["path"])
            replay(read(path), truth, "L1249")
            distinct = readings(row, path, truth)
            primary = first_grade(row, distinct)
            grades[tag] = dict(first=primary, qualifies=qualifies(primary),
                               status=row["status"], distinct_readings=distinct)
    good = sum(grades[tag]["qualifies"] for tag in plant_tags)
    silent = sum(grades[tag]["silent"] for tag in shuffles)
    null_reads = sum(bool(grades[tag]["distinct_readings"]) for tag in shuffles)
    result = "PASS" if good >= 3 and silent == 4 else "DID_NOT_PASS"
    checkpoint(stage, status=result, qualifying_plants=good, silent_shuffles=silent,
               shuffles_with_full_replay=null_reads, requested_plant_and_zero_replay_threshold=good >= 3 and not null_reads,
               grades=grades, input_commit=input_commit, decision_commit=decision_commit)
    longjob()


def run_pilot():
    freeze()
    if not (OUT / "STAGE1.json").exists():
        pilot()


def exec_native(command):
    executable = shutil.which(command[0])
    assert executable
    os.execv(executable, [executable, *command[1:]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "prepare-panel", "panel", "exec", "longjob"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.mode == "exec":
        exec_native(args.args)
    else:
        setup()
        if args.mode == "pilot":
            run_pilot()
        elif args.mode == "longjob":
            print(longjob(), flush=True)
        else:
            opened = read(OUT / "STAGE1.json")
            cards = 43 if opened["status"] == "PASS" else 37
            (prepare_panel if args.mode == "prepare-panel" else panel)(cards)

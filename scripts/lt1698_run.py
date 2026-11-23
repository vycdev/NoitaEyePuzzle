"""Run the frozen shorter-prefix opened and sealed puzzle panels."""

import argparse
import os
from pathlib import Path

from cl1466_engine import load_case
from fm1577_common import legal
from nj1606_common import grade, replay
from sc1409_replay_io import text_hash
from ss1686_moves import adapter, frequency, load_native, load_ranks, prefix_hits, used_rows, write_native
from ss1686_run import committed, seal

from lt1698_endings import ENDING_CAP, scan
from lt1698_packets import build_pair
from lt1698_preflight import ARMS, ARM_CAP, MIN_CORRECT, PROPOSAL_CAP, SEALED_MIN_REMAINING
from lt1698_runtime import (LABELS, NATIVE, OUT, ROOT, RUNS, STOCK, TIMER, TMP,
                           answer_path, awake, boundary, checkpoint, child, external, hard_end,
                           inputs, pin, read, setup, status, success, verify, write)

VALID_NEGATIVES = {"RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT", "TIME_CAP"}


def frozen():
    path = OUT / "FREEZE.json"
    revision = committed(path)
    config = read(path)
    for record in config["dependencies"].values():
        verify(record)
    for field in ("stage0", "stage0_joint", "stage1", "ending_rule"):
        verify(config[field])
    return config, revision


def verify_path(row, field):
    return ROOT / verify(row[field])["path"]


def proposal(packet, directory, end, truth=None):
    started = awake()
    end = min(end, started + PROPOSAL_CAP)
    soft, warm, ranks_path = (directory / name for name in ("soft.txt", "warm.txt", "rank8.txt"))
    seconds = min(PROPOSAL_CAP, end - awake() - 12)
    timings = {}
    timings["smooth"] = child("ss1686_worker.py", ("smooth", packet, soft, seconds), "smooth",
                              min(seconds + 8, end - awake()), directory)
    success(timings["smooth"])
    for mode, target in (("round", warm), ("rank", ranks_path)):
        timings[mode] = external((NATIVE, f"--{mode}", soft, target), mode,
                                 min(25, end - awake()), directory)
        success(timings[mode])
    data = read(packet)
    key = load_native(warm, data["n"], data["a"])
    ranks = load_ranks(ranks_path)
    assert sorted(key["q"]) == list(range(data["n"]))
    assert [row["top"][0]["row"] for row in ranks] == key["T"]
    assert all(legal(row, letter, data["sites"], "L1249", data["n"])
               for letter, row in enumerate(key["T"]))
    row = key | dict(frequent=frequency(data)[0], ranks=ranks, prefix_hits=prefix_hits(data, key),
                     stats=read(soft.with_suffix(".json")))
    ordinary = directory / "proposal.json"
    write(ordinary, row)
    result = dict(proposal=pin(ordinary), prefix_hits=row["prefix_hits"], smoother=row["stats"],
                  pins=row["frequent"][:8], timings=timings, awake_seconds=awake()-started)
    if truth is not None:
        known, comparison = (directory / name for name in ("opened-key.txt", "opened-ranks.txt"))
        write_native(truth, known)
        try:
            timings["opened_ranks"] = external((NATIVE, "--rank", soft, comparison, known),
                                                "opened-ranks", 25, directory)
            success(timings["opened_ranks"])
        finally:
            known.unlink()
        exact = load_ranks(comparison)
        used = used_rows(data)
        assert all((r["true_rank"] == 1) == (key["T"][j] == truth["T"][j])
                   for j, r in enumerate(exact))
        result["opened_ranks"] = dict(all_true_ranks=[r["true_rank"] for r in exact],
                                      used_rows=sorted(used), pin_ranks={x: exact[x]["true_rank"]
                                                                       for x in result["pins"]},
                                      reset_names_correct=sum(x == y for x, y in
                                                              zip(key["q"], truth["q"], strict=True)),
                                      receipt=pin(comparison))
    return result


def ending_selection(packet, raw, language, directory, end, fixed, arm_name="P8"):
    if end - awake() < 6:
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED")
    data = read(packet)
    key = read(raw)["certificate"]["witness"]
    try:
        _, scan_receipt = scan(data, key, directory, end - 3, f"{arm_name}-equivalent", fixed)
    except (RuntimeError, TimeoutError):
        timings = sorted(directory.glob(f"{arm_name}-equivalent-*.timing.json"))
        if not timings or read(timings[-1])["watchdog"] != "time":
            raise
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan_timing=read(timings[-1]))
    if end - awake() < 3:
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan=scan_receipt)
    spec = directory / f"{arm_name}-score-input.json"
    result = directory / f"{arm_name}-selected.json"
    write(spec, dict(language=language, readings=str(ROOT / scan_receipt["readings"]["path"])))
    cutoff = min(ENDING_CAP, end - awake())
    timing = child("lt1698_worker.py", ("rank", packet, raw, result, spec, awake() + cutoff),
                   f"{arm_name}-score", cutoff, directory)
    if timing["watchdog"] == "time":
        return dict(status="ARM_CAP_FIRST_KEY_RETAINED", scan=scan_receipt, score_timing=timing)
    success(timing)
    chosen = read(result)
    return {field: value for field, value in chosen.items() if field != "witness"} | dict(
        status="COMPLETE", snapshot=pin(result), scan=scan_receipt, score_timing=timing)


def arm(name, packet, root, guess, cap, directory, language):
    started = awake()
    output = directory / f"{name}.json"
    params = lambda begun: ("finish", packet, root, guess, TIMER, STOCK, output,
                            name[0], int(name[1:]), begun, cap, os.getpid())
    timing = child("ss1686_worker.py", params, name, cap, directory)
    raw = read(output) or {}
    counts = {key: raw[key] for key in ("elapsed", "build_seconds", "prefix_models", "suffix_clauses",
                                      "pins", "sat") if key in raw}
    result = dict(status=status(raw, timing), timing=timing, snapshot=pin(output) if raw else None,
                  nominal_cap=ARM_CAP, **counts)
    if result["status"] == "REPLAY":
        certificate = raw["certificate"]
        key = certificate["witness"]
        fixed = raw["pins"]
        if name == "R6":
            proposed = read(guess)["T"]
            matched = [i for i, (actual, other) in enumerate(zip(key["T"], proposed, strict=True))
                       if actual == other]
            if len(proposed) - len(matched) == 6:
                fixed = matched
        ending = ending_selection(packet, output, language, directory, started + cap, fixed, name)
        if ending["status"] == "COMPLETE":
            key = read(verify_path(ending, "snapshot"))["witness"]
        if name == "R6":
            assert sum(x != y for x, y in zip(key["T"], proposed, strict=True)) <= 6
        else:
            proposed = read(guess)["T"]
            assert all(key["T"][x] == proposed[x] for x in raw["pins"])
        result.update(physical=replay(read(packet), key, "L1249"), ending=ending,
                      text_sha256=text_hash(key["plaintext"]), first_replay_seconds=certificate["seconds"])
        print("Legal synthetic replay", directory.name, name, flush=True)
    return result | dict(total_awake_seconds=round(awake() - started, 3))


def open_grade(attempt, packet, truth):
    if attempt["status"] != "REPLAY":
        return None
    ending = attempt.get("ending", {})
    if ending.get("status") == "COMPLETE":
        key = read(verify_path(ending, "snapshot"))["witness"]
    else:
        key = read(verify_path(attempt, "snapshot"))["certificate"]["witness"]
    if "text_sha256" in attempt:
        assert text_hash(key["plaintext"]) == attempt["text_sha256"]
    result = grade(read(packet), truth, key, "L1249")
    return {k: v for k, v in result.items() if k not in ("reset_edits", "move_edits")}


def qualifies(score):
    return bool(score and score["correct"] >= MIN_CORRECT and score["ciphertext_equivalent"]
                and score["messages"] == 9 and score["letters"] == 1027
                and all(score[key] for key in ("forward", "decoded", "reverse")))


def allocation(end, nominal, other_work):
    return max(0, min(nominal, end - awake() - other_work))


def verdict(rows, arms):
    plants = [row for tag, row in rows.items() if not tag.endswith("-shuffle")]
    shuffles = [row for tag, row in rows.items() if tag.endswith("-shuffle")]
    counts = {}
    arm_shuffles = {}
    plant_outcomes = {}
    for name in arms:
        scores = [row["attempts"][name] for row in plants]
        counts[name] = sum(qualifies(attempt.get("grade")) for attempt in scores)
        plant_outcomes[name] = dict(
            no_key=sum(attempt["status"] in VALID_NEGATIVES for attempt in scores),
            below_98=sum(attempt["status"] == "REPLAY" and not qualifies(attempt.get("grade"))
                         for attempt in scores),
            unresolved=sum(attempt["status"] not in VALID_NEGATIVES | {"REPLAY"} for attempt in scores))
        arm_shuffles[name] = {
            "keyless": sum(row["attempts"][name]["status"] in VALID_NEGATIVES for row in shuffles),
            "keys": sum(row["attempts"][name]["status"] == "REPLAY" for row in shuffles),
        }
    clean = sum(all(row["attempts"][name]["status"] in VALID_NEGATIVES for name in arms) for row in shuffles)
    shuffle_keys = sum(any(row["attempts"][name]["status"] == "REPLAY" for name in arms) for row in shuffles)
    passed = counts["P8"] >= 3 and clean == len(shuffles) == 4
    return dict(qualifying_plants=counts, plant_outcomes=plant_outcomes, shuffle_outcomes=arm_shuffles,
                silent_shuffles=clean, shuffle_keys=shuffle_keys, passed=passed)


def run_panel(manifest, tag, end, arms, answers=None, level=None):
    rows = {}
    plant_tags = [t for t in manifest["inputs"] if not t.endswith("-shuffle")]
    ordered = [t + suffix for t in plant_tags for suffix in ("", "-shuffle")]
    paths = {t: tuple(verify_path(manifest["inputs"][t], field) for field in ("packet", "root"))
             for t in ordered}
    progress = TMP / f"{tag}-progress.json"
    assert len(plant_tags) == 4 and len(ordered) == 8
    for index, t in enumerate(plant_tags):
        base_path, _ = paths[t]
        directory = RUNS / t
        directory.mkdir(exist_ok=True)
        left = allocation(end, PROPOSAL_CAP, (len(plant_tags) - index - 1) * 130 + len(ordered) * 105)
        truth = read(verify_path(answers, t)) if answers is not None else None
        if left < 30:
            result = dict(error="Hard study deadline left less than 30 seconds for this proposal")
        else:
            try:
                result = proposal(base_path, directory, awake() + left, truth)
                if result["smoother"]["iterations"] != 480:
                    result["error"] = "Proposal did not complete the frozen 480 iterations"
            except (RuntimeError, TimeoutError) as exc:
                result = dict(error=str(exc))
        rows[t] = dict(proposal=result, attempts={})
        paired = f"{t}-shuffle"
        assert adapter(read(base_path)) == adapter(read(paths[paired][0]))
        rows[paired] = dict(proposal={k: v for k, v in result.items()
                                     if k not in ("opened_ranks", "timings", "awake_seconds")}
                            | dict(identical_supplied_prefix=t), attempts={})
        write(progress, rows)

    for name in arms:
        arm_end = end
        if level == 840 and name == "R6":
            p8_pass = verdict(rows, ("P8",))["passed"]
            if p8_pass:
                # Preserve the sealed-entry allowance when the report-only arm can finish in time.
                arm_end = min(hard_end() - SEALED_MIN_REMAINING - 15, end)
                if arm_end < awake() + len(ordered) * 105:
                    arm_end = min(end, awake() + len(ordered) * 105)
            else:
                arm_end = min(end, hard_end() - 240 - 480 - 2400)
        elif level == 868 and name == "R6" and verdict(rows, ("P8",))["passed"]:
            arm_end = min(end, max(hard_end() - SEALED_MIN_REMAINING - 15, awake() + len(ordered) * 105))
        for index, t in enumerate(ordered):
            row = rows[t]
            cap = allocation(arm_end, ARM_CAP, (len(ordered) - index - 1) * 105)
            if "error" in row["proposal"]:
                decision = dict(status="NOT_RUN_PROPOSAL_FAILURE", error=row["proposal"]["error"])
            elif cap < 3:
                decision = dict(status="NOT_RUN_HARD_LIMIT")
            else:
                directory = RUNS / t
                directory.mkdir(exist_ok=True)
                guess = verify_path(row["proposal"], "proposal")
                decision = arm(name, *paths[t], guess, cap, directory, manifest["inputs"][t]["language"])
                if answers is not None and t in answers:
                    decision["grade"] = open_grade(decision, paths[t][0], read(verify_path(answers, t)))
            row["attempts"][name] = decision
            write(progress, rows)
        if level is not None:
            completed = arms[:arms.index(name) + 1]
            checkpoint(f"OPENED{level}_{name}", status="COMPLETE", **verdict(rows, completed))
    return rows


def stage2():
    _, revision = frozen()
    end = boundary("STAGE2")
    panels = read(OUT / "STAGE0.json")["panels"]
    history, selected = {}, None
    for level in (840, 868):
        suffix = str(level)
        panel_end = boundary(f"OPENED{level}", end - (2880 if level == 840 else 480))
        panel = panels[suffix]
        rows = run_panel(panel, f"opened{level}", panel_end, ARMS, panel["answers"], level=level)
        gate = verdict(rows, ARMS)
        checkpoint(f"OPENED{level}", status="PASS" if gate["passed"] else "DID_NOT_PASS",
                   freeze_commit=revision, cases=rows, **gate)
        history[suffix] = pin(OUT / f"OPENED{level}.json")
        if gate["passed"]:
            selected = level
            break
    checkpoint("STAGE2", status="PASS" if selected else "DID_NOT_PASS",
               freeze_commit=revision, selected_level=selected, opened_receipts=history)
    if not selected:
        checkpoint("STAGE3", status="SKIPPED_OPENED_GATE", sealed_plants=0)


def stage3():
    config, revision = frozen()
    opened_gate = read(OUT / "STAGE2.json")
    level = opened_gate["selected_level"]
    if level is None:
        return
    search_allowed = hard_end() - awake() >= SEALED_MIN_REMAINING
    end = boundary("STAGE3")
    from dt1568_prepare import CONTRACT, GEOMETRY
    import ss1691_packets as sources

    source_file = OUT / "SEALED_SOURCES.json"
    timing = child("lt1698_worker.py", ("sources", source_file), "fresh-sources",
                   min(720, end - awake() - 60))
    success(timing)
    works = read(source_file)["works"]
    assert set(works) == set(LABELS)
    assert len({work["id"] for work in works.values()}) == 4
    assert len({work["normalized_body_sha256"] for work in works.values()}) == 4
    cuts = config["cuts"][str(level)]
    sources.SEED = config["source_seed"]
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    rows, checks, answers = {}, {}, {}
    for label in LABELS:
        tag = f"37-sealed-{label}-{level}"
        work = works[label]
        full, answer, draw, provenance = sources.source_and_packet(label, work, 37, geometry, branches)
        new, check = build_pair(full, answer, tag, cuts, label[:2], draw["seeds"]["shuffle"], end, matched=True)
        rows.update(new)
        target = answer_path(tag)
        write(target, answer | dict(source=work["id"], provenance=provenance))
        target.chmod(0o600)
        answers[tag] = pin(target)
        checks[tag] = check | dict(draw=draw, source=work["id"])

    manifest_path = OUT / "SEALED_INPUTS.json"
    manifest = dict(inputs=rows, answer_commitments=answers, cuts=cuts, controls=checks,
                    supplied=level, sources=pin(source_file), source_timing=timing, freeze_commit=revision)
    write(manifest_path, manifest)
    input_commit = seal([OUT / "STAGE3_START.json", source_file, manifest_path],
                        f"Seal eight fresh {level}-letter puzzle input hashes")
    if not search_allowed:
        checkpoint("STAGE3", status="PACKETS_ONLY_HARD_LIMIT", sealed_plants=4, input_commit=input_commit,
                   reason="Fewer than 80 awake minutes remained when the opened panel finished.")
        return
    end = boundary("STAGE3_SEARCH")
    assert committed(manifest_path) == input_commit
    decisions = run_panel(manifest, f"sealed{level}", end - 45, ("P8",))
    decision_path = OUT / "SEALED_DECISIONS.json"
    write(decision_path, dict(status="SEALED_BEFORE_ANSWERS", input_commit=input_commit,
                              selected_arm="P8", supplied=level, cases=decisions))
    decision_commit = seal([OUT / "STAGE3_SEARCH_START.json", decision_path],
                           f"Seal blind {level}-letter puzzle decisions before grading")
    assert committed(decision_path) == decision_commit
    rows = read(decision_path)["cases"]
    for tag, key in answers.items():
        truth = read(ROOT / verify(key)["path"])
        packet, _ = inputs(tag)
        rows[tag]["attempts"]["P8"]["grade"] = open_grade(rows[tag]["attempts"]["P8"], packet, truth)
    gate = verdict(rows, ("P8",))
    checkpoint("STAGE3", status="PASS" if gate["passed"] else "DID_NOT_PASS",
               arm="P8", supplied=level, sealed_plants=4, input_commit=input_commit,
               decision_commit=decision_commit, cases=rows, **gate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage2", "stage3"))
    args = parser.parse_args()
    setup()
    try:
        {"stage2": stage2, "stage3": stage3}[args.stage]()
    except Exception as exc:
        checkpoint(f"{args.stage.upper()}_FAILURE", status="STOPPED", error=repr(exc))
        raise

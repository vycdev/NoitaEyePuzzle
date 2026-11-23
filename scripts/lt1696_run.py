"""Run the frozen opened panel, conditional 930 diagnostic, and sealed stage."""

import argparse
import os
from pathlib import Path

from cl1466_engine import load_case
from fm1577_common import legal
from nj1606_common import grade, replay
from sc1409_replay_io import text_hash
from ss1686_moves import adapter, frequency, load_native, load_ranks, prefix_hits, used_rows, write_native
from ss1686_run import committed, seal

from lt1696_packets import build_pair, opened
from lt1696_preflight import (ARMS, ARM_CAP, ARM_RESERVE, DIAGNOSTIC_RESERVE, MIN_CORRECT,
                              PROPOSAL_CAP, PROPOSAL_RESERVE, SEALED_MIN_REMAINING)
from lt1696_runtime import (LABELS, NATIVE, OUT, RANKER, ROOT, RUNS, STOCK, TIMER, TMP,
                           answer_path, awake, boundary, checkpoint, child, external, hard_end,
                           inputs, pin, read, setup, status, success, verify, write)

VALID_NEGATIVES = {"RESTRICTED_EXHAUSTED", "BASE_ROOT_UNSAT", "TIME_CAP"}


def frozen():
    path = OUT / "FREEZE.json"
    revision = committed(path)
    config = read(path)
    for record in config["dependencies"].values():
        verify(record)
    return config, revision


def verify_path(row, field):
    return ROOT / verify(row[field])["path"]


def proposal(packet, directory, end, use_core, truth=None):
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
    if use_core:
        extended = directory / "rank128.txt"
        timings["rank128"] = external((RANKER, "--rank", soft, extended), "rank128", 25, directory)
        success(timings["rank128"])
        more = load_ranks(extended)
        assert len(ranks) == len(more) and all(
            before["legal_choices"] == after["legal_choices"] and before["top"] == after["top"][:8]
            for before, after in zip(ranks, more, strict=True))
        assert all(entry["legal_choices"] >= len(entry["top"]) for entry in more)
        path = directory / "proposal128.json"
        write(path, row | dict(ranks=more))
        result["core_proposal"] = pin(path)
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


def arm(name, packet, root, guess, cap, directory):
    output = directory / f"{name}.json"
    if name == "CORE":
        entry = "lt1696_worker.py"
        params = lambda started: ("core", packet, root, guess, TIMER, output, started, cap, os.getpid())
    else:
        entry = "ss1686_worker.py"
        params = lambda started: ("finish", packet, root, guess, TIMER, STOCK, output,
                                  name[0], int(name[1:]), started, cap, os.getpid())
    timing = child(entry, params, name, cap, directory)
    raw = read(output) or {}
    counts = {key: raw[key] for key in ("elapsed", "build_seconds", "prefix_models", "suffix_clauses",
                                      "pins", "sat", "rounds", "final_cutoffs") if key in raw}
    result = dict(status=status(raw, timing), timing=timing, snapshot=pin(output) if raw else None,
                  nominal_cap=ARM_CAP, **counts)
    if result["status"] == "REPLAY":
        certificate = raw["certificate"]
        witness = certificate["witness"]
        result.update(physical=replay(read(packet), witness, "L1249"),
                      text_sha256=text_hash(witness["plaintext"]), first_replay_seconds=certificate["seconds"])
        print("Readable synthetic replay", directory.name, name, flush=True)
    return result


def open_grade(attempt, packet, truth):
    if attempt["status"] != "REPLAY":
        return None
    witness = read(verify_path(attempt, "snapshot"))["certificate"]["witness"]
    assert text_hash(witness["plaintext"]) == attempt["text_sha256"]
    result = grade(read(packet), truth, witness, "L1249")
    return {k: v for k, v in result.items() if k not in ("reset_edits", "move_edits")}


def qualifies(score):
    return bool(score and score["correct"] >= MIN_CORRECT and score["ciphertext_equivalent"]
                and score["messages"] == 9 and score["letters"] == 1027
                and all(score[key] for key in ("forward", "decoded", "reverse")))


def allocation(end, nominal, other_work):
    remaining = end - awake()
    return max(0, min(nominal, remaining - other_work))


def run_panel(manifest, tag, end, arms, answers=None):
    rows = {}
    full_tags = list(manifest["inputs"])
    plant_tags = [t for t in full_tags if not t.endswith("-shuffle")]
    ordered = [t+suffix for t in plant_tags for suffix in ("", "-shuffle") if t+suffix in full_tags]
    paths = {t: tuple(verify_path(manifest["inputs"][t], field) for field in ("packet", "root"))
             for t in ordered}
    progress = TMP / f"{tag}-progress.json"
    proposal_errors = (RuntimeError, TimeoutError)
    for index, t in enumerate(plant_tags):
        base_path, _ = paths[t]
        directory = RUNS / t
        directory.mkdir(exist_ok=True)
        left = allocation(end, PROPOSAL_CAP, (len(plant_tags)-index-1)*PROPOSAL_RESERVE
                          + len(ordered)*ARM_RESERVE*len(arms) + 30)
        truth = read(verify_path(answers, t)) if answers is not None else None
        try:
            if left < 30:
                raise TimeoutError("Hard study deadline left less than 30 seconds for this proposal")
            result = proposal(base_path, directory, awake()+left, "CORE" in arms, truth)
        except proposal_errors as exc:
            result = dict(error=str(exc))
        rows[t] = dict(proposal=result, attempts={})
        paired = f"{t}-shuffle"
        if paired in paths:
            assert adapter(read(base_path)) == adapter(read(paths[paired][0]))
            rows[paired] = dict(proposal={k: v for k, v in result.items()
                                         if k not in ("opened_ranks", "timings", "awake_seconds")}
                                | dict(identical_supplied_prefix=t), attempts={})
        write(progress, rows)

    tasks = [(t, name) for name in arms for t in ordered]
    for index, (t, name) in enumerate(tasks):
        row = rows[t]
        pending = len(tasks)-index-1
        cap = allocation(end, ARM_CAP, pending*ARM_RESERVE)
        if "error" in row["proposal"]:
            decision = dict(status="NOT_RUN_PROPOSAL_FAILURE", error=row["proposal"]["error"])
        elif cap < 3:
            decision = dict(status="NOT_RUN_HARD_LIMIT")
        else:
            directory = RUNS / t
            directory.mkdir(exist_ok=True)
            guess = verify_path(row["proposal"], "core_proposal" if name == "CORE" else "proposal")
            decision = arm(name, *paths[t], guess, cap, directory)
            if answers is not None and t in answers:
                decision["grade"] = open_grade(decision, paths[t][0], read(verify_path(answers, t)))
        row["attempts"][name] = decision
        write(progress, rows)
    return rows


def verdict(rows, arms):
    plants = [row for tag, row in rows.items() if not tag.endswith("-shuffle")]
    shuffles = [row for tag, row in rows.items() if tag.endswith("-shuffle")]
    counts = {name: sum(qualifies(row["attempts"][name].get("grade")) for row in plants) for name in arms}
    clean = sum(all(row["attempts"][name]["status"] in VALID_NEGATIVES for name in arms) for row in shuffles)
    shuffle_keys = sum(any(row["attempts"][name]["status"] == "REPLAY" for name in arms) for row in shuffles)
    passes = [name for name in arms if counts[name] >= 3 and clean == len(shuffles) == 4]
    return dict(qualifying_plants=counts, silent_shuffles=clean, shuffle_keys=shuffle_keys,
                passing_arms=passes, selected=passes[0] if passes else None)


def stage2():
    _, revision = frozen()
    end = boundary("STAGE2")
    stage0 = read(OUT / "STAGE0.json")
    panel = stage0["panel"]
    rows = run_panel(panel, "opened899", end - DIAGNOSTIC_RESERVE, ARMS, panel["answers"])
    gate = verdict(rows, ARMS)
    checkpoint("STAGE2", status="PASS" if gate["selected"] else "DID_NOT_PASS",
               freeze_commit=revision, cases=rows, **gate)
    if not gate["selected"]:
        diag_end = boundary("STAGE2_930")
        diagnostic = opened(stage0["archives"], 930, diag_end, matched=False)
        rows = run_panel(diagnostic, "opened930", diag_end, ARMS, diagnostic["answers"])
        checkpoint("STAGE2_930", status="REPORT_ONLY", panel=diagnostic, cases=rows, **verdict(rows, ARMS))
        checkpoint("STAGE3", status="SKIPPED_OPENED_GATE", sealed_plants=0)


def stage3():
    config, revision = frozen()
    opened_gate = read(OUT / "STAGE2.json")
    selected = opened_gate["selected"]
    if not selected:
        return
    search_allowed = hard_end() - awake() >= SEALED_MIN_REMAINING
    end = boundary("STAGE3")
    from dt1568_prepare import CONTRACT, GEOMETRY
    import ss1691_packets as sources

    source_file = OUT / "SEALED_SOURCES.json"
    timing = child("lt1696_worker.py", ("sources", source_file), "fresh-sources",
                   min(720, end-awake()-60))
    success(timing)
    works = read(source_file)["works"]
    assert set(works) == set(LABELS)
    assert len({work["id"] for work in works.values()}) == 4
    assert len({work["normalized_body_sha256"] for work in works.values()}) == 4
    cuts = config["cuts"]["899"]
    sources.SEED = config["source_seed"]
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    rows, checks, answers = {}, {}, {}
    for label in LABELS:
        tag = f"37-sealed-{label}-899"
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
                    sources=pin(source_file), source_timing=timing, freeze_commit=revision)
    write(manifest_path, manifest)
    start = OUT / "STAGE3_START.json"
    input_commit = seal([start, source_file, manifest_path], "Seal eight fresh 899-letter puzzle input hashes")
    if not search_allowed:
        checkpoint("STAGE3", status="PACKETS_ONLY_HARD_LIMIT", sealed_plants=4, input_commit=input_commit,
                   reason="Fewer than 80 awake minutes remained when the opened panel finished.")
        return
    end = boundary("STAGE3_SEARCH")
    decisions = run_panel(manifest, "sealed899", end-45, (selected,))
    decision_path = OUT / "SEALED_DECISIONS.json"
    write(decision_path, dict(status="SEALED_BEFORE_ANSWERS", input_commit=input_commit,
                              selected_arm=selected, cases=decisions))
    decision_commit = seal([OUT / "STAGE3_SEARCH_START.json", decision_path],
                           "Commit the blind 899-letter puzzle decisions before grading")
    assert committed(decision_path) == decision_commit
    rows = read(decision_path)["cases"]
    for tag, key in answers.items():
        truth = read(ROOT / verify(key)["path"])
        packet, _ = inputs(tag)
        rows[tag]["attempts"][selected]["grade"] = open_grade(rows[tag]["attempts"][selected], packet, truth)
    gate = verdict(rows, (selected,))
    checkpoint("STAGE3", status="PASS" if gate["selected"] else "DID_NOT_PASS",
               arm=selected, sealed_plants=4, input_commit=input_commit,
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

"""Verify and grade the finished synthetic PORTFOLIO continuation."""
import argparse
import ast
from collections import Counter
import datetime as dt
from functools import lru_cache
import hashlib
from pathlib import Path
import shutil
import subprocess

from cr1391_common import COPY, RECEIPTS, ROOT, check, digest, load, matches, save, stamp
from wc1390_run import LANE1

PORT = ROOT / "results/portfolio_1360_20261117"
LONG = Path("results/portfolio_cont_1372")
RESULT = COPY / "generated/RESULT.json"
TAGS = ("fresh0_en", "fresh1_en")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()


def datetime_at(value):
    return dt.datetime.fromisoformat(value)


def history_proof(path):
    name = str(path.relative_to(ROOT))
    commit, when = git("log", "-1", "--format=%H%x09%cI", "--", name).split("\t")
    sha = hashlib.sha256(subprocess.check_output(["git", "show", f"{commit}:{name}"], cwd=ROOT))
    assert sha.hexdigest() == digest(path)["sha256"]
    return {"commit": commit, "utc": when, "file": digest(path)}


def frozen_asset(pin, *, restore=True):
    local = ROOT / pin["path"]
    if local.is_file():
        return check(local, pin)
    fallback = check(LANE1 / pin["path"], pin)
    if not restore:
        return fallback
    snapshot = COPY / "1360_pins" / pin["path"]
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    if not snapshot.exists():
        shutil.copyfile(fallback, snapshot)
    return check(snapshot, pin)


def copied(pin):
    return COPY / Path(pin["path"]).relative_to(LONG)


def seals():
    start = stamp("A_verify_start")
    job = ROOT.parent / "NoitaEyePuzzle-longjob-portfolio_cont_1372"
    result = load(RESULT)
    assert result["status"] == "complete" and result["answers_opened"] == 0
    assert not result["grading_performed"] and result["null_calls"] == 0
    handoff = check(PORT / "LONGJOB_HANDOFF.json", result["handoff"])
    original = load(handoff)
    check(PORT / "FREEZE.json", original["freeze"])
    result_pin = digest(RESULT)
    if (job / LONG / "generated/RESULT.json").is_file():
        check(job / LONG / "generated/RESULT.json", result_pin)

    # The job used absolute symlinks to its disposable clone. Materialize only
    # the five individually pinned runtime assets in our copy.
    for pin in original["solver_pins"]:
        path = Path(pin["path"])
        if path.parent == Path("generated/pf1360"):
            frozen = COPY / "generated/runtime" / path.name
            if frozen.is_symlink():
                source = check(job / path, pin)
                frozen.unlink()
                shutil.copy2(source, frozen)
            check(frozen, pin)

    try:
        old_seals = subprocess.check_output(
            ["git", "-C", str(job), "ls-files", "--", str(LONG / "generated/seals")],
            text=True).splitlines()
    except subprocess.CalledProcessError:
        old_seals = []
    assert len(result["completed"]) == len(result["reservations"]) == 45
    expected = {(row["tag"], i + row["next_restart"], seed)
                for row in original["cases"] for i, seed in enumerate(row["next_seeds"])}
    assert expected == {(r["tag"], r["restart"], r["seed"]) for r in result["completed"]}
    assert expected == {(r["tag"], r["restart"], r["seed"]) for r in result["reservations"]}
    rows = []
    for row in result["completed"]:
        item = {k: row[k] for k in ("name", "tag", "restart", "seed", "status")}
        item["issues"] = []
        if row["status"] == "sealed":
            for field in ("seal", "output"):
                pin = row[field]
                path = copied(pin)
                if matches(path, pin):
                    item[field] = digest(path)
                else:
                    item["issues"].append({"mismatch": field, "expected": pin,
                                           "observed": digest(path) if path.is_file() else None})
            if "seal" in item:
                seal = load(ROOT / item["seal"]["path"])
                identity = all(seal[k] == row[k] for k in ("output", "tag", "restart", "seed"))
                chronological = (datetime_at(row["summary"]["utc"]) <= datetime_at(seal["utc"])
                                 <= datetime_at(result["finished_utc"]))
                if not identity or not chronological or seal["answer_opened"]:
                    item["issues"].append({"seal_identity": identity, "seal_timing": chronological,
                                           "seal_answer_flag": seal["answer_opened"]})
                item["durable_seal_utc"] = seal["utc"]
        else:
            assert row["status"] == "spent_without_output" and "output" not in row and "seal" not in row
            item["abstention"] = row["summary"]
        rows.append(item)

    save(RECEIPTS / "PORTFOLIO_SEALS.json", {
        "started": start, "checkpoint": stamp("A_verify_checkpoint"), "result": result_pin,
        "job_finished_utc": result["finished_utc"], "git_tracked_seals_in_job_clone": old_seals,
        "seals": rows, "job_answer_count": 0, "job_accepted": result["accepted"],
        "commit_note": "Job persisted individual seals; this index first commits their byte pins.",
    })


def original_run_rows(state):
    waves = load(PORT / "FREEZE.json")["budget_max_restarts"]
    del waves  # The count of recorded waves comes from the completed state.
    file_proofs = {}
    sealed = []
    for wave in sorted({r["wave"] for r in state["runs"]}):
        path = PORT / f"WAVE_{wave:02d}_SEALED.json"
        proof = history_proof(path)
        file_proofs[proof["file"]["path"]] = proof
        sealed.extend(load(path)["rows"])
    assert sealed == state["runs"]
    answer_history = []
    for line in (PORT / "ANSWER_OPEN.jsonl").read_text().splitlines():
        import json
        event = json.loads(line)
        proof = file_proofs[event["seal"]["path"]]
        assert proof["file"] == event["seal"]
        assert datetime_at(proof["utc"]) <= datetime_at(event["utc"])
        answer_history.append({"tag": event["tag"], "seal": proof, "opened_utc": event["utc"]})
    assert {row["tag"] for row in answer_history} == {"fresh2_fi", "fresh3_fi"}
    return list(file_proofs.values()), answer_history


@lru_cache
def frozen_assessor():
    # Import the frozen functions without the historical module's top-level writes.
    import numpy as np
    freeze = load(PORT / "FREEZE.json")
    for pin in [*freeze["pins"], freeze["accept_rule_source"]]:
        frozen_asset(pin)
    models = {p["path"]: p for p in freeze["pins"]}
    @lru_cache
    def tables_for(language):
        pin = models[f"generated/pf1360/lm_{language}.npz"]
        with np.load(frozen_asset(pin)) as data:
            return {key: data[key] for key in data.files}
    namespace = {"tables_for": tables_for, "ABC": "abcdefghijklmnopqrstuvwxyz "}
    files = {
        "tq1283_common.py": {"readers", "inverse", "defect", "legal", "encrypt", "decrypt", "certificate"},
        "tq1283_replay.py": {"physical"},
        "pf1360_common.py": {"assess"},
    }
    for name, wanted in files.items():
        path = ROOT / "scripts" / name
        nodes = [n for n in ast.parse(path.read_text()).body
                 if isinstance(n, ast.FunctionDef) and n.name in wanted]
        assert {n.name for n in nodes} == wanted
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return namespace["assess"], namespace["certificate"], namespace["physical"]


def verdict():
    stamp("A_input_only_start")
    index_path = RECEIPTS / "PORTFOLIO_SEALS.json"
    index = load(index_path)
    seal_commit = history_proof(index_path)
    result = load(check(RESULT, index["result"]))
    freeze = load(PORT / "FREEZE.json")
    assert freeze["threshold"] == -2.46
    state = load(PORT / "STATE.json")
    waves, answer_history = original_run_rows(state)
    assess, _, _ = frozen_assessor()
    cases = {row["tag"]: row["input"] for row in freeze["cases"]}
    assessments = []
    verified_original = []
    for row in state["runs"]:
        item = {k: row[k] for k in ("tag", "restart", "seed")}
        try:
            packet = load(frozen_asset(cases[row["tag"]]))
            path = frozen_asset(row["output"])
        except ValueError as error:
            assessments.append(dict(item, issue=str(error)))
            continue
        score = assess(packet, load(path), freeze["threshold"])
        assert all(row[k] == v for k, v in score.items())
        verified_original.append(dict(item, output=digest(path), assessment=score))
    new_assessments = []
    for row, sealed in zip(result["completed"], index["seals"], strict=True):
        item = {k: row[k] for k in ("tag", "restart", "seed", "status")}
        if sealed["issues"] or row["status"] != "sealed":
            new_assessments.append(dict(item, issues=sealed["issues"], assessment=None))
            continue
        assert row["input"] == cases[row["tag"]]
        packet = load(frozen_asset(cases[row["tag"]]))
        path = check(copied(row["output"]), sealed["output"])
        check(copied(row["seal"]), sealed["seal"])
        score = assess(packet, load(path), freeze["threshold"])
        assert score == row["assessment"]
        new_assessments.append(dict(item, output=digest(path), assessment=score))
    qualified = {tag: row for tag, row in state["grades"].items() if row["pass_rule"]}
    accepted_original = {r["tag"] for r in verified_original if r["assessment"]["accepted"]}
    qualified = {tag: row for tag, row in qualified.items() if tag in accepted_original}
    accepted_more = [r for r in new_assessments if r["assessment"] and r["assessment"]["accepted"]]
    assert not accepted_more and accepted_original == set(qualified)
    null_rows = [r for r in verified_original if r["tag"] == "fresh_null_en"]
    null_good = len(null_rows) == 3 and not any(r["assessment"]["readable"] for r in null_rows)
    save(RECEIPTS / "PORTFOLIO_VERDICT.json", {
        "verdict": "FAIL", "qualified": len(qualified), "required": 3, "plants": 4,
        "scope": "Fresh synthetic L1249, 29 cards, supplied readers, 449/1027 known",
        "rule": freeze["gate"], "freeze": history_proof(PORT / "FREEZE.json"),
        "seal_index_commit": seal_commit, "original_wave_commits": waves,
        "earlier_finnish_answer_access": answer_history, "qualifying_finnish": qualified,
        "english_answers_opened": 0, "null_calls": len(null_rows), "null_clean": null_good,
        "restarts_spent": dict(state["counts"], **result["counts"]),
        "verified_original": verified_original, "original_pin_issues": assessments,
        "continuation": new_assessments, "checkpoint": stamp("A_verdict_checkpoint"),
    })


def diagnostic():
    stamp("A_diagnostic_start")
    path = RECEIPTS / "PORTFOLIO_VERDICT.json"
    proof = history_proof(path)
    verdict = load(path)
    assert verdict["english_answers_opened"] == 0 and verdict["verdict"] == "FAIL"
    freeze = load(PORT / "FREEZE.json")
    opens = []
    scores = {}
    _, certify, physical = frozen_assessor()
    for row in freeze["cases"]:
        tag = row["tag"]
        if tag not in TAGS:
            continue
        opened = stamp(f"A_open_{tag}_after_verdict_commit")
        assert datetime_at(proof["utc"]) <= datetime_at(opened["utc"])
        answer = load(frozen_asset(row["answer"], restore=False))
        packet = load(frozen_asset(row["input"]))
        assert certify(packet, answer["key"], answer["plaintext"])
        assert physical(answer["plaintext"], answer["key"], packet["n"]) == packet["ciphertext"]
        opens.append({"tag": tag, "utc": opened["utc"], "committed_verdict": proof})
        candidates = [r for r in verdict["verified_original"] + verdict["continuation"]
                      if r["tag"] == tag and "output" in r]
        best = 0
        for candidate in candidates:
            output = load(check(ROOT / candidate["output"]["path"], candidate["output"]))
            correct = sum(x == y for a, b in zip(answer["plaintext"], output["plaintext"], strict=True)
                          for x, y in zip(a, b, strict=True))
            best = max(best, correct)
        scores[tag] = {"best_characters": best, "total": 1027, "accuracy": best / 1027,
                       "verified_outputs": len(candidates)}
    save(RECEIPTS / "PORTFOLIO_REPORT_ONLY.json", {
        "scores": scores, "answer_access": opens, "gate_credit": False,
        "checkpoint": stamp("A_diagnostic_checkpoint"),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("seals", "verdict", "diagnostic"))
    globals()[parser.parse_args().stage]()

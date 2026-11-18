"""Run and grade the sealed fresh inputs under the frozen Noita puzzle settings."""
import collections
from pathlib import Path
import subprocess
import sys
import time

import fg1398_run as run

ROOT, WORK, RESULTS = run.ROOT, run.WORK, run.RESULTS
previous, frozen = run.previous, run.frozen
read, pin, checkpoint = run.read, run.pin, run.checkpoint
CASES = run.CASES
NATIVE_ENDPOINTS = {"CAPPED", "SAT", "UNSAT", "ALL", "BEAM_EXHAUSTED"}

def freeze_runner():
    freeze = read(RESULTS / "GENERATION_FREEZE.json")
    run.verify_pin(freeze["driver"])
    checkpoint("RUNNER_FREEZE", driver=pin(Path(__file__)), generation=pin(RESULTS / "GENERATION_FREEZE.json"),
               budget_seconds=run.BUDGET, watchdog_seconds=run.WATCH,
               case_order=list(CASES), max_active_children=2, adjudication="Frozen R2 selects once after native exit",
               null_rule="Completed endpoint and no R2 return scoring at least -2.46",
               cap_rule="R2 at native CAPPED endpoint counts; watchdog is an incomplete endpoint",
               minimum_passes=3, minimum_correct=1007, output_commit_before_reveal=True)


def tracked_and_pushed(path):
    previous.confirmed_in_head(path)
    origin = run.git_output("rev-parse", "origin/main")
    remote_receipt = subprocess.check_output(["git", "show", f"{origin}:{path.relative_to(ROOT)}"],
                                             cwd=ROOT, timeout=30)
    if previous.digest(remote_receipt) != pin(path)["sha256"]:
        raise RuntimeError(f"Input seal is absent or differs on origin/main: {path}")
    return origin


def validate_packet(path, freeze, language):
    lines = path.read_text().splitlines()
    n, readers, support, cap, first, _, restarts = map(int, lines[0].split())
    assert (n, readers, support, cap, first, restarts) == (29, 27, 4, run.BUDGET, 0, 0)
    assert lines[-2] == str(freeze["beam_width"]) and lines[-1] == "- 0 frequent"
    tabletail = [str(ROOT / next(row["path"] for row in freeze["tables"]
                               if row["path"].endswith(f"/{stem}_{language}.bin")))
                 for stem in ("lm", "S")]
    assert [lines[-6], lines[-3]] == tabletail
    packet = frozen.parse(path)
    assert packet["language"] == language
    assert packet["q"] == [-1] * n and packet["T"] == [list(range(n))] + [[-1] * n] * 26
    assert [len(row) for row in packet["ciphertext"]] == freeze["plant_protocol"]["lengths"]
    for row, known in zip(packet["crib"], freeze["plant_protocol"]["known_prefixes"], strict=True):
        assert all(x >= 0 for x in row[:known]) and row[known:] == [-1] * (len(row) - known)


def decode():
    # Leave room for sealing and grading if a launch is delayed.
    deadline = min(run.begin(2, run.HARD), run.HARD - 1_200 - 120)
    freeze = read(RESULTS / "FREEZE.json")
    runner_path = RESULTS / "RUNNER_FREEZE.json"
    runner = read(runner_path)
    previous.confirmed_in_head(runner_path)
    run.verify_pin(runner["driver"])
    run.verify_pin(runner["generation"])
    previous.BINARY = ROOT / run.verify_pin(freeze["binary"])["path"]
    for item in [freeze["rule"], *freeze["tables"]]:
        run.verify_pin(item)
    inputs_path = RESULTS / "SEALED_INPUTS.json"
    remote = tracked_and_pushed(inputs_path)
    sealed = read(inputs_path)
    run.verify_pin(sealed["freeze"])
    assert sealed["answers_sealed"] and not sealed["decode_started"]
    assert tuple(row["case"] for row in sealed["rows"]) == CASES
    for row in sealed["rows"]:
        validate_packet(ROOT / run.verify_pin(row["input"])["path"], freeze, row["language"])
    pending = collections.deque(sealed["rows"])
    children = {}
    finished = {}
    unavailable = {}
    checkpoint("STAGE2_QUEUE", input_commit_present_at=remote, deadline_awake_seconds=deadline,
               slots=2, queue=list(CASES))
    try:
        while pending or children:
            for tag, child in list(children.items()):
                process, started, watch, path, output = child
                reason = None
                if process.poll() is None:
                    if run.elapsed() >= deadline:
                        reason = "STAGE2_DEADLINE"
                    elif run.awake() - started >= watch:
                        reason = "WATCHDOG"
                    else:
                        continue
                info = previous.reap(tag, child, reason)
                del children[tag]
                finished[tag] = (path, output, info)
                result = read(output) if output.exists() and info["returncode"] == 0 else {}
                checkpoint("RUN_" + tag, case=tag, child=info,
                           **{key: result[key] for key in
                              ("status", "nodes", "distinct_texts", "elapsed_seconds",
                               "first_certificate_seconds", "peak_rss_bytes") if key in result})
                print(f"{tag} reaped. {result.get('status', reason or 'ERROR')}. "
                      f"{result.get('nodes', '—')} nodes, {result.get('distinct_texts', '—')} certificates.", flush=True)
            while pending and len(children) < 2:
                row = pending.popleft()
                tag = row["case"]
                if run.elapsed() + run.WATCH > deadline:
                    unavailable[tag] = "The full frozen case budget cannot fit before the Stage 2 deadline."
                    continue
                try:
                    previous.launch(tag, ROOT / row["input"]["path"], run.WATCH, children)
                except (RuntimeError, OSError) as error:
                    unavailable[tag] = str(error)
            if children:
                next_watch = min(started + watch - run.awake() for _, started, watch, _, _ in children.values())
                time.sleep(max(.05, min(1.0, next_watch, deadline - run.elapsed())))
    finally:
        for tag, child in children.items():
            finished[tag] = (child[3], child[4], previous.reap(tag, child, "INTERRUPTED"))

    endpoints = {}
    for row in sealed["rows"]:
        tag = row["case"]
        path = RESULTS / f"SEAL_{tag}.json"
        if tag in finished:
            previous.blind_select(tag, *finished[tag])
            receipt = read(path)
            receipt["completed"] = bool(receipt["output_present"] and
                                        receipt["native_status"] in NATIVE_ENDPOINTS and
                                        receipt["child"]["stop_reason"] is None)
            receipt["answer_opened"] = False
            receipt["process_log"] = pin(WORK / "tmp" / f"{tag}.log")
            run.write(path, receipt)
        else:
            checkpoint("SEAL_" + tag, case=tag, input=row["input"], files=[], r2="unavailable",
                       native_status="NOT_RUN", certificates=None, completed=False, output_present=False,
                       answer_opened=False, reason=unavailable[tag])
        endpoints[tag] = read(path)["completed"]
    checkpoint("SEALED_OUTPUTS", seals=[pin(RESULTS / f"SEAL_{tag}.json") for tag in CASES],
               input_manifest=pin(inputs_path), runner=pin(runner_path), endpoints=endpoints,
               all_five_decisions_sealed=True, no_answers_opened=True)
    checkpoint("STAGE2", status="COMPLETE" if all(endpoints.values()) else "INCOMPLETE",
               completed=sum(endpoints.values()), outputs=pin(RESULTS / "SEALED_OUTPUTS.json"))


def accuracy(row, answer, packet):
    truth = read(ROOT / run.verify_pin(answer)["path"])
    frozen.verify(truth, packet)
    assert len(truth["plaintext"]) == 9 and sum(map(len, truth["plaintext"])) == 1027
    text = frozen.flat(truth["plaintext"])
    row.update(truth_text_sha256=previous.digest(text), planted_all_nine_exact=True,
               best_correct=None, worst_correct=None, truth_S_rank=None)
    if row["output_present"]:
        retained, meta = previous.witness_records(WORK / "outputs" / f"{row['case']}.json", row["certificates"])
        match = next((item for item in meta if item["text_sha256"] == row["truth_text_sha256"]), None)
        if match:
            row["truth_S_rank"] = 1 + sum(item["S"] > match["S"] + 1e-10 for item in meta)
        counts = [sum(x == y for x, y in zip(text, frozen.flat(item["witness"]["plaintext"]), strict=True))
                  for item in retained]
        if counts:
            row.update(best_correct=max(counts), worst_correct=min(counts))
    if row.get("selected"):
        recovered = read(ROOT / row["selected"]["file"]["path"])
        frozen.verify(recovered, packet)
        alternative = frozen.flat(recovered["plaintext"])
        residuals = [i for i, (x, y) in enumerate(zip(text, alternative, strict=True)) if x != y]
        row.update(correct=len(text) - len(residuals), residual_positions=residuals,
                   certified_residuals=len(residuals), selected_all_nine_exact=True,
                   ciphertext_sha256=previous.digest(frozen.flat(packet["ciphertext"])))
        row["passes"] = row["completed"] and row["readable"] and row["correct"] >= 1007


def grade():
    deadline = run.begin(3, 1_200)
    path = RESULTS / "SEALED_OUTPUTS.json"
    previous.confirmed_in_head(path)
    manifest = read(path)
    assert manifest["all_five_decisions_sealed"] and manifest["no_answers_opened"]
    for item in [manifest["input_manifest"], manifest["runner"], *manifest["seals"]]:
        run.verify_pin(item)
    rows = [read(ROOT / item["path"]) for item in manifest["seals"]]
    inputs = read(RESULTS / "SEALED_INPUTS.json")["rows"]
    assert tuple(row["case"] for row in rows) == CASES
    for row in rows:
        files = [row["input"], *row["files"]]
        if row.get("process_log"):
            files.append(row["process_log"])
        if row.get("selected"):
            files.append(row["selected"]["file"])
        for item in files:
            run.verify_pin(item)
        assert row["answer_opened"] is False
    run.require_time(deadline, "Stage 3")
    seal_commit = run.git_output("log", "-1", "--format=%H", "--", str(path.relative_to(ROOT)))
    checkpoint("REVEAL", output_manifest=pin(path), output_commit=seal_commit)
    for row, supplied in zip(rows, inputs, strict=True):
        run.require_time(deadline, "Stage 3")
        assert row["input"] == supplied["input"]
        selection = row.get("selected")
        row.update(correct=None, passes=False, certified_residuals=None, selected_all_nine_exact=None,
                   readable=bool(selection and selection["score4"] >= frozen.FLOOR))
        packet = frozen.parse(ROOT / row["input"]["path"])
        if supplied["case"] == "null_en0":
            if selection:
                frozen.verify(read(ROOT / selection["file"]["path"]), packet)
                row["selected_all_nine_exact"] = True
            row["null_clean"] = row["completed"] and not row["readable"]
        else:
            accuracy(row, supplied["answer"], packet)
    passed = sum(row["passes"] for row in rows[:4])
    null = rows[-1]
    verdict = "INCOMPLETE" if not all(row["completed"] for row in rows) else (
        "PASS" if passed >= 3 and null["null_clean"] else "FAIL")
    run.require_time(deadline, "Stage 3")
    checkpoint("STAGE3", status=verdict, plants_passed=passed, rows=rows,
               null_verdict=("INCOMPLETE" if not null["completed"] else "CLEAN" if null["null_clean"]
                             else "FALSE ACCEPT"), any_readable=any(row["readable"] for row in rows),
               all_outputs_committed_before_reveal=True, eye_input=False)
    print(f"{verdict}. {passed}/4 plants pass. Null completed={null['completed']}.", flush=True)


if __name__ == "__main__":
    commands = dict(stage0=run.stage0, freeze_sources=run.freeze_sources, freeze_runner=freeze_runner,
                    generate=run.generate, decode=decode, grade=grade)
    commands[sys.argv[1]](*sys.argv[2:])

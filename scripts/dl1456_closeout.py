"""Capture the failed baseline and compare it with the graded narrow build."""
import ast
import json
from pathlib import Path

from dl1456_prepare import BINARY, FG, FG_GRADE, FG_SEAL, TT, TT_AUDIT, WM, WM_FREEZE
from dl1456_runtime import OUT, WORK, checkpoint, committed, load, native_path, pin, verify

TAG = "baseline_29_en0"


def last_ranked_sample():
    last = None
    with native_path(TAG, ".expansions.jsonl").open() as stream:
        for line in stream:
            row = json.loads(line)
            if row["truth_rank"] >= 1:
                last = {k: row[k] for k in ("node", "truth_rank", "truth_depth",
                                             "truth_decided", "truth_priority", "frontier")}
    return last


def historical_comparison(packet):
    old_seals = committed("9b2966c3a", FG / "JOB_SEALED_OUTPUTS.json")
    spec = next(item["file"] for item in old_seals["case_seals"] if item["case"] == "en0")
    old = load(verify(spec)["path"])
    native_spec = next(item for item in old["files"] if Path(item["path"]).name == "native.json")
    native = load(verify(native_spec)["path"])
    old_input = next(item for item in old["files"] if Path(item["path"]).name == "input.txt")
    before = Path(verify(old_input)["path"]).read_text().split()
    after = packet.read_text().split()
    changed = [i for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b]
    assert changed == [3, len(before) - 3]
    assert before[3] == "14400" and after[3] == "600"
    assert before[-3] == "-" and after[-3] == str(WORK / "inputs/29_en0.truth")

    old_grade = committed(FG_GRADE, FG / "JOB_GRADE.json")["cases"]["en0"][0]
    assert old_grade["correct"] == 1027 and old_grade["returned_all_nine_exact"]
    return dict(fg1412_seal=spec, fg1412_native=native_spec, fg1412_input=old_input,
                fg1412_frontier_cap=native["frontier_cap"],
                fg1412_first_exact_seconds=old["evaluations"][0]["selected"]["seconds"],
                fg1412_R2_correct=old_grade["correct"], ciphertext_exact_messages=9,
                different_input_tokens=["time cap", "observational tracker path"],
                cutoff_from_grade_commit=FG_GRADE)


def closeout():
    stage = load(OUT / "STAGE0.json")
    assert stage["status"] == "FAIL"
    err = ast.parse(stage["error"], mode="eval").body
    assert isinstance(err, ast.Call) and err.func.id == "AssertionError" and len(err.args) == 1
    scores = ast.literal_eval(err.args[0])
    assert scores["R2"] is None and scores["C1"] is None and scores["readable"] == 0
    native = load(native_path(TAG))
    obs = load(native_path(TAG, ".observation.json"))
    timing = load(WORK / "outputs" / f"{TAG}.timing.json")
    assert timing["returncode"] == 0 and timing["watchdog"] is None and timing["reaped"]
    assert native["status"] == "BEAM_EXHAUSTED"
    assert scores["eligible_distinct"] == native["certified_completions"]
    last_ranked = last_ranked_sample()

    old_tie = committed(TT_AUDIT, TT / "STAGE1.json")
    old_tie_count = old_tie["tied_choice_factors"].count(2)
    assert old_tie_count == 162 and set(old_tie["tied_choice_factors"]) <= {1, 2}
    packet = WORK / "inputs" / f"{TAG}.txt"
    tracker = WORK / "inputs/29_en0.truth"
    fields = ("nodes", "elapsed_seconds", "beam_pruned", "frontier_cap", "frontier_peak",
              "maximum_depth", "status", "root_consistent", "root_seconds",
              "first_prune_seconds", "first_prune_depth", "certified_completions", "distinct_texts")
    checkpoint(
        "BASELINE_DIAGNOSTIC", status="BASELINE_FAILED",
        native={k: native[k] for k in fields}, scores=scores, timing=timing,
        nodes_per_second=native["nodes"] / native["elapsed_seconds"],
        planted_branch=dict(status="evicted", depth=obs["truth_pruned_depth"],
                            end_frontier_rank=None, last_completed_before_pop_sample=last_ranked),
        comparison=historical_comparison(packet),
        historical_43=dict(first_informative_depth=old_tie["first_informative_depth"],
                           first_informative_characters=old_tie["first_informative_characters"],
                           binary_ties=old_tie_count, log2_tie_product=old_tie_count,
                           known_fraction="90%", receipt=pin(TT / "STAGE1.json")),
        files=dict(input=pin(packet), tracker=pin(tracker)))

    wide = committed(WM_FREEZE, WM / "RUN_FREEZE.json")
    build = committed(WM_FREEZE, WM / "CHECK_PINS_BUILD.json")["result"]
    assert wide["solver"] == pin(BINARY)
    fg = committed(FG_SEAL, FG / "RUN_FREEZE.json")
    seal = committed(FG_SEAL, FG / "SEALED_INPUTS.json")
    checkpoint("PINS", status="PASS",
               wm1439=[verify(build[field]) for field in ("binary", "wide_source", "frozen_source")],
               freeze=pin(WM / "RUN_FREEZE.json"), selected_policy=wide["selection"],
               four_tables=[verify(item) for item in fg["assets"][1:]],
               fg1412_code=[verify(item) for item in fg["code"]], r2=fg["score"],
               opened=[dict(case=item["case"], input=verify(item["input"]),
                            answer=verify(item["answer"]), planted_reencrypted_messages=9)
                       for item in seal["rows"] if "answer" in item])
    bulk = [packet, tracker, *sorted((WORK / "outputs").glob(f"{TAG}*"))]
    checkpoint("BULK_MANIFEST", status="COMPLETE", files=[pin(path) for path in bulk],
               command="DL1456_REPLAY_START=now /Users/vycdev/eyeloop/venv/bin/python -B scripts/dl1456_prepare.py baseline",
               dependencies="Apple Silicon macOS, pinned local wm1439 executable and opened fg1412 inputs/tables, Python 3.12 and NumPy. Use fresh task-owned output files for a replay.",
               input_seed=1412004000,
               repeatable="Packet tokens and truth are deterministic apart from the replay-local tracker path. Timing, throughput and memory receipts are measurements.")


if __name__ == "__main__":
    closeout()

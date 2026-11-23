"""Freeze the fallback, run the opened panels, and seal a fresh panel on a pass."""

import argparse
import os
import subprocess

from dt1568_prepare import CONTRACT, GEOMETRY
from nj1606_common import DECK
from ss1686_moves import ITERATIONS, SMOOTH_SEED, adapter
from ss1686_run import committed, seal

from pf1703_endings import ENDING_CAP, RULE
from pf1703_packets import build_pair
from pf1703_preflight import HIDING, LEVELS, at, cuts_for
from pf1703_runtime import (LABELS, OLD, OUT, ROOT, RUNS, STOCK, TMP, answer_path, awake,
                           boundary, checkpoint, child, free_disk, hard_end, inputs, pin,
                           read, setup, success, verify, write)
from pf1703_search import (ARM_CAP, EXHAUSTED, FALLBACK_CAP, MIN_CORRECT, NO_KEY, PROPOSAL_CAP,
                          both_arms, open_grade, planted_ranks, proposal, qualifies)

SOURCE_SEED = 1703000000
SEALED_MIN_REMAINING = 4800
RESERVE_810 = 2400
ARMS = ("P8", "P8F")


def git(*args, check=True):
    free_disk()
    cap = min(60, hard_end() - awake())
    if cap < 3:
        raise TimeoutError("Hard limit before Git operation")
    return subprocess.run(["git", *args], check=check, cwd=ROOT, text=True, timeout=cap,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))


def push():
    for _ in range(8):
        attempt = git("push", "origin", "main", check=False)
        print(attempt.stdout, end="", flush=True)
        if attempt.returncode == 0:
            return
        if not any(reason in attempt.stdout for reason in ("[rejected]", "non-fast-forward", "fetch first")):
            raise RuntimeError("Push failed: " + attempt.stdout)
        print(git("pull", "--rebase", "origin", "main").stdout, flush=True)
    raise RuntimeError("Eight push attempts lost the concurrent main update race")


def publish(paths, message):
    free_disk()
    seal(paths, message)
    push()
    return committed(paths[-1])


def freeze():
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] == "PASS"
    prior = read(OLD / "FREEZE.json")
    checks = read(OUT / "STAGE0.json")
    files = tuple(sorted((ROOT / "scripts").glob("pf1703_*.py")))
    anchored = [verify(entry) for path, entry in prior["dependencies"].items()
                if not path.startswith("generated/")]
    dependencies = [*anchored, *checks["inherited"], checks["ending_binary"],
                    pin(STOCK), pin(HIDING), pin(OLD / "FREEZE.json"),
                    pin(OLD / "SEALED_INPUTS.json"), pin(OLD / "OPENED840.json"),
                    pin(ROOT / CONTRACT), pin(ROOT / GEOMETRY), pin(DECK / "STAGE0.json"),
                    *(pin(ROOT / "scripts" / name) for name in
                      ("cl1466_engine.py", "ds1484_packets.py", "eg1279_common.py",
                       "eg1279_priors.py", "sc1409_replay_io.py")),
                    *(pin(path) for path in files)]
    config = dict(
        cards=37, framing="L1249, 27 readers at floor(37 * letter / 27), nine reset bodies",
        levels=list(LEVELS), cuts={str(level): cuts_for(level) for level in LEVELS},
        hiding="1669 largest remainder by message length, ties by message index",
        proposal=dict(seed=SMOOTH_SEED, iterations=ITERATIONS, cap_seconds=PROPOSAL_CAP,
                      matched="One shared proposal per supplied prefix"),
        arms=dict(P8="Stock 1696 eight most frequent variable rows, ties by letter index",
                  P8F="Use the identical P8 run. Only without a returned key after exhaustion or cap, "
                      "rerun stock search with exactly one pin changed to rank two. Rank the same eight "
                      "pins by ascending first-minus-second native proposal score, ties by row index. "
                      "Stop at the first legal full replay. Each rerun starts from the original proposal."
                      ),
        arm_cap_seconds=ARM_CAP, fallback_runs=8, fallback_cap_seconds=FALLBACK_CAP,
        ending_rule=pin(OUT / "ENDING_RULE.json"), ending_rule_text=RULE,
        ending_scan_and_score_caps_each=ENDING_CAP,
        success=dict(plant=f"At least {MIN_CORRECT}/1027, both keys legal and replay exactly all nine bodies",
                     opened="At least three of four P8F reads with four keyless completed portfolios. "
                            "A nominal cap is recorded as keyless. Truncated or unrun portfolios do not pass.",
                     sealed="At least three of four P8F reads with four fully exhausted keyless portfolios. "
                            "Any shuffle cap is unresolved. P8 reported on identical packets."),
        schedule=dict(opened=[780, 810], fallback_to_810_only_if_780_fails=True,
                      minimum_810_reserve_seconds=RESERVE_810, order="Four plants, then their four shuffles, "
                      "in EN0, EN1, FI0, FI1 order. Postgrade diagnostics follow all decisions.",
                      sealed_entry_minimum_seconds=SEALED_MIN_REMAINING, total_awake_seconds=12600,
                      child_rss_limit_bytes=5 << 30, disk_floor_bytes=6 << 30, maximum_active_workers=1),
        source=dict(seed=SOURCE_SEED, rule="Step 1698 catalogue, edition ID, title and normalized-body rules "
                    "against prior tracked source receipts, including step 1698 and intervening receipts.",
                    catalogues=[pin(ROOT / "generated/letters840_37_1698/sources/catalogue" / name)
                                for name in ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip", "nlfcl-fi-vrt.zip.md5")]),
        seal_order="Push input hashes before search. Push blind decisions before evaluator grading.",
        synthetic_only=True, owner_gate_credit=0,
        dependencies={entry["path"]: entry for entry in dependencies},
        development=pin(OUT / "STAGE1.json"), preflight=pin(OUT / "STAGE0.json"),
        joint_endings=pin(OUT / "STAGE0_JOINT.json"),
    )
    path = OUT / "FREEZE.json"
    write(path, config)
    checkpoints = ("START", "STAGE0_START", "ENDING_RULE", "STAGE0", "STAGE0_JOINT_START",
                   "STAGE0_JOINT", "STAGE1_START", "STAGE1", "FREEZE")
    revision = publish([*files, *(OUT / f"{name}.json" for name in checkpoints)],
                       "Freeze the 37-card one-pin fallback and synthetic panels")
    checkpoint("FREEZE_PUBLISHED", status="PUSHED", commit=revision)


def frozen():
    path = OUT / "FREEZE.json"
    revision = committed(path)
    receipt = read(OUT / "FREEZE_PUBLISHED.json")
    assert receipt and receipt["commit"] == revision
    config = read(path)
    for entry in (*config["dependencies"].values(), *config["source"]["catalogues"]):
        verify(entry)
    for field in ("development", "preflight", "joint_endings", "ending_rule"):
        verify(config[field])
    return config, revision


def run_panel(inputs_manifest, level, cohort, end):
    tags = [f"37-{cohort}-{label}-{level}" for label in LABELS]
    order = tags + [f"{tag}-shuffle" for tag in tags]
    assert set(order) == inputs_manifest.keys()
    paths = {tag: tuple(at(inputs_manifest[tag][field]) for field in ("packet", "root")) for tag in order}
    rows, guesses = {}, {}
    for tag in order:
        base = tag.removesuffix("-shuffle")
        packet, root = paths[tag]
        directory = RUNS / tag
        directory.mkdir(exist_ok=True)
        if tag == base:
            guess = None
            if end - awake() >= 30:
                try:
                    guess = proposal(packet, directory, end)
                    if guess["smoother"]["iterations"] != ITERATIONS:
                        guess["error"] = "Proposal stopped before the frozen iteration count"
                except (RuntimeError, TimeoutError) as exc:
                    guess = dict(error=str(exc))
            if guess is None:
                guess = dict(error="Less than 30 awake seconds remained for the proposal")
            guesses[base] = guess
        else:
            assert adapter(read(packet)) == adapter(read(paths[base][0]))
            guess = {key: value for key, value in guesses[base].items() if key not in ("timings", "awake_seconds")}
            guess["identical_supplied_prefix"] = base
        if "error" in guess:
            arms = {arm: dict(status="NOT_RUN_PROPOSAL_FAILURE") for arm in ARMS}
        else:
            arms = both_arms(packet, root, at(guess["proposal"]), directory,
                             inputs_manifest[tag]["language"], end)
        rows[tag] = dict(proposal=guess, attempts=arms)
        write(TMP / f"{cohort}-{level}-progress.json", rows)
        print(tag, {arm: attempt["status"] for arm, attempt in arms.items()}, flush=True)
    return rows


def grade_panel(rows, manifest, answers, end):
    for tag, spec in answers.items():
        truth = read(at(spec))
        packet = at(manifest[tag]["packet"])
        row = rows[tag]
        for attempt in row["attempts"].values():
            attempt["grade"] = open_grade(attempt, packet, truth)
        guess = row["proposal"]
        if "error" not in guess and end - awake() >= 3:
            guess["planted"] = planted_ranks(packet, RUNS / tag, truth, at(guess["proposal"]), end)


def verdict(rows, sealed):
    plants = [row for tag, row in rows.items() if not tag.endswith("-shuffle")]
    nulls = [row for tag, row in rows.items() if tag.endswith("-shuffle")]
    counts = {arm: sum(qualifies(row["attempts"][arm]["grade"]) for row in plants) for arm in ARMS}
    summaries = {}
    for arm in ARMS:
        decisions = [row["attempts"][arm] for row in nulls]
        states = [decision["status"] for decision in decisions]
        summaries[arm] = dict(exhausted=sum(state in EXHAUSTED for state in states),
                              capped=states.count("TIME_CAP"), keys=states.count("REPLAY"),
                              keyless=sum(state in NO_KEY for state in states),
                              incomplete=sum(state not in NO_KEY | {"REPLAY"} for state in states))
    required = "exhausted" if sealed else "keyless"
    passed = counts["P8F"] >= 3 and summaries["P8F"][required] == 4
    return dict(qualifying_plants=counts, shuffles=summaries, passed=passed)


def stage2():
    _, revision = frozen()
    end = boundary("STAGE2")
    panels = read(OUT / "STAGE0.json")["panels"]
    selected = None
    receipts = {}
    for level in LEVELS:
        panel_end = boundary(f"OPENED{level}", end - (RESERVE_810 if level == 780 else 0))
        panel = panels[str(level)]
        rows = run_panel(panel["inputs"], level, "opened", panel_end - 30)
        grade_panel(rows, panel["inputs"], panel["answers"], panel_end)
        gate = verdict(rows, sealed=False)
        path = checkpoint(f"OPENED{level}", status="PASS" if gate["passed"] else "DID_NOT_PASS",
                          supplied=level, freeze_commit=revision, cases=rows, **gate)
        receipts[str(level)] = pin(path)
        if gate["passed"]:
            selected = level
            break
    checkpoint("STAGE2", status="PASS" if selected else "DID_NOT_PASS", selected_level=selected,
               opened_receipts=receipts, freeze_commit=revision)


def build_fresh(level, config, revision, end):
    import ss1691_packets as sources

    free_disk()
    source_file = OUT / "SEALED_SOURCES.json"
    timing = child("pf1703_worker.py", ("sources", source_file), "fresh-sources", min(900, end - awake()))
    success(timing)
    works = read(source_file)["works"]
    assert set(works) == set(LABELS)
    assert len({work["id"] for work in works.values()}) == 4
    assert len({work["normalized_body_sha256"] for work in works.values()}) == 4
    cuts = config["cuts"][str(level)]
    sources.SEED = SOURCE_SEED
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
    path = OUT / "SEALED_INPUTS.json"
    write(path, dict(inputs=rows, answer_commitments=answers, cuts=cuts, controls=checks,
                     supplied=level, sources=pin(source_file), source_timing=timing, freeze_commit=revision))
    return path, publish([OUT / "STAGE3_START.json", source_file, path],
                         f"Seal fresh {level}-letter puzzle input hashes")


def stage3():
    config, revision = frozen()
    level = read(OUT / "STAGE2.json")["selected_level"]
    if level is None:
        checkpoint("STAGE3", status="SKIPPED_OPENED_GATE", sealed_plants=0)
        return
    if hard_end() - awake() < SEALED_MIN_REMAINING:
        checkpoint("STAGE3", status="SKIPPED_80_MINUTE_RULE", sealed_plants=0, supplied=level)
        return
    end = boundary("STAGE3")
    print(git("pull", "--rebase", "origin", "main").stdout, flush=True)
    path, input_commit = build_fresh(level, config, revision, end)
    end = boundary("STAGE3_SEARCH")
    manifest = read(path)
    assert committed(path) == input_commit
    rows = run_panel(manifest["inputs"], level, "sealed", end - 180)
    decision_path = OUT / "SEALED_DECISIONS.json"
    write(decision_path, dict(status="SEALED_BEFORE_ANSWERS", input_commit=input_commit,
                              selected_arm="P8F", supplied=level, cases=rows))
    decision_commit = publish([OUT / "STAGE3_SEARCH_START.json", decision_path],
                              f"Seal blind {level}-letter puzzle decisions before grading")
    assert committed(decision_path) == decision_commit
    # A concurrent rebase during the decision push can change the input commit ID.
    input_at_grade = committed(path)
    rows = read(decision_path)["cases"]
    grade_panel(rows, manifest["inputs"], manifest["answer_commitments"], end)
    gate = verdict(rows, sealed=True)
    checkpoint("STAGE3", status="PASS" if gate["passed"] else "DID_NOT_PASS",
               supplied=level, sealed_plants=4, input_commit_at_search=input_commit,
               input_commit_at_grade=input_at_grade, decision_commit=decision_commit, cases=rows, **gate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "stage2", "stage3"))
    args = parser.parse_args()
    setup()
    try:
        {"freeze": freeze, "stage2": stage2, "stage3": stage3}[args.stage]()
    except Exception as exc:
        checkpoint(f"{args.stage.upper()}_FAILURE", status="STOPPED", error=repr(exc))
        raise

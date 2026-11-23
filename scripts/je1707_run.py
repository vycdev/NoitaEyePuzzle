"""Publish the frozen puzzle arm and run the opened and sealed 780-letter panels."""

import subprocess
import sys

from dt1568_prepare import CONTRACT, GEOMETRY
from nj1606_common import DECK, replay
from nj1606_prepare import cuts_for
from ss1686_moves import ITERATIONS, SMOOTH_SEED
from ss1686_run import committed, seal

from je1707_endings import BINARY, JOINT_CAP, JOINT_METHOD, MODEL_DIR, RULE
from je1707_packets import build_pair
from je1707_preflight import at
from je1707_runtime import (
    ASSETS, LABELS, OLD, OLD_WORK, OUT, ROOT, RUNS, STOCK, TMP, answer_path,
    awake, boundary, checkpoint, child, free_disk, hard_end, pin, read, setup, success, verify, write,
)
from je1707_search import DROP_CAP, DROP_RUNS, P6_CAP, run_panel
from je1707_stock import ARM_CAP, EXHAUSTED, FALLBACK_CAP, MIN_CORRECT, PROPOSAL_CAP
from je1707_stock import open_grade, planted_ranks, qualifies
from je1707_stock_ending import ENDING_CAP, RULE as STOCK_ENDING

SOURCE_SEED = 1707000000
SEALED_BUDGET = 70 * 60


def git(*args, check=True):
    free_disk()
    cap = min(90, hard_end() - awake())
    if cap < 3:
        raise TimeoutError("Hard limit before Git operation")
    return subprocess.run(["git", *map(str, args)], check=check, cwd=ROOT, text=True,
                          timeout=cap, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def publish(paths, message):
    free_disk()
    seal(paths, message)
    for _ in range(8):
        result = git("push", "origin", "main", check=False)
        print(result.stdout, end="", flush=True)
        if not result.returncode:
            revision = committed(paths[-1])
            git("merge-base", "--is-ancestor", revision, "origin/main")
            return revision
        if not any(reason in result.stdout for reason in ("[rejected]", "non-fast-forward", "fetch first")):
            raise RuntimeError("Push failed: " + result.stdout)
        print(git("pull", "--rebase", "origin", "main").stdout, end="", flush=True)
    raise RuntimeError("Concurrent main updates blocked eight push attempts")


def files():
    return sorted((ROOT / "scripts").glob("je1707_*"))


def freeze():
    boundary("STAGE3")
    previous = read(OLD / "FREEZE.json")
    checks = read(OUT / "STAGE0_PREPARED.json")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert all(read(OUT / f"STAGE{i}.json")["status"] in {"PASS", "DID_NOT_PASS"} for i in (1, 2))
    inherited = [verify(row) for path, row in previous["dependencies"].items()
                 if not path.startswith("generated/")]
    anchors = [*inherited, *checks["inherited"], pin(BINARY), pin(STOCK), pin(ROOT / CONTRACT),
               pin(ROOT / GEOMETRY), pin(DECK / "STAGE0.json"), pin(OLD / "FREEZE.json"),
               *(pin(ASSETS / f"joint-{lang}.bin") for lang in ("en", "fi")),
               *(pin(MODEL_DIR / f"model_{lang}.ngram.gz") for lang in ("en", "fi")),
               *(pin(OLD_WORK / "sources/catalogue" / name) for name in
                 ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip", "nlfcl-fi-vrt.zip.md5")),
               *(pin(path) for path in files())]
    path = OUT / "FREEZE.json"
    write(path, dict(arm="P8F+J", cards=37, readers=[37 * row // 27 for row in range(27)],
                     law="L1249", supplied=780, cuts=cuts_for(780),
                     proposal=dict(seed=SMOOTH_SEED, iterations=ITERATIONS, cap_awake=PROPOSAL_CAP,
                                   one_shared_proposal_per_matched_prefix=True),
                     route=dict(stock_cap=ARM_CAP, replacement_cap=FALLBACK_CAP, replacement_runs=8,
                                pin_order="Ascending native top-one minus top-two score, then row number",
                                drop_cap=DROP_CAP, drop_runs=DROP_RUNS, p6_cap=P6_CAP,
                                pin_rule="Keep the remaining members of the original eight; freely solve removed rows",
                                order="Stock, eight second-choice replacements, four individual drops, both weakest dropped",
                                first_legal_key=True),
                     endings=dict(method=JOINT_METHOD, rule=RULE, cap=JOINT_CAP, stock_rule=STOCK_ENDING,
                                  stock_scan_and_score_caps_each=ENDING_CAP),
                     success=dict(plant=f"{MIN_CORRECT}/1027 or more, all nine messages replay both keys exactly",
                                  panel="3 of 4 qualifying plants with 4 of 4 exhausted keyless matched shuffles",
                                  unresolved="Any capped or incomplete keyless shuffle",
                                  synthetic_only=True, owner_gate_credit=0),
                     sealed=dict(remaining_awake_minimum=SEALED_BUDGET, source_seed=SOURCE_SEED,
                                 input_commit_before_search=True, decisions_commit_before_grading=True),
                     scheduling=dict(workers=1, child_rss_limit=5 << 30, disk_floor=6 << 30,
                                     overall_awake_limit=12600,
                                     case_order="EN0, EN1, FI0, FI1, then their four matched shuffles"),
                     development=[*(pin(OUT / f"STAGE{i}.json") for i in range(3)),
                                  pin(OUT / "STAGE2_DECISIONS.json")],
                     dependencies={row["path"]: row for row in anchors}))
    names = ("START", "STAGE0_START", "STAGE0_PREPARED", "STAGE0", "STAGE1_START", "STAGE1",
             "STAGE2_START", "STAGE2_DECISIONS", "STAGE2", "STAGE3_START", "FREEZE")
    revision = publish([*files(), *(OUT / f"{name}.json" for name in names)],
                       "Freeze the joint-ending and dropped-pin 780-letter puzzle arm")
    checkpoint("FREEZE_PUBLISHED", status="PUSHED", commit=revision)


def frozen():
    path = OUT / "FREEZE.json"
    config = read(path)
    revision = committed(path)
    git("merge-base", "--is-ancestor", revision, "origin/main")
    for spec in (*config["dependencies"].values(), *config["development"]):
        verify(spec)
    return config, revision


def solver_manifest(manifest):
    return {tag: {field: value for field, value in row.items()
                  if field in {"packet", "root", "language", "shuffle"}}
            for tag, row in manifest.items()}


def grade(rows, manifest, answers, end):
    for tag, spec in answers.items():
        truth = read(at(spec))
        packet = at(manifest[tag]["packet"])
        row = rows[tag]
        row["grade"] = open_grade(row["decision"], packet, truth)
        proposal = row["proposal"]
        if "proposal" in proposal and end - awake() >= 3:
            row["planted"] = planted_ranks(packet, RUNS / tag, truth, at(proposal["proposal"]), end)
    planted = [rows[tag]["grade"] for tag in answers]
    shuffles = {tag: row["decision"]["status"] for tag, row in rows.items() if tag.endswith("-shuffle")}
    counts = dict(qualifying=sum(map(qualifies, planted)),
                  exhausted=sum(state in EXHAUSTED for state in shuffles.values()),
                  capped=sum(state == "TIME_CAP" for state in shuffles.values()),
                  keys=sum(state == "REPLAY" for state in shuffles.values()),
                  incomplete=sum(state not in EXHAUSTED | {"REPLAY", "TIME_CAP"} for state in shuffles.values()))
    return counts | dict(shuffles=shuffles, passed=counts["qualifying"] >= 3 and counts["exhausted"] == 4)


def opened():
    _, revision = frozen()
    end = boundary("OPENED")
    manifest = read(OUT / "STAGE0_PREPARED.json")["opened"]
    exported = solver_manifest(manifest)
    rows = run_panel(exported, "opened", end - 45)
    write(TMP / "opened-decisions.json", rows)
    results = grade(rows, exported, {tag: row["answer"] for tag, row in manifest.items() if "answer" in row}, end)
    checkpoint("STAGE3", status="PASS" if results["passed"] else "DID_NOT_PASS",
               freeze_commit=revision, cases=rows, **results)


def build_fresh(config, revision, end):
    import ss1691_packets as generator

    source_file = OUT / "SEALED_SOURCES.json"
    timing = child("je1707_sources.py", (source_file,), "fresh-sources", min(900, end - awake()))
    success(timing)
    works = read(source_file)["works"]
    assert set(works) == set(LABELS)
    assert len({work["id"] for work in works.values()}) == 4
    assert len({work["normalized_body_sha256"] for work in works.values()}) == 4
    generator.SEED = SOURCE_SEED
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    rows, controls, answers = {}, {}, {}
    for label in LABELS:
        tag = f"37-sealed-{label}-780"
        full, key, draw, provenance = generator.source_and_packet(label, works[label], 37, geometry, branches)
        fresh, check = build_pair(full, key, tag, config["cuts"], label[:2],
                                  draw["seeds"]["shuffle"], end, matched=True)
        rows.update(fresh)
        changed = read(at(rows[tag]["packet"]))
        changed["crib"][0][0] = (changed["crib"][0][0] + 1) % changed["a"]
        try:
            replay(changed, key, "L1249")
        except AssertionError:
            check["single_supplied_cell_change_rejected"] = True
        else:
            raise AssertionError("Known key unexpectedly replayed a changed supplied letter")
        target = answer_path(tag)
        write(target, key | dict(source=works[label]["id"], provenance=provenance))
        target.chmod(0o600)
        answers[tag] = pin(target)
        controls[tag] = check | dict(draw=draw, source=works[label]["id"])
    path = OUT / "SEALED_INPUTS.json"
    write(path, dict(inputs=rows, answer_commitments=answers, supplied=780, cuts=config["cuts"],
                     controls=controls, sources=pin(source_file), source_timing=timing, freeze_commit=revision))
    revision = publish([OUT / "STAGE3.json", OUT / "STAGE4_START.json", source_file, path],
                       "Seal fresh synthetic 780-letter puzzle inputs")
    return path, revision


def sealed():
    if read(OUT / "STAGE3.json")["status"] != "PASS":
        checkpoint("STAGE4", status="SKIPPED_OPENED_PANEL", plants=0)
        return
    if hard_end() - awake() < SEALED_BUDGET:
        checkpoint("STAGE4", status="SKIPPED_70_MINUTE_RULE", plants=0)
        return
    end = boundary("STAGE4")
    print(git("pull", "--rebase", "origin", "main").stdout, end="", flush=True)
    config, revision = frozen()
    path, input_commit = build_fresh(config, revision, end)
    manifest = read(path)
    assert committed(path) == input_commit
    git("merge-base", "--is-ancestor", input_commit, "origin/main")
    boundary("STAGE4_SEARCH")
    rows = run_panel(solver_manifest(manifest["inputs"]), "sealed", end - 140)
    decision_path = OUT / "SEALED_DECISIONS.json"
    write(decision_path, dict(status="SEALED_BEFORE_GRADING", input_commit_at_search=input_commit,
                              freeze_commit_at_search=revision, cases=rows))
    decision_commit = publish([OUT / "STAGE4_SEARCH_START.json", decision_path],
                              "Seal blind synthetic 780-letter puzzle decisions")
    input_at_grade = committed(path)
    git("merge-base", "--is-ancestor", input_at_grade, decision_commit)
    git("merge-base", "--is-ancestor", decision_commit, "origin/main")
    for tag, spec in manifest["answer_commitments"].items():
        assert at(spec) == answer_path(tag)
    rows = read(decision_path)["cases"]
    results = grade(rows, manifest["inputs"], manifest["answer_commitments"], end)
    checkpoint("STAGE4", status="PASS" if results["passed"] else "DID_NOT_PASS",
               input_commit_at_search=input_commit, input_commit_at_grade=input_at_grade,
               decision_commit=decision_commit, cases=rows, **results)


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    try:
        {"freeze": freeze, "opened": opened, "sealed": sealed}[action]()
    except Exception as exc:
        checkpoint(action.upper() + "_FAILURE", status="STOPPED", error=repr(exc))
        raise

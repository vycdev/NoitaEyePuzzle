"""Freeze the practice arm, publish packet hashes, solve, then grade."""

import secrets
import subprocess
import sys

from dt1568_prepare import CONTRACT, GEOMETRY
from nj1606_prepare import cuts_for
from ss1686_moves import adapter, prefix_hits

from mp1711_develop import cpu_seconds, grade_case, solve_case
from mp1711_endings import BINARY, JOINT_CAP, JOINT_METHOD, MODEL_DIR, RULE
from mp1711_packets import build_pair
from mp1711_preflight import PRIOR
from mp1711_proposal import MULTI_CAP, SCHEDULE, START_CAP
from mp1711_runtime import (
    ASSETS, LABELS, OUT, ROOT, RUNS, STOCK, WORK, answer_path, at, awake, boundary,
    checkpoint, child, free_disk, hard_end, pin, read, setup, success, write,
)
from mp1711_search import DROP_CAP, DROP_RUNS, P6_CAP, portfolio
from mp1711_stock import ARM_CAP, EXHAUSTED, FALLBACK_CAP, MIN_CORRECT, PROPOSAL_CAP, qualifies
from mp1711_stock_ending import ENDING_CAP, RULE as STOCK_ENDING

FREEZE = OUT / "mp1711_FREEZE.json"
SOURCES = OUT / "mp1711_SEALED_SOURCES.json"
INPUTS = OUT / "mp1711_SEALED_INPUTS.json"
DECISIONS = OUT / "mp1711_SEALED_DECISIONS.json"
SEALED_MIN = 90 * 60
OPTIONAL_MIN = 30 * 60


def git(*args, check=True):
    free_disk()
    cap = min(90, hard_end() - awake())
    if cap < 3:
        raise TimeoutError("Hard limit before Git operation")
    return subprocess.run(["git", *map(str, args)], check=check, cwd=ROOT, text=True,
                          timeout=cap, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def revision(path):
    return git("log", "-1", "--format=%H", "--", path.relative_to(ROOT)).stdout.strip()


def publish(paths, message):
    paths = [str(path.relative_to(ROOT)) for path in paths]
    assert not git("diff", "--cached", "--name-only").stdout.strip()
    git("add", "--", *paths)
    free_disk()
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True,
                   timeout=min(90, hard_end() - awake()))
    print(git("commit", "-m", message).stdout, end="", flush=True)
    for _ in range(8):
        result = git("push", "origin", "main", check=False)
        print(result.stdout, end="", flush=True)
        if not result.returncode:
            return git("rev-parse", "HEAD").stdout.strip()
        if not any(reason in result.stdout for reason in ("[rejected]", "non-fast-forward", "fetch first")):
            raise RuntimeError("Push failed: " + result.stdout)
        print(git("pull", "--rebase", "origin", "main").stdout, end="", flush=True)
    raise RuntimeError("Concurrent main updates blocked eight push attempts")


def tracked_pins(path, entries):
    for name, spec in entries.items():
        if name.startswith("scripts/"):
            assert at(spec) == ROOT / name
    commit = git("log", "-1", "--format=%H", "--", path.relative_to(ROOT)).stdout.strip()
    assert commit
    return dict(file=pin(path), last_changed_commit=commit)


def freeze():
    boundary("mp1711_stage2")
    assert read(OUT / "mp1711_stage1.json")["status"] == "PASS"
    previous = PRIOR / "FREEZE.json"
    inherited = [
        tracked_pins(previous, read(previous)["dependencies"]),
        tracked_pins(SCHEDULE, read(SCHEDULE)["code"]),
    ]
    stage_files = sorted(OUT.glob("*.json"))
    script_files = sorted((ROOT / "scripts").glob("mp1711_*"))
    anchors = [*script_files, ROOT / GEOMETRY, ROOT / CONTRACT, STOCK, BINARY,
               *(ASSETS / f"joint-{lang}.bin" for lang in ("en", "fi")),
               *(MODEL_DIR / f"model_{lang}.ngram.gz" for lang in ("en", "fi")),
               *(path for path in sorted(ASSETS.iterdir()) if path.is_file()
                 and path != BINARY and not path.name.startswith("joint-"))]
    write(FREEZE, dict(
        status="FROZEN_BEFORE_FRESH_DRAW", arm="P8F+J+M", law="L1249",
        cards=37, readers=[37*x//27 for x in range(27)], total=1027,
        supplied=750, cuts=cuts_for(750),
        multi_start=dict(schedule=pin(SCHEDULE), starts=read(SCHEDULE)["starts"],
                         selection=read(SCHEDULE)["selector"], cap_awake=MULTI_CAP,
                         per_start_awake=START_CAP, complete_candidates_only=True,
                         adaptation="Use winning soft move tables for native margins and replacements. "
                                    "Use selected top moves and reset names for all SAT phases.",
                         stock_comparison="Choose stock only when the winning replay count is strictly lower. "
                                          "Perfect multi-start replay saves the stock computation. "
                                          "A missing multi-start score is incomplete.",
                         stock_cap_awake=PROPOSAL_CAP, share_identical_prefix_and_root=True),
        route=dict(order="P8, eight one-pin second choices, four one-pin drops, two weakest dropped",
                   margin_order="Ascending native first minus second, then row",
                   cap_p8=ARM_CAP, cap_replacement=FALLBACK_CAP, cap_single_drop=DROP_CAP,
                   count_single_drop=DROP_RUNS, cap_double_drop=P6_CAP, first_legal_key=True),
        endings=dict(method=JOINT_METHOD, rule=RULE, cap=JOINT_CAP,
                     fallback=STOCK_ENDING, fallback_scan_and_score_caps_each=ENDING_CAP),
        gate=dict(min_correct=MIN_CORRECT, total=1027, min_plants=3, plants=4, shuffles=4,
                  legal_keys_replay_forward_decode_reverse_all_nine=True,
                  equivalence="Each residual lies in an alternative full reading certified by legal keys "
                              "re-encrypting all nine messages to the same ciphertext.",
                  shuffle_exhaustion="Every shuffle must exhaust all frozen restricted route arms keyless "
                                     "or prove the base root inconsistent. A cap or incomplete arm fails.",
                  owner_gate_credit=0, synthetic_only=True),
        draw=dict(languages=LABELS, independent_private_seed_per_case=True,
                  independent_public_shuffle_seed=True,
                  generation="Step 1691 public prose and fixed S3 geometry, step 1707 mask and matched shuffle.",
                  source_metadata_policy="Compare public IDs, titles and body hashes with the step 1707 "
                                         "source ledger plus 1696, 1698, 1703, 1705, 1707 and 1709 receipts.",
                  commit_inputs_before_search=True, commit_decisions_before_grading=True),
        stage4=dict(supplied=720, cuts=cuts_for(720), labels=["en0", "fi0"],
                    sources="same works, independent draws", stage_entry_minimum_awake=OPTIONAL_MIN),
        scheduling=dict(workers=1, memory_per_child=5 << 30, floor_disk_before_child=6 << 30,
                        total_awake=12600, minimum_to_search_sealed=SEALED_MIN,
                        order="four plants EN0, EN1, FI0, FI1, then corresponding matched shuffles"),
        inherited=inherited, dependencies=list(map(pin, anchors)),
        development=list(map(pin, stage_files)),
    ))
    commit = publish([*script_files, *stage_files, FREEZE, WORK / ".gitignore"],
                     "Freeze the 37-card multi-start practice arm")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    checkpoint("mp1711_stage2", status="PUSHED", commit=commit)


def verify_frozen():
    frozen = read(FREEZE)
    for entry in (*frozen["dependencies"], *frozen["development"]):
        at(entry)
    for entry in frozen["inherited"]:
        at(entry["file"])
    commit = revision(FREEZE)
    git("merge-base", "--is-ancestor", commit, "origin/main")
    return frozen, commit


def generate(cohort, supplied, labels, works, end, matched):
    """Evaluator-side generation. Search workers receive only packet and root."""
    import ss1691_packets as generator

    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    inputs, answers, checks = {}, {}, {}
    for label in labels:
        if end - awake() < 5:
            raise TimeoutError("Awake limit before completing packet generation")
        tag = f"mp1711_{cohort}-{label}-{supplied}"
        generator.SEED = secrets.randbits(63)
        master_seed = generator.SEED
        full, key, draw, provenance = generator.source_and_packet(label, works[label], 37, geometry, branches)
        shuffle_seed = secrets.randbits(63) if matched else None
        pair, check = build_pair(full, key, tag, cuts_for(supplied), label[:2],
                                 shuffle_seed, end, matched)
        inputs.update(pair)
        target = answer_path(tag)
        write(target, key | dict(source=works[label]["id"], provenance=provenance,
                                 draw=draw, seed=master_seed))
        target.chmod(0o600)
        answers[tag] = pin(target)
        checks[tag] = check | dict(source=works[label]["id"], shuffle_seed=shuffle_seed)
    return inputs, answers, checks


def search(inputs, end):
    rows = {}
    plants = [f"mp1711_sealed-{label}-750" for label in LABELS]
    order = plants + [tag + "-shuffle" for tag in plants]
    assert set(order) == set(inputs)
    for tag in order:
        packet, root = (at(inputs[tag][field]) for field in ("packet", "root"))
        run = RUNS / tag
        print("Sealed case", tag, flush=True)
        if end - awake() < 3:
            row = dict(proposal=dict(method=None), decision=dict(status="NOT_RUN_HARD_LIMIT", route=None))
        elif tag.endswith("-shuffle"):
            plant = tag.removesuffix("-shuffle")
            prior_packet, prior_root = (at(inputs[plant][field]) for field in ("packet", "root"))
            assert adapter(read(prior_packet)) == adapter(read(packet))
            assert pin(prior_root)["sha256"] == pin(root)["sha256"]
            pick = rows[plant]["proposal"]
            if pick["method"] is None:
                decision = dict(status="PROPOSAL_INCOMPLETE", route=None)
            else:
                guess = at(pick["proposal"]["proposal"])
                assert prefix_hits(read(packet), read(guess)) == pick["proposal"]["prefix_hits"]
                run.mkdir()
                decision = portfolio(packet, root, guess, run, inputs[tag]["language"], end)
            row = dict(proposal=dict(shared_from=plant, method=pick["method"]), decision=decision)
        else:
            row = solve_case(packet, root, run, inputs[tag]["language"], end)
        rows[tag] = row | dict(cpu_seconds=cpu_seconds(row))
        write(WORK / "mp1711_blind_progress.json", rows)
    return rows


def sealed():
    end = boundary("mp1711_stage3")
    frozen, freeze_commit = verify_frozen()
    assert frozen["cuts"] == list(cuts_for(750))
    timing = child("mp1711_sources.py", (SOURCES,), "mp1711_public_sources", min(900, end - awake()))
    success(timing)
    works = read(SOURCES)["works"]
    assert set(works) == set(LABELS)
    assert len({w["id"] for w in works.values()}) == len({w["normalized_body_sha256"] for w in works.values()}) == 4
    inputs, answers, checks = generate("sealed", 750, LABELS, works, end, matched=True)
    write(INPUTS, dict(status="SEALED", supplied=750, inputs=inputs, answer_commitments=answers,
                       controls=checks, sources=pin(SOURCES), source_timing=timing, freeze_commit=freeze_commit))
    input_commit = publish([OUT / "mp1711_stage2.json", OUT / "mp1711_stage3_START.json", SOURCES, INPUTS],
                           "Seal fresh 750-letter practice puzzle inputs")
    assert revision(INPUTS) == input_commit
    git("merge-base", "--is-ancestor", input_commit, "origin/main")
    if hard_end() - awake() < SEALED_MIN:
        checkpoint("mp1711_stage3", status="SEALED_UNOPENED_90_MINUTE_RULE", input_commit=input_commit)
        return
    boundary("mp1711_stage3_search")
    # Pass only the verified public manifest fields across the solver interface.
    rows = search(read(INPUTS)["inputs"], end - 140)
    write(DECISIONS, dict(status="SEALED_BEFORE_GRADING", cases=rows, input_commit_at_search=input_commit))
    decision_commit = publish([OUT / "mp1711_stage3_search_START.json", DECISIONS],
                              "Seal 750-letter practice puzzle decisions before grading")
    git("merge-base", "--is-ancestor", revision(INPUTS), decision_commit)
    git("merge-base", "--is-ancestor", decision_commit, "origin/main")
    rows = read(DECISIONS)["cases"]
    for tag, answer in answers.items():
        assert at(answer) == answer_path(tag)
        case = inputs[tag] | dict(answer=answer)
        rows[tag].update(grade_case(case, rows[tag], RUNS / tag, end))
    verdicts = {tag: row["decision"]["status"] for tag, row in rows.items() if tag.endswith("-shuffle")}
    passed = sum(qualifies(rows[tag].get("grade")) for tag in answers)
    exhausted = sum(status in EXHAUSTED for status in verdicts.values())
    checkpoint("mp1711_stage3", status="PASS" if passed >= 3 and exhausted == 4 else "DID_NOT_PASS",
               input_commit_at_search=input_commit, input_commit_at_grade=revision(INPUTS),
               decisions_commit=decision_commit, qualifying=passed, exhausted=exhausted,
               caps=sum(status == "TIME_CAP" for status in verdicts.values()), shuffles=verdicts,
               cases=rows, cpu_seconds=cpu_seconds(rows))
    # Seeds stay in the evaluator area until both commits are confirmed.
    checkpoint("mp1711_draws", status="REVEALED_AFTER_DECISIONS", draws={
        tag: read(at(row))["draw"] for tag, row in answers.items()
    })


def opened720():
    if hard_end() - awake() < OPTIONAL_MIN:
        checkpoint("mp1711_stage4", status="SKIPPED_30_MINUTE_RULE")
        return
    end = boundary("mp1711_stage4")
    frozen, _ = verify_frozen()
    assert read(OUT / "mp1711_stage3.json")["status"] in {"PASS", "DID_NOT_PASS", "SEALED_UNOPENED_90_MINUTE_RULE"}
    works = read(SOURCES)["works"]
    inputs, answers, checks = generate("opened", 720, tuple(frozen["stage4"]["labels"]), works, end, matched=False)
    rows = {}
    for tag, case in inputs.items():
        run = RUNS / tag
        row = solve_case(at(case["packet"]), at(case["root"]), run, case["language"], end)
        row.update(grade_case(case | dict(answer=answers[tag]), row, run, end))
        rows[tag] = dict(replay_count=row.get("replay_count"), grade=row["grade"],
                         route=row["decision"]["route"], status=row["decision"]["status"],
                         multi_completed=row["proposal"]["multi"]["n_complete"],
                         cpu_seconds=cpu_seconds(row), selected_replay=row.get("selected_replay"),
                         answer=answers[tag], inputs=case, control=checks[tag])
        checkpoint("mp1711_stage4_progress", status="RUNNING", cases=rows)
    checkpoint("mp1711_stage4", status="COMPLETE", cases=rows)


if __name__ == "__main__":
    setup()
    action = sys.argv[1]
    try:
        {"freeze": freeze, "sealed": sealed, "opened720": opened720}[action]()
    except Exception as exc:
        checkpoint(f"mp1711_{action}_error", status="ERROR", error=repr(exc))
        raise

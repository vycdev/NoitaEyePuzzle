"""Drive the opened ladder, freeze, and sealed practice-puzzle panel."""

from contextlib import contextmanager
from pathlib import Path
import secrets
import subprocess
import sys

from dt1568_prepare import CONTRACT, GEOMETRY
from nj1606_prepare import cuts_for
from ss1686_moves import adapter, prefix_hits

from fl1714_develop import cpu_seconds, grade_case, solve_case
from fl1714_packets import build_pair, matched_shuffle
from fl1714_preflight import PRIOR
from fl1714_runtime import (
    ASSETS, EVALUATOR, LABELS, OUT, ROOT, RUNS, TMP, WORK, answer_path, at, awake, boundary,
    checkpoint, child, environment, free_disk, hard_end, pin, read, setup, success, write,
)
from fl1714_search import portfolio
from fl1714_stock import EXHAUSTED, qualifies

RUNGS = (720, 660, 600)
SEALED_MIN = 120 * 60
OPENED = OUT / "fl1714_stage1.json"
FREEZE = OUT / "fl1714_FREEZE.json"
SEALED_INPUTS = OUT / "fl1714_SEALED_INPUTS.json"
SEALED_DECISIONS = OUT / "fl1714_SEALED_DECISIONS.json"
OLD_FREEZE = PRIOR / "mp1711_FREEZE.json"
START = OUT / "fl1714_START.json"


def git(*args, check=True):
    environment(TMP)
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
    while hard_end() - awake() > 8:
        result = git("push", "origin", "main", check=False)
        print(result.stdout, end="", flush=True)
        if not result.returncode:
            return git("rev-parse", "HEAD").stdout.strip()
        if not any(reason in result.stdout for reason in ("[rejected]", "non-fast-forward", "fetch first",
                                                           "cannot lock ref")):
            raise RuntimeError("Push failed: " + result.stdout)
        print(git("pull", "--rebase", "origin", "main").stdout, end="", flush=True)
    raise TimeoutError("No awake time left for concurrent main update")


def draw(label, work, tag):
    """Evaluator only. Seeds and full plaintext are stored outside solver paths."""
    import ss1691_packets as generator

    environment(TMP)
    geometry = read(ROOT / GEOMETRY)
    branches = read(ROOT / CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    assert len(branches) == 940
    generator.SEED = secrets.randbits(63)
    full, key, seeds, provenance = generator.source_and_packet(label, work, 37, geometry, branches)
    path = answer_path(tag)
    write(path, key | dict(source=work["id"], provenance=provenance, draw=seeds, seed=generator.SEED))
    path.chmod(0o600)
    return full, key, pin(path)


def choose_sources(cohort, end):
    path = OUT / f"fl1714_{cohort}_sources.json"
    if path.is_file():
        timings = [read(item) for item in sorted(TMP.glob(f"fl1714_{cohort}_sources-*.timing.json"))]
        timing = next(item for item in reversed(timings) if item["returncode"] == 0 and not item["watchdog"])
    else:
        timing = child("fl1714_sources.py", (cohort, path), f"fl1714_{cohort}_sources", min(900, end - awake()))
        success(timing)
    works = read(path)["works"]
    assert len({w["id"] for w in works.values()}) == len({w["normalized_body_sha256"] for w in works.values()})
    return path, works, timing


def solve_plant(case, tag, end):
    packet, root = (at(case[field]) for field in ("packet", "root"))
    return solve_case(packet, root, RUNS / tag, case["language"], end)


def solve_shuffle(shuffle, plant, prior, tag, end):
    if prior["proposal"]["method"] is None:
        return dict(status="PROPOSAL_INCOMPLETE", route=None)
    packet, root = (at(shuffle[field]) for field in ("packet", "root"))
    plant_packet, plant_root = (at(plant[field]) for field in ("packet", "root"))
    assert adapter(read(plant_packet)) == adapter(read(packet))
    assert pin(plant_root)["sha256"] == pin(root)["sha256"]
    chosen = prior["proposal"]["proposal"]
    guess = at(chosen["proposal"])
    assert prefix_hits(read(packet), read(guess)) == chosen["prefix_hits"]
    run = RUNS / tag
    run.mkdir()
    return portfolio(packet, root, guess, run, shuffle["language"], end)


def active_wrong_pins(row, truth):
    if row["proposal"]["method"] is None:
        return {}
    guess = read(at(row["proposal"]["proposal"]["proposal"]))
    wrong = {}
    for attempt in row["decision"].get("attempts", []):
        replacement = attempt["replaced_pin"]
        fixed = [x for x in guess["frequent"][:8] if x not in attempt["dropped"]]
        wrong[attempt["route"]] = [
            x for x in fixed
            if (guess["ranks"][x]["top"][1]["row"] if x == replacement else guess["T"][x]) != truth["T"][x]
        ]
    return wrong


def diagnose(row, evaluation, case, directory, end):
    if qualifies(evaluation["grade"]):
        return dict(cause=None)
    decision = row["decision"]
    truth = read(at(case["answer"]))
    wrong = active_wrong_pins(row, truth)
    result = dict(active_wrong_pins=wrong, engine_status=decision["status"])
    if decision["status"] == "REPLAY":
        from fl1714_diagnose import ending_miss

        return result | ending_miss(row, case, directory, end)
    if decision["status"] == "NOT_RUN_HARD_LIMIT":
        return result | dict(cause="step time limit")
    if wrong and all(wrong.values()):
        return result | dict(cause="wrong pins")
    if decision["status"] in ("TIME_CAP", "PROPOSAL_INCOMPLETE"):
        return result | dict(cause="engine cap")
    return result | dict(cause=decision["status"].lower().replace("_", " "))


def opened():
    assert read(OUT / "fl1714_stage0.json")["status"] == "PASS"
    previous = read(OUT / "fl1714_stage1_progress.json")
    end = boundary("fl1714_stage1_resume" if previous else "fl1714_stage1")
    source_path, works, source_timing = choose_sources("opened", end)
    plants = {}
    for label in ("en0", "fi0"):
        lang = label[:2]
        tag = f"fl1714_opened-{lang}"
        saved = answer_path(tag)
        if saved.is_file():
            from fl1714_replay import recreate

            answer = pin(saved)
            full, key = recreate(label, works[label], answer)
            plants[lang] = full, key, answer
        else:
            plants[lang] = draw(label, works[label], tag)
    rows = previous["cases"] if previous else {}
    last = previous["lowest_each"] if previous else {}
    stopped = {name.split("-")[0] for name, item in rows.items() if not item["read"]}

    def save(status, shuffles):
        shared = [rung for rung in RUNGS if all(rows.get(f"{lang}-{rung}", {}).get("read")
                                               for lang in plants)]
        return checkpoint("fl1714_stage1" if status != "RUNNING" else "fl1714_stage1_progress",
                          status=status, cases=rows, lowest_each=last, lowest_shared=min(shared, default=None),
                          shuffles=shuffles, source_timing=source_timing, sources=pin(source_path),
                          cpu_seconds=cpu_seconds([rows, shuffles, source_timing]))

    for rung in RUNGS:
        for lang, (full, key, answer) in plants.items():
            if lang in stopped or f"{lang}-{rung}" in rows:
                continue
            tag = f"fl1714_opened-{lang}-{rung}"
            print("Opened plant", tag, flush=True)
            packet_rows, controls = build_pair(full, key, tag, cuts_for(rung), lang, None, end)
            case = packet_rows[tag] | dict(answer=answer)
            row = solve_plant(case, tag, end)
            evaluation = grade_case(case, row, RUNS / tag, end)
            write(WORK / f"{tag}.pre_diagnostic.json", dict(input=case, controls=controls, result=row, grade=evaluation))
            diagnostic = diagnose(row, evaluation, case, RUNS / tag, end)
            record = dict(input=case, controls=controls, result=row, grade=evaluation, diagnostic=diagnostic)
            rows[f"{lang}-{rung}"] = record | dict(read=qualifies(evaluation["grade"]),
                                                   cpu_seconds=cpu_seconds(record))
            last[lang] = rung
            if not rows[f"{lang}-{rung}"]["read"]:
                stopped.add(lang)
            save("RUNNING", {})
    shuffles = previous["shuffles"] if previous else {}
    for lang, rung in last.items():
        if lang in shuffles:
            continue
        tag = f"fl1714_opened-{lang}-{rung}"
        print("Opened matched shuffle", tag, flush=True)
        tested = rows[f"{lang}-{rung}"]
        shuffle = matched_shuffle(tag, cuts_for(rung), lang, secrets.randbits(63))
        decision = solve_shuffle(shuffle, tested["input"], tested["result"], tag + "-shuffle", end)
        shuffles[lang] = dict(rung=rung, input=shuffle, decision=decision, cpu_seconds=cpu_seconds(decision))
        save("RUNNING", shuffles)
    save("COMPLETE", shuffles)


def freeze():
    boundary("fl1714_stage2")
    ladder = read(OPENED)
    rung = ladder["lowest_shared"]
    if rung is None:
        checkpoint("fl1714_stage2", status="NO_SHARED_READ", lowest_each=ladder["lowest_each"])
        return
    old = read(OLD_FREEZE)
    scripts = sorted((ROOT / "scripts").glob("fl1714_*.*"))
    deps = [
        *scripts, OLD_FREEZE, ROOT / GEOMETRY, ROOT / CONTRACT,
        ROOT / "scripts/je1707_joint.cpp", at(old["multi_start"]["schedule"]),
        *(at(entry["file"]) for entry in old["inherited"]),
        *(ASSETS / item.name for item in (at(spec) for spec in old["dependencies"])
          if item.parent.name == "assets"),
    ]
    write(FREEZE, dict(
        status="FROZEN_BEFORE_FRESH_DRAW", parent_arm=pin(OLD_FREEZE),
        arm=old["arm"], changes=[], law="L1249", cards=37, readers=old["readers"], total=1027,
        supplied=rung, cuts=cuts_for(rung), multi_start=old["multi_start"],
        route=old["route"], endings=old["endings"],
        gate=dict(min_correct=1007, min_plants=3, plants=4, shuffles=4,
                  equivalent_residuals="Both legal keys must independently replay all nine messages exactly.",
                  no_shuffle_key=True, shuffle_caps_count_as_no_observed_key=True,
                  require_all_shuffles_completed_or_full_budget=True, owner_gate_credit=0),
        draw=dict(languages=LABELS, sources="Unused public editions audited by ID, title and hash",
                  geometry=GEOMETRY, independent_private_seed_per_case=True,
                  independent_public_shuffle_seed=True,
                  commit_inputs_before_search=True, commit_decisions_before_grading=True),
        scheduling=dict(workers=1, memory_per_child=5 << 30, floor_disk_before_child=6 << 30,
                        total_awake=12600, minimum_to_search_sealed=SEALED_MIN,
                        search_order="EN0, EN1, FI0, FI1, then corresponding matched shuffles"),
        dependencies=list(map(pin, deps)),
        replay_after_grading="python -B scripts/fl1714_replay.py sealed",
        opened_result=pin(OPENED),
    ))
    receipts = sorted(path for path in OUT.glob("fl1714_*.json") if not path.stem.endswith("_progress"))
    commit = publish([*scripts, *receipts, WORK / ".gitignore"],
                     "Freeze the lower-supply 37-card practice panel")
    git("merge-base", "--is-ancestor", commit, "origin/main")
    checkpoint("fl1714_stage2", status="PUSHED", commit=commit, supplied=rung)


def generate_sealed(frozen, end):
    source_path, works, timing = choose_sources("sealed", end)
    inputs, answers, controls = {}, {}, {}
    rung = frozen["supplied"]
    for label in LABELS:
        tag = f"fl1714_sealed-{label}-{rung}"
        full, key, answers[tag] = draw(label, works[label], tag)
        packet_rows, controls[tag] = build_pair(full, key, tag, tuple(frozen["cuts"]), label[:2],
                                               secrets.randbits(63), end)
        inputs.update(packet_rows)
    write(SEALED_INPUTS, dict(status="SEALED", supplied=rung, inputs=inputs,
                             answer_commitments=answers, controls=controls, sources=pin(source_path),
                             source_timing=timing, freeze_commit=revision(FREEZE)))
    return publish([OUT / "fl1714_stage2.json", OUT / "fl1714_seal_preparation_START.json", source_path, SEALED_INPUTS],
                   "Seal fresh lower-supply practice puzzle inputs")


@contextmanager
def hide_answers():
    """Guard the controller during blind selection. The worker allowlists are independent."""
    active = True
    denied = (EVALUATOR, WORK / "fl1714_sealed_prose")
    def guard(event, args):
        if active and event == "open" and isinstance(args[0], (str, bytes, Path)):
            target = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if any(target.is_relative_to(path) for path in denied):
                raise PermissionError(f"Evaluator path opened during blind search: {target}")
    sys.addaudithook(guard)
    try:
        yield
    finally:
        active = False


def blind_search(inputs, rung, end):
    """This interface sees only solver inputs and its earlier blind decisions."""
    rows = {}
    plants = [f"fl1714_sealed-{label}-{rung}" for label in LABELS]
    order = plants + [tag + "-shuffle" for tag in plants]
    assert set(order) == set(inputs)
    for tag in order:
        print("Sealed case", tag, flush=True)
        minimum = 3 if tag.endswith("-shuffle") else 1205
        if end - awake() < minimum:
            row = dict(proposal=dict(method=None), decision=dict(status="NOT_RUN_HARD_LIMIT", route=None))
        elif tag.endswith("-shuffle"):
            plant = tag.removesuffix("-shuffle")
            row = dict(decision=solve_shuffle(inputs[tag], inputs[plant], rows[plant], tag, end),
                       proposal=dict(shared_from=plant, method=rows[plant]["proposal"]["method"]))
        else:
            row = solve_plant(inputs[tag], tag, end)
        rows[tag] = row | dict(cpu_seconds=cpu_seconds(row))
        write(WORK / "fl1714_blind_progress.json", rows)
    return rows


def sealed():
    end = boundary("fl1714_seal_preparation")
    frozen = read(FREEZE)
    for spec in frozen["dependencies"]:
        at(spec)
    git("merge-base", "--is-ancestor", revision(FREEZE), "origin/main")
    sufficient_at_entry = hard_end() - awake() >= SEALED_MIN
    input_commit = generate_sealed(frozen, end)
    git("merge-base", "--is-ancestor", revision(SEALED_INPUTS), "origin/main")
    if not sufficient_at_entry or hard_end() - awake() < SEALED_MIN:
        checkpoint("fl1714_stage3", status="SEALED_UNOPENED_120_MINUTE_RULE",
                   input_commit=input_commit, supplied=frozen["supplied"])
        return

    boundary("fl1714_stage3_search")
    manifest = read(SEALED_INPUTS)
    with hide_answers():
        rows = blind_search(manifest["inputs"], frozen["supplied"], end - 170)
    write(SEALED_DECISIONS, dict(status="SEALED_BEFORE_GRADING", cases=rows, input_commit_at_search=input_commit))
    decision_commit = publish([OUT / "fl1714_stage3_search_START.json", SEALED_DECISIONS],
                              "Seal lower-supply practice puzzle decisions before grading")
    git("merge-base", "--is-ancestor", revision(SEALED_INPUTS), decision_commit)
    git("merge-base", "--is-ancestor", decision_commit, "origin/main")
    results = read(SEALED_DECISIONS)["cases"]
    for tag, answer in manifest["answer_commitments"].items():
        assert at(answer) == answer_path(tag)
        if results[tag]["decision"]["status"] == "NOT_RUN_HARD_LIMIT" and results[tag]["proposal"]["method"] is None:
            continue
        case = manifest["inputs"][tag] | dict(answer=answer)
        results[tag].update(grade_case(case, results[tag], RUNS / tag, end))
    verdicts = {tag: row["decision"]["status"] for tag, row in results.items() if tag.endswith("-shuffle")}
    n_read = sum(qualifies(row.get("grade")) for row in results.values())
    n_exhausted = sum(verdict in EXHAUSTED for verdict in verdicts.values())
    n_caps = sum(verdict == "TIME_CAP" for verdict in verdicts.values())
    passed = n_read >= 3 and n_exhausted + n_caps == 4
    checkpoint("fl1714_stage3", status="PASS" if passed else "DID_NOT_PASS",
               input_commit_at_search=input_commit, input_commit_at_grade=revision(SEALED_INPUTS),
               decisions_commit=decision_commit, qualifying=n_read, exhausted=n_exhausted,
               caps=n_caps, shuffles=verdicts, cases=results,
               cpu_seconds=cpu_seconds([manifest, results]))


if __name__ == "__main__":
    setup()
    actions = {"opened": opened, "freeze": freeze, "sealed": sealed}
    for stage in sys.argv[1:]:
        if stage == "sealed" and not FREEZE.is_file():
            continue
        try:
            actions[stage]()
        except Exception as exc:
            checkpoint(f"fl1714_{stage}_error", status="ERROR", error=repr(exc))
            raise

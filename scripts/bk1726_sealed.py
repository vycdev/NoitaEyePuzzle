"""Publish the lower-rung freeze, inputs, and each sealed practice decision."""

import os
from shlex import join
from stat import S_IMODE
import sys

import bk1726_runtime as rt
from fl1714_develop import cpu_seconds
import ld1719_oracle as oracle
import ld1719_packets as packets
import ld1719_pipeline as pipeline
from ld1719_run import classify, pair
import ld1719_runtime as frozen
from nj1606_prepare import cuts_for
from s4_1724_run import on_origin, origin, solve_plant, summarize

ORDER = ("en0", "fi0", "en0-shuffle", "fi0-shuffle", "en1", "fi1")


def path(name):
    return rt.OUT / f"{name}.json"


def cases_for(rung):
    return {label: f"sealed-{label.removesuffix('-shuffle')}-{rung}"
                   + ("-shuffle" if label.endswith("-shuffle") else "") for label in ORDER}


def files(intake):
    return [rt.ROOT / spec["path"] for spec in
            (*intake["answer_commitments"].values(), intake["source_commitment"])]


def locked(intake):
    for file in files(intake):
        assert S_IMODE(file.stat().st_mode) == 0 and not os.access(file, os.R_OK), file


def published(revision, filename):
    remote = origin()
    if frozen.git("cat-file", "-e", remote, check=False).returncode:
        frozen.git("fetch", "origin", "main")
    assert on_origin(revision, remote), (revision, remote)
    frozen.match_commit(revision, filename)


def freeze():
    end = rt.begin(2, 900)
    opened = rt.read(path("STAGE1"))
    assert opened["status"] in ("COMPLETE", "AWAKE_LIMIT")
    for rung, rows in sorted(opened["rungs"].items(), key=lambda entry: (720, 600, 480, 780).index(int(entry[0]))):
        if not all(row["grade"]["qualifying"] for row in rows.values()):
            opened["first_unqualified_rung"] = int(rung)
            break
    for rung, rows in opened["rungs"].items():
        for label, row in rows.items():
            old = row["blocker"]
            if old and ".v2-primary" in old:
                tag = f"opened-{label}-{rung}"
                cap = rt.read(rt.FREEZE1719)["budgets"]["primary_plant_cap"]
                reason = f"The Stage 1 limit barred the {cap} s reranked engine for {tag}."
                row.update(blocker=reason, launcher_detail=old, route="repair")
                opened["blockers"] = [reason if message == old else message for message in opened["blockers"]]
                rt.write(path(tag), row)
    rt.write(path("STAGE1"), opened)
    rung = opened["lowest_eligible"]
    if rung is None:
        return rt.checkpoint("STAGE2", status="SKIPPED_NO_ELIGIBLE_RUNG")
    base = rt.read(rt.FREEZE1719)
    wrappers = sorted((rt.ROOT / "scripts").glob("bk1726_*.py"))
    rt.checkpoint("FREEZE", status="FROZEN_BEFORE_SEALED_DRAW",
                  supplied=rung, cuts=cuts_for(rung), cards=43, law="L1249", order=ORDER,
                  tags=cases_for(rung), budgets=base["budgets"], starts=base["starts"],
                  reranker_awake_seconds=base["reranker_awake_seconds"], acceptance=base["acceptance"],
                  pipeline=rt.pin(rt.FREEZE1719), pipeline_dependencies=base["dependencies"],
                  pipeline_assets=base["assets"], memory_guard=rt.pin(rt.ROOT / "scripts/lp1722_memory.c"),
                  controller_dependencies=[rt.pin(rt.ROOT / "scripts/s4_1724_run.py")],
                  wrappers=[rt.pin(file) for file in wrappers], opened=rt.pin(path("STAGE1")),
                  draw="Frozen 1719 public-book route, independent random seeds, prior 840 editions excluded.",
                  shuffles="Matched EN0 and FI0 controls, no legal key under the full cap.",
                  reserve_awake_seconds=rt.RESERVE)
    assert rt.awake() < end
    receipts = [*wrappers, *(p for p in rt.OUT.glob("*.json") if p.name != "STAGE2.json")]
    revision = frozen.publish(sorted(receipts), f"Freeze the sealed 43-card practice panel at {rung}")
    return rt.checkpoint("STAGE2", status="FREEZE_PUSHED", commit=revision, supplied=rung)


def prepare():
    freeze_result = rt.read(path("STAGE2"))
    frozen.match_commit(freeze_result["commit"], path("FREEZE"))
    protocol = rt.read(path("FREEZE"))
    end = frozen.hard_end() - rt.RESERVE
    rt.checkpoint("STAGE3_START", status="PREPARING", deadline_awake=end, free_bytes=rt.free_disk())
    public = rt.read(path("SEALED_INPUTS"))
    if public is None:
        packets.choose_sources("sealed", end)
        public = packets.prepare_sealed(protocol["supplied"], end)
        for file in files(public):
            file.chmod(0o000)
        rt.checkpoint("SEALED_INPUTS", status="LOCKED_BEFORE_SEARCH", freeze_commit=freeze_result["commit"],
                      protocol=rt.pin(path("FREEZE")), order=ORDER, **public)
    locked(public)
    revision = frozen.publish([path("STAGE2"), path("STAGE3_START"), path("SEALED_INPUTS")],
                              "Commit the locked 43-card practice inputs before search")
    rt.checkpoint("INPUT_PUSH", status="PUSHED", commit=revision)
    return revision


def elapsed(case):
    timings = {}

    def collect(item):
        if isinstance(item, dict):
            if "pid" in item and "launched_utc" in item:
                timings[item["pid"], item["launched_utc"]] = item["awake_seconds"]
            else:
                for child in item.values():
                    collect(child)
        elif isinstance(item, list):
            for child in item:
                collect(child)

    collect(case)
    return sum(timings.values())


def solve(session=1):
    caps = rt.bind()
    protocol = rt.read(path("FREEZE"))
    assert protocol["budgets"] == caps
    intake = rt.read(path("SEALED_INPUTS"))
    input_commit = rt.read(path("INPUT_PUSH"))["commit"]
    published(input_commit, path("SEALED_INPUTS"))
    published(intake["freeze_commit"], path("FREEZE"))
    for spec in (*protocol["pipeline_dependencies"], *protocol["pipeline_assets"].values(),
                 protocol["memory_guard"], *protocol["controller_dependencies"],
                 *protocol["wrappers"], protocol["pipeline"]):
        rt.verify(spec)
    locked(intake)
    rung = protocol["supplied"]
    tags = cases_for(rung)
    assert set(tags.values()) == set(intake["inputs"])
    pairs = {label: pair(intake["inputs"][tag]) for label, tag in tags.items()}
    search_end = frozen.hard_end() - rt.RESERVE
    observed = rt.read(path("STAGE1"))["rungs"][str(rung)]
    forecast = {lang: round(1.1 * elapsed(observed[lang + "0"]["case"]) + 30, 3) for lang in ("en", "fi")}
    seconds = 2 * (sum(forecast.values()) + caps["shuffle_cap"] + 30)
    rt.checkpoint(f"FORECAST{session}", status="FULL_PANEL_FITS" if rt.awake() + seconds < search_end else "PARTIAL",
                  per_language_awake_seconds=forecast, forecast_awake_seconds=seconds,
                  shuffle_awake_seconds=caps["shuffle_cap"], reserve_awake_seconds=rt.RESERVE)

    os.environ["BK1726_CLOSED"] = str(frozen.EVALUATOR)
    finished = {}
    reason = None
    for label in ORDER:
        tag = tags[label]
        target = path(tag)
        if target.exists():
            revision = frozen.git("log", "-1", "--format=%H", "--", target).stdout.decode().strip()
            remote = origin()
            if frozen.git("cat-file", "-e", remote, check=False).returncode:
                frozen.git("fetch", "origin", "main")
            if not revision or not on_origin(revision, remote):
                revision = frozen.publish([target], f"Seal the 43-card practice decision for {label}")
            published(revision, target)
            finished[label] = revision
            continue
        rt.free_disk()
        locked(intake)
        progress = rt.WORK / f"{tag}.progress.json"
        state = rt.read(progress) or {}
        is_shuffle = label.endswith("-shuffle")
        estimate = caps["shuffle_cap"] + 30 if is_shuffle else forecast[label[:2]]
        if state:
            estimate = max(0, estimate - elapsed(state))
        if is_shuffle:
            first_arm = caps["shuffle_cap"]
        elif "selection" not in state:
            first_arm = caps["proposal_cap"] * len(protocol["starts"])
        elif "primary" not in state:
            first_arm = caps["primary_plant_cap"]
        else:
            first_arm = 0  # The launcher admits subsequent arms only at their full allocation.
        need = max(estimate, first_arm + 4)
        if search_end - rt.awake() < need:
            reason = f"{label} needs {need:.0f} s before the 1,500 s reserve"
            break
        try:
            if is_shuffle:
                match = label.removesuffix("-shuffle")
                case = rt.read(path(tags[match]))["case"]
                first = case.get("original_selection", case["selection"])
                state = pipeline.solve_shuffle(tags[match], pairs[label], first, caps, pairs[match], search_end)
                state["matched_selection"] = {k: first[k] for k in ("first", "prefix_hits")}
                rt.write(progress, state)
            else:
                solve_plant(tag, pairs[label], state, lambda: rt.write(progress, state),
                            pipeline, caps, protocol["reranker_awake_seconds"], search_end)
        except TimeoutError as exc:
            reason = str(exc)
            break
        locked(intake)
        summary = summarize(tag, state, rt.read(pairs[label][0]))
        rt.checkpoint(tag, label=label, input=intake["inputs"][tag], input_commit=input_commit,
                      session=session, case=state, **summary)
        finished[label] = frozen.publish([target], f"Seal the 43-card practice decision for {label}")

    remaining = [label for label in ORDER if label not in finished]
    pending = [rt.pin(file) for label in remaining
               if (file := rt.WORK / f"{tags[label]}.progress.json").exists()]
    receipt = f"SESSION{session}"
    row = rt.checkpoint(receipt, status="UNOPENED_CONTINUATION" if remaining else "ALL_DECISIONS_PUSHED",
                        finished=finished, remaining=remaining, reason=reason, inputs_commit=input_commit,
                        freeze_commit=intake["freeze_commit"], order=ORDER, tags=tags, progress=pending,
                        evaluator_locked=True,
                        resume=join([sys.executable, "-B", "scripts/bk1726_sealed.py", "resume", str(session + 1)]))
    frozen.publish([path("INPUT_PUSH"), path(f"FORECAST{session}"), path(receipt)],
                   f"Checkpoint the sealed 43-card practice panel after session {session}")
    if not remaining:
        grade(row, protocol, intake, pairs)
    return row


def grade(seal, protocol, intake, pairs):
    decisions = {}
    for label, tag in seal["tags"].items():
        published(seal["finished"][label], path(tag))
        decisions[label] = rt.read(path(tag))["case"]
    controls = {label: case for label, case in decisions.items() if label.endswith("-shuffle")}
    tiers = classify(controls)
    assert sum(map(len, tiers.values())) == 2
    assert all(case["timing"]["cap_awake_seconds"] == protocol["budgets"]["shuffle_cap"]
               for case in controls.values())
    locked(intake)
    os.environ.pop("BK1726_CLOSED", None)
    end = frozen.hard_end() - 240
    results, diagnostics = {}, {}
    try:
        for file in files(intake):
            file.chmod(0o600)
        rt.verify(intake["source_commitment"])
        for label, spec in intake["answer_commitments"].items():
            name = next(name for name, tag in seal["tags"].items() if tag == label)
            results[name] = pipeline.grade(decisions[name], rt.read(pairs[name][0]),
                                           rt.read(frozen.at(spec)), label)
        count = sum(row["qualifying"] for row in results.values())
        acceptance = protocol["acceptance"]
        rt.checkpoint("STAGE3", status="PASS_PRACTICE" if count >= acceptance["min_plants"]
                      and not tiers["legal_key"] else "DID_NOT_PASS", qualifying=count,
                      grades=results, shuffles=tiers, cpu_seconds=cpu_seconds(list(decisions.values())))
        misses = [label for label, row in results.items() if not row["qualifying"]]
        for i, label in enumerate(misses):
            tag = seal["tags"][label]
            try:
                diagnostics[label] = oracle.run(
                    tag, pairs[label], frozen.at(intake["answer_commitments"][tag]), decisions[label],
                    min(rt.awake()+425, rt.awake() + (end-rt.awake())/(len(misses)-i)))
            except TimeoutError as exc:
                diagnostics[label] = dict(status="TIME_LIMIT", reason=str(exc))
            rt.checkpoint("ORACLE", status="RUNNING", diagnoses=diagnostics)
        rt.checkpoint("ORACLE", status="COMPLETE", diagnoses=diagnostics)
    finally:
        for file in files(intake):
            file.chmod(0o000)
    frozen.publish([path("STAGE3"), path("ORACLE")], "Grade the published 43-card practice panel")


def main():
    if sys.argv[1:] and sys.argv[1] == "resume":
        session = int(sys.argv[2])
        rt.initialize(rt.utc(), path(f"START_SESSION{session}"))
        solve(session)
        return
    rt.setup()
    rt.bind()
    phase = freeze()
    if phase["status"] == "FREEZE_PUSHED":
        prepare()
        solve()


if __name__ == "__main__":
    main()

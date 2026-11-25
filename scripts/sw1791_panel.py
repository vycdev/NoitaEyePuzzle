"""Verify, search and grade sealed synthetic W4 puzzle panels."""

import json
from pathlib import Path
from shutil import copy2
import stat
import subprocess
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
import na1790_panel as prior
from se1731_panel import checked, confirm_pushed, git

WORK = ROOT / "generated/sealw4na2_1791"
OUT = ROOT / "results/sealw4na2_1791_20261125"
FLOOR_PROTOCOL = OUT / "FLOOR_PROTOCOL.json"
FLOOR_SEAL = OUT / "FLOOR_SEALED.json"
OLD_SEAL = prior.PRIOR / "SEALED.json"
OLD_FREEZE = prior.PRIOR / "FREEZE.json"
STAGE0_SECONDS = 1200


def remaining():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - awake()


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def publish(title, paths):
    """Push an owned batch and surface any Git error."""
    assert not git("diff", "--cached", "--name-only").stdout
    git("add", "-A", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True)
    for _ in range(3):
        committed = git("commit", "-m", title, check=False)
        if committed.returncode == 0:
            break
        message = committed.stderr.decode().strip()
        if "index.lock" not in message:
            raise RuntimeError(message)
        sleep(1)
    else:
        raise RuntimeError("Git's index remained locked across commit attempts")
    for _ in range(8):
        git("pull", "--rebase", "origin", "main")
        result = git("push", "origin", "main", check=False)
        if result.returncode == 0:
            return confirm_pushed(paths[0])
        print(result.stderr.decode().strip(), flush=True)
        sleep(1)
    raise RuntimeError("Origin rejected eight pull/rebase/push attempts")


def configure():
    import wr1784_checks as checks
    import wr1784_rule as rule
    import wr1784_run as runner
    import wr1784_runtime as runtime

    for name in ("assets", "inputs", "solve", "logs", "tmp", "sources", "evaluator"):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    runtime.remaining = runner.remaining = remaining
    runtime.checkpoint = runner.checkpoint = checkpoint
    runtime.push = publish
    runtime.setup()
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry+1] = [str(Path(__file__).resolve()), "worker"]
        return argv

    runtime.stock.frozen.command = local_worker
    # Reuse the prior regression with this run's output paths. Vary the
    # known-key draw while keeping its physical and root-domain audit.
    prior.WORK = WORK
    assert tuple(runtime.STARTS) == tuple(read(OLD_FREEZE)["start_order"])
    assert checks.CUTS == runtime.CUTS
    return runner, runtime


def worker(*args):
    import wr1784_rule as rule
    import wr1784_worker

    rule.WORK = WORK
    rule.ASSETS = WORK / "assets"
    rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    wr1784_worker.main(*args)


def stage0(runner, runtime):
    from random import Random
    from unittest.mock import patch

    began = awake()
    checkpoint("STAGE0_START", status="RUNNING", free_disk_bytes=free_disk(),
               deadline_awake=min(began + STAGE0_SECONDS, began + remaining()))
    git("fetch", "origin", "main")
    assert confirm_pushed(OLD_FREEZE) == prior.FREEZE
    assert confirm_pushed(OLD_SEAL) == prior.SEAL
    freeze, seal = read(OLD_FREEZE), read(OLD_SEAL)
    previous = ROOT / "results/sealw4na_1790_20261125"
    archived = read(previous / "PINS.json")
    assert confirm_pushed(previous / "PINS.json")
    assert archived["packets"] == seal["packet_commitments"]
    packets = {tag: verify(seal["packet_commitments"][tag]) for tag in prior.ORDER}
    assert set(seal["packet_commitments"]) == set(prior.ORDER)
    assert seal["freeze_commit"] == prior.FREEZE and seal["revealed_answers"] == seal["solver_runs"] == 0
    for path, spec in ((OLD_FREEZE, archived["freeze"]), (OLD_SEAL, archived["seal"])):
        verify(spec, path)
    code = {row["path"]: row for row in freeze["code"] + freeze["inherited_code"]}
    assert len(code) == archived["code_files_verified"] == 119
    for spec in code.values():
        prior.same_as_commit(checked(spec), prior.FREEZE)
    checkpoint("PINS", status="PASS", code_count=len(code), packets=packets,
               freeze=pin(OLD_FREEZE), seal=pin(OLD_SEAL), seed_check="deferred until after decisions push")

    build_path = previous / "BUILD.json"
    regression_path = previous / "EN_B_REGRESSION.json"
    assert confirm_pushed(build_path) and confirm_pushed(regression_path)
    build, archived_regression = read(build_path), read(regression_path)
    build_specs = [row["rebuilt"] for row in build["files"].values()]
    try:
        for spec in build_specs:
            source = checked(spec)
            target = WORK / "assets" / source.name
            copy2(source, target)
            verify(spec, target)
        reuse = True
    except (OSError, ValueError):
        runtime.build()
        runtime.extend_launcher()
        reuse = False
    try:
        regression = prior.replay_en_b(runner, runtime)
        assert all(archived_regression[key] and regression[key] for key in
                   ("root_bytes_equal", "decision_without_timing_equal", "witness_bytes_equal"))
    except (AssertionError, OSError, ValueError, RuntimeError):
        if not reuse:
            raise
        runtime.build()
        runtime.extend_launcher()
        reuse = False
        regression = prior.replay_en_b(runner, runtime)
    checkpoint("BUILD", status="REUSED_1790" if reuse else "REBUILT",
               source=pin(build_path), files=[pin(p) for p in sorted((WORK / "assets").iterdir())])
    checkpoint("EN_B_REGRESSION", status="PASS", **regression)

    # The prior control supplies its own seeds to Random and to the site bank.
    # Patch their seeds only, leaving the audit and encryption untouched.
    from nj1775_model import bank

    with patch.object(prior, "Random", lambda seed: Random(seed + 100000)), \
         patch("nj1775_model.bank", lambda layout, seed: bank(layout, seed + 100000)):
        known = prior.control(runtime)
    known["seeds"] = {name: value + 100000 for name, value in known["seeds"].items()}
    assert known["replay"] == dict(decoded=True, forward=True, letters=1027, messages=9, reverse=True)
    if awake() - began > STAGE0_SECONDS:
        raise TimeoutError("Stage 0 exceeded its 20-minute allowance")
    checkpoint("STAGE0", status="PASS", known_key=known, pins=pin(OUT / "PINS.json"),
               build=pin(OUT / "BUILD.json"), regression=pin(OUT / "EN_B_REGRESSION.json"),
               free_disk_bytes=free_disk())


def source_tag(tag):
    return tag.removesuffix("-shuffle") + "0" if tag.endswith("-shuffle") else tag


def panel_spec(panel):
    if panel == 840:
        frozen = read(OLD_FREEZE)
        return OLD_SEAL, prior.ORDER, frozen["cuts"], frozen["reader_budget_cpu_seconds"]
    protocol = read(FLOOR_PROTOCOL)
    return FLOOR_SEAL, tuple(protocol["order"]), protocol["cuts"], protocol["reader_budget_cpu_seconds"]


def menu_paths(runner, rows, tag):
    return [checked(rows[source_tag(tag)][str(index)]["proposal"]) for index in runner.STARTS]


def search(panel, runner, runtime):
    from lw1780_layout import check_packet
    from s83_1739_work import proposal_inputs, proposal_signature

    label = f"PANEL{panel}"
    stage = "STAGE1" if panel == 840 else "FLOOR_SEARCH"
    if panel == 840:
        assert read(OUT / "STAGE0.json")["status"] == "PASS"
    else:
        assert (OUT / "FLOOR_SEARCH_START.json").exists() or remaining() >= 6600, (
            "Less than 110 minutes remain"
        )
        assert confirm_pushed(FLOOR_PROTOCOL) == read(FLOOR_SEAL)["protocol_commit"]
        frozen = read(FLOOR_PROTOCOL)
        assert frozen["fixed_starts"] == list(runner.STARTS)
        for spec in frozen["code"] + frozen["assets"]:
            verify(spec)
    seal_path, order, cuts, budget = panel_spec(panel)
    seal_commit = confirm_pushed(seal_path)
    seal = read(seal_path)
    checkpoint(stage + "_START", status="RUNNING", commit=seal_commit,
               free_disk_bytes=free_disk(), reader_budget_cpu_seconds=budget)
    for spec in read(OUT / "BUILD.json")["files"]:
        verify(spec)

    inputs = {}
    for tag in order:
        packet = checked(seal["packet_commitments"][tag])
        data = read(packet)
        check_packet(data, 83)
        assert [sum(letter is not None for letter in line) for line in data["crib"]] == cuts
        root, timing = runtime.export_root(tag, packet)
        prefix, _ = proposal_inputs((packet, root), WORK / "inputs" / f"{tag}.prefix.json")
        inputs[tag] = dict(packet=pin(packet), domains=pin(root), prefix=pin(prefix),
                           timing=timing, signature=proposal_signature((prefix, root)))
    for tag in order:
        if tag.endswith("-shuffle"):
            assert inputs[source_tag(tag)]["signature"] == inputs[tag]["signature"], tag
    checkpoint(label + "_INPUTS", status="VERIFIED", seal_commit=seal_commit, inputs=inputs)
    plants = tuple(tag for tag in order if not tag.endswith("-shuffle"))
    rows = runner.proposals(inputs, tags=plants, state_name=f"proposals-{panel}")

    def launch(tag):
        item = inputs[tag]
        packet = checked(item["packet"])
        selection = runner.choose(rows[source_tag(tag)].values())
        menus = menu_paths(runner, rows, tag)
        return (*runner.reader_job(tag, packet, checked(item["domains"]), selection, menus, budget),
                packet, selection)

    def collect(tag, job, args, timing):
        output, packet, selection = args
        result = runner.result(job, output, timing, packet)
        starts = rows[source_tag(tag)]
        trace = {key: val for key, val in dict(reader=result["solver"],
                                              fallback=result["fallback"], log=timing["log"]).items() if val}
        checkpoint(f"DECISION_{tag}", **result, decision="KEY" if result["witness"] else "NO_KEY",
                   packet=pin(packet), selection=selection, budget=budget, trace=trace,
                   fixed_starts_completed=len(starts), proposal_source=source_tag(tag),
                   proposal_cpu_seconds=(0 if tag.endswith("-shuffle") else
                                         round(sum(row["timing"]["cpu_seconds"]
                                                   for row in starts.values()), 6)),
                   seal_commit=seal_commit, answers_opened=0)

    decision_paths = [OUT / f"DECISION_{tag}.json" for tag in order]
    runner.collect_parallel([tag for tag, path in zip(order, decision_paths, strict=True) if not path.exists()],
                            launch, collect)
    for path in decision_paths:
        decision = read(path)
        assert decision["fixed_starts_completed"] == 19 and decision["seal_commit"] == seal_commit
    checkpoint(stage, status="DECISIONS_COMPLETE_SEALED", seals_opened=0,
               decisions={tag: pin(path) for tag, path in zip(order, decision_paths, strict=True)},
               proposal_state=pin(WORK / "solve" / f"proposals-{panel}.json"))
    runtime.push(f"Seal all six W4 {panel}-letter decisions",
                 [*decision_paths, OUT / f"{stage}.json", OUT / f"{stage}_START.json",
                  OUT / f"{label}_INPUTS.json"])
    commits = {tag: confirm_pushed(path) for tag, path in zip(order, decision_paths, strict=True)}
    assert len(set(commits.values())) == 1
    checkpoint(label + "_PUSH", status="ALL_DECISIONS_ON_ORIGIN", decisions=commits,
               evaluator_files_opened=0)


def canonical(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def unlock(path, folder, expected_name):
    assert path == folder / expected_name and not path.is_symlink(), path
    assert stat.S_IMODE(path.stat().st_mode) in (0, stat.S_IRUSR), path
    subprocess.run(["chmod", "u+r", str(path)], check=True, timeout=10)


def regenerate_840(seeds, seal, order):
    """Step 1784 pinned seeds and packets. Derive the missing answer hashes."""
    from hashlib import sha256

    import lw1780_data as generator
    from hw1772_packets import matched_shuffle
    from wr1784_checks import derive, draw

    sources = read(OLD_FREEZE)["sources"]
    model = generator.practice(sources)
    packets, commitments = {}, {}
    for tag in order:
        if tag.endswith("-shuffle"):
            packet, _ = matched_shuffle(packets[source_tag(tag)], read(OLD_FREEZE)["cuts"],
                                        derive(seeds[tag], "shuffle"))
        else:
            packet, answer, _ = draw(model, sources[tag[7:9]], seeds[tag])
            payload = canonical(answer)
            commitments[tag] = dict(path=f"generated/w4repair_1784/evaluator/{tag}.answer.json",
                                    bytes=len(payload), sha256=sha256(payload).hexdigest())
        payload = canonical(packet)
        spec = seal["packet_commitments"][tag]
        assert len(payload) == spec["bytes"] and sha256(payload).hexdigest() == spec["sha256"], tag
        packets[tag] = packet
    return commitments


def grade(panel, runner, runtime):
    label = f"PANEL{panel}"
    stage = "STAGE2" if panel == 840 else "FLOOR_GRADE"
    assert not (OUT / f"{stage}.json").exists(), "Panel already graded or void"
    seal_path, order, _, budget = panel_spec(panel)
    seal = read(seal_path)
    git("fetch", "origin", "main")
    seal_commit = confirm_pushed(seal_path)
    decisions = {tag: read(OUT / f"DECISION_{tag}.json") for tag in order}
    commits = {tag: confirm_pushed(OUT / f"DECISION_{tag}.json") for tag in order}
    assert len(set(commits.values())) == 1 and all(
        decision["seal_commit"] == seal_commit and decision["answers_opened"] == 0
        for decision in decisions.values())
    checkpoint(stage + "_START", status="RUNNING", decisions=commits, free_disk_bytes=free_disk())
    folder = (prior.PRIOR_WORK if panel == 840 else WORK) / "evaluator"
    seed_spec = seal["seed_commitment"]
    seed_path = ROOT / seed_spec["path"]
    plants = [tag for tag in order if not tag.endswith("-shuffle")]
    seed_verified = False
    try:
        unlock(seed_path, folder, "sealed-seeds.json" if panel == 840 else "floor-seeds.json")
        verify(seed_spec)
        seed_verified = True
        seeds = read(seed_path)
        assert set(seeds) == set(order)
        specs = (regenerate_840(seeds, seal, order) if panel == 840 else seal["answer_commitments"])
        assert set(specs) == set(plants)
        answers = {}
        for tag in plants:
            path = ROOT / specs[tag]["path"]
            unlock(path, folder, f"{tag}.answer.json")
            answers[tag] = read(checked(specs[tag]))
    except (OSError, ValueError, AssertionError) as error:
        return checkpoint(stage, status="VOID", reason=f"Evaluator commitment check failed: {error}",
                          seed_commitment=seed_spec, seed_digest_verified=seed_verified, decisions=commits)
    checkpoint(label + "_REVEAL", status="VERIFIED", seed_commitment=seed_spec, answers=specs,
               answer_basis="replayed 1784 seed commitment and six packet hashes" if panel == 840
               else "pushed 720 answer commitments", decisions=commits)

    grades = {}
    for tag, decision in decisions.items():
        packet = read(checked(seal["packet_commitments"][tag]))
        grade_row = runner.grade_case(tag, packet, decision, answers.get(tag))
        grades[tag] = grade_row | dict(reader_cpu_seconds=decision["reader_cpu_seconds"],
                                       proposal_cpu_seconds=decision["proposal_cpu_seconds"],
                                       decision=decision["decision"])
    qualified = sum(row["status"] == "PASS" for row in grades.values())
    keyless = sum(row["status"] == "SILENT" for row in grades.values())
    verdict = "PASS" if qualified >= 3 and keyless == 2 else "FAIL"
    frozen_grade = checkpoint(stage, status=verdict, qualified=qualified, silent_controls=keyless,
                              grades=grades, seed_digest_verified=True, decisions=commits,
                              reader_budget_cpu_seconds=budget, actual_input_run=False)
    rows = read(WORK / "solve" / f"proposals-{panel}.json")
    splits = {}
    for tag in plants:
        if grades[tag]["status"] == "MISS":
            packet = read(checked(seal["packet_commitments"][tag]))
            oracle = runner.oracle(tag, packet, answers[tag], decisions[tag]["selection"],
                                   menu_paths(runner, rows, tag))
            checkpoint(f"ORACLE_{tag}", **oracle, diagnostic_only=True)
            splits[tag] = pin(OUT / f"ORACLE_{tag}.json")
    checkpoint(stage + "_ORACLES", status="COMPLETE", splits=splits, regraded_cases=0)
    return frozen_grade


def main(action):
    if remaining() <= 0:
        raise TimeoutError("Four-hour awake limit reached")
    runner, runtime = configure()
    if action == "stage0":
        stage0(runner, runtime)
        runtime.push("Verify the frozen W4 panel without opening its evaluator",
                     [OUT / f"{name}.json" for name in
                      ("START", "STAGE0_START", "PINS", "BUILD", "EN_B_REGRESSION", "STAGE0")]
                     + [Path(__file__).resolve(), WORK / ".gitignore"])
    elif action in {"search840", "search720"}:
        search(int(action[-3:]), runner, runtime)
    elif action in {"grade840", "grade720"}:
        grade(int(action[-3:]), runner, runtime)
    else:
        raise ValueError(action)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "worker":
        worker(*args)
    else:
        main(action)

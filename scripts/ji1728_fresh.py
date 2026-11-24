"""Draw opened 900-letter practice plants and commit an optional sealed follow-up."""

import secrets
import stat
import time

from ft1578_runtime import awake, free_disk, pin, read, write
from ji1728_precheck import ARCHIVE, OLD, OUT, WORK, checked, checkpoint
from ji1728_run import CUTS_900, CLOSEOUT, V3_ORDER, batch, choose, declared, end, grade_read, legacy_cap, remaining, timing_config

SEEDS = {"en900": (172890021, 172890083), "fi900": (172890031, 172890183)}
SEALED = ("en0", "en1", "fi0", "fi1")


def draw(tag, seeds):
    from nj1606_common import mask, replay
    from sd1716_packets import plant

    source = checked(read(OLD / "FREEZE.json")["sources"][tag[:2]])
    packet, key = plant(tag, source, *seeds)
    packet = mask(packet, CUTS_900)
    assert sum(sum(x is not None for x in body) for body in packet["crib"]) == 900
    replay(packet, key, "L1249")
    return packet, key


def export(tag, packet, directory):
    import ws1709_worker

    ws1709_worker.NATIVE = ARCHIVE / "assets/ws1709_root.dylib"
    path, root = (directory / f"{tag}.{kind}.json" for kind in ("packet", "root"))
    write(path, packet)
    ws1709_worker.export_root(path, root)
    assert read(root)["root_consistent"]
    return path, root


def fresh(*, decision_name="STAGE2", design_check=declared, configure=timing_config,
          extra_proposals=None):
    from ji1728_joint import STARTS, START_CPU, PROPOSAL_CPU
    from ji1728_oracle import diagnostics

    decision = read(OUT / f"{decision_name}.json")
    assert decision is not None
    remaining_before = remaining()
    if decision["status"] != "PASS" or remaining_before < 4800:
        reason = "Stage 2 did not pass" if decision["status"] != "PASS" else "fewer than 80 awake minutes remained"
        checkpoint("STAGE3", status="NOT_ADMITTED", reason=reason, remaining_at_admission=remaining_before)
        return

    checkpoint("STAGE3_START", status="RUNNING", free_bytes=free_disk(), design=design_check(),
               remaining_at_admission=remaining_before, cuts=CUTS_900, opened_seeds=SEEDS)
    configure()
    start_cpu = time.process_time()
    pairs, answers = {}, {}
    for tag, seeds in SEEDS.items():
        packet, truth = draw(tag, seeds)
        pairs[tag] = export(tag, packet, WORK)
        destination = WORK / f"{tag}.answer.json"
        write(destination, truth)
        answers[tag] = destination
    inputs = {tag: dict(packet=pin(paths[0]), root=pin(paths[1]), answer=pin(answers[tag]))
              for tag, paths in pairs.items()}
    checkpoint("STAGE3_INPUTS", status="GENERATED", inputs=inputs,
               generator_parent_cpu_s=time.process_time() - start_cpu)

    stage_deadline = end() - CLOSEOUT - 3000
    jobs = [(tag, "joint", pair, spec["index"], START_CPU)
            for spec in STARTS for tag, pair in pairs.items()]
    starts = batch(jobs, stage_deadline, "STAGE3_JOINT_PROGRESS")
    if extra_proposals is not None:
        extensions = extra_proposals(pairs, starts, stage_deadline)
        for tag, rows in extensions.items():
            starts[tag] += rows
    for index in V3_ORDER:
        jobs = []
        for tag, pair in pairs.items():
            used = sum(row["timing"]["cpu_seconds"] for row in starts[tag])
            # Preserve the frozen per-start cap where the common pool permits.
            # Leave one CPU second for each later start plus timer accounting.
            maximum = legacy_cap(used, index)
            if maximum > 0 and awake() < stage_deadline:
                jobs.append((tag, "proposal", pair, index, maximum))
        if not jobs:
            break
        done = batch(jobs, stage_deadline, f"STAGE3_PROGRESS_{index:02}")
        for tag, rows in done.items():
            starts[tag] += rows

    choices = {tag: choose(rows) for tag, rows in starts.items()}
    outcomes = {}
    for tag, pair in pairs.items():
        assert remaining() > CLOSEOUT
        charge = sum(row["timing"]["cpu_seconds"] for row in starts[tag])
        assert charge <= PROPOSAL_CPU
        selected = choices[tag]
        outcomes[tag] = dict(selection=selected, proposal_cpu_s=charge,
                             selected_audit=diagnostics(read(pair[0]), read(checked(selected["proposal"])),
                                                        read(answers[tag])),
                             reading=grade_read(tag, pair, selected, read(answers[tag])))
        checkpoint("STAGE3_READ_PROGRESS", status="RUNNING", outcomes=outcomes)
    count = sum(case["reading"]["status"] == "CERTIFIED" and case["reading"]["grade"]["correct"] >= 1007
                for case in outcomes.values())
    checkpoint("STAGE3", status="TWO_READS" if count == 2 else "NO_SHARED_900_RUNG",
               outcomes=outcomes, proposal_cpu_s=sum(c["proposal_cpu_s"] for c in outcomes.values()),
               reading_cpu_s=sum(c["reading"]["cpu_seconds"] for c in outcomes.values()))


def seal_inputs():
    from ji1728_run import git
    from nj1606_common import protected_positions, shuffle

    protocol = OUT / "SEALED_900_PROTOCOL.json"
    path = str(protocol.relative_to(OUT.parents[1]))
    revision = git("log", "-1", "--format=%H", "origin/main", "--", path)
    assert revision and git("show", f"{revision}:{path}") == protocol.read_text().strip()
    checkpoint("SEALED_900_START", status="RUNNING", protocol_commit=revision, free_bytes=free_disk())
    directory, vault = (WORK / "sealed900" / name for name in ("solver", "evaluator"))
    directory.mkdir(parents=True)
    vault.mkdir(mode=0o700)
    protected = protected_positions()
    inputs, commitments = {}, {}
    for tag in SEALED:
        assert remaining() > CLOSEOUT
        packet, key = draw(tag, (secrets.randbits(63), secrets.randbits(64)))
        paths = export(tag, packet, directory)
        inputs[tag] = dict(packet=pin(paths[0]), root=pin(paths[1]))
        destination = vault / f"{tag}.answer.json"
        write(destination, key)
        commitments[tag] = pin(destination)
        destination.chmod(0)
        if tag.endswith("0"):
            null_tag = tag[:2] + "-shuffle"
            null, evidence = shuffle(packet, CUTS_900, protected, secrets.randbits(64))
            assert sum(row["changed"] for row in evidence) > 0
            paths = export(null_tag, null, directory)
            inputs[null_tag] = dict(packet=pin(paths[0]), root=pin(paths[1]))
    assert all(stat.S_IMODE(checked_path.stat().st_mode) == 0
               for checked_path in (vault / f"{tag}.answer.json" for tag in SEALED))
    checkpoint("SEALED_900_INPUTS", status="SEALED_UNOPENED_FOR_SOLVING", protocol_commit=revision,
               inputs=inputs, evaluator_commitments=commitments,
               solver_runs=0, evaluator_answer_reopens=0)

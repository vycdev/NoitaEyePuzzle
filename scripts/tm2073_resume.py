"""Finish a pilot interrupted between case checkpoints using the same sealed inputs."""

from hashlib import sha256
from subprocess import run

from tm2073_run import (
    BOOK_NAMES, NATIVE, OUT, ROOT, WORK, begin, checkpoint, details, digest,
    draw, free_disk, grade_native, pin, read, run_batch, seed, verify, wire, write, check,
)


def regenerate(root):
    answers = {}
    for i in range(8):
        name = BOOK_NAMES[i % 4]
        tag = f"{name[2:]}-{i // 4 + 1}"
        answers[tag] = draw(root, tag, name, check)
    for j in (0, 2):
        name = BOOK_NAMES[j]
        tag = f"SEP16-{name[2:]}"
        answers[tag] = draw(root, tag, name, check, extra=0)
    commitments = read(OUT / "STAGE2_ANSWERS.json")["commitments"]
    assert {tag: digest(case) for tag, case in answers.items()} == commitments
    return answers


def prior_runs(tags):
    """Only reuse completed children whose output and log match their pins."""
    runs, seen = {}, []
    for path in (OUT / "STAGE2_INPUTS.json", *sorted(OUT.glob("STAGE2_RESUME*_INPUTS.json"))):
        stage = path.name.removesuffix("_INPUTS.json")
        plans = read(path)["cases"]
        seen.append(stage)
        for tag in tags:
            worker = OUT / f"{stage}_{tag}.json"
            if worker.exists():
                receipt = read(worker)
                assert receipt["exit"] == 0
                for asset in (plans[tag], receipt["output"], receipt["log"]):
                    verify(asset)
                assert tag not in runs, f"Duplicate completed pilot case {tag}"
                runs[tag] = receipt
    return runs, seen


def resume():
    if (OUT / "STAGE2.json").exists():
        raise FileExistsError("The pilot is already graded")
    setup = read(OUT / "STAGE2_BUILD.json")
    assert setup["status"] == "PASS"
    for spec in [setup["program"], *setup["sources"], *read(OUT / "STAGE0.json")["models"]]:
        verify(spec)
    root = "step2073/stage2/v1"
    answers = regenerate(root)
    tags = sorted(answers, key=lambda tag: (not tag.startswith("SEP16-"), tag))
    original = read(OUT / "STAGE2_INPUTS.json")["cases"]
    for tag, case in answers.items():
        incoming = verify(original[tag])
        regenerated = wire(case, seed(root, tag, "search"), 900, mode=1).encode()
        assert sha256(regenerated).hexdigest() == incoming["sha256"]
    completed, directories = prior_runs(tags)
    pending = [tag for tag in tags if tag not in completed]
    stage = f"STAGE2_RESUME{len(directories)}"
    begin(stage)
    partial = []
    for name in directories:
        for tag in pending:
            output = WORK / name / f"{tag}.out"
            log = output.with_suffix(".log")
            if output.is_file():
                free_disk()
                state = run(["lsof", "-t", str(output)], capture_output=True, timeout=10)
                if state.stdout or state.returncode != 1:
                    raise RuntimeError(f"Cannot rule out an active pilot writer for {output}")
                partial.append(dict(tag=tag, output=pin(output), log=pin(log), stage=name))
    checkpoint("STAGE2_INTERRUPTION", status="RESUMED", reused=sorted(completed),
               resumed=pending, incomplete_workers=partial,
               resume_policy="Repeat only interrupted or unlaunched cases. Original packets, seeds, "
                             "build, CPU cap and awake deadline are unchanged.",
               cpu_accounting="The interrupted children did not finish with CPU receipts. "
                              "Their unreported search time is excluded from scored-stage totals.")
    if pending:
        tasks = {tag: (answers[tag], seed(root, tag, "search")) for tag in pending}
        completed.update(run_batch(stage, NATIVE, tasks, 900, mode=1, allow_partial=True))
    checkpoint("STAGE2_SEAL", status="SEALED" if len(completed) == len(tags) else "PARTIAL",
               cases=completed, omitted=[tag for tag in tags if tag not in completed])
    directory = WORK / "evaluator/STAGE2"
    directory.mkdir(parents=True, exist_ok=True)
    rows = {}
    for tag, case in answers.items():
        answer_path = directory / f"{tag}.answer.json"
        write(answer_path, case)
        if tag in completed:
            receipt = completed[tag]
            rows[tag] = (details(case) | grade_native(case, ROOT / receipt["output"]["path"]) |
                         dict(run=receipt, answer=pin(answer_path)))
    plants = [row for tag, row in rows.items() if not tag.startswith("SEP16-")]
    controls = [row for tag, row in rows.items() if tag.startswith("SEP16-")]
    control_reads = sum(row["read"] and row["second_mover"] is None for row in controls)
    exact = sum(row["exact"] for row in plants)
    pass_gate = len(plants) == 8 and exact >= 5 and control_reads == 2
    status = "INCOMPLETE_AT_AWAKE_LIMIT" if len(rows) < len(tags) else "PASS" if pass_gate else "FAIL"
    checkpoint("STAGE2", status=status, rows=rows, exact=exact, reads=sum(row["read"] for row in plants),
               tested=len(plants), planned=8, budget_cpu_s=900, separator_controls=len(controls),
               separator_control_reads=control_reads, resumed=True,
               plant_cpu_s=round(sum(row["cpu_s"] for row in plants), 6),
               total_cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6))
    if not pass_gate:
        checkpoint("STAGE3", status="GATED", reason="Pilot requires five exact two-mover reads "
                   "and two single-mover reads with no second mover.")
        checkpoint("P17", status="GATED", tested=0, reads=0, exact=0, separator_controls=0,
                   separator_control_reads=0, nulls=0, nulls_keyless=0, rows={}, total_cpu_s=0)


if __name__ == "__main__":
    resume()

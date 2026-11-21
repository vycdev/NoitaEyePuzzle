"""Run and grade the frozen SEEDVARY29 portfolio on opened synthetic puzzles."""
from pathlib import Path

from sc1409_replay_io import pin, read, verify, write
import sd1540_grade as grading
import sd1540_run as sealing
from sv1541_support import EN391, EN400, OUT, P1, P3, P4, SHUFFLE, SOURCE, VARIANTS, WORK
from sv1541_support import awake, begin, checkpoint, configure, plan_reached_remote, run, worker


MINIMUM = 1007
PILOT_CAP = 300
SEARCH_CAP = 700


def duration(variants, cap):
    return ((len(variants) + 1) // 2) * (cap + 20) + 30


def label_file(label):
    return label.upper().replace("-", "_")


def portfolio(label, variants, cap, mode, deadline, stage):
    if awake() + duration(variants, cap) > deadline:
        raise TimeoutError(f"{label}: unable to reserve {len(variants)} variants at {cap}s")
    case = read(OUT / "INPUTS.json")["cases"][label]
    for field in ("packet", "root"):
        verify(case[field])
    name = label_file(label)
    existing = OUT / f"{name}_SEAL.json"
    if existing.exists():
        receipt = read(existing)
        verify(receipt["seal"])
        assert [row["seed"] for row in receipt["arms"]] == list(variants)
        return receipt["certificates"]
    checkpoint(f"{name}_START", status="RUNNING", variants=variants, cap_seconds=cap, mode=mode)
    seals = []
    seal_path = WORK / "outputs" / f"{label}.sealed.json"
    for offset in range(0, len(variants), 2):
        pair = variants[offset:offset + 2]
        jobs = [worker(f"{label}-v{variant}", cap, "search", mode, variant, case, 0)
                for variant in pair]
        pending, timing = [], {}
        for job in jobs:
            base = WORK / "outputs" / job[0]
            saved = base.with_suffix(".timing.json")
            if saved.exists():
                timing[job[0]] = read(saved)
                assert timing[job[0]]["reaped"] and timing[job[0]]["cap_seconds"] == cap
            else:
                assert not base.with_suffix(".launch.json").exists(), base
                pending.append(job)
        if pending:
            timing.update(run(pending, deadline, stage))
        for variant, job in zip(pair, jobs, strict=True):
            row = sealing.collect(label, job[0], variant, timing[job[0]])
            phase_path = WORK / "outputs" / f"{job[0]}.phases.json"
            if phase_path.exists():
                row["phase_audit"] = read(phase_path)
                row["phase_receipt"] = pin(phase_path)
            trace_path = WORK / "outputs" / f"{job[0]}.trace.json"
            if trace_path.exists():
                row["trace"] = pin(trace_path)
            seals.append(row)
            print(label, variant, row["status"], row["certificates"],
                  row["first_certificate_seconds"], row["conflicts"], flush=True)
        write(seal_path, seals)
        checkpoint(f"{name}_PROGRESS", status="PAIR_REAPED", variants_completed=len(seals),
                   first_certificate_seconds=[row["first_certificate_seconds"] for row in seals])
    certified = sum(row["certificates"] for row in seals)
    checkpoint(f"{name}_SEAL", status="SEALED", certificates=certified, seal=pin(seal_path),
               arms=[{key: value for key, value in row.items() if key not in ("valid", "excluded")}
                     for row in seals])
    return certified


def select_and_grade(label):
    name = label_file(label)
    existing = OUT / f"{name}_GRADE.json"
    if existing.exists():
        return read(existing)
    sources = read(SOURCE / "manifest.json")
    spec = sources[label]
    seal = read(OUT / f"{name}_SEAL.json")["seal"]
    case, arms, union, rows, decisions = grading.choose(label, spec, seal)
    checkpoint(f"{name}_DECISIONS", status="SEALED_BEFORE_GRADING", decisions=decisions)
    grade = grading.grade_root(spec, case, arms, union, rows, decisions)
    if label == SHUFFLE:
        grade["shuffle_silent"] = bool(
            grade["shuffle_silent"] and grade["readable_floor_hits"] == 0)
    return checkpoint(f"{name}_GRADE", status="GRADED", **grade)


def passed_arm(row):
    pick = row["C1"]["pick"]
    return row["evaluable"] and pick is not None and pick["correct"] >= MINIMUM


def campaign():
    plan = plan_reached_remote()
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    mode = stage0["chosen"]
    assert f"**Chosen method: {mode}**" in Path(plan["path"]).read_text()
    assert VARIANTS == (15411, 15412, 15413, 15414, 15415, 15416)
    checkpoint("PLAN_PUSHED", status="VERIFIED_ON_ORIGIN_MAIN", plan=plan)
    write(WORK / "manifest.json", read(OUT / "INPUTS.json")["cases"])

    deadline = begin("STAGE1")
    grades = {}
    portfolio(P1, VARIANTS[:2], PILOT_CAP, mode, deadline, "STAGE1")
    pilot = grades[P1] = select_and_grade(P1)
    pilot_ok = any(passed_arm(row) for row in pilot["arms"])
    checkpoint("PILOT", status="PASS" if pilot_ok else "NO_LOSS_GATE_FAILED",
               passed=pilot_ok, grade=pin(OUT / f"{label_file(P1)}_GRADE.json"))

    if pilot_ok:
        discovered = portfolio(EN400, VARIANTS, SEARCH_CAP, mode, deadline, "STAGE1")
        power = discovered > 0
        grades[EN400] = select_and_grade(EN400)
        if not power:
            portfolio(EN391, VARIANTS[:2], SEARCH_CAP, mode, deadline, "STAGE1")
            grades[EN391] = select_and_grade(EN391)
        complete = all(grade["evaluable"] for grade in grades.values())
        status = "POWER_GATE_PASS" if power else (
            "POWER_GATE_FAILED" if complete else "POWER_GATE_INCOMPLETE")
    else:
        power = False
        status = "NO_LOSS_GATE_FAILED" if pilot["evaluable"] else "PILOT_INCOMPLETE"
    checkpoint("STAGE1", status=status, pilot_pass=pilot_ok, power_pass=power, roots=list(grades))

    deadline = begin("STAGE2")
    skipped = {}
    roots = []
    if power:
        schedule = [(EN391, VARIANTS), (P3, VARIANTS), (P4, VARIANTS), (SHUFFLE, VARIANTS[:2])]
        available = deadline - awake()
        required = sum(duration(variants, SEARCH_CAP) for _, variants in schedule)
        if required > available:
            schedule.pop(2)
            required -= duration(VARIANTS, SEARCH_CAP)
            skipped[P4] = "Full Stage 2 schedule exceeds the remaining measured awake time."
        if required > available:
            schedule[-1] = (SHUFFLE, VARIANTS[:1])
            skipped[SHUFFLE] = "The second shuffle variant was dropped to preserve the first."
        checkpoint("STAGE2_SCHEDULE", status="FROZEN_CAPS", schedule=schedule, skipped=skipped)
        for label, variants in schedule:
            if awake() + duration(variants, SEARCH_CAP) > deadline:
                skipped[label] = "No time remained for this portfolio at its full per-child cap."
                continue
            portfolio(label, variants, SEARCH_CAP, mode, deadline, "STAGE2")
            grades[label] = select_and_grade(label)
            roots.append(label)
    checkpoint("STAGE2", status=("TIME_LIMIT" if skipped else "DONE") if power else "NOT_TRIGGERED",
               roots=roots, skipped=skipped)
    wrong = sum(grade["wrong_picks"] for grade in grades.values())
    silent = grades.get(SHUFFLE, {}).get("shuffle_silent")
    english = sum(grades.get(label, {}).get("reads_before_joint_controls", False)
                  for label in (EN400, EN391))
    finnish = sum(grades.get(label, {}).get("reads_before_joint_controls", False)
                  for label in (P3, P4))
    checkpoint("VERDICT", status="COMPLETE", pilot_pass=pilot_ok, power_pass=power,
               root_grades={label: pin(OUT / f"{label_file(label)}_GRADE.json") for label in grades},
               english_C1_reads=english, finnish_C1_rescues=finnish,
               finnish_panel_reads=2 + finnish if silent and not wrong else None,
               shuffle_silent=silent, wrong_picks=wrong,
               success=bool(power and english == 2 and finnish and silent and not wrong))


if __name__ == "__main__":
    configure()
    sealing.WORK = WORK
    grading.WORK = WORK
    campaign()

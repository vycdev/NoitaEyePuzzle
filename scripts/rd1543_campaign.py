"""Seal and grade the frozen RANDDEC29 synthetic puzzle portfolios."""
from sc1409_replay_io import pin, read, verify, write
import sd1540_grade as grading
import sd1540_run as sealing
from rd1543_support import EN391, EN400, P1, P3, P4, SHUFFLE, VARIANTS
from rd1543_support import begin, load_sources, plan_reached_remote, worker
from rd1543_watch import OUT, WORK, awake, checkpoint, configure, supervise


PILOT_CAP = 300
CAP = 700


def duration(seeds, cap=CAP):
    return ((len(seeds) + 1) // 2) * (cap + 10) + 45


def stem(label):
    return label.upper().replace("-", "_")


def portfolio(label, seeds, cap, stage, deadline):
    case = read(OUT / "INPUTS.json")["cases"][label]
    for key in ("packet", "root"):
        verify(case[key])
    name = stem(label)
    seal_receipt = OUT / f"{name}_SEAL.json"
    if seal_receipt.exists():
        saved = read(seal_receipt)
        verify(saved["seal"])
        assert [row["seed"] for row in saved["arms"]] == list(seeds)
        return saved
    if awake() + duration(seeds, cap) > deadline:
        raise TimeoutError(f"{label}: unable to reserve full portfolio")
    checkpoint(f"{name}_START", status="RUNNING", seeds=seeds, cap_seconds=cap)
    arms = []
    seal_path = WORK / "outputs" / f"{label}.sealed.json"
    for offset in range(0, len(seeds), 2):
        pair = seeds[offset:offset + 2]
        jobs = [worker(f"{label}-v{seed}", cap, "search", "D1", seed, case, 0)
                for seed in pair]
        completed = {}
        pending = []
        for job in jobs:
            dest = WORK / "outputs" / job[0]
            saved = dest.with_suffix(".timing.json")
            if saved.exists():
                completed[job[0]] = read(saved)
                assert completed[job[0]]["cap_seconds"] == cap and completed[job[0]]["reaped"]
            else:
                assert not dest.with_suffix(".launch.json").exists(), dest
                pending.append(job)
        if pending:
            completed.update(supervise(pending, deadline, stage))
        for seed, job in zip(pair, jobs, strict=True):
            timing = completed[job[0]]
            assert timing["reaped"] and timing["max_threads"] <= 1
            row = sealing.collect(label, job[0], seed, timing)
            base = WORK / "outputs" / job[0]
            for field, suffix in (("phase_receipt", ".phases.json"), ("trace", ".trace.json")):
                path = base.with_suffix(suffix)
                if path.exists():
                    row[field] = pin(path)
            arms.append(row)
            print(label, seed, row["status"], row["certificates"],
                  row["first_certificate_seconds"], row["conflicts"], flush=True)
        write(seal_path, arms)
        checkpoint(f"{name}_PROGRESS", status="PAIR_REAPED", finished=len(arms),
                   first_certificate_seconds=[row["first_certificate_seconds"] for row in arms])
    return checkpoint(f"{name}_SEAL", status="SEALED", seal=pin(seal_path),
                      certificates=sum(row["certificates"] for row in arms),
                      arms=[{k: v for k, v in row.items() if k not in ("valid", "excluded")}
                            for row in arms])


def choose_and_grade(label, specs, receipt):
    name = stem(label)
    target = OUT / f"{name}_GRADE.json"
    if target.exists():
        return read(target)
    spec = specs[label]
    case, per_seed, union, rows, decisions = grading.choose(label, spec, receipt["seal"])
    checkpoint(f"{name}_DECISIONS", status="SEALED_BEFORE_GRADING", decisions=decisions)
    grade = grading.grade_root(spec, case, per_seed, union, rows, decisions)
    if label == SHUFFLE:
        grade["shuffle_silent"] = bool(grade["shuffle_silent"] and grade["readable_floor_hits"] == 0)
    return checkpoint(f"{name}_GRADE", status="GRADED", **grade)


def main_schedule(deadline):
    schedule = [(EN391, VARIANTS), (P3, VARIANTS), (SHUFFLE, VARIANTS[:2]), (P4, VARIANTS)]
    skipped = {}
    for label in (P4, P3, SHUFFLE):
        if awake() + sum(duration(seeds) for _, seeds in schedule) <= deadline:
            break
        schedule = [(name, seeds) for name, seeds in schedule if name != label]
        skipped[label] = "Insufficient remaining awake time for the full frozen schedule."
    checkpoint("STAGE3_SCHEDULE", status="FROZEN_CAPS", schedule=schedule, skipped=skipped)
    return schedule, skipped


def campaign():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    diversifier = read(OUT / "DIVERSIFIER.json")
    assert diversifier["chosen"] == "D1" and diversifier["all_probe_calls_fired"]
    assert sorted(map(int, diversifier["toys"])) == list(VARIANTS)
    plan = plan_reached_remote()
    for row in read(OUT / "SOURCE.json")["grading_and_sealing"]:
        verify(row)
    checkpoint("PLAN_PUSHED", status="VERIFIED_ON_ORIGIN_MAIN", plan=plan)
    specs = load_sources()
    # The sealing manifest has packet identities and no planted keys.
    write(WORK / "manifest.json", read(OUT / "INPUTS.json")["cases"])
    grades = {}

    def run(label, seeds, cap, stage, deadline):
        receipt = portfolio(label, seeds, cap, stage, deadline)
        grades[label] = choose_and_grade(label, specs, receipt)
        return receipt["certificates"]

    deadline = begin("STAGE1")
    count = run(P1, VARIANTS[:2], PILOT_CAP, "STAGE1", deadline)
    pilot = bool(count and grades[P1]["reads_before_joint_controls"])
    checkpoint("STAGE1", status=("PASS" if pilot else "NO_LOSS_FAILED" if grades[P1]["evaluable"]
                                 else "INCOMPLETE"), certificates=count, pilot_pass=pilot)

    power = False
    if pilot:
        deadline = begin("STAGE2")
        count = run(EN400, VARIANTS, CAP, "STAGE2", deadline)
        power = count > 0
        if not power:
            run(EN391, VARIANTS[:2], CAP, "STAGE2", deadline)
        checkpoint("STAGE2", status="PASS" if power else "POWER_GATE_FAILED",
                   certificates=count, power_pass=power)
    else:
        checkpoint("STAGE2", status="HELD_BY_NO_LOSS")

    if power:
        deadline = begin("STAGE3")
        schedule, skipped = main_schedule(deadline)
        roots = []
        for label, seeds in schedule:
            if label in skipped:
                continue
            needed = duration(seeds)
            if label == P3:
                needed += duration(VARIANTS[:2])
            if awake() + needed > deadline:
                skipped[label] = "The full cap and any required shuffle no longer fit."
                if label == P3:
                    skipped.setdefault(P4, "Dropped before P3 under the frozen time rule.")
                continue
            run(label, seeds, CAP, "STAGE3", deadline)
            roots.append(label)
        checkpoint("STAGE3", status="TIME_LIMIT" if skipped else "DONE", roots=roots, skipped=skipped)
    else:
        checkpoint("STAGE3", status="HELD_BY_POWER_GATE" if pilot else "HELD_BY_NO_LOSS")

    wrong = sum(grade["wrong_picks"] for grade in grades.values())
    silent = grades.get(SHUFFLE, {}).get("shuffle_silent")
    english = sum(grades.get(label, {}).get("reads_before_joint_controls", False)
                  for label in (EN400, EN391))
    finnish = sum(grades.get(label, {}).get("reads_before_joint_controls", False)
                  for label in (P3, P4))
    checkpoint("VERDICT", status="COMPLETE", pilot_pass=pilot, power_pass=power,
               root_grades={label: pin(OUT / f"{stem(label)}_GRADE.json") for label in grades},
               english_C1_reads=english, finnish_C1_rescues=finnish,
               shuffle_silent=silent, wrong_picks=wrong,
               success=bool(power and english == 2 and finnish and silent and not wrong))


if __name__ == "__main__":
    configure()
    sealing.WORK = WORK
    grading.WORK = WORK
    campaign()

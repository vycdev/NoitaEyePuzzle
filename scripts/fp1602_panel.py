"""Run each frozen W4 remedy and the unchanged step 1593 completion and grader."""
import shutil
import subprocess

import cs1590_run as chooser
import sf1593_run as steering
from cf1583_pins import cuts_of, matched
from cf1583_worker import prefix_packet
from cs1590_run import Trial
from fm1577_common import ROOT, awake, read, replay, write
from fm1577_plants import shuffled
from fp1602_runtime import CLOSEOUT, OUT, WORK, available, checkpoint, pin, timed
from sf1593_screen import BATCH_SECONDS

CAP = 900
MARGIN = 45
REMEDIES = ("ports-linked", "ports-prefix", "ports-full")
PILOT = "1577-fi-960"
PANEL = ("1577-fi-899", "dev-fi-899", "1577-en-899", "dev-en-899")
NOVEL = {"1577-fi-960", "1577-fi-899", "dev-en-899"}
GUIDES = tuple(WORK / "pins" / f"dev-en-899-{suffix}.json" for suffix in ("pool", "pool-plain"))
UNION = WORK / "pins/dev-en-899-step1590-pool.json"
FACTS = WORK / "pins/dev-en-forced-values.json"


def packet_path(tag):
    return WORK / "inputs" / f"{tag}.json"


def prepare_alias(remedy, tag, packet=None):
    alias = f"{remedy}-{tag}"
    if packet is None:
        shutil.copyfile(packet_path(tag), packet_path(alias))
    else:
        write(packet_path(alias), packet)
    return alias


def phase_a(remedy, tag, alias):
    packet = read(packet_path(alias))
    prefix = prefix_packet(packet)
    if remedy != "ports-full":
        path = WORK / "inputs" / f"{alias}-truncated.json"
        write(path, prefix)
    else:
        path = packet_path(alias)
    run, raw = timed(f"A-{alias}", CAP, lambda output, end: (
        "fp1602_remedy.py", remedy, path, output, end, WORK / "cache/learned.dylib"), alloc=True)
    finished = run["status"] == "SAT"
    key_path, complete = None, None
    if finished:
        key = raw["prefix_certificate"]
        assert replay(prefix, key, "W4") == 9
        key_path = OUT / f"KEY_{alias}.json"
        write(key_path, dict(certificate=key))
        if remedy == "ports-full":
            full = raw["certificate"]
            assert replay(packet, full, "W4") == 9
            complete = OUT / f"CERT_A-{alias}.json"
            write(complete, dict(certificate=full))
    measures = {name: raw.get(name) for name in
                ("initial_cnf", "build_seconds", "initial_families", "samples", "topology")}
    return checkpoint(f"A_{alias}", status=run["status"], remedy=remedy, tag=tag, alias=alias,
                      run=run, measures=measures, packet=pin(path),
                      key=pin(key_path) if key_path else None,
                      full_witness=pin(complete) if complete else None)


def bind_grader(plant):
    def answer(tag):
        language = plant[-2:]
        assert (OUT / f"SEAL_{tag}-steer-{language}.json").is_file()
        return WORK / "answers" / f"{plant}.json"

    chooser.WORK = WORK
    chooser.OUT = OUT
    chooser.checkpoint = checkpoint
    chooser.open_answer = answer
    steering.checkpoint = checkpoint
    steering.input_path = packet_path


def phase_b(tag, alias, a):
    plant = tag.replace("-shuffle", "").rsplit("-", 1)[0]
    language = plant[-2:]
    is_pilot = tag == "dev-en-899"
    prior = ROOT / a["key"]["path"] if a["key"] else None
    trial = Trial(alias, language, CAP, prior, FACTS if is_pilot else None, GUIDES if is_pilot else ())
    output = WORK / "outputs" / f"{trial.label}.json"
    started = awake()
    end = started + CAP
    raw, runs = {}, []
    while awake() < end-.7:
        batch_end = awake()+BATCH_SECONDS
        common = (packet_path(alias), output, prior or "-", WORK / "assets" / f"S_{language}.bin",
                  trial.facts or "-", started, end, *trial.guides)
        run, raw = timed(f"B-{alias}-{len(runs)+1:02d}", BATCH_SECONDS+6,
                         lambda _output, _deadline: ("sf1593_worker.py", batch_end, *common),
                         output=output, trial_end=end)
        runs.append(run)
        status = run["status"]
        if status in ("MEMORY_CAP", "ROUND_CAP", "OPTIMAL", "UNSAT",
                      "TIME_LIMIT_NO_LAUNCH", "MEMORY_NO_LAUNCH", "DISK_NO_LAUNCH"):
            break
        if awake() >= end-.7:
            break
        if status == "TIME_CAP":
            assert raw.get("state"), "batch watchdog without a checkpoint"
        else:
            assert status == "BATCH", status
    search = checkpoint(f"SEARCH_{trial.label}", status=runs[-1]["status"], phase="B",
                        cap_seconds=CAP, elapsed_awake_seconds=awake()-started,
                        cpu_seconds=sum(row.get("cpu_seconds", 0) for row in runs),
                        peak_rss_bytes=max(row.get("peak_rss_bytes", 0) for row in runs),
                        legal_texts_found=raw.get("legal_texts_found", 0),
                        lower=raw.get("lower"), upper=raw.get("upper"), frontier=raw.get("frontier"),
                        n_children=sum("reaped" in row for row in runs),
                        output=pin(output) if output.exists() else None)
    bind_grader(plant)
    seal = steering.seal(trial, search, (*GUIDES, UNION) if is_pilot else ())
    grade = steering.grade(trial, seal, raw)
    if seal["pick"] is not None:
        key = read(ROOT / seal["pick"]["path"])
        assert replay(read(packet_path(alias)), key, "W4") == 9
        write(OUT / f"CERT_B-{alias}.json", dict(certificate=key))
    summary = {field: grade.get(field) for field in
               ("status", "qualifies", "best_steered_correct", "best_c1_pool_correct")}
    summary["pick_correct"] = grade["pick"]["correct"] if grade.get("pick") else None
    summary["receipt"] = pin(OUT / f"GRADE_{trial.label}.json")
    return dict(search=search, grade=summary, sealed=seal["count"], readable=seal["readable"])


def matched_shuffle(remedy, tag):
    plant, rung = tag.rsplit("-", 1)
    shuffled_tag = f"{plant}-shuffle-{rung}"
    original = read(packet_path(tag))
    cuts = cuts_of(original["crib"])
    seed = 1602000+int(rung)
    control = original | {"ciphertext": shuffled(original["ciphertext"], cuts, seed)}
    matched(original, control, cuts)
    alias = prepare_alias(remedy, shuffled_tag, control)
    a = phase_a(remedy, shuffled_tag, alias)
    b = phase_b(shuffled_tag, alias, a)
    found = bool(a["full_witness"] or b["sealed"] or b["search"]["legal_texts_found"])
    blocked = {"TIME_LIMIT_NO_LAUNCH", "MEMORY_NO_LAUNCH", "DISK_NO_LAUNCH", "MEMORY_CAP"}
    complete = a["status"] not in blocked and b["search"]["status"] not in blocked
    return checkpoint(f"SHUFFLE_{remedy}-{tag}", status="ALARM" if found else
                      "ZERO_LEGAL_TEXTS" if complete else "INCOMPLETE",
                      tag=shuffled_tag, seed=seed, phase_a=a, phase_b=b)


def gain_over_baseline(a, baseline):
    """At the shared 540 s checkpoint, compare rate and learned size."""
    def sample(samples):
        return next((row for row in samples or () if row["target"] == 540), None)

    left = sample(a["measures"]["samples"])
    right = sample(baseline["measurements"]["samples"])
    if left is None or right is None or not left["learned_mean_size"] or not right["learned_mean_size"]:
        return False
    if left["sat"]["conflicts"] < right["sat"]["conflicts"] or not right["sat"]["conflicts"]:
        return False
    left_cost = left["sat"]["propagations"]/left["sat"]["conflicts"]
    right_cost = right["sat"]["propagations"]/right["sat"]["conflicts"]
    return left["learned_mean_size"] <= .75*right["learned_mean_size"] or left_cost <= .75*right_cost


def grade_phase_a(tag, a):
    if a["full_witness"] is None:
        return None
    plant = tag.rsplit("-", 1)[0]
    packet = read(packet_path(tag))
    truth = read(WORK / "answers" / f"{plant}.json")
    key = read(ROOT / a["full_witness"]["path"])["certificate"]
    assert replay(packet, truth, "W4") == replay(packet, key, "W4") == 9
    return dict(correct=sum(x == y for left, right in zip(key["plaintext"], truth["plaintext"], strict=True)
                            for x, y in zip(left, right, strict=True)), total=1027, exact_messages=9)


def stage3():
    frozen = read(OUT / "STAGE2.json")
    assert frozen["status"] == "FROZEN"
    for path in (frozen["plan"], frozen["toy_receipt"], frozen["native"], frozen["telemetry"],
                 *frozen["code"], *frozen["extra_pins"]):
        assert pin(ROOT / path["path"]) == path
    relative = str((OUT / "PLAN.md").relative_to(ROOT))
    assert subprocess.check_output(["git", "show", f"HEAD:{relative}"]) == (OUT / "PLAN.md").read_bytes()
    checkpoint("STAGE3_START", status="RUNNING")
    baseline = next(row for row in read(OUT / "STAGE1.json")["rows"] if row["tag"] == PILOT)
    pilots, cases, skipped, candidates = [], [], [], []
    alarm = False

    def save(name, status):
        return checkpoint(name, status=status, pilots=pilots, cases=cases, skipped=skipped)

    for remedy in REMEDIES:
        alias = prepare_alias(remedy, PILOT)
        a = phase_a(remedy, PILOT, alias)
        gained = gain_over_baseline(a, baseline)
        eligible = bool(a["key"] or gained)
        pilots.append(dict(remedy=remedy, phase_a=a, clear_gain=gained, survives=eligible))
        if a["status"] == "UNSAT":
            alarm = True
            break
        if eligible:
            candidates.append((remedy, a))
        save("STAGE3_PROGRESS", "RUNNING")

    if alarm:
        return save("STAGE3", "UNSOUND")
    candidates.sort(key=lambda trial: (not trial[1]["key"], trial[1]["run"]["elapsed_awake_seconds"]))

    # Finish every higher-priority rung before allocating time to lower-priority
    # checks. English runs are optional when the hard clock is tight.
    for tag in (PILOT, *PANEL):
        for remedy, pilot_a in candidates:
            novel = tag in NOVEL
            reserve = (CAP if tag == PILOT else 2*CAP) + (2*CAP if novel else 0)
            if tag == PILOT and not pilot_a["key"]:
                continue
            if available() < CLOSEOUT + MARGIN + reserve:
                skipped.append(dict(remedy=remedy, tag=tag, reason="insufficient time to reserve full phases and matched control"))
                continue
            alias = f"{remedy}-{tag}"
            a = pilot_a if tag == PILOT else phase_a(remedy, tag, prepare_alias(remedy, tag))
            if a["status"] == "UNSAT":
                cases.append(dict(remedy=remedy, tag=tag, phase_a=a, phase_b=None))
                return save("STAGE3", "UNSOUND")
            b = phase_b(tag, alias, a) if a["key"] else None
            full_grade = grade_phase_a(tag, a)
            control_needed = novel and (full_grade or (b and (b["grade"]["qualifies"] or b["readable"])))
            null = matched_shuffle(remedy, tag) if control_needed else None
            cases.append(dict(remedy=remedy, tag=tag, phase_a=a, phase_b=b,
                              phase_a_full_grade=full_grade, shuffle=null))
            if null and null["status"] == "ALARM":
                return save("STAGE3", "UNSOUND")
            save("STAGE3_PROGRESS", "RUNNING")
    return save("STAGE3", "COMPLETE")


if __name__ == "__main__":
    stage3()

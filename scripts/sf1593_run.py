"""Run and seal the frozen open W4 practice panel."""
import signal
import shutil
import subprocess
import sys
from dataclasses import replace
from importlib.metadata import version
from pathlib import Path

import cs1590_run as previous
from cf1583_pins import DEV_SOURCE, DEV_TAGS, cuts_of, mask, matched, pin
from cf1583_worker import prefix_packet
from cs1590_run import Trial
from fm1577_common import LENGTHS, ROOT, awake, read, replay, write
from fm1577_plants import shuffled
from sf1593_pins import (CLOSEOUT, FACTS, FIRST, GUIDES, OUT, PLANTS, PREVIOUS, WORK,
                         OLD, checkpoint, deadline, input_path, key_path, verify)
from sf1593_runtime import timed
from sf1593_screen import restart_batches, steer_command

NULL_SEED_960 = 1593960
ARCHIVED_UNION = WORK / "pins/dev-en-899-step1590-pool.json"
PILOT_CAP = 2700
RUN_MARGIN = 45


def available():
    return deadline()-CLOSEOUT-awake()


def answer_for(plant):
    if plant in DEV_TAGS:
        needed = f"{DEV_TAGS[plant]}.answer.json"
        spec = next(record["source"] for record in read(FIRST / "STAGE0.json")["copied"]
                    if Path(record["source"]["path"]).name == needed)
        if plant == "dev-en":
            path = WORK / "archive1590/pins/dev-en.answer.json"
            if not path.exists():
                original = OLD / "pins/dev-en.answer.json"
                verify(original, spec)
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(original, path)
        else:
            path = DEV_SOURCE / needed
    else:
        assert plant in ("1577-en", "1577-fi")
        lang = plant[-2:]
        path = ROOT / "generated/fm1577/answers" / f"W4-{lang}.json"
        pins = read(ROOT / "results/freemove29_1577_20261122/STAGE0.json")["pins"]
        spec = next(record["local"] for record in pins if record["local"]["path"] == str(path.relative_to(ROOT)))
    verify(path, spec)
    return path


def open_answer(tag):
    plant = tag.rsplit("-", 1)[0]
    assert any((OUT / f"SEAL_{tag}-steer-{lang}.json").exists() for lang in ("en", "fi"))
    return answer_for(plant)


def bind_pinned_chooser():
    previous.WORK = WORK
    previous.OUT = OUT
    previous.checkpoint = checkpoint
    previous.open_answer = open_answer


def phase_a(tag, cap):
    # The prefix formula has a single SAT query and uses the process setting.
    path = WORK / "inputs" / f"{tag}-prefix.json"
    packet = prefix_packet(read(input_path(tag)))
    if path.exists():
        assert read(path) == packet
    else:
        write(path, packet)
    run, raw = timed(f"{tag}-prefix", "prefix", awake()+cap, lambda output, _, end: (
        "cf1583_worker.py", "prefix", path, output, end, "-"), alloc=True)
    key = raw.get("certificate") if run["status"] == "SAT" else None
    if key is None:
        return run["status"], None
    assert replay(packet, key, "W4") == 9
    target = key_path(tag)
    if target.exists():
        target = key_path(f"{tag}-rerun")
    write(target, {"certificate": key})
    checkpoint(f"KEY_{tag}", status="REPLAYED", messages=9, key=pin(target), packet=pin(path))
    return run["status"], target


def steer(trial, remedy):
    began = awake()
    end = began+trial.budget
    if remedy == "R-alloc":
        run, raw = timed(trial.label, "steer", end,
                         steer_command(trial.tag, trial.language, trial.prior, trial.facts, trial.guides),
                         alloc=True, zero=began)
        runs = [run]
    else:
        assert remedy == "R-restart"
        runs, raw = restart_batches(trial.label, "steer", trial.tag, trial.language, trial.prior,
                                    trial.facts, trial.guides, end, began)
    coupling = raw.get("coupling")
    coupling_pin = None
    if coupling is not None:
        path = WORK / "outputs" / f"{trial.label}-coupling.json"
        write(path, coupling)
        coupling_pin = pin(path)
    row = checkpoint(f"SEARCH_{trial.label}", status=runs[-1]["status"], remedy=remedy,
                     phase="steer", cap_seconds=trial.budget,
                     elapsed_awake_seconds=awake()-began, peak_rss_bytes=max(r["peak_rss_bytes"] for r in runs),
                     cpu_seconds=sum(r["cpu_seconds"] for r in runs),
                     lower=raw.get("lower"), upper=raw.get("upper"), gap=raw.get("gap"),
                     frontier=raw.get("frontier"), stats=raw.get("stat"),
                     legal_texts_found=raw.get("legal_texts_found", 0), coupling=coupling_pin,
                     output=runs[-1]["output"], child_count=len(runs))
    return row, raw


def seal(trial, search, include=()):
    # The step 1590 writer binds run, scores and the exact original C1 pick.
    # Use the aggregate receipt name even when the search used several children.
    path = OUT / f"RUN_{trial.label}.json"
    if not path.exists():
        write(path, search | {"aggregate": True})
    return previous.choose(trial, search, include=include)


def grade(trial, sealed, raw):
    for field in ("run", "packet", "pool", "pick"):
        if sealed[field] is not None:
            verify(ROOT / sealed[field]["path"], sealed[field])
    if "-shuffle-" in trial.tag:
        data = read(input_path(trial.tag))
        witnesses = raw.get("certificates", ())
        for record in witnesses:
            assert replay(data, record["certificate"], "W4") == 9
        if witnesses:
            return checkpoint(f"GRADE_{trial.label}", status="SOUNDNESS_ALARM", qualifies=False,
                              count=sealed["count"], witnesses=len(witnesses), readable=sealed["readable"])
    return previous.grade(trial, sealed)


def pilot(remedy):
    began = awake()
    checkpoint("STAGE2_START", status="RUNNING", cap_seconds=PILOT_CAP)
    assert available() > 2400+RUN_MARGIN
    primary = Trial("dev-en-899", "en", 1800, key_path("dev-en-899"), FACTS, GUIDES)
    null = Trial("dev-fi-shuffle-899", "fi", 600, key_path("dev-fi-shuffle-899"))
    primary_search, primary_raw = steer(primary, remedy)
    primary_seal = seal(primary, primary_search, (*GUIDES, ARCHIVED_UNION))
    null_search, null_raw = steer(null, remedy)
    null_seal = seal(null, null_search)
    assert awake()-began < PILOT_CAP
    null_grade = grade(null, null_seal, null_raw)
    primary_grade = None
    if null_grade["status"] == "SOUNDNESS_ALARM":
        status = "SOUNDNESS_ALARM"
    else:
        primary_grade = grade(primary, primary_seal, primary_raw)
        wrong = primary_grade["highest_wrong"]
        if primary_grade["qualifies"]:
            status = "READS-899"
        elif wrong and wrong["steering_score"] >= primary_grade["planted_score"]:
            status = "STEER-OUTSCORED"
        else:
            status = "STEER-SHORT"
    return checkpoint("STAGE2", status=status, tag=primary.tag, null_tag=null.tag,
                      search=primary_search | {"output": None}, null_search=null_search | {"output": None},
                      grade=pin(OUT / f"GRADE_{primary.label}.json") if primary_grade else None,
                      null_grade=pin(OUT / f"GRADE_{null.label}.json"),
                      qualifies=bool(primary_grade and primary_grade["qualifies"]))


def additional_crib(plant):
    path = input_path(f"{plant}-899")
    packet = read(path)
    base = cuts_of(packet["crib"])
    cuts = [cut+(length-cut)//2 for cut, length in zip(base, LENGTHS, strict=True)]
    historical = read(PREVIOUS / "MASK_960.json")
    assert cuts == historical["cuts"] and sum(cuts) == 960
    # Extract only the newly supplied letters into the solver packet.
    # The worker sees this packet through its input allowlist.
    source = answer_for(plant)
    crib = mask(read(source)["plaintext"], cuts)
    assert mask(crib, base) == packet["crib"]
    target = input_path(f"{plant}-960")
    prepared = packet | {"crib": crib}
    if target.exists():
        assert prepared == read(target)
    else:
        write(target, prepared)
    checkpoint(f"MASK_{plant}-960", status="PINNED", source=pin(source), packet=pin(target),
               parent=pin(path), cuts=cuts, reveal_by_message=[y-x for x,y in zip(base,cuts,strict=True)])
    return target


def run_plant(tag, remedy, *, prefix_cap=900, retained=False):
    budget = 900
    prefix = key_path(tag)
    if retained and prefix.exists():
        assert replay(prefix_packet(read(input_path(tag))), read(prefix)["certificate"], "W4") == 9
        a_status = "RETAINED"
    else:
        a_status, prefix = phase_a(tag, prefix_cap)
    language = "fi" if "-fi-" in tag else "en"
    facts = FACTS if tag.startswith("dev-en-") and "-shuffle-" not in tag else None
    trial = Trial(tag, language, budget, prefix, facts)
    search, raw = steer(trial, remedy)
    sealed = seal(trial, search)
    graded = grade(trial, sealed, raw)
    return checkpoint(f"CASE_{tag}", status=graded["status"], tag=tag,
                      qualifies=graded["qualifies"], prefix_status=a_status,
                      phase_b_status=search["status"], phase_a_cap=0 if a_status == "RETAINED" else prefix_cap,
                      phase_b_cap=budget, grade=pin(OUT / f"GRADE_{trial.label}.json"),
                      search=pin(OUT / f"SEARCH_{trial.label}.json"), alarm=graded["status"] == "SOUNDNESS_ALARM")


def panel(remedy, pilot_row):
    checkpoint("STAGE3_START", status="RUNNING", pilot=pilot_row["status"])
    if pilot_row["status"] == "SOUNDNESS_ALARM":
        return checkpoint("STAGE3", status="SOUNDNESS_ALARM", rungs={}, dropped=[])

    eligible = {"dev-en": dict(tag="dev-en-899", qualifies=pilot_row["qualifies"],
                               prefix_status="RETAINED", phase_a_cap=0, phase_b_cap=1800,
                               phase_b_status=pilot_row["search"]["status"], grade=pilot_row["grade"],
                               search=pin(OUT / "SEARCH_dev-en-899-steer-en.json"))}
    dropped = []
    for plant in ("1577-en", "1577-fi", "dev-fi"):
        a_cap = 1800 if plant == "1577-fi" else 900
        b_cap = 900
        tag = f"{plant}-899"
        need = (0 if key_path(tag).exists() else a_cap) + b_cap
        if available() < need+RUN_MARGIN:
            dropped.append(dict(tag=tag, required_awake_seconds=need, available_awake_seconds=available(),
                                reason="hard awake limit with closeout reserve"))
            continue
        eligible[plant] = run_plant(tag, remedy, prefix_cap=a_cap, retained=True)

    qualified_899 = [p for p in PLANTS if eligible.get(p, {}).get("qualifies")]
    rung899 = dict(qualifying=len(qualified_899), total=4, tested=len(eligible), rows=eligible)
    checkpoint("RUNG_899", status="GRADED", **rung899)
    rungs = {"899": rung899}
    qualifying_rung, matched_control = 899, pilot_row["null_grade"]
    failures = [p for p in PLANTS if p in eligible and p not in qualified_899]
    extra = {}
    for plant in failures:
        # A 960 winner requires a complete 900 + 900 second matched shuffle.
        need = 3600
        if available() < need+RUN_MARGIN:
            dropped.append(dict(tag=f"{plant}-960", required_awake_seconds=need,
                                available_awake_seconds=available(), reason="plant and mandatory null reserve"))
            continue
        additional_crib(plant)
        extra[plant] = run_plant(f"{plant}-960", remedy)

    added = [p for p in PLANTS if extra.get(p, {}).get("qualifies")]
    if extra:
        rungs["960"] = dict(qualifying=len(qualified_899)+len(added), total=4, tested=len(extra),
                           added_qualifying=len(added), carried_899=qualified_899, rows=extra)
        checkpoint("RUNG_960", status="GRADED", **rungs["960"])
    if added:
        plant = added[0]
        positive = read(input_path(f"{plant}-960"))
        cuts = cuts_of(positive["crib"])
        control = positive | {"ciphertext": shuffled(positive["ciphertext"], cuts, NULL_SEED_960)}
        matched(positive, control, cuts)
        tag = f"{plant}-shuffle-960"
        path = input_path(tag)
        write(path, control)
        checkpoint("NULL_960", status="PINNED", seed=NULL_SEED_960, packet=pin(path), matched=f"{plant}-960")
        null = run_plant(tag, remedy)
        matched_control = null
        if null["alarm"]:
            return checkpoint("STAGE3", status="SOUNDNESS_ALARM", rungs=rungs, dropped=dropped,
                              matched_control=matched_control)
        qualifying_rung = 960
    k = rungs[str(qualifying_rung)]["qualifying"]
    return checkpoint("STAGE3", status=f"PANEL-{k}of4-{qualifying_rung}", rungs=rungs,
                      dropped=dropped, matched_control=matched_control)


def run():
    bind_pinned_chooser()
    frozen = read(OUT / "STAGE1.json")
    assert frozen["status"] == "FROZEN"
    versions = frozen["versions"]
    assert version("numpy") == versions["numpy"] and version("python-sat") == versions["sat"]
    assert sys.version == versions["python"]
    for spec in (frozen["plan"], *frozen["source"], *frozen["pins"], versions["native"]):
        verify(ROOT / spec["path"], spec)
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    for spec in (frozen["plan"], *[s for s in frozen["source"] if s["path"].startswith("scripts/sf1593_")]):
        path = ROOT / spec["path"]
        assert path.read_bytes() == subprocess.check_output(["git", "show", f"{commit}:{spec['path']}"])
    checkpoint("EXECUTION", status="FROZEN_COMMIT", commit=commit, remedy=frozen["remedy"])
    result = pilot(frozen["remedy"])
    panel(frozen["remedy"], result)


def interrupted(_signum, _frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    run()

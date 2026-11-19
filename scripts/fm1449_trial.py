"""Freeze, measure and grade the FAILMEMO practice arms."""
import argparse
from itertools import zip_longest
import subprocess

from lb1394_common import FLOOR, GIB, ROOT, load, pin, verify_pin, write
from fm1449_run import (BASE, HARD_CASES, HISTORY, LIMITS, NULL, OUT, PRACTICE, WORK,
                        begin, call, checkpoint, children, need, output, runtime, unpack, watch)

FORMS = ("exact", "relabel", "wrong")
CASES = (*HARD_CASES, NULL)
PILOT_CAP = 600
LIVE_CAP = 120
THRESHOLD = .30
PROTOCOL = OUT / "PROTOCOL.json"
PREFLIGHT = ("STAGE0", "STAGE1_REPLAY", "TOYS", "DEAD_AUDIT", "PLANT_PROBES", "BUILD")
SOURCE_FILES = ("fm1449_run.py", "fm1449_audits.py", "fm1449_trial.py", "fm1449_build.py",
                "fm1449_memo.h", "fm1449_audit.h", "fm1449_probe.h", "fm1449_toys.py",
                "rb1447_run.py", "rb1447_trial.py", "pt1436_gate.py", "pt1436_watch.py",
                "lb1394_common.py", "cr1413_common.py")


def freeze():
    begin("FREEZE")
    need(all(load(OUT / f"{name}.json")["pass_"] for name in PREFLIGHT[:2]), "Required byte replay failed")
    need(load(OUT / "DEAD_AUDIT.json")["checked"] == 1000, "Required dead-state audit incomplete")
    need(load(OUT / "TOYS.json")["wrong_rejected"] > 0, "Toy negative control failed")
    prior = load(HISTORY / "PROTOCOL.json")
    stage0 = load(OUT / "STAGE0.json")
    inputs = {}
    for case, spec in stage0["cases"].items():
        declared = unpack(ROOT / spec["timed_packet"]["path"])
        name_counts = [len({card for body, clues in zip(declared["ciphertext"], declared["crib"], strict=True)
                            for card, clue in zip(body, clues, strict=True) if (clue >= 0) == known})
                       for known in (True, False)]
        inputs[case] = dict(packet=spec["timed_packet"], truth=spec.get("witness"),
                            original_grade=spec["original_grade"], native_history=spec["native_history"],
                            cap=spec["cap"], language=prior["cases"][case]["language"],
                            cipher_labels_in_crib=name_counts[0], cipher_labels_in_hidden_tail=name_counts[1])
    candidate_pins = [pin(WORK / name) for name in ("fast", "fast.cpp")]
    write(PROTOCOL, dict(
        model="Revealed synthetic 29-card L1249 at 3/8, frozen fg1412 frequent search and reader positions",
        assets=stage0["pins"], build=candidate_pins, scripts=[pin(ROOT / "scripts" / f) for f in SOURCE_FILES],
        evidence=[pin(OUT / f"{name}.json") for name in PREFLIGHT], inputs=inputs,
        width=dict(effective=3911, nominal=20000), floor=FLOOR, selection=prior["selector"],
        framing=dict(messages=9, known=385, total=1027, prefixes=prior["prefixes"]),
        forms=dict(EXACT="Forward masks of all move rows and all trajectory decks. Inverses and message progress are derivable.",
                   RELABEL="Freeze labels referenced by the full ciphertext, supplied names or graph observations. Sort all other label columns by first distinguishing occurrence across deck rows.",
                   WRONG="Deliberate unsafe control dropping all trajectory deck matrices, including initial names."),
        proof="Close after every child is proved dead. Physical failure is dead. Legal leaves, completed text revisits, beam eviction, cap and other unresolved work cannot prove death. No score cut or SAME rule.",
        cache="192 MiB estimated resident key storage per form; retain existing entries if full, track skipped admissions. Deterministic compressed root-XOR full-key equality after hash lookup. Share exact and relabel storage when the packet anchors all but at most one label.",
        exactness=dict(toys=24, sampled_real_entries=1000, planted_path_probes=4, replay_records=150),
        validation=dict(cases=["EN_a", "fi0"], form="relabel", caps=LIMITS,
                        pass_rule="C1 and R2 selected witness and text match the archived 1436 selections."),
        bite=dict(cases=CASES, off_seconds=PILOT_CAP, shadow_seconds=PILOT_CAP, live_timing_seconds=LIVE_CAP,
                  threshold=THRESHOLD, rule="At least 30% of expanded OFF states cut under EXACT or RELABEL on EN_c or en1, with no planted cache hit or beam eviction. If both qualify at the same maximum fraction, choose EXACT.",
                  control="Wrong labels omitted only in shadow on real packets; active wrong on all 24 toys. Saved 1400 null port uses the identical bite schedule."),
        panel=dict(caps=LIMITS, required=3, correct_minimum=1007,
                   equivalence="Two independently validated legal keys reproduce every message.",
                   null="C1 abstains with no readable certificate. Repeat capped misses at twice the cap only if the planted path expanded deeper than archival OFF.",
                   time_drop_order=["SAME omitted", "twice-cap repeat", "EN_a second run"]),
        smaller_rung=dict(trigger="3/4 at 3/8 and clean null", fraction="5/16", caps=LIMITS,
                          rule="Largest remainders with message-order tie break; same ciphertexts and frozen effective width; handoff at lowest passing rung."),
        max_workers=2, rss_watchdog_bytes=4*GIB, launch_disk_floor=6*GIB, hard_awake_limit=12600,
    ))
    checkpoint("FREEZE", protocol=pin(PROTOCOL))


def frozen():
    published = subprocess.check_output(
        ["git", "show", f"origin/main:{PROTOCOL.relative_to(ROOT)}"], cwd=ROOT, timeout=15)
    need(PROTOCOL.read_bytes() == published, "Freeze must be published before timed measurements")
    plan = load(PROTOCOL)
    for item in [*plan["assets"], *plan["build"], *plan["scripts"], *plan["evidence"]]:
        verify_pin(item)
    for spec in plan["inputs"].values():
        for key in ("packet", "truth", "original_grade", "native_history"):
            if spec[key]:
                verify_pin(spec[key])
    return plan


def helper():
    # The previous trial's pinned C1 evaluator is reused read-only. Redirect all
    # per-run paths before it sees a packet or writes a selected witness.
    import rb1447_run
    import rb1447_trial
    rb1447_run.WORK = rb1447_trial.WORK = WORK
    watch.WORK, watch.OUT, watch.HARD = WORK, OUT, 12600
    return rb1447_trial


def summary(tag, child):
    result = helper().summary(tag, child)
    native = load(output(tag))
    memo_file = output(tag, ".fm.json")
    result.update(memo=load(memo_file) if memo_file.is_file() else None,
                  propagation_failures=native["failures"], scored_enqueues=native["scored_enqueues"],
                  native_rss_bytes=native["peak_rss_bytes"])
    return result


def grade(tag, case, cap, child, plan):
    result = helper().grade(tag, case, cap, child, plan)
    memo = load(output(tag, ".fm.json"))
    need(not any(memo["planted_hits"]), f"FAILMEMO dropped a planted branch: {tag}")
    return dict(result, memo=memo, memo_metrics=pin(output(tag, ".fm.json")))


def validation():
    begin("VALIDATION")
    plan = frozen()
    cases = plan["validation"]["cases"]
    calls = []
    for case in cases:
        tag = f"validate_{case}"
        calls.append(call(tag, runtime(case, tag, LIMITS[case]), LIMITS[case], flags=("--fm-relabel",)))
    done = children(calls)
    results = {}
    for case in cases:
        tag = f"validate_{case}"
        result = grade(tag, case, LIMITS[case], done[tag], plan)
        before = load(ROOT / plan["inputs"][case]["original_grade"]["path"])
        identical = {}
        for name in ("C1", "R2"):
            a, b = before[name], result[name]
            identical[name] = bool(a and b and a["text_sha256"] == b["text_sha256"] and
                                   verify_pin(a["witness"])["sha256"] == verify_pin(b["witness"])["sha256"])
        results[case] = dict(result, identical=identical)
    passed = all(row["success"] and all(row["identical"].values()) for row in results.values())
    checkpoint("VALIDATION", pass_=passed, cases=results)
    need(passed, "Timed positive control did not reproduce both 1436 selections")


def same_prefix(a, b):
    count = 0
    with output(a, ".expansions.jsonl").open("rb") as left, output(b, ".expansions.jsonl").open("rb") as right:
        for i, (r1, r2) in enumerate(zip_longest(left, right), 1):
            if r1 is None or r2 is None:
                break
            need(r1 == r2, f"{a} and {b} differ at branch record {i}")
            count = i
    return count


def bite():
    begin("STAGE2")
    plan = frozen()
    need(load(OUT / "VALIDATION.json")["pass_"], "Positive controls are required before the timed bite check")
    # Match hard plant pairs on the same step for all throughput comparisons.
    calls = []
    for arm in ("exact", "relabel", "off", "shadow"):
        cap = PILOT_CAP if arm in ("off", "shadow") else LIVE_CAP
        flags = () if arm == "off" else (f"--fm-{arm}",)
        for case in HARD_CASES:
            tag = f"bite_{arm}_{case}"
            calls.append(call(tag, runtime(case, tag, cap), cap, binary=BASE/"fast" if arm == "off" else None,
                              flags=flags))
    for arm in ("exact", "relabel", "off", "shadow"):
        cap = PILOT_CAP if arm in ("off", "shadow") else LIVE_CAP
        tag = f"bite_{arm}_{NULL}"
        flags = () if arm == "off" else (f"--fm-{arm}",)
        calls.append(call(tag, runtime(NULL, tag, cap), cap, binary=BASE/"fast" if arm == "off" else None,
                          flags=flags))
    done = children(calls)
    results = {}
    qualified = []
    for case in CASES:
        tags = {arm: f"bite_{arm}_{case}" for arm in ("off", "shadow", "exact", "relabel")}
        arm = {key: summary(tag, done[tag]) for key, tag in tags.items()}
        shadow = arm["shadow"]
        counts = shadow["memo"]["skipped"]
        expansion_marks = output(tags["shadow"], ".fm.tsv")
        with expansion_marks.open() as stream:
            observed = sum(1 for _ in stream)
        need(observed == shadow["expanded"] == sum(row[0] for row in shadow["memo"]["depths"]),
             f"Incomplete per-expansion shadow marks: {case}")
        fractions = {name: count / observed for name, count in zip(FORMS, counts, strict=True)}
        historical_matches = {name: same_prefix(tags["off"], tags[name])
                              for name in ("shadow", "exact", "relabel")
                              if arm[name]["memo"]["live_skipped"] == 0}
        need(min(historical_matches.values()) >= 150, f"Too few matching branch records: {case}")
        for i, name in enumerate(FORMS[:2]):
            alive = (not shadow["memo"]["planted_hits"][i]
                     and shadow["planted_eviction_depth"] == -1
                     and not any(arm[name]["memo"]["planted_hits"]))
            arm[name]["planted_survives"] = alive if case != NULL else None
            if case != NULL and alive and fractions[name] >= THRESHOLD:
                qualified.append((fractions[name], -i, name))
        results[case] = dict(arms=arm, fractions=fractions, prefix_matches=historical_matches,
                             expansion_marks=pin(expansion_marks))
        if case == NULL:
            grades = {}
            for name, tag in tags.items():
                cap = PILOT_CAP if name in ("off", "shadow") else LIVE_CAP
                scored = helper().grade(tag, case, cap, done[tag], plan)
                grades[name] = {k: scored[k] for k in
                                ("C1", "certificates", "readable_certificates", "null_clean")}
            results[case]["null_grades"] = grades
    chosen = max(qualified)[2] if qualified else None
    checkpoint("STAGE2", pass_=bool(chosen), chosen=chosen, cases=results,
               failing_link=None if chosen else "Distinct binary subtrees and all 29 ciphertext labels anchored")
    if not chosen:
        checkpoint("STAGE3", status="NOT_RUN", blocker="Neither legal cache cleared the 30% bite gate",
                   archived_OFF_C1="2/4", current_positive_controls="2/2")
        checkpoint("STAGE4", status="NOT_RUN", blocker="No passing 3/8 MEMO panel; no fresh handoff")


def panel():
    begin("STAGE3")
    plan = frozen()
    power = load(OUT / "STAGE2.json")
    need(power["pass_"], "The 30% bite gate must pass before the panel")
    form = power["chosen"]
    cases = [*HARD_CASES, "fi0", NULL, "EN_a"]
    if watch.elapsed() + 1220 >= watch.HARD - watch.CLOSEOUT:
        cases.remove("EN_a")
    calls = []
    for case in cases:
        tag = f"panel_{case}"
        calls.append(call(tag, runtime(case, tag, LIMITS[case]), LIMITS[case], flags=(f"--fm-{form}",)))
    done = children(calls)
    graded = {case: grade(f"panel_{case}", case, LIMITS[case], done[f"panel_{case}"], plan) for case in cases}
    if "EN_a" not in cases:
        graded["EN_a"] = dict(load(OUT / "VALIDATION.json")["cases"]["EN_a"], carried_from_validation=True)
    repeats = {}
    for case in HARD_CASES:
        row = graded[case]
        old = load(ROOT / plan["inputs"][case]["original_grade"]["path"])
        old_depth = max(data["depth"] for data in helper().rows(
            ROOT / next(f["path"] for f in old["files"] if f["path"].endswith(".expansions.jsonl")))
                        if data["truth"])
        if row["status"] == "CAPPED" and row["memo"]["planted_expanded"] > old_depth:
            cap = 2*LIMITS[case]
            if watch.elapsed() + cap + 18 < watch.HARD - watch.CLOSEOUT:
                tag = f"repeat_{case}"
                child = children([call(tag, runtime(case, tag, cap), cap, flags=(f"--fm-{form}",))])[tag]
                repeats[case] = grade(tag, case, cap, child, plan)
            else:
                repeats[case] = {"skipped": "remaining awake time"}
    count = sum(graded[case]["success"] for case in PRACTICE)
    checkpoint("STAGE3", pass_=count>=3 and graded[NULL]["null_clean"], chosen=form, C1=f"{count}/4",
               cases=graded, twice_cap=repeats)


def lower():
    begin("STAGE4")
    plan = frozen()
    previous = load(OUT / "STAGE3.json")
    need(previous["pass_"], "3/8 plus a clean null must pass before 5/16")
    form = previous["chosen"]
    calls = []
    for case in PRACTICE:
        tag = f"lower_{case}"
        source = helper().reduced_packet(case, tag, plan)
        calls.append(call(tag, source, LIMITS[case], flags=(f"--fm-{form}",)))
    done = children(calls)
    graded = {case: grade(f"lower_{case}", case, LIMITS[case], done[f"lower_{case}"], plan) for case in PRACTICE}
    count = sum(row["success"] for row in graded.values())
    rung = "5/16" if count >= 3 else "3/8"
    checkpoint("STAGE4", C1=f"{count}/4", cases=graded, lowest=rung, archived_OFF_3_8_C1="2/4")
    (OUT / "HANDOFF.md").write_text(f"""# FAILMEMO fresh gate handoff

The lowest passing revealed practice rung was {rung}. MEMO {form.upper()} returned
{previous['C1']} at 3/8 and {count}/4 at 5/16. The saved step-1400 null abstained
at 3/8. [Protocol](PROTOCOL.json) · [3/8](STAGE3.json) · [5/16](STAGE4.json)

Lane 3 can choose when to prepare and submit a fresh sealed gate. Freeze the
chosen rung, solver, selection rule, four fresh plants, matched null and common
budget before generation. Seal the outputs before answers are revealed. Require
at least three texts with at least 1,007/1,027 correct and exact replay of all
nine messages under both legal keys. Require the matched null to yield no
readable result.
""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "validation", "bite", "panel", "lower"))
    args = parser.parse_args()
    watch.setup()
    globals()[args.stage]()


if __name__ == "__main__":
    main()

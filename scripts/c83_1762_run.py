"""Run the selector controls, freeze settings, then grade archived practice."""
from collections import Counter
from pathlib import Path
from random import Random
import sys

from c83_1762_common import (
    ASSETS, DEVELOP, OUT, PRIOR, REGRESSIONS, ROOT, SCRIPT, SHUFFLES, WORK, archived, begin,
    checkpoint, confirm_pushed, free_disk, git, left, path, pin, publish, read, run_child, setup, write,
)

PILOT = dict(round_cpu_seconds=240, case_cpu_seconds=490, narrowed_cpu_seconds=85,
             max_rounds=4, max_freed=10, shrink_above=6,
             deletion_total_cpu_seconds=130, deletion_cpu_seconds=12)
DEVELOP_LIMITS = dict(PILOT, round_cpu_seconds=640, case_cpu_seconds=1240,
                      narrowed_cpu_seconds=150, deletion_total_cpu_seconds=160)
SEEDS = {"open-en720": 1762720, "fi0": 1762721}


def grade(case, key):
    from nj1606_common import grade as physical_grade, replay

    packet = read(path(case["packet"]))
    physical = replay(packet, key, "L1249")
    if "truth" not in case:
        return dict(legal_key=True, physical=physical)
    truth = read(path(case["truth"]))
    rated = physical_grade(packet, truth, key, "L1249")
    assert rated["messages"] == physical["messages"] == 9
    assert len(rated["residuals"]) == rated["total"] - rated["correct"]
    return dict(rated, legal_key=True, physical=physical,
                qualifies=rated["correct"] * 100 >= 98 * rated["total"]
                and rated["ciphertext_equivalent"])


def attempt(label, case, plan):
    inputs = {k: case[k] for k in ("packet", "root", "proposal")}
    raw = WORK / "runs" / f"{label}.json"
    plan_path = raw.with_suffix(".plan.json")
    write(plan_path, plan)
    from c83_1762_common import RESERVE, cutoff
    timing = run_child(label, ["solve", *map(path, inputs.values()), plan_path, raw,
                               cutoff() - RESERVE], plan["case_cpu_seconds"] + 5)
    result = read(raw) or {}
    key = result.pop("key", None)
    status = result.get("status", timing["status"]) if timing["status"] == "FINISHED" else timing["status"]
    if timing["status"] == "ERROR":
        raise RuntimeError(f"Solver error in {label}")
    witness = raw.with_suffix(".witness.json")
    if key is not None and status == "LEGAL_KEY":
        write(witness, key)
    # Seal the candidate and its round/core trace before opening grading inputs.
    item = dict(result, status=status, label=label, timing=timing, inputs=inputs, plan=pin(plan_path),
                output=pin(raw) if raw.is_file() else None,
                witness=pin(witness) if key is not None and status == "LEGAL_KEY" else None)
    write(raw.with_suffix(".search.json"), item)
    if item["witness"]:
        item["grade"] = grade(case, key)
    return item


def choose_damages(tag, packet, menu, reference):
    from b83_1757_baseline import runs_pushes

    # Draw nested subsets of regularly exercised rows where every replacement
    # changes a supplied read with the other planted rows held fixed.
    counts = Counter(x for body in packet["crib"] for x in body[:-1] if x is not None)
    assert reference["q"] == menu["q"]
    eligible = []
    n, readers = packet["n"], packet["sites"]
    base = runs_pushes(reference["T"], n)
    reset = [reference["q"].index(glyph) for glyph in range(n)]

    def preserves(x, substitution):
        for cipher, crib in zip(packet["ciphertext"], packet["crib"], strict=True):
            positions = reset
            for glyph, letter in zip(cipher, crib, strict=True):
                if letter is None:
                    break
                if positions[glyph] != readers[letter]:
                    return False
                push = substitution if x == letter else base[letter]
                positions = [push[p] for p in positions]
        return True

    for x in sorted(counts):
        row = reference["T"][x]
        if x and counts[x] >= 10 and row in menu["rankings"][x] and all(
            not preserves(x, runs_pushes([alternate], n)[0])
            for alternate in menu["rankings"][x] if alternate != row
        ):
            eligible.append(x)
    selected = Random(SEEDS[tag]).sample(eligible, 3)
    return dict(seed=SEEDS[tag], eligible=eligible, selected=selected,
                supplied_use_counts={x: counts[x] for x in selected})


def control_cases():
    controls = {}
    for tag in REGRESSIONS:
        case = archived(tag)
        guess = read(path(case["proposal"]))
        reference = read(path(case["truth"]))
        packet = read(path(case["packet"]))
        if tag == "fi0":
            # The archived FI0 read used v4w's unrestricted repair phase.
            # Carry that already certified repair row into this pilot's menu
            # so the injected removals are the only known missing rows.
            regression = read(PRIOR / "DEV_fi0.json")
            replay_key = read(path(regression["witness"]))
            assert grade(case, replay_key)["correct"] == 1027
            repaired = [x for x, row in enumerate(replay_key["T"]) if row not in guess["rankings"][x]]
            assert repaired == [3]
            for x in repaired:
                guess["rankings"][x][-1] = replay_key["T"][x]
            dest = WORK / "fi0-repair-menu.json"
            write(dest, guess)
            case = dict(case, proposal=pin(dest))
        else:
            repaired = []
        draw = choose_damages(tag, packet, guess, reference)
        controls[tag] = dict(case=case, guess=guess, reference=reference, draw=draw, repaired=repaired)
    return controls


def stage0():
    begin(0, stage="ledger, selector proof and seeded corruption")
    git("fetch", "origin", "main")
    archive = read(PRIOR / "STAGE0.json")
    assert archive["v4w_commit"] == "0bcc8255ca0eb40d3992ebe9c7e35d0269350870"
    confirm_pushed(path(archive["v4w"]), archive["v4w_commit"])
    for asset in ("sh1723_footprint", "sh1723_footprint.dylib", "deadline.dylib"):
        assert path(archive["native"][asset]) == ASSETS / asset
    path(archive["native"]["scorer"])
    probe = {str(mib): run_child(f"probe-{mib}", ["probe"], 20, limit=mib << 20) for mib in (5120, 64)}
    assert [probe[str(mib)]["status"] for mib in (5120, 64)] == ["FINISHED", "FOOTPRINT_CAP"]
    assert "128 MiB committed" in path(probe["5120"]["log"]).read_text()
    tiny = WORK / "tiny.json"
    timing = run_child("tiny", ["tiny", tiny], 45)
    assert timing["status"] == "FINISHED"
    controls = control_cases()
    checkpoint("PILOT_DRAW", status="PINNED_BEFORE_PILOT", settings=PILOT,
               draw={tag: item["draw"] for tag, item in controls.items()},
               repaired_control_rows={tag: item["repaired"] for tag, item in controls.items()},
               v4w=archive["v4w"],
               ledger=dict(ceded="1757 used a fixed score and never iterated exact menu cores",
                           step1747="43-card deferred-row work did not run the proposed cores",
                           related="1647 caps at 29, 1689 cores at 31, 1704 at 57, "
                                   "1708 first-choice lower bound at 83"))
    regressions, corruptions = {}, {}
    for tag, item in controls.items():
        case = item["case"]
        label = f"regression-{tag}"
        result = attempt(label, case, dict(PILOT, initial_free=[]))
        passes = result.get("grade", {}).get("correct") == 1027 and not any(
            row.get("raw_core") for row in result.get("rounds", []))
        regressions[tag] = passes
        checkpoint(f"PILOT_{label}", **result, passes=passes)
    for k in (1, 2, 3):
        for tag, item in controls.items():
            case, guess, reference = (item[name] for name in ("case", "guess", "reference"))
            label = f"{tag}-remove{k}"
            removed = item["draw"]["selected"][:k]
            menus = [list(menu) for menu in guess["rankings"]]
            hints = guess["T"].copy()
            for x in removed:
                original = reference["T"][x]
                menus[x] = [row for row in menus[x] if row != original]
                assert len(menus[x]) < len(guess["rankings"][x])
                if hints[x] == original:
                    hints[x] = menus[x][0]
            dest = WORK / f"{label}.proposal.json"
            write(dest, dict(guess, rankings=menus, T=hints))
            result = attempt(label, dict(case, proposal=pin(dest)), dict(PILOT, initial_free=[]))
            named = sorted({x for row in result.get("rounds", [])[:3] for x in row.get("freed", [])})
            passes = (set(removed) <= set(named) and result.get("grade", {}).get("qualifies", False))
            corruptions[label] = passes
            checkpoint(f"PILOT_{label}", **result, removed=removed, named=named, passes=passes)
    passes = all(regressions.values()) and sum(corruptions.values()) >= 5
    checkpoint("STAGE0", status="PASS" if passes else "DID_NOT_PASS", regression=regressions,
               corruption=corruptions, recovered=sum(corruptions.values()),
               selector_controls=read(tiny), tiny_timing=timing, footprint_controls=probe,
               v4w=archive["v4w"])
    return passes


def freeze():
    pilot = read(OUT / "STAGE0.json")
    assert pilot["status"] == "PASS"
    begin(1, recovered=pilot["recovered"])
    protocol = OUT / "PROTOCOL.json"
    code = [pin(p) for p in sorted(SCRIPT.glob("c83_1762_*.py"))]
    archive = read(PRIOR / "STAGE0.json")
    checkpoint("PROTOCOL", status="FROZEN_BEFORE_DEVELOPMENT", v4w=archive["v4w"],
               v4w_commit=archive["v4w_commit"], pilot=pin(OUT / "STAGE0.json"),
               code=code, archived_assets=archive["native"],
               initial_free=[],
               initial_free_reason="The pilot named seeded absences from an empty free set. "
               "Starting empty spends the full ten-row limit on solver-backed releases.",
               limits=DEVELOP_LIMITS, order=DEVELOP, shuffle_keyless_verdicts=[
                   "UNRESTRICTED_UNSAT", "RESTRICTED_UNSAT_FREE_LIMIT",
                   "RESTRICTED_UNSAT_ROUND_LIMIT", "ROUND_CPU_CAP", "CPU_CAP"],
               read_proof="A legal key for all nine ciphertexts and at least 98% correct. "
               "Grade differences only after the search receipt is saved.",
               deletion_rule="Try dropping letters in ascending order, one pass. On exact UNSAT "
               "replace the core with the returned subcore. On a model or cap retain the letter. "
               "Stop at six letters or the fixed deletion, round, or case CPU allowance.",
               stop_rule="A legal key ends the case. An empty exact core refutes the unrestricted "
               "formula. Release the whole final core if it fits in ten letters and another "
               "reader round remains. On cap or overflow finish with the recorded restricted state.",
               stage3_minimum_remaining_seconds=4500, max_workers=1, min_disk_bytes=6 << 30,
               footprint_bytes=5 << 30)
    files = [OUT / "START.json", OUT / "STAGE0_START.json", OUT / "PILOT_DRAW.json",
             *sorted(OUT.glob("PILOT_*.json")), OUT / "STAGE0.json", OUT / "STAGE1_START.json",
             protocol, *(path(spec) for spec in code)]
    committed = publish("Freeze the 83-card menu selector loop before development", list(dict.fromkeys(files)))
    checkpoint("STAGE1", status="PASS", rule=pin(protocol), pushed_commit=committed[protocol.name])


def absent_hits(case, outcome):
    if "truth" not in case:
        return {}
    from nj1606_common import replay

    packet, guess, truth = (read(path(case[k])) for k in ("packet", "proposal", "truth"))
    assert replay(packet, truth, "L1249")["letters"] == 1027
    used = {x for body in truth["plaintext"] for x in body[:-1]}
    absent = sorted(x for x in used if truth["T"][x] not in guess["rankings"][x])
    assert absent == sorted(case["absent"]), (absent, case["absent"])
    return dict(absent=absent, missing_released=sorted(set(absent) & set(outcome.get("free", []))),
                cores=[dict(round=row["number"],
                            raw_overlap=sorted(set(absent) & set(row["raw_core"])),
                            freed_overlap=sorted(set(absent) & set(row.get("freed", []))))
                       for row in outcome.get("rounds", []) if "raw_core" in row],
                reference=case["truth"])


def development():
    commit = read(OUT / "STAGE1.json")
    assert commit["status"] == "PASS"
    protocol = path(commit["rule"])
    assert confirm_pushed(protocol) == commit["pushed_commit"]
    frozen = read(protocol)
    for spec in frozen["code"]:
        path(spec)
    begin(2, rule=pin(protocol), pushed_commit=commit["pushed_commit"], order=frozen["order"])
    outcomes = {}
    from c83_1762_common import RESERVE

    for tag in frozen["order"]:
        if left() <= RESERVE:
            break
        receipt = OUT / f"DEV_{tag}.json"
        if receipt.is_file():
            outcomes[tag] = read(receipt)
            continue
        case = archived(tag)
        result = attempt(f"dev-{tag}", case, dict(frozen["limits"], initial_free=frozen["initial_free"]))
        outcomes[tag] = checkpoint(receipt.stem, **result, **absent_hits(case, result))
        if result["status"] == "AWAKE_LIMIT":
            break
    reads = outcomes.get("en1", {}).get("grade", {}).get("qualifies", False)
    shuffles = {tag: outcomes.get(tag, {}).get("status", "NOT_RUN") for tag in SHUFFLES}
    passed = reads and all(status in frozen["shuffle_keyless_verdicts"] for status in shuffles.values())
    checkpoint("STAGE2", status="PASS" if passed else "DID_NOT_PASS",
               en1_qualifies=reads, shuffles=shuffles, rule=pin(protocol),
               decisions={tag: pin(OUT / f"DEV_{tag}.json") for tag in outcomes},
               skipped=[tag for tag in frozen["order"] if tag not in outcomes],
               tracked_benchmark_supplied_letters=840)
    return passed


def main():
    setup()
    {"pilot": stage0, "freeze": freeze, "develop": development}[sys.argv[1]]()


if __name__ == "__main__":
    main()

"""Validate, freeze, and pilot the two FRONTENTRY frontier arms."""
from bisect import bisect_left, insort
from itertools import zip_longest
from random import Random
import sys

import fs1467_toys as toys
import fs1467_trace as trace
import rv1454_toys as physical
from lb1394_common import rows

import fe1469_build
import fe1469_run as run

A = ("--entry",)
AB = ("--entry-shallow",)
ARMS = {"A": A, "AB": AB}
BIN = run.WORK / "build/frontentry"
TOY_SEED = 1469007


def certificate_hashes(directory):
    return {entry["text_sha256"] for entry in
            rows(directory / "native.json.certificates.jsonl") if entry["seconds"] <= run.CAP}


def expansion_sha(receipt):
    return next(item["sha256"] for item in receipt["streams"]
                if item["path"].endswith(".expansions.jsonl"))


def decision_tokens(path):
    with path.open() as stream:
        for i, line in enumerate(stream):
            t = line.split()
            yield [t[0], *t[2:]] if i == 0 else [*t[:3], *t[4:15]]


def audit_schedule(directory, *, shallow):
    """Replay the actual ordering, eviction, and fixed share from decision bytes."""
    agenda, states, forced, changed = [], {}, 0, 0

    def pop(serial):
        key = states.pop(serial)
        at = bisect_left(agenda, key)
        assert agenda[at] == key
        agenda.pop(at)

    def offer(data, depth, cap):
        serial, decided, priority, eviction = data
        serial, eviction = int(serial), int(eviction)
        if serial < 0:
            assert eviction == -1
            return
        key = (float(priority), int(decided), depth, -serial)
        states[serial] = key
        insort(agenda, key)
        expected = -agenda[0][-1] if cap and len(agenda) > cap else -1
        assert eviction == expected
        if eviction >= 0:
            pop(eviction)

    raw = run.load(directory / "native.json")
    decisions = decision_tokens(directory / "native.json.decisions.txt")
    root = next(decisions)
    assert root[0] == "root"
    cap = raw["frontier_cap"]
    offer(root[1:], 0, cap)
    count = 0
    for count, step in enumerate(decisions, 1):
        assert len(step) == 14 and step[0] == "node"
        serial, depth = map(int, step[1:3])
        best = agenda[-1]
        expected = best
        if shallow and count % 8 == 0:
            min_depth = min(row[2] for row in agenda)
            expected = next(row for row in reversed(agenda) if row[2] == min_depth)
            forced += 1
            changed += expected != best
        assert states[serial] == expected and depth == expected[2], (count, serial, expected)
        pop(serial)
        if int(step[3]) >= 0:
            offer(step[6:10], depth + 1, cap)
            offer(step[10:14], depth + 1, cap)
    assert count == raw["expanded"] and forced == raw["shallow_expansions"]
    return dict(expansions=count, shallow_picks=forced, shallow_picks_different_from_normal=changed)


def toy_controls():
    rng = Random(TOY_SEED)
    physical.ASSETS = run.prior.ASSETS
    results = []
    for trial in range(24):
        fixture, readers, planted = toys.toy(trial, rng)
        ciphertext, crib = fixture[-2:]
        keys, expected = toys.oracle(fixture, readers)
        assert planted in expected
        directory = run.WORK / "toys" / str(trial)
        directory.mkdir(parents=True, exist_ok=True)
        packet, sites = directory / "input.txt", directory / "readers.txt"
        physical.packet(packet, fixture, readers=readers, budget=30, keep=0)
        sites.write_text(" ".join(map(str, readers)) + "\n")
        children = []
        try:
            for arm, flags in ARMS.items():
                target = directory / arm
                children.append(run.guard.start_child(
                    [BIN, packet, target / "native.json", "--reader-layout", sites,
                     "--decision-trace", *flags], target, 33))
        finally:
            outcomes = run.guard.wait_children(children)
        variants = {}
        for target, child in outcomes.items():
            run.prior.check_child(child)
            native = target / "native.json"
            raw = run.load(native)
            assert raw["status"] == "ALL" and raw["beam_pruned"] == 0
            actual = set()
            for record in rows(native.with_suffix(".json.alltexts.jsonl")):
                witness = record["witness"]
                text = tuple(map(tuple, witness["plaintext"]))
                deck = tuple(witness["q"])
                moves = tuple(map(tuple, witness["T"]))
                assert sorted(deck) == list(physical.IDENTITY)
                assert physical.agree(deck, fixture[2])
                assert moves[0] == physical.IDENTITY
                assert all(row in physical.ACTIONS and physical.legal(row, site, readers)
                           for row, site in zip(moves, readers, strict=True))
                assert physical.decode(ciphertext, crib, deck, moves, readers) == text
                assert physical.encode(text, deck, moves, readers) == ciphertext
                actual.add(text)
            assert actual == expected and raw["distinct_texts"] == len(actual), (trial, target)
            variants[target.name] = dict(child=child, schedule=audit_schedule(target, shallow=target.name == "AB"),
                                         entry_certificates=sum(1 for _ in rows(native.with_suffix(".json.entry.jsonl"))))
        results.append(dict(trial=trial, readers=readers, legal_keys=keys,
                            distinct_certificates=len(expected), variants=variants))
    run.guard.checkpoint("TOYS", seed=TOY_SEED, cases=results, floor=12, stride=12,
                         distinct_certificates_per_arm=sum(r["distinct_certificates"] for r in results),
                         legal_keys=sum(r["legal_keys"] for r in results))
    return results


def stage1():
    stage0 = run.load(run.OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    run.guard.checkpoint("STAGE1_START")
    build = fe1469_build.build()
    toy_controls()

    stage1_root = run.WORK / "stage1"
    jobs = [(case, stage1_root / arm / case, BIN, flags)
            for arm, flags in ARMS.items() for case in run.FLOOR]
    jobs.append((run.EN, stage1_root / "A" / run.EN, BIN, (*A, "--decision-trace")))
    floor = {arm: {} for arm in ARMS}
    historical = run.load(run.prior.OUT / "STAGE2.json")["cases"]
    for label, child, readers in run.run_archived(jobs):
        directory = child[1]
        arm = directory.parent.name
        if label == run.EN:
            row = run.archived_receipt(label, child, readers, grade=False)
            archived = run.load(run.prior.OUT / "STAGE3.json")["cases"][label]["new"]
            for artifact in archived["streams"]:
                run.verify_pin(artifact)
            old = run.prior.WORK / "stage3" / label / "new"
            assert (old / "input.txt").read_bytes() == (directory / "input.txt").read_bytes()
            assert (old / "readers.txt").read_bytes() == (directory / "readers.txt").read_bytes()
            same = row["sequence"] == run.sequence(old) and expansion_sha(row) == expansion_sha(archived)
            same = same and all(a == b for a, b in zip_longest(
                decision_tokens(old / "native.json.decisions.txt"),
                decision_tokens(directory / "native.json.decisions.txt")))
            before, after = certificate_hashes(old), certificate_hashes(directory)
            en = dict(row, sequence_identical=same, contains_baseline=before <= after,
                      complete_sequence=row["native"]["status"] == archived["native"]["status"] == "BEAM_EXHAUSTED",
                      old_texts=len(before), new_texts=len(after))
            continue
        row = run.archived_receipt(label, child, readers)
        reference = stage0["cases"][label]
        before, after = (certificate_hashes(path) for path in (run.WORK / "stage0" / label, directory))
        ratio = row["native"]["elapsed_seconds"] / historical[label]["native"]["elapsed_seconds"]
        same = (row["sequence"] == reference["sequence"] and
                expansion_sha(row) == expansion_sha(reference) == expansion_sha(historical[label]))
        floor[arm][label] = dict(row, sequence_identical=same,
                                 elapsed_ratio_vs_1467=ratio, same_texts=before == after,
                                 contains_baseline=before <= after, old_texts=len(before), new_texts=len(after))
    a_pass = (en["sequence_identical"] and en["complete_sequence"] and en["contains_baseline"] and
              all(case["sequence_identical"] and case["contains_baseline"] for case in floor["A"].values()))
    floor_pass = all(
        row["grade"]["correct"] == 1027 and row["grade"]["equivalent"]
        for cases in floor.values() for row in cases.values()
    ) and all(row["same_texts"] and row["elapsed_ratio_vs_1467"] <= 1.25 for row in floor["AB"].values())
    status = "PASS" if a_pass and floor_pass else "STOP"
    run.guard.checkpoint("STAGE1", status=status, a_parity_pass=a_pass, floor_pass=floor_pass,
                         build=build, floor=floor, english_stride_blind_parity=en)
    return freeze_arms()


def freeze_arms():
    """Bind the arms before the opened pilot and its per-arm floor checks."""
    result = run.load(run.OUT / "STAGE1.json")
    if not result["a_parity_pass"]:
        return False
    if (run.OUT / "FREEZE.json").exists():
        return True
    inputs = (run.OUT / "PINS.json", run.OUT / "STAGE0.json", run.OUT / "STAGE1.json",
              run.OUT / "TOYS.json")
    paths = ("fe1469_build.py", "fe1469_run.py", "fe1469_stages.py", "fe1469_panel.py",
             "nc1393_fast.h", "mc1383_eval.h", "fs1467_trace.h", "fs1467_wide.h", "rv1454_common.py")
    run.guard.checkpoint(
        "FREEZE", arms=ARMS, build=result["build"], pins=[run.pin(p) for p in inputs] +
        [run.pin(run.ROOT / "scripts" / p) for p in paths],
        shallow_rule="On expansion numbers divisible by eight, expand the best retained state at the shallowest nonempty depth. Eviction keeps the original priority rule.",
        cutoff=run.CAP, watchdog_bytes=4 * run.guard.GIB, max_workers=2, C1_floor=-2.46,
        pilot_cases=run.TRIALS, optional_misses=run.MISSES,
        go_rule="An arm qualifies if it recovers at least one opened stride case exactly by C1 and preserves exact C1 on both floor controls. AB must also reproduce both floor certificate sets within 1.25 times the archived full run times. Prefer more exact pilot texts, then greater Finnish generated depth, then A.",
        panel_rule="Four fresh plants and one suffix-shuffle null. Require at least 1007 of 1027 correct with complete legal re-encryption. Handoff at 3 of 4 with no C1 null text.",
        answers_in_native_solver=False, eye_input=False)
    return True


def pilot_trace(label, child, readers, result):
    directory = child[1]
    path = trace.reconstruct(label, directory, run.BASE / "keypath", readers)
    compatible = {row["serial"] for row in run.load(run.ROOT / path["path"]["path"]) if row["generated"]}
    graded = run.load(directory / "index.json")["index"]["records"]
    exact_ranks = {row["local_rank"] for row in graded if row["correct"] == 1027}
    entry = [row for row in rows(directory / "native.json.entry.jsonl") if row["rank"] in exact_ranks]
    result.update(trace=path, exact_entry=entry, planted_state_certified_on_entry=any(
        row["serial"] in compatible for row in entry))


def stage2():
    freeze = run.load(run.OUT / "FREEZE.json")
    for artifact in [*freeze["pins"], freeze["build"]["source"], freeze["build"]["binary"]]:
        run.verify_pin(artifact)
    run.guard.checkpoint("STAGE2_START")
    pilot = {arm: {} for arm in ARMS}
    jobs = [(case, run.WORK / "stage2" / arm / case, BIN, (*flags, "--decision-trace"))
            for case in run.TRIALS for arm, flags in ARMS.items()]
    complete = run.run_archived(jobs)
    run.guard.checkpoint("PILOT_OUTPUTS", streams=[
        run.pin(path) for _, child, _ in complete for path in sorted(child[1].glob("native.json*"))])
    for label, child, readers in complete:
        arm = child[1].parent.name
        result = run.archived_receipt(label, child, readers)
        result["schedule"] = audit_schedule(child[1], shallow=arm == "AB")
        pilot_trace(label, child, readers, result)
        pilot[arm][label] = result
    exact = {arm: sum(row["grade"]["correct"] == 1027 and row["grade"]["equivalent"]
                      for row in cases.values()) for arm, cases in pilot.items()}
    controls = run.load(run.OUT / "STAGE1.json")["floor"]
    floors_passed = {
        arm: all(row["grade"]["correct"] == 1027 and row["grade"]["equivalent"] and
                 (arm == "A" or row["same_texts"] and row["elapsed_ratio_vs_1467"] <= 1.25)
                 for row in cases.values())
        for arm, cases in controls.items()
    }
    qualifying = [arm for arm in ARMS if exact[arm] and floors_passed[arm]]
    better = max(qualifying or ARMS, key=lambda arm: (
        exact[arm], pilot[arm][run.FI]["trace"]["maximum_generated_depth"], arm == "A"))
    go = bool(qualifying)
    run.guard.checkpoint("STAGE2", status="GO" if go else "STOP", arms=pilot, floors_passed=floors_passed,
                         exact_counts=exact, selected_arm=better if go else None)
    # The optional comparison uses opened inputs and does not change the pilot decision.
    # Reserve all three fresh batches whenever the pilot qualifies.
    needed_batches = 5 if go else 2
    if run.LIMIT - run.guard.elapsed() >= (needed_batches * (run.CAP + 3) + 900):
        history = run.load(run.prior.HISTORY / "PROTOCOL.json")["cases"]
        for case in run.MISSES:
            for name in ("input", "answer", "runtime"):
                run.verify_pin(history[case][name])
        jobs = [(case, run.WORK / "stage2_optional" / better / case, BIN, ARMS[better])
                for case in run.MISSES]
        optional = {label: run.archived_receipt(label, child, readers)
                    for label, child, readers in run.run_archived(jobs)}
        run.guard.checkpoint("STAGE2_OPTIONAL", status="COMPLETE", arm=better, cases=optional)
    else:
        run.guard.checkpoint("STAGE2_OPTIONAL", status="SKIPPED", reason="Reserved required runs and closeout time")
    return go


if __name__ == "__main__":
    run.setup()
    actions = {"stage1": stage1, "freeze": freeze_arms, "stage2": stage2}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        raise SystemExit("usage: fe1469_stages.py stage1|freeze|stage2")
    if not actions[sys.argv[1]]():
        raise SystemExit("Stage requirements did not advance the task")

"""Audit finished receipts and retain the next step's inputs."""
from collections import Counter
import shutil

from ft1578_runtime import awake, read, pin, verify, write
from sr1980_run import (
    ARMS, BUDGET, CEILING, DEPTHS, KINDS, LAUNCHER, OUT, OUTCOMES, TAGS, WORK,
    clues_from_masks, disposition, mark, practice, summarize, validate_key, verify_freeze,
)


def recorded_cases(receipt, k, kinds, plans):
    rows = dict(receipt["cases"])
    expected = {}
    for tag in TAGS:
        for kind in kinds:
            for guess in plans[k, tag]["guesses"]:
                for arm in ARMS:
                    key = "/".join((tag, kind, guess["id"], arm))
                    expected[key] = WORK / "STAGE2" / f"K{k}" / key
    assert len(expected) == receipt["planned"] and rows.keys() <= expected.keys()
    missing = Counter()
    for key, folder in expected.items():
        if key in rows:
            continue
        local = read(folder / "case-receipt.json")
        if local is not None:
            rows[key] = local
        else:
            missing["launched_without_final_receipt" if (folder / "worker.log").exists()
                    else "not_launched"] += 1
    return list(rows.values()), dict(missing)


def audit():
    assert not (OUT / "FATAL_TRUE.json").exists()
    verify_freeze()
    pilots = practice()
    plans = {(row["depth"], row["tag"]): row
             for row in read(OUT / "GUESS_SETS.json")["cases"]}
    totals = {}
    for k in DEPTHS:
        for group, kinds in (("PLANTS", ("plant",)), ("CONTROLS", KINDS[1:])):
            receipt = read(OUT / f"STAGE2_K{k}_{group}.json")
            if receipt is None:
                continue
            rows, missing = recorded_cases(receipt, k, kinds, plans)
            for row in rows:
                tag, kind, arm, guess = (row[key] for key in ("tag", "kind", "arm", "guess"))
                pilot = pilots[tag]
                body = pilot["bodies"][kind]
                plan = next(p for p in plans[k, tag]["guesses"] if p["id"] == guess)
                clues = clues_from_masks(plan["masks"], k, body["reader_count"] - 1)
                path = WORK / "STAGE2" / f"K{k}" / tag / kind / guess / arm / "input.json"
                verify(row["input"], path)
                case = read(path)
                assert case["ciphertext"] == body["ciphertext"]
                native = arm == "supplied"
                if native:
                    assert set(case) == {"n", "width", "a", "ciphertext", "separator_row", "crib"}
                    assert case["separator_row"] == pilot["answer"]["separator_row"]
                    assert all(line == pre + [None] * (len(c) - k)
                               for line, pre, c in zip(case["crib"], clues, body["ciphertext"], strict=True))
                else:
                    assert set(case) == set(body) | {"space_site", "prefixes", "spaces_only"}
                    assert case["prefixes"] == clues and case["space_site"] == 0 and case["spaces_only"]
                process = row["process"]
                if process.get("reaped"):
                    verify(process["stdout"])
                    assert process["preexec_cpu_ceiling"] == BUDGET
                    assert process["peak_sampled_threads"] <= 1
                observed, key = disposition(path, process, arm)
                assert observed["status"] == row["status"]
                if key:
                    verify(row["witness"])
                    assert validate_key(body, clues, key,
                                        expected_move=case["separator_row"] if native else None) == 9
                    if native:
                        sites = set(key["sites"])
                        assert all((p+1) % body["n"] not in sites for p in sites)
            cohort = {}
            for kind in kinds:
                cohort[kind] = {}
                for arm in ARMS:
                    selected = [r for r in rows if r["arm"] == arm and r["kind"] == kind]
                    groups = (("all", selected),) if kind != "plant" else (
                        ("true", [r for r in selected if r["guess_group"] == "true"]),
                        ("wrong", [r for r in selected if r["guess_group"] != "true"]),
                    )
                    cohort[kind][arm] = {}
                    for label, member in groups:
                        cohort[kind][arm][label] = summarize(member)
                        cohort[kind][arm][label]["by_deck"] = {
                            tag: summarize([r for r in member if r["tag"] == tag]) for tag in TAGS
                        }
                        cohort[kind][arm][label]["proof_modes"] = dict(Counter(
                            r["progress"].get("shape", {}).get("initial_conflict", "search")
                            for r in member if r["status"] == "KEYLESS"
                        ))
            totals[f"K{k}_{group}"] = dict(planned=receipt["planned"], recorded=len(rows),
                completed=sum(row["status"] in OUTCOMES and row["progress"].get("cap_reason") != "AWAKE"
                              for row in rows),
                awake_censored=sum(row["status"].startswith("AWAKE_LIMIT")
                                   or row["progress"].get("cap_reason") == "AWAKE" for row in rows),
                missing=missing, groups=cohort)
    return pilots, plans, totals


def close():
    start = read(OUT / "START.json")
    deadline = start["start_awake"] + start["hard_awake_seconds"]
    assert awake() < deadline
    mark("CLOSEOUT_START", status="RUNNING", deadline_awake=deadline)
    pilots, plans, totals = audit()
    stage2 = read(OUT / "STAGE2.json")
    if stage2 is None:
        assert awake() >= deadline - 150
        wrong = totals["K12_PLANTS"]["groups"]["plant"]["withheld"]["wrong"]
        assert wrong["cases"] == 40 and wrong["outcomes"].get("KEYLESS", 0) < 10
        stage2 = mark(
            "STAGE2", status="FAIL", stage3_authorized=False, k9_closed_early_stop=True,
            reason="The awake cutoff interrupted the final control batch before its stage receipt.",
            withheld_wrong_refutations=wrong["outcomes"].get("KEYLESS", 0),
        )
    replay = WORK / "next-closure-inputs"
    replay.mkdir(exist_ok=True)
    for tag in TAGS:
        body = pilots[tag]["bodies"]["plant"]
        write(replay / f"{tag}-K9.json", {
            "ciphertext": [row[:9] for row in body["ciphertext"]],
            "n": body["n"], "width": body["width"], "reader_count": body["reader_count"],
            "true_masks": plans[9, tag]["guesses"][0]["masks"],
        })
    kept = [LAUNCHER, CEILING, *(replay / f"{tag}-K9.json" for tag in TAGS)]
    # These paths are the owned output trees of this driver.
    remove = [WORK / name for name in ("intake", "STAGE2", "tmp")]
    mark("CLOSEOUT", status="AUDITED", timed=totals, retained=[pin(path) for path in kept],
         pruning_audit_inputs="Two synthetic nine-cell openings for resident move-domain closure",
         stage2=stage2)
    for path in remove:
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)


if __name__ == "__main__":
    close()

"""Summarize forced individual repairs in the existing sealed W153 menus."""

import argparse
from collections import Counter

from allocation import ANSWERS as FRESH_ANSWERS, PUBLIC as FRESH_PUBLIC
from allocation import SEAL as FRESH_SEAL, SEALED as FRESH_FORECASTS
from screen import ANSWERS, ARMS, RESULTS, digest, dump, independent_menu, load, verified_inputs


def action_grade(claimed, true, legal):
    damaged = [t for t, (a, b) in enumerate(zip(claimed[:20], true)) if a != b]
    forced = {}
    if legal:
        for t in range(20):
            names = {actions[t] for actions in legal}
            if len(names) == 1:
                forced[t] = next(iter(names))
    return {
        "packets": 1,
        "damaged_sites": len(damaged),
        "correct_forced_repairs": sum(forced.get(t) == true[t] for t in damaged),
        "all_damaged_sites_correct": bool(damaged) and all(forced.get(t) == true[t] for t in damaged),
        "wrong_forced_ids": sum(name != true[t] for t, name in forced.items()),
        "wrong_forced_edits": sum(name != true[t] and name != claimed[t] for t, name in forced.items()),
        "forced_sites": len(forced),
    }


def base():
    public, rows, audit = verified_inputs()
    entries = {entry["case"]: entry for entry in public if entry["q"] == 83}
    answers = load(ANSWERS)
    stats = {str(length): {arm: Counter() for arm in ARMS} for length in (20, 26)}
    for case, truth in answers.items():
        if case.startswith("F5/"):
            continue
        true_right = truth["actions"][1]
        for arm, detail in truth["packet_ids"].items():
            ident = detail["id"]
            left, right = entries[ident]["windows"]
            candidates = independent_menu(right["actions"], 20)
            for length, branch in rows[ident].items():
                retained = [candidates[int(index)] for index in branch["survivors"]]
                result = action_grade(right["actions"], true_right, retained)
                if arm != "three":
                    assert not result["wrong_forced_ids"]
                    known = set(left["seen"]) | set(right["seen"][:int(length)])
                    result["named_ceiling"] = sum(name in known for name in truth["emissions"][1][26:32])
                    result["named_withheld"] = sum(g is not None for g in branch["pooled"])
                    assert result["named_withheld"] <= result["named_ceiling"]
                stats[length][arm].update(result)
    return {"stats": stats, "seal": audit["seal"]}


def fresh():
    assert load(FRESH_SEAL) == {
        "public_sha256": digest(FRESH_PUBLIC), "sealed_sha256": digest(FRESH_FORECASTS),
    }
    entries = load(FRESH_PUBLIC)
    rows = load(FRESH_FORECASTS)["rows"]
    stats = {key: {arm: Counter() for arm in ARMS} for key in ("20/20", "20/26", "26/26")}
    for truth in load(FRESH_ANSWERS).values():
        for arm in ARMS:
            ident = truth["packet_ids"][arm]["id"]
            claimed = entries[ident]["windows"][1]["actions"]
            for key, counts in stats.items():
                result = action_grade(claimed, truth["actions"][1], rows[ident][key]["legal"])
                if arm != "three":
                    assert not result["wrong_forced_ids"]
                counts[arm].update(result)
    return {"stats": stats, "seal": load(FRESH_SEAL)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", choices=("main", "fresh"))
    cohort = parser.parse_args().cohort
    result = base() if cohort == "main" else fresh()
    dump(RESULTS / f"partial_{cohort}.json", result)

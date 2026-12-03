"""Compare disclosure allocations and locally legal chart controls on fresh plants."""

import argparse
import hashlib
from itertools import combinations
from time import perf_counter

from screen import (
    ARMS, AUDIT, BOOKS, GENERATED, RESULTS, Problem, cpu_seconds, digest, dump,
    independent_menu, load, physical_replay, presentations, read_book, rng_for, with_right,
)
from sensitivity import RECOUNT, SENSITIVITY, check_cpu, physical_certificate, remaining_cpu, run_engine


STEM = GENERATED / "allocation"
PUBLIC = STEM.with_suffix(".public.json")
ANSWERS = STEM.with_suffix(".answers.json")
SEALED = STEM.with_suffix(".sealed.json")
SEAL = STEM.with_suffix(".seal.json")
SETTINGS = [(20, 20), (20, 26), (22, 24), (24, 22), (26, 20), (26, 26)]


def sources(edition, old_cases):
    runes = read_book(edition)
    used = [(source["rune"], source["index"])
            for name, old_case in old_cases.items() if name.startswith(edition)
            for source in old_case["source"]]
    pool = [(rune, start) for rune, data in runes.items() for start in range(len(data) - 31)
            if all(rune != old_rune or abs(start - old_start) >= 32 for old_rune, old_start in used)]
    rng = rng_for("allocation", edition, "source")
    for _ in range(32):
        rune, start = rng.choice(pool)
        used.append((rune, start))
        pool = [(r, t) for r, t in pool if r != rune or abs(t - start) >= 32]
        excerpt = runes[rune][start:start + 32]
        yield {"rune": rune, "index": start, "line": excerpt[0][1],
               "last_line": excerpt[-1][1], "actions": [action for action, _ in excerpt]}
    assert all(r1 != r2 or abs(i - j) >= 32
               for (r1, i), (r2, j) in combinations(used, 2))


def generate():
    old_cases = load(RESULTS / "screen.json")["cases"]
    public, answers = {}, {}
    for edition in BOOKS:
        windows = list(sources(edition, old_cases))
        for i in range(16):
            origins = windows[2 * i:2 * i + 2]
            actions = [source["actions"] for source in origins]
            case = f"{edition}{i:02d}"
            for packet, truth in presentations(83, ("allocation", edition, i), actions, origins):
                left, right = packet["windows"]
                left["seen"], right["seen"] = [glyphs[:26] for glyphs in truth["emissions"]]
                public[packet["case"]] = packet
                answers[case] = truth
            clean = public[truth["packet_ids"]["clean"]["id"]]
            left, right = truth["emissions"]
            common = [glyph for glyph in dict.fromkeys(right[:20]) if glyph in left[:20]]
            if len(common) >= 2:
                first, second = common[:2]
                control = hashlib.sha256(f"W153/allocation/{edition}/{i}/alias".encode()).hexdigest()[:16]
                swap = {first: second, second: first}
                changed = [swap.get(glyph, glyph) for glyph in right]
                public[control] = {
                    **clean, "case": control, "windows": [clean["windows"][0],
                        {"actions": clean["windows"][1]["actions"], "seen": changed[:26]}],
                }
                truth["packet_ids"]["alias"] = {"id": control, "swapped": [first, second]}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)
    print(f"Generated {len(answers)} paired cases and {len(public)} public presentations.", flush=True)


def disclose(entry, left_length, right_length):
    left, right = entry["windows"]
    revised = with_right(entry, right["actions"], right_length)
    revised["windows"][0] = {**left, "seen": left["seen"][:left_length]}
    return revised


def exists(entry, actions):
    revised = with_right(entry, actions, len(entry["windows"][1]["seen"]))
    model = Problem(revised, (0, 1))
    return model.parameters is not None and next(model.space.points(), None) is not None


def nearest_unique(claimed, legal):
    ranked = sorted((sum(a != b for a, b in zip(claimed, candidate)), candidate) for candidate in legal)
    if not ranked or (len(ranked) > 1 and ranked[0][0] == ranked[1][0]):
        return None
    return ranked[0][1]


def trial():
    baseline = load(AUDIT)
    budget = remaining_cpu(baseline, RECOUNT, SENSITIVITY)
    started_cpu, started_wall = cpu_seconds(), perf_counter()
    public = load(PUBLIC)
    menus = [(ident, l, r, disclose(entry, l, r)) for ident, entry in public.items() for l, r in SETTINGS]
    left_lengths = tuple(sorted({l for l, _ in SETTINGS}))
    batches = {(ident, l): disclose(entry, l, 26) for ident, entry in public.items() for l in left_lengths}
    engine = dict(zip(batches, list(run_engine([(entry, 2) for entry in batches.values()], budget, anchor=True))))
    verified, certificates = 0, 0
    legal_at_baseline, rows = {}, {}
    for ident, l, r, entry in menus:
        width, right = 20, entry["windows"][1]
        fits = engine[ident, l]
        survived = {actions for actions, fit in fits.items() if fit["counts"][r - width]}
        if (l, r) == SETTINGS[0]:
            candidates = independent_menu(right["actions"], width)
            assert len(candidates) == 1771
        else:
            candidates = legal_at_baseline[ident]
            assert survived <= candidates
        replay = {actions for actions in candidates if exists(entry, actions)}
        assert replay == survived, (ident, l, r, len(replay), len(survived))
        verified += len(candidates)
        legal_at_baseline.setdefault(ident, replay)
        for actions in sorted(survived):
            assert physical_certificate(batches[ident, l], actions, fits[actions]) >= r
            certificates += 1
        assert all(sum(a != b for a, b in zip(right["actions"], seq)) <= 2 and
                   list(seq[width:]) == right["actions"][width:] for seq in survived)
        rows.setdefault(ident, {})[f"{l}/{r}"] = {
            "legal": sorted(survived),
            "nearest": nearest_unique(right["actions"], survived),
        }
        check_cpu(started_cpu, budget)
        if len(rows) % 32 == 0 and (l, r) == SETTINGS[-1]:
            print(f"Independently audited {len(rows)}/{len(public)} presentations at six allocations.",
                  flush=True)
    dump(SEALED, {
        "rows": rows, "audited_algebra_branches": verified, "physical_certificates": certificates,
        "cpu_seconds": check_cpu(started_cpu, budget), "wall_seconds": perf_counter() - started_wall,
    })
    dump(SEAL, {"public_sha256": digest(PUBLIC), "sealed_sha256": digest(SEALED)})


def grade():
    assert load(SEAL) == {"public_sha256": digest(PUBLIC), "sealed_sha256": digest(SEALED)}
    public, answers, sealed = load(PUBLIC), load(ANSWERS), load(SEALED)
    rows = sealed["rows"]
    graded = {}
    for case, truth in answers.items():
        graded[case] = case_result = {}
        for arm, detail in truth["packet_ids"].items():
            ident = detail["id"]
            entry = public[ident]
            chart = list(truth["chart"])
            expected = truth["actions"]
            for window in (0, 1):
                if window == 1 and arm == "alias":
                    a, b = detail["swapped"]
                    chart[a], chart[b] = chart[b], chart[a]
                replay = physical_replay(83, entry["slopes"], truth["selectors"], chart,
                                         expected[window], truth["resets"][window])
                assert replay[:26] == entry["windows"][window]["seen"]
            settings = {}
            for setting, selection in rows[ident].items():
                legal, nearest = selection["legal"], selection["nearest"]
                settings[setting] = {
                    "survivors": len(legal), "true_retained": expected[1] in legal,
                    "correct_unique": legal == [expected[1]],
                    "wrong_unique": len(legal) == 1 and legal != [expected[1]],
                    "nearest_correct": nearest == expected[1],
                    "nearest_wrong": nearest is not None and nearest != expected[1],
                }
            case_result[arm] = settings
    summary = {}
    for l, r in SETTINGS:
        setting = f"{l}/{r}"
        baseline = "20/26"
        result = {}
        for arm in (*ARMS, "alias"):
            arms = [case[arm] for case in graded.values() if arm in case]
            cases = [arm_case[setting] for arm_case in arms]
            result[arm] = {
                "cases": len(cases), "excluded": sum(case["survivors"] == 0 for case in cases),
                "true_retained": sum(case["true_retained"] for case in cases),
                "correct_unique": sum(case["correct_unique"] for case in cases),
                "wrong_unique": sum(case["wrong_unique"] for case in cases),
                "nearest_correct": sum(case["nearest_correct"] for case in cases),
                "nearest_wrong": sum(case["nearest_wrong"] for case in cases),
                "paired_wins": sum(case[setting]["correct_unique"] and not case[baseline]["correct_unique"]
                                   for case in arms),
                "paired_losses": sum(case[baseline]["correct_unique"] and not case[setting]["correct_unique"]
                                     for case in arms),
            }
        result["qualified"] = (
            all(result[arm]["true_retained"] == 32 and result[arm]["correct_unique"] >= 24
                for arm in ARMS[:3])
            and result["three"]["excluded"] >= 24
            and all(result[arm]["wrong_unique"] == 0 for arm in ARMS)
        )
        result["nearest_qualified"] = (
            all(result[arm]["true_retained"] == 32 and result[arm]["nearest_correct"] >= 24
                for arm in ARMS[:3])
            and result["three"]["excluded"] >= 24
            and all(result[arm]["nearest_wrong"] == 0 for arm in ARMS)
        )
        summary[setting] = result
    dump(RESULTS / "allocation.json", {
        **{key: value for key, value in sealed.items() if key != "rows"},
        "summary": summary, "cases": graded,
        "source": {case: [{key: value for key, value in window.items() if key != "actions"}
                          for window in truth["sources"]] for case, truth in answers.items()},
        "manifest": {path.name: {"sha256": digest(path), "bytes": path.stat().st_size}
                     for path in (PUBLIC, ANSWERS, SEALED, SEAL)},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "trial", "grade"))
    {"generate": generate, "trial": trial, "grade": grade}[parser.parse_args().stage]()

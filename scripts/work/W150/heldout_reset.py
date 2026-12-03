"""Histogram-preserving target chart changes after six authentic training cribs."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations

import prepare
import run

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
ARMS = ("dense", "sparse")


def bias(edition, case, role):
    return prepare.rng(edition, case, role, cohort="reset")


def round_robin(edition, case, i, counts):
    groups = defaultdict(list)
    for glyph in sorted(counts):
        groups[counts[glyph]].append(glyph)
    random = bias(edition, case, f"dense-{i}")
    rename = {}
    for members in groups.values():
        random.shuffle(members)
        rename.update(zip(members, members[1:] + members[:1]))
    return rename


def matching_swap(edition, case, windows):
    original = [Counter(window["glyphs"]) for window in windows[-2:]]
    active = set().union(*original)
    seen = {g for window in windows[:6] for g in window["glyphs"]}
    options = [(a, b) for a, b in combinations(sorted(active), 2)
               if (a in seen or b in seen) and all(counts[a] == counts[b] for counts in original)]
    preferred = [pair for pair in options if len(set(pair) & seen) == 1] or options
    if not preferred:
        return None
    a, b = bias(edition, case, "sparse").choice(preferred)
    return {a: b, b: a}


def seal_edition(edition):
    path = GENERATED / f"novel_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "novel_seal.json")["sha256"][path.name]
    sealed = prepare.read(path)
    book = prepare.read(GENERATED / f"novel_{edition}_input.json")
    records = []
    for packet, predicted in zip(book["packets"], sealed["records"]):
        if packet["arm"] != "units":
            continue
        assert packet["case"] == predicted["case"] and predicted["arm"] == "units"
        case = packet["case"]
        windows = packet["windows"]
        forced = {int(glyph): text for glyph, text in predicted["inferred"]["variable"]["forced"].items()}
        swapped = matching_swap(edition, case, windows)
        arms = {}
        for arm in ARMS:
            if arm == "sparse" and swapped is None:
                arms[arm] = None
                continue
            changes = [round_robin(edition, case, i, Counter(window["glyphs"])) if arm == "dense" else swapped
                       for i, window in enumerate(windows[6:])]
            rows = []
            for mapping, original in zip(changes, windows[6:]):
                glyphs = [mapping.get(g, g) for g in original["glyphs"]]
                if glyphs == original["glyphs"] and arm == "dense":
                    raise ValueError(f"No dense control change in {edition} case {case}")
                rows.append(dict(rename=mapping, glyphs=glyphs,
                                 prediction=run.earliest(glyphs, forced)))
            arms[arm] = rows
        records.append(dict(case=case, arms=arms))
    prepare.write(GENERATED / f"reset_{edition}_sealed.json", dict(time=prepare.utc(), records=records))


def seal():
    artifacts = [GENERATED / f"reset_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "reset_seal.json", dict(time=prepare.utc(), sha256=files))


def adjudicate(edition, frozen, answers, earlier):
    started = run.cpu()
    holdouts = answers["windows"][6:]
    training = [dict(glyphs=row["glyphs"], source="".join(row["blocks"])) for row in answers["windows"][:6]]
    main = {}
    for arm, proposals in frozen["arms"].items():
        if proposals is None:
            main[arm] = dict(status="UNAVAILABLE", correct=0, qualified=False, unknown=False)
            continue
        sources = []
        correct = []
        moved = 0
        for sealed, true in zip(proposals, holdouts):
            trans = {int(g): changed for g, changed in sealed["rename"].items()}
            original = true["glyphs"]
            actual = sealed["glyphs"]
            assert Counter(original) == Counter(actual)
            assert all((original[i] == original[j]) == (actual[i] == actual[j])
                       for i in range(len(original)) for j in range(len(original)))
            key = {block: trans.get(g, g) for block, g in answers["key"].items()}
            assert [key[block] for block in true["blocks"]] == actual
            moved += sum(a != b for a, b in zip(original, actual))
            source = "".join(true["blocks"])
            sources.append(dict(glyphs=actual, source=source))
            call = sealed["prediction"]
            if call and "".join(true["blocks"][call["start"]:])[:8] == call["context"]:
                correct.append(call)
        available = max(0., 29.5 - earlier - (run.cpu() - started))
        units = answers["units"]
        windows = training + sources
        first = run.invoke("primary", "feasible", "variable", units, answers["capacity"],
                           windows, min(2., available / 2))
        audit = run.audit(first, units, answers["capacity"], windows, "variable",
                          min(2., max(0.0, available - first["charged"])))
        state = run.certified(first, audit, units)["status"]
        if state == "SAT":
            path = run.key_witness("variable", units, answers["capacity"], windows, first["results"][0]["key"])
            for index, proposed in enumerate(proposals, 6):
                run.replay_prediction(proposed["prediction"], windows[index], answers["windows"][index], path[index])
        main[arm] = dict(status=state, correct=len(correct), call_count=sum(p["prediction"] is not None for p in proposals),
                         moved=moved, qualified=state == "SAT" and bool(correct),
                         unknown=state in ("CAP", "UNKNOWN") and bool(correct))
    charged = run.cpu() - started
    assert earlier + charged < 30
    return dict(case=frozen["case"], arms=main, new_cpu=charged, combined_cpu=earlier + charged)


def reveal(edition):
    path = GENERATED / f"reset_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "reset_seal.json")["sha256"][path.name]
    frozen = prepare.read(path)
    original = prepare.read(RESULTS / f"novel_{edition}.json")
    before = {row["case"]: row["cpu"] for row in original["records"] if row["arm"] == "units"}
    answer = prepare.read(GENERATED / f"novel_{edition}_answer.json")
    source = {p["case"]: p for p in answer["packets"] if p["arm"] == "units"}
    rows = []
    for row in frozen["records"]:
        key = row["case"]
        case = dict(source[key], units=answer["units"], capacity=answer["capacity"])
        rows.append(adjudicate(edition, row, case, before[key]))
    assert len(rows) == prepare.CASES
    prepare.write(RESULTS / f"reset_{edition}.json", dict(time=prepare.utc(), records=rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("train", "seal", "reveal"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage == "seal":
        seal()
    else:
        {"train": seal_edition, "reveal": reveal}[args.stage](args.edition)

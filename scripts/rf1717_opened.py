"""Check the declared reset fallback on the step 1714 opened packets."""

from fl1714_develop import cpu_seconds
from fl1714_endings import scan
from fl1714_search import portfolio
from fl1714_stock import EXHAUSTED, open_grade, qualifies
from rf1717_diagnosis import diagnose
from rf1717_fallback import FALLBACK_CAP, MEAN_FLOOR, active_key, build, refine
from rf1717_preflight import FIELDS, HISTORIC
from rf1717_runtime import (
    OUT, ROOT, RUNS, TMP, assets_bindings, at, awake, boundary, checkpoint, pin, read, setup, write,
)
from ss1686_moves import adapter, prefix_hits

REPORT = ROOT / "notes/RESETFIX37_20261124.md"
RULE = (
    "After the inherited fixed-reset ending, invoke one search if its independently replayed reading "
    "scores below -5.5 log2 per hidden endpoint under the unchanged five-gram model. Require all nine "
    "messages to share the same supplied first letter and glyph, with a free nonidentity opening "
    "row and no public reset names. Hold the deck immediately after that move fixed. Release the "
    "opening row and any unpinned row exercised at most once in the supplied continuations. Enumerate "
    "legal row domains through exact supplied paths, with base arcs first, and search up to 4096 "
    "hidden nodes per supplied-path leaf, ordering next arcs by visible five-gram score. Limit the "
    "whole search to 300 awake seconds. Use the top scored visited reading only if it changes the "
    "physical reset, clears the score floor, matches every supplied letter and physically replays "
    "all nine messages. The score floor is an answer-free trigger and selection cutoff; actual "
    "qualifying accuracy and equivalence are assessed after grading."
)


def current_case(tag, row, end):
    packet, answer = (at(row["input"][key]) for key in ("packet", "answer"))
    decision = row["result"]["decision"]
    directory = RUNS / f"rf1717_opened-{tag}"
    directory.mkdir(exist_ok=True)
    if tag in {"fi-720", "en-720"}:
        retained = read(OUT / "rf1717_stage0.json")["cases"][tag]["ending"]
        baseline = active_key(decision)
        assert baseline == read(at(retained["snapshot"]))["witness"]
        timing = retained["timing"]
    else:
        data = read(packet)
        raw = read(at(decision["snapshot"]))
        baseline, ending, _ = scan(data, raw["certificate"]["witness"], raw["pins"], directory,
                                   f"rf1717_recheck-{tag}", end, tag[:2])
        assert baseline == active_key(decision)
        assert {field: ending[field] for field in FIELDS} == {field: decision["joint"][field] for field in FIELDS}
        timing = ending["timing"]
    refined = refine(decision, packet, directory, tag[:2], end)
    selected = directory / "rf1717_selected_replay.json"
    write(selected, active_key(refined))
    grade = open_grade(refined, packet, read(answer))
    costs = cpu_seconds([timing, refined["reset_fallback"]])
    return dict(grade=grade, route=row["result"]["proposal"]["method"] + "/" + refined["route"],
                shows_read=qualifies(grade), baseline_cpu_seconds=row["cpu_seconds"],
                recheck_cpu_seconds=costs, timings=[timing], fallback=refined["reset_fallback"],
                selected=pin(selected))


def recheck_shuffle(lang, historical, prior, end):
    packet, root = (at(historical["input"][field]) for field in ("packet", "root"))
    assert adapter(read(packet)) == adapter(read(at(prior["input"]["packet"])))
    assert pin(root)["sha256"] == prior["input"]["root"]["sha256"]
    proposal = prior["result"]["proposal"]["proposal"]
    guess = at(proposal["proposal"])
    assert prefix_hits(read(packet), read(guess)) == proposal["prefix_hits"]
    directory = RUNS / f"rf1717_opened-{lang}-shuffle"
    directory.mkdir()
    old = historical["decision"]
    base = portfolio(packet, root, guess, directory, lang, end)
    decision = refine(base, packet, directory, lang, end)
    assert [r["nominal_cap"] for r in decision["attempts"]] == [
        r["nominal_cap"] for r in old["attempts"]]
    return dict(status=decision["status"], route=decision["route"], rung=historical["rung"],
                cpu_seconds=cpu_seconds(decision), decision=decision)


def opened():
    setup()
    assets_bindings()
    assert read(OUT / "rf1717_stage0.json")["status"] == "PASS"
    finished = read(OUT / "rf1717_stage1.json")
    if finished and len(finished["shuffles"]) == 2:
        print(finished["status"], flush=True)
        return
    prior_start = read(OUT / "rf1717_stage1_START.json")
    ceiling = (prior_start["deadline_awake"] if prior_start else awake() + 75 * 60)
    end = boundary("stage1_resume" if prior_start else "stage1", ceiling)
    history = read(HISTORIC)
    progress = read(OUT / "rf1717_stage1_progress.json")
    if progress:
        build_info = progress["build"]
        plants, shuffles = progress["plants"], progress["shuffles"]
    else:
        diagnosis = OUT / "rf1717_diagnosis.json"
        diagnose(diagnosis)
        REPORT.write_text("# 37-card reset repair · Step 1717\n\n" + RULE + "\n")
        checkpoint("stage1_rule", status="DECLARED", rule=RULE, diagnosis=pin(diagnosis),
                   cap_awake_seconds=FALLBACK_CAP, mean_floor=MEAN_FLOOR)
        build_info = build(end)
        plants, shuffles = {}, {}

    def save(status, path):
        checkpoint(path, status=status, plants=plants, shuffles=shuffles, build=build_info,
                   stage_cpu_seconds=cpu_seconds([build_info, plants, shuffles]))

    for tag in ("fi-720", "en-720", "en-660", "en-600"):
        if tag not in plants:
            plants[tag] = current_case(tag, history["cases"][tag], end)
            save("RUNNING", "stage1_progress")
    for lang in ("fi", "en"):
        if lang not in shuffles:
            previous = history["shuffles"][lang]
            shuffles[lang] = recheck_shuffle(lang, previous, history["cases"][f"{lang}-{previous['rung']}"], end)
            save("RUNNING", "stage1_progress")
    passes_plant = all(row["shows_read"] for row in plants.values())
    passes_shuffles = all(row["status"] in EXHAUSTED | {"TIME_CAP"} for row in shuffles.values())
    state = ("FALLBACK_DID_NOT_PASS" if not passes_plant else
             "PASS" if passes_shuffles else "SHUFFLE_DID_NOT_PASS")
    save(state, "stage1")


if __name__ == "__main__":
    opened()

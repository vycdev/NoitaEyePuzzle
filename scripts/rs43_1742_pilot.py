"""Run the opened row-synthesis pilot and grade its saved, answer-free ranks."""
import sys
from c43_1735_inputs import old, pair, read_answer
from ft1578_runtime import awake
import rs43_1742_runtime as rt
from rs43_1742_precheck import FRESH_EN, FRESH_FI

BRACKET_EN = "opened-en0-600"
BRACKET_FI = "opened-fi0-600"
GRADED_EN = "sealed-en0-720"
CONTROL = FRESH_EN + "-shuffle"
EARLY_EN = FRESH_EN + "-initial"
PILOT_CAP = 2400


def m43_selection(label):
    return rt.read(rt.OLD_WORK / "runs" / f"{label}.selection.json")


def cases():
    intake = rt.read(rt.PAST / "OPENED_INPUTS.json")
    case = {}
    for tag in (FRESH_EN, FRESH_FI, CONTROL, EARLY_EN):
        packet_tag = FRESH_EN if tag == EARLY_EN else tag
        selection_label = (f"{FRESH_EN}.m43.v2.menu" if tag in (FRESH_EN, CONTROL)
                           else FRESH_EN if tag == EARLY_EN else FRESH_FI)
        paths = pair(intake["inputs"][packet_tag])
        case[tag] = (paths, m43_selection(selection_label),
                     intake["answer_commitments"].get(packet_tag))
    for tag in (BRACKET_EN, BRACKET_FI, GRADED_EN):
        paths, state, truth = old(tag)
        case[tag] = paths, state["selection"], truth
    plant, shuffle = (rt.read(case[tag][0][0]) for tag in (FRESH_EN, CONTROL))
    assert plant["crib"] == shuffle["crib"]
    for known, original, control in zip(plant["crib"], plant["ciphertext"],
                                         shuffle["ciphertext"], strict=True):
        assert all(x is None or c == d for x, c, d in zip(known, original, control, strict=True))
    assert case[FRESH_EN][1] == case[CONTROL][1]
    return case


def grammar():
    from rs43_1742_synth import CLEAR_MARGIN, SUSPECT_CAP

    return dict(law="L1249", score_order=["supplied hits", "hidden prefix reads"],
                continuation="Force supplied letters through mismatches. Read each hidden suffix "
                             "until its first unreadable glyph. Hold reset and all other rows fixed.",
                suspects="Hidden-only in letter-index order, then descending number of supplied "
                         "mismatches downstream of the row in the same message, then letter index.",
                suspect_cap=SUSPECT_CAP,
                tie_order="Identity, then native nested site combinations and move orientation.",
                separation_margin=CLEAR_MARGIN,
                separation="First vs second score gap of at least three supplied hits, or with "
                           "equal supplied hits, at least three hidden reads.",
                rank_gate="At least half of wrong used rows that are hidden-only or absent from "
                          "the M43 pool must be selected suspects and rank <=8. Exclude the 440-hit "
                          "archived precursor. A non-suspect rank is report-only.",
                control_gate="No selected shuffle suspect has a separated score.",
                audit="Run score-only exhaustion on all variable letters to measure non-suspect "
                      "ranks. Proposals and gate can use selected suspects only.")


def score_cases(end):
    all_cases = cases()
    manifest = dict(status="DECLARED_BEFORE_ROW_SCORES", rule=grammar(), cases={})
    for tag, (paths, selection, _) in all_cases.items():
        proposal = rt.at(selection["proposal"])
        manifest["cases"][tag] = dict(packet=rt.pin(paths[0]), root=rt.pin(paths[1]),
                                     proposal=rt.pin(proposal), supplied_matches=selection["prefix_hits"])
    manifest["code"] = [rt.pin(rt.ROOT / f"scripts/rs43_1742_{name}") for name in
                        ("runtime.py", "exec.py", "pilot.py", "synth.py", "rows.cpp")]
    manifest["native"] = rt.pin(rt.SYNTH)
    path = rt.OUT / "PILOT_RULE.json"
    if path.exists():
        prior = rt.read(path)
        assert {k: v for k, v in prior.items() if k != "code"} == {
            k: v for k, v in manifest.items() if k != "code"}
        assert [row for row in prior["code"] if not row["path"].endswith("pilot.py")] == [
            row for row in manifest["code"] if not row["path"].endswith("pilot.py")]
    else:
        rt.write(path, manifest)

    scored = {}
    for tag, details in manifest["cases"].items():
        dest = rt.RUNS / f"{tag}.synth.json"
        if not dest.exists():
            inputs = [rt.at(details[key]) for key in ("packet", "root", "proposal")]
            timing = rt.launch("synth", (*inputs, dest, "audit"), f"pilot-{tag}", 250, end)
            rt.m43.check(timing)
            row = rt.read(dest)
            assert row["baseline_score"][0] == details["supplied_matches"]
            rt.write(dest, row | dict(timing=timing))
        scored[tag] = rt.pin(dest)
        rt.checkpoint("PILOT_PROGRESS", status="SCORING", scored=scored)
    rt.checkpoint("PILOT_SCORES", status="SEALED_LOCALLY_BEFORE_COMPARISON", scored=scored,
                  rule=rt.pin(path))
    return all_cases, scored


def m43_menus(tag, paths, selected, end):
    """Reuse the exact archived M43 pool, with a fresh build if needed."""
    archived = {
        FRESH_EN: f"{FRESH_EN}.m43.v2",
        FRESH_FI: f"{FRESH_FI}.m43",
        EARLY_EN: f"{FRESH_EN}.m43",
    }.get(tag, f"diagnostic-{tag}")
    old = rt.OLD_WORK / "runs" / f"{archived}.menu"
    assert rt.read(old.with_suffix(".menu.selection.json")) == selected
    old_receipt = rt.read(old.with_suffix(".menu.json"))
    width = rt.read(rt.M43)["hidden_only_pool_width"]
    if old_receipt.get("hidden_width", 0) == width:
        return old_receipt
    dest = rt.RUNS / f"{tag}.m43.json"
    selected_path = dest.with_suffix(".selection.json")
    rt.write(selected_path, selected)
    timing = rt.launch("menu", (*paths, selected_path, dest, width), f"pilot-{tag}-m43", 100, end)
    rt.m43.check(timing)
    return rt.read(dest) | dict(timing=timing)


def external_ranks(tag, paths, selection, answer, rows, end):
    """Measure absolute M43 adopted ranks for targets below its stored pool."""
    targets = {str(row["letter"]): answer["T"][row["letter"]] for row in rows
               if row["m43_pool_rank"] is None}
    if not targets:
        return {}
    target_path = rt.RUNS / f"{tag}.m43-targets.json"
    selected_path = rt.RUNS / f"{tag}.m43-rank-selection.json"
    destination = rt.RUNS / f"{tag}.m43-depths.json"
    if destination.exists():
        assert rt.read(target_path) == targets and rt.read(selected_path) == selection
        return rt.read(destination)
    rt.write(target_path, targets)
    rt.write(selected_path, selection)
    timing = rt.launch("coverage", (*paths, selected_path, target_path, destination),
                       f"pilot-{tag}-m43-depth", 90, end)
    rt.m43.check(timing)
    return rt.read(destination)


def compare(tag, paths, selected, answer, scores, end):
    import numpy as np
    from rs43_1742_synth import index_of, score_pair

    raw = rt.read(rt.at(selected["proposal"]))
    menus = m43_menus(tag, paths, selected, end)
    broad = rt.read(rt.at(menus["broad"]))
    ordered = rt.read(rt.at(menus["proposal"]))["rankings"]
    used = {x for message in answer["plaintext"] for x in message[:-1]}
    wrong_names = sum(x != y for x, y in zip(raw["q"], answer["q"], strict=True))
    wrong = sorted(x for x in used if raw["T"][x] != answer["T"][x])
    targets = [x for x in wrong if (str(x) not in scores["supplied_transitions"]
                                    or answer["T"][x] not in ordered[x][:8])]
    rows = []
    for x in targets:
        target = answer["T"][x]
        row = scores["rows"][str(x)]
        pool_rank = broad[x].index(target) + 1 if target in broad[x] else None
        menu_rank = ordered[x].index(target) + 1 if target in ordered[x] else None
        with np.load(rt.at(row["scores"]), allow_pickle=False) as bank:
            coords, values = bank["coords"], bank["scores"]
        i = index_of(coords, target)
        assert i is not None, f"Planted row {x} is outside the exhaustively scored root"
        value = values[i]
        better = int(np.count_nonzero(values > value))
        same = int(np.count_nonzero(values == value))
        rank = 1 + better + int(np.count_nonzero(values[:i] == value))
        hidden_only = str(x) not in scores["supplied_transitions"]
        rows.append(dict(letter=x, hidden_only=hidden_only, suspect=x in scores["suspects"],
                         pilot_target=hidden_only or pool_rank is None, synth_rank=rank,
                         tied_rank=[better+1, better+same], score=score_pair(value),
                         best_score=row["top"][0]["score"], legal_rows=row["legal_rows"],
                         root_legal_rows=row["root_legal_rows"], m43_pool_rank=pool_rank,
                         m43_menu_rank=menu_rank))
    depths = external_ranks(tag, paths, selected, answer, rows, end)
    for row in rows:
        depth = depths.get(str(row["letter"]))
        row["m43_adopted_absolute_rank"] = depth["adopted"] if depth else None
        if depth:
            assert depth["root_legal_rows"] == row["root_legal_rows"]
    return dict(wrong_reset_names=wrong_names, wrong_used_rows=wrong, targets=rows,
                m43_menu=menus["proposal"])


def summaries(case, scores):
    return dict(baseline_score=scores["baseline_score"], suspects=scores["suspects"],
                scoring_cpu_s=scores["cpu_s"], timing=scores["timing"],
                independent_score_checks=scores["independent_score_checks"],
                legal_rows=[scores["fixed_rows"].get(str(x), case.get(str(x), {}).get("legal_rows"))
                            for x in range(len(case)+len(scores["fixed_rows"]))],
                root_legal_rows={x: row["root_legal_rows"] for x, row in case.items()},
                suspect_scores={str(x): dict(best=case[str(x)]["top"][0]["score"],
                                            next=case[str(x)]["top"][1]["score"],
                                            best_tied=case[str(x)]["best_tied"],
                                            separated=case[str(x)]["separated"])
                                for x in scores["suspects"]})


def pilot():
    rt.setup()
    assert rt.read(rt.OUT / "STAGE0.json")["status"] == "PASS"
    prior_start = rt.read(rt.OUT / "ld1719_STAGE1_START.json")
    end = prior_start["deadline_awake"] if prior_start else rt.begin(1, awake() + PILOT_CAP)
    assert awake() < end
    if not rt.SYNTH.exists():
        rt.m43.compile_library("/usr/bin/clang++", ("-O3", "-std=c++17"), "rs43_1742_rows.cpp",
                              rt.SYNTH, end)
    all_cases, pins = score_cases(end)
    return grade_cases(all_cases, pins, end)


def grade_cases(all_cases, pins, end):
    assert set(all_cases) == set(pins)
    metrics = {}
    for tag, (paths, selection, spec) in all_cases.items():
        values = rt.read(rt.at(pins[tag]))
        detail = summaries(values["rows"], values)
        if spec:
            with read_answer(spec) as answer:
                detail.update(compare(tag, paths, selection, answer, values, end))
        metrics[tag] = detail

    target_rows = [row for tag, case in metrics.items() if tag not in (CONTROL, EARLY_EN)
                   for row in case["targets"] if row["pilot_target"]]
    success = sum(row["suspect"] and row["synth_rank"] <= 8 for row in target_rows)
    separated = [int(x) for x, row in metrics[CONTROL]["suspect_scores"].items() if row["separated"]]
    passed = bool(target_rows) and 2 * success >= len(target_rows) and not separated
    assert awake() < end
    top8_all = sum(row["synth_rank"] <= 8 for row in target_rows)
    return rt.checkpoint("STAGE1", status="PASS" if passed else "PILOT_GATE_FAILED",
                         cases=metrics, counts=dict(top8=success, targets=len(target_rows),
                                                    top8_including_non_suspects=top8_all),
                         shuffle_separated=separated, development_engine_trials=[],
                         eligible_for_freeze=passed)


def grade_saved():
    rt.setup()
    end = rt.read(rt.OUT / "ld1719_STAGE1_START.json")["deadline_awake"]
    assert awake() < end
    seal = rt.read(rt.OUT / "PILOT_SCORES.json")
    assert seal["status"] == "SEALED_LOCALLY_BEFORE_COMPARISON"
    manifest = rt.read(rt.at(seal["rule"]))
    assert manifest["rule"] == grammar()
    for spec in manifest["code"]:
        if not spec["path"].endswith("pilot.py"):
            rt.verify(spec)
    all_cases = cases()
    for tag, (paths, selection, _) in all_cases.items():
        frozen = manifest["cases"][tag]
        assert [rt.at(frozen[key]) for key in ("packet", "root")] == list(paths)
        assert frozen["proposal"] == selection["proposal"]
    return grade_cases(all_cases, seal["scored"], end)


if __name__ == "__main__":
    grade_saved() if sys.argv[1:] == ["--grade-saved"] else pilot()

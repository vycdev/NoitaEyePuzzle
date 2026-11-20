"""Run the opened 31-card development panel after the frozen pilot passes."""
from pathlib import Path

from ds1484_packets import replay
from lb1394_common import awake
from lg1522_common import LABELS, OUT, checkpoint, remaining
from lg1522_pipeline import (HYBRID_SECONDS, PIN_SECONDS, SPEC, answer, case_input, export_case,
                             grade_view, load_spec, pin, prepare_view, read, resolve_views,
                             seal, search, setup)

# Preserve both English plants and the shuffle if the budget requires a cut.
ORDER = ("en0", "fi0", "null", "fi1")
CLOSE_RESERVE = 360
ROOT_SECONDS = 90
PAIR_SECONDS = ROOT_SECONDS + HYBRID_SECONDS


def finish_grades(views, references):
    return {tag: grade_view(summary, data, references[tag])
            for tag, (summary, data) in views.items()}


def originals(pilot, deadline):
    tags = [tag for tag in ORDER if tag != pilot]
    exported, prepared = {}, {}
    drops = []
    entry_allowance = len(tags) * PAIR_SECONDS + 2 * PIN_SECONDS + CLOSE_RESERVE
    if remaining() < entry_allowance + 2 * PIN_SECONDS:
        drops.append("truth-removed views")
    if remaining() < entry_allowance:
        drops.append("shuffle pinned re-solve")
    if remaining() < entry_allowance - PIN_SECONDS:
        drops.append("fi1")
        tags.remove("fi1")
    for tag in tags:
        if remaining() < PAIR_SECONDS + CLOSE_RESERVE:
            raise TimeoutError(f"Insufficient awake time for required case {tag}")
        entry = export_case(tag, case_input(tag), deadline)
        streams = search(entry, tag, deadline)
        exported[tag] = (entry, streams)
        prepared[tag] = prepare_view(entry, streams, tag,
                                     skip_pin=(tag == "null" and "shuffle pinned re-solve" in drops))
        checkpoint(f"DEV_{tag.upper()}_HYBRIDS", status="REAPED", entry=entry, hybrids=streams)
    resolved = resolve_views(prepared, deadline)
    return resolved, exported, drops


def controls(picks, exported, drops, deadline):
    if "truth-removed views" in drops:
        return {}, None
    if remaining() < ((len(picks) + 1) // 2) * PIN_SECONDS + CLOSE_RESERVE:
        drops.append("truth-removed views")
        return {}, None
    refs, prepared = {}, {}
    for tag in picks:
        entry, streams = exported[tag]
        key = answer(tag)
        reference = replay(case_input(tag).packet(), key)
        name = tag + "_removed"
        refs[name] = key
        prepared[name] = prepare_view(entry, streams, name, filter_reference=reference)
    resolved = resolve_views(prepared, deadline)
    if not resolved:
        return {}, None
    commit = seal("REMOVED_SEAL", {tag: summary for tag, (summary, _) in resolved.items()},
                  spec=pin(SPEC), removal_rule="Drop any original hybrid input within 20 letters of the planted text.")
    return finish_grades(resolved, refs), commit


def main():
    setup()
    spec = load_spec()
    pilot = spec["pilot"]
    initial = read(OUT / "STAGE2.json")
    assert initial["status"] == "PASS" and initial["case"] == pilot
    deadline = awake() + remaining() - CLOSE_RESERVE
    checkpoint("STAGE3_START", status="RUNNING", spec=pin(SPEC), stage_deadline_awake=deadline)
    resolved, exported, drops = originals(pilot, deadline)
    commit = seal("DEV_SEAL", {tag: summary for tag, (summary, _) in resolved.items()},
                  pilot=pin(OUT / "PILOT_SEAL.json"), spec=pin(SPEC), budget_drops=drops)
    rows = finish_grades(resolved, {tag: answer(tag) for tag in resolved})
    rows[pilot] = initial["grade"]
    original_pilot = read(OUT / "PILOT_SEAL.json")["cases"][pilot]
    exported[pilot] = (original_pilot["entry"], original_pilot["hybrids"])
    picks = [tag for tag in LABELS[:-1] if tag in rows and rows[tag]["pick"]]
    removed, control_commit = controls(picks, exported, drops, deadline)
    shuffle = rows["null"]
    silent = not shuffle["pick"] and shuffle["readable"] == 0 and shuffle["evaluable"]
    not_run = sorted(set(LABELS) - set(rows))
    passes = sum(row["qualifies"] for row in rows.values())
    wrong = sum(row["wrong_pick"] for row in (*rows.values(), *removed.values()))
    usable = all(row["evaluable"] for row in (*rows.values(), *removed.values()))
    result = "PASS" if passes >= 3 and not wrong and silent and usable else (
        "FAIL" if usable and not not_run and "shuffle pinned re-solve" not in drops else "INCOMPLETE")
    checkpoint("STAGE3", status=result, cases=rows, passes=passes, wrong_picks=wrong, shuffle_silent=silent,
               truth_removed=removed, not_run=not_run, budget_drops=drops, pushed_seal_commit=commit,
               pushed_removed_seal_commit=control_commit, spec=pin(SPEC))
    print(result, flush=True)


if __name__ == "__main__":
    main()

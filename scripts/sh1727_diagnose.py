"""Compare graded misses with their planted keys and audit matched proposals."""

from ft1578_runtime import awake, environment, read, verify
from h43_1607_packets import shuffle_checks
from nj1606_common import CUTS_960, decode, protected_positions, replay
from sh1727_panel import OUT, install_clock
import sh1723_run as panel
from ss1686_moves import prefix_hits, used_rows


def load(spec):
    return read(panel.checked(spec))


def checks_before_answers():
    grade = read(OUT / "S2_GRADES.json")
    assert grade is not None, "Grading must precede the diagnostics"
    commits = {tag: panel.published(OUT / f"DECISION_{tag}.json") for tag in panel.ORDER}
    assert grade["decision_commits"] == commits
    return grade


def compare(packet, truth, guess, supplied, full):
    wrong_slots = [i for i, (a, b) in enumerate(zip(guess["q"], truth["q"], strict=True)) if a != b]
    wrong_rows = [x for x in full if guess["T"][x] != truth["T"][x]]
    absent_rows = [x for x in full if truth["T"][x] not in guess["rankings"][x]]
    return dict(supplied_hits=prefix_hits(packet, guess), wrong_reset_slots=wrong_slots,
                wrong_used_rows=wrong_rows, wrong_supplied_rows=sorted(supplied.intersection(wrong_rows)),
                absent_rows=absent_rows, absent_supplied_rows=sorted(supplied.intersection(absent_rows)))


def cross_replay(packet, truth, names, rows):
    key = dict(q=names, T=rows)
    hits = prefix_hits(packet, key)
    text = decode(packet, key) if hits == 960 else None
    correct = None
    if text is not None:
        replay(packet, key | {"plaintext": text}, "L1249")
        correct = sum(x == y for a, b in zip(text, truth["plaintext"], strict=True)
                      for x, y in zip(a, b, strict=True))
    return dict(supplied_hits=hits, legal_full_replay=correct is not None, correct=correct)


def coordinate_mode(packet, truth, guess):
    """Test the unique slot relabeling implied by the two named reset decks."""
    n = packet["n"]
    where = {glyph: slot for slot, glyph in enumerate(guess["q"])}
    relabel = [where[glyph] for glyph in truth["q"]]
    moved_readers = [slot for slot in packet["sites"] if relabel[slot] != slot]
    wrong_conjugates = []
    exercised = sorted({x for body in truth["plaintext"] for x in body[:-1]})
    for x in exercised:
        actual, proposed = truth["T"][x], guess["T"][x]
        if any(relabel[(actual[slot] + 1) % n] != (proposed[relabel[slot]] + 1) % n for slot in range(n)):
            wrong_conjugates.append(x)
    return dict(reader_slots_moved=moved_readers, exercised_rows=len(exercised),
                nonconjugate_used_rows=wrong_conjugates,
                is_reader_preserving_relabeling=not (moved_readers or wrong_conjugates))


def component_oracles(packet, truth, guess, supplied, full):
    summary = compare(packet, truth, guess, supplied, full)
    stored_only = [want if want in guess["rankings"][x] else guess["T"][x]
                   for x, want in enumerate(truth["T"])]
    return summary | dict(
        planted_rows=cross_replay(packet, truth, guess["q"], truth["T"]),
        planted_names=cross_replay(packet, truth, truth["q"], guess["T"]),
        planted_names_and_stored_rows=cross_replay(packet, truth, truth["q"], stored_only),
        coordinate_mode=coordinate_mode(packet, truth, guess),
    )


def diagnose():
    grade = checks_before_answers()
    config = read(OUT / "SEALED_INPUTS.json")
    selection_spec = read(OUT / "SELECTIONS.json")
    starts = load(selection_spec["start_checkpoints"])
    rank_oracle = (read(OUT / "S2_MISS_ORACLE.json") or {}).get("rows", {})
    misses = {tag for tag, row in grade["plants"].items() if not row["qualifies"]}
    panel.checkpoint("STAGE2_DIAGNOSTICS_START", 2, status="RUNNING", misses=sorted(misses))
    summaries, details = None, {}
    for tag in sorted(misses | {"en0"}):
        assert awake() < panel.deadline(2) - 180
        packet = load(config["inputs"][tag]["packet"])
        truth = load(config["evaluator_commitments"][tag])
        assert replay(packet, truth, "L1249")["letters"] == 1027
        pinned = dict(packet["moves"]).keys()
        supplied = set(used_rows(packet)) - pinned
        full = sorted({x for body in truth["plaintext"] for x in body[:-1]} - pinned)
        selection = selection_spec["cases"][tag]
        selected = load(selection["proposal"])
        frozen_start_rows = []
        for index in range(16):
            start = starts[tag][str(index)]
            assert start["status"] == "FINISHED"
            guess = load(start["proposal"])
            row = compare(packet, truth, guess, supplied, full)
            assert row["supplied_hits"] == start["hits"] == guess["prefix_hits"]
            frozen_start_rows.append(dict(index=index, selected=index == selection["index"],
                                          joint_key_exact=not (row["wrong_reset_slots"] or row["wrong_used_rows"]),
                                          **row))
        if tag == "en0":
            summaries = dict(rows=frozen_start_rows, used_supplied=len(supplied), used_full=len(full),
                             names=packet["n"], selected=selection["index"])
        if tag not in misses:
            continue
        phases = read(OUT / f"DECISION_{tag}.json")["trials"]
        reranked = phases.get("v2", {}).get("reranked")
        observed = component_oracles(packet, truth, selected, supplied, full)
        rank_rows = rank_oracle.get(tag, {}).get("candidate_ranks", {})
        if rank_rows:
            for x in full:
                assert (rank_rows[str(x)]["stored_rank"] is None) == (x in observed["absent_rows"])
        details[tag] = dict(used_supplied=len(supplied), used_full=len(full), names=packet["n"],
                            selected=observed,
                            absent_full_menu_ranks={str(x): rank_rows[str(x)]["full_rank"]
                                                    for x in observed["absent_rows"]} if rank_rows else None,
                            reranked=component_oracles(packet, truth, load(reranked), supplied, full)
                            if reranked else None, starts=frozen_start_rows,
                            exact_joint_mode_starts=[s["index"] for s in frozen_start_rows if s["joint_key_exact"]],
                            max_supplied_hits=max(s["supplied_hits"] for s in frozen_start_rows),
                            min_wrong_used_rows=min(len(s["wrong_used_rows"]) for s in frozen_start_rows),
                            min_wrong_reset_names=min(len(s["wrong_reset_slots"]) for s in frozen_start_rows))
    panel.checkpoint("EN0_STARTS", 2, status="COMPLETE", **summaries)
    panel.checkpoint("STAGE2", 2, status="GRADED_AND_DIAGNOSED", grade=grade["status"],
                     qualified=grade["qualified"], misses=details,
                     mode_check="Compare the selected joint row/name assignment with the planted one across starts. "
                     "The unique slot relabeling implied by reset names must preserve the readers and conjugate "
                     "all used action rows to explain a difference solely by coordinates. Component swaps are "
                     "literal replays with one planted component and no further fitting or search.")


def without_timing(proposal):
    return proposal | {"stats": {k: v for k, v in proposal["stats"].items() if k != "seconds"}}


def audit_shuffle():
    checks_before_answers()
    stage_start = read(OUT / "S2_STAGE3_START.json")
    end = (stage_start["stage_deadline_awake"] if stage_start else
           min(awake() + 900, panel.deadline(2) - 150))
    assert awake() < end
    if stage_start is None:
        panel.checkpoint("STAGE3_START", 2, status="RUNNING", stage_deadline_awake=end)
    config = read(OUT / "SEALED_INPUTS.json")
    spec = read(OUT / "SELECTIONS.json")
    starts = load(spec["start_checkpoints"])
    tags = ("en0", "en-shuffle")
    packets = [load(config["inputs"][tag]["packet"]) for tag in tags]
    protected = protected_positions()
    evidence = config["construction"][tags[1]]
    findings = []
    decision_mismatches = []
    try:
        changed = shuffle_checks(*packets, CUTS_960, protected, evidence["messages"])
        assert changed == evidence["changed"] and len(protected) == evidence["protected_cells"], "Shuffle counts differ"
        assert sum(CUTS_960) == evidence["supplied"] == 960, "Supplied lengths differ"
        assert config["inputs"][tags[0]]["root"]["sha256"] == config["inputs"][tags[1]]["root"]["sha256"], "Root pins differ"
        assert packets[0]["ciphertext"] != packets[1]["ciphertext"], "Full ciphertext was duplicated"
        for index in range(16):
            assert awake() < end, "Stage 3 time limit"
            rows = [starts[tag][str(index)] for tag in tags]
            proposals = [load(row["proposal"]) for row in rows]
            weights = [verify(row["soft"]) for row in rows]
            hits = [prefix_hits(packet, guess) for packet, guess in zip(packets, proposals, strict=True)]
            assert hits == [row["hits"] for row in rows] == [guess["prefix_hits"] for guess in proposals], (index, hits)
            same = without_timing(proposals[0]) == without_timing(proposals[1])
            row = dict(index=index, supplied_hits=hits, same_proposal=same,
                       soft_equal=weights[0]["sha256"] == weights[1]["sha256"])
            if not same:
                row["different_proposal_stats"] = [{key: p["stats"][key] for key in ("iterations", "seconds")}
                                                   for p in proposals]
            findings.append(row)
        selected = []
        for tag in tags:
            index = min(range(16), key=lambda i: (-starts[tag][str(i)]["hits"], starts[tag][str(i)]["loss"], i))
            best = spec["cases"][tag]
            assert index == best["index"], (tag, index, best["index"])
            row = starts[tag][str(index)]
            assert row["proposal"] == best["proposal"] and row["soft"] == best["soft"], (tag, "Selection pin mismatch")
            decision = read(OUT / f"DECISION_{tag}.json")
            if decision["proposal"] != best["proposal"] or decision["packet"] != config["inputs"][tag]["packet"]:
                decision_mismatches.append(tag)
            selected.append(index)
        assert not decision_mismatches, ("Decision links differ", decision_mismatches)
        assert selected == [13, 13] and findings[13]["supplied_hits"] == [318, 318]
        assert findings[13]["soft_equal"] and findings[13]["same_proposal"]
    except (AssertionError, ValueError) as error:
        return panel.checkpoint("STAGE3", 2, status="AUDIT_FAILED", findings=findings,
                                reason=repr(error), decision_mismatches=decision_mismatches, regraded=False)
    return panel.checkpoint("STAGE3", 2, status="EXPECTED_MATCH", findings=findings, hidden_cells_changed=changed,
                            protected_cells=len(protected), supplied_positions=960, selected_starts=selected,
                            distinct_full_packets=True, identical_root_domains=True, regraded=False)


if __name__ == "__main__":
    environment(panel.WORK / "tmp")
    install_clock()
    diagnose()
    audit_shuffle()

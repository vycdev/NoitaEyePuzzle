"""Separate glyph-to-text influence, ranking influence and replay acceptance."""

import time
from collections import Counter

from adapters import ALPHABET, decode, encode, menu
from audit import (
    ARMS, OUTPUT, admissible, check_offered, compensation, fixture_raw, fixtures,
    legal_replacements, present_stub, reference_fields, registers, write_json,
)
from ranking_audit import groups, raise_score, score, select
from reference import Trace, changed_positions, physical_check


def planted_stub(arm, setting, chart, panels):
    """Make a frozen response before either received packet exists."""
    label = " ".join(str(entry).upper() for entry in setting)
    prompt = ("THE SUPPLIED RULE IS " + label + ". "
              "THE KEEPER SHUTS THE DOOR AND SETS DOWN THE LANTERN. ")
    assert set(prompt) <= set(ALPHABET)
    fixture = [fixture_raw(arm, p[0], setting, chart, p[1],
                           (prompt * 6)[:len(p[2])], p[3]) for p in panels]
    raws = [entry[0] for entry in fixture]
    texts = tuple(entry[1] for entry in fixture)
    metadata = registers(raws) if arm == "W170" else {}
    report = {"texts": texts, "fields": reference_fields(arm, texts, raws, setting, metadata),
              "claimed_admitted": True, "claimed_replay": True}
    return report, raws


def replay_agrees(arm, setting, chart, panels, report, received):
    return [encode(arm, p[0], setting, chart, text, raw[0]) == raw
            for p, text, raw in zip(panels, report["texts"], received)]


def replay_stress():
    receipt = {}
    for arm in ARMS:
        chart, panels = next(fixtures(arm))
        results = []
        for setting in menu(arm):
            stub, originals = planted_stub(arm, setting, chart, panels)
            perturbed = [raw.copy() for raw in originals]
            position = 12
            trace = Trace(arm, panels[0][0], setting, chart, originals[0][0])
            replacement = next(legal_replacements(originals[0], position, chart, trace.rank))
            perturbed[0][position] = replacement
            assert admissible(perturbed[0], chart, arm)
            assert all(present_stub(stub, packet) == stub for packet in (originals, perturbed))
            before = replay_agrees(arm, setting, chart, panels, stub, originals)
            after = replay_agrees(arm, setting, chart, panels, stub, perturbed)
            assert before == [True, True] and after == [False, True]
            actual = tuple(decode(arm, p[0], setting, chart, raw) for p, raw in zip(panels, perturbed))
            assert actual[1] == stub["texts"][1] and actual[0] != stub["texts"][0]
            assert replay_agrees(arm, setting, chart, panels, {"texts": actual}, perturbed) == before
            physical_check(perturbed[0], panels[0][0])
            results.append({"setting": setting, "intervention_raw_index": position,
                            "raw_before_after": [originals[0][position], replacement],
                            "actual_output_changes": changed_positions(stub["texts"][0], actual[0]),
                            "stub_replay_flags_before": before, "stub_replay_flags_after": after})
        receipt[arm] = results
    return receipt


def selector_controls(arm):
    ties = {}
    indirect = {}
    cases = Counter()
    for serial, (chart, panels) in enumerate(fixtures(arm)):
        settings = menu(arm)
        planting = settings[serial % len(settings)]
        raws = [fixture_raw(arm, p[0], planting, chart, *p[1:])[0] for p in panels]
        base = check_offered(arm, panels, chart, raws, registers(raws) if arm == "W170" else {})
        baseline = select(arm, [base, base])
        for group, (old_score, _, winner) in baseline.items():
            setting = settings[winner - 1]
            raw, panel = raws[0], panels[0]
            original, other = base[winner - 1][0]
            if group not in ties:
                trace = Trace(arm, panel[0], setting, chart, raw[0])
                witness, candidate, text = compensation(arm, panel[0], setting, chart, raw,
                                                        original, trace, None)
                pair = [candidate, raws[1]]
                revised = check_offered(arm, panels, chart, pair, registers(pair) if arm == "W170" else {},
                                        setting, (text, other))
                assert score(arm, revised[winner - 1][1]) == old_score
                cases["ties_attempted"] += 1
                selected = select(arm, [base, revised])[group]
                if selected == baseline[group]:
                    ties[group] = {"packet": serial + 1, "setting": setting, "score_and_winner": selected,
                                   "compensation": witness}
            if group not in indirect:
                candidate, text, _ = raise_score(arm, panel, chart, raw, original, setting)
                pair = [candidate, raws[1]]
                higher = check_offered(arm, panels, chart, pair, registers(pair) if arm == "W170" else {},
                                       setting, (text, other))
                frozen = [[(f"THE STORED PASSAGE FOR DRAW {draw + 1}, RULE {i + 1}.",) * 2
                           for i, _ in enumerate(settings)] for draw in range(2)]

                def hybrid(first, second):
                    return [[(utterances[i], field) for i, (_, field) in enumerate(rows)]
                            for utterances, rows in zip(frozen, (first, second))]

                source, follow = hybrid(base, base), hybrid(base, higher)
                assert [texts for rows in source for texts, _ in rows] == [
                    texts for rows in follow for texts, _ in rows]
                start_score, start_draw, start_index = select(arm, source)[group]
                new_score, new_draw, new_index = select(arm, follow)[group]
                assert start_draw == 1 and new_draw == 2 and new_score > start_score
                start_text = frozen[start_draw - 1][start_index - 1][0]
                finish_text = frozen[new_draw - 1][new_index - 1][0]
                assert start_text != finish_text
                indirect[group] = {"start_draw_setting": [start_draw, start_index],
                                   "end_draw_setting": [new_draw, new_index],
                                   "frozen_reports": [start_text, finish_text]}
        if set(ties) == set(indirect) == set(groups(arm)):
            break
    assert set(ties) == set(indirect) == set(groups(arm))
    return {"stable_ties_changes_in_text": ties, "selector_only_dependence": indirect, "counts": cases}


def main():
    start = time.monotonic()
    report = {"key_only_replay_collision": replay_stress(), "numeric_selection_controls": {
        arm: selector_controls(arm) for arm in ("W170", "W222", "W279")}}
    report["runtime_seconds"] = time.monotonic() - start
    print(write_json(OUTPUT / "response_controls.json", report), flush=True)


if __name__ == "__main__":
    main()

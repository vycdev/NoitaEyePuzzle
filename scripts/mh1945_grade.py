"""Read opened synthetic answers only after the prefix choices are sealed."""

from collections import Counter
import json
import sys

from cd1917_intake import audit, support
from ft1578_runtime import ROOT, pin, read, verify
from mh1945_intake import ARCHIVE, LANE, OUT, PILOT, checkpoint, inputs
from pf1937_release import clipped


def truth(tag):
    answer = read(ARCHIVE / "DRAWS.json")["answers"][tag]
    path = LANE / answer["path"]
    verify(answer, path)
    return read(path)["key"]


def regression():
    decision = read(OUT / "T4_REGRESSION_SEALED.json")
    wire = ROOT / decision["wire"]["path"]
    verify(decision["wire"], wire)
    fields = wire.read_text().splitlines()
    _, alphabet, _ = map(int, fields[0].split())
    q = list(map(int, fields[2].split()))
    fixed = {}
    for x, line in enumerate(fields[3:3 + alphabet]):
        mode, *row = map(int, line.split())
        if mode == 1:
            fixed[x] = row
    key = truth("T4")
    expected = read(ARCHIVE / "HELD_HANDOFF.json")["audit"]["T4"]
    slots = sum(g == h for g, h in zip(q, key["q"], strict=True))
    wrong = [x for x, row in fixed.items() if row != key["T"][x]]
    assert slots == expected["reset_slots_correct"] == 83
    assert wrong == expected["exact_move_mismatches"] == [3, 22]
    checkpoint("T4_REGRESSION", "PASS", correct_reset_slots=slots, wrong_moves=wrong,
               wire=decision["wire"], frontier=decision["status_at_frontier"],
               solver_cpu_seconds=decision["solver_cpu_seconds"])


def first_mismatched_read(packet, reset, fixed):
    """Trace the fixed path to the first read the frozen frontier cannot decode."""
    readers = {site: x for x, site in enumerate(packet["sites"])}
    for m, (cipher, known) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        deck = reset.copy()
        used = set()
        for t, (glyph, supplied) in enumerate(zip(cipher, known, strict=True)):
            site = deck.index(glyph)
            x = readers.get(site)
            if x is None or supplied is not None and x != supplied:
                return dict(message=m, tick=t, supplied=supplied, decoded=x,
                            glyph=glyph, site=site, rows=sorted(used))
            if x not in fixed:
                break
            used.add(x)
            rotated = deck[1:] + deck[:1]
            deck = [rotated[src] for src in fixed[x]]
    return None


def changes(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def preserves_replay(packet, plant, x, move):
    rows = plant["T"].copy()
    rows[x] = move
    try:
        audit(packet, plant | {"T": rows})
    except AssertionError:
        return False
    return True


def grade_case(tag, decision):
    packet, menu = inputs(tag)
    plant = truth(tag)
    audit(packet, plant)
    prefix = clipped(packet, PILOT[tag])
    text = [line[:PILOT[tag]] for line in plant["plaintext"]]
    verify(decision["choices"])
    classes = [json.loads(line) for line in (ROOT / decision["choices"]["path"]).read_text().splitlines()]
    assert len(classes) == decision["count"]
    old = read(ARCHIVE / ("DEV_D4.json" if tag == "D4" else f"HELD_{tag}.json"))
    trace_spec = old["trace"]
    trace_path = LANE / trace_spec["path"]
    verify(trace_spec, trace_path)
    backbone = read(trace_path)["backbone"]
    prefix_plant = plant | {"plaintext": text}
    audit(prefix, prefix_plant)
    used_rows = {x for line in text for x in line[:-1]}
    grade = dict(planted_rank=None, text_only_rank=None, exact_key_rank=None,
                 planted_handoff_rank=None, full_equivalent_handoff_rank=None)
    counts, conflicts = Counter(), Counter()
    reset_errors, text_errors = [], []
    same_profile = {}
    fixed_mismatches = {}
    forced_reset_mismatches = []
    first_conflict_trace = None
    for entry in classes:
        chosen = {field: entry[field] for field in ("q", "T", "plaintext")}
        audit(prefix, chosen)
        rank = entry["rank"]
        counters = dict(plaintext=sum(changes(a, b) for a, b in zip(chosen["plaintext"], text, strict=True)),
                        reset=changes(chosen["q"], plant["q"]))
        text_errors.append(counters["plaintext"])
        reset_errors.append(counters["reset"])
        fixed = {x: chosen["T"][x] for x in entry["fixed_rows"]}
        wrong = {x for x, move in fixed.items() if move != plant["T"][x]}
        if rank == 1:
            forced_reset_mismatches = [p for p in backbone["slots"] if chosen["q"][p] != plant["q"][p]]
            fixed_mismatches = {x: dict(
                support=support(fixed[x]), planted_support=support(plant["T"][x]),
                single_row_prefix_equivalent=preserves_replay(prefix, prefix_plant, x, fixed[x]),
                single_row_full_equivalent=preserves_replay(packet, plant, x, fixed[x]))
                for x in sorted(wrong)}
            assert all(not row["single_row_full_equivalent"] or row["single_row_prefix_equivalent"]
                       for row in fixed_mismatches.values())
        state = entry["first_propagation"]["status"]
        counts[state] += 1
        same_profile[entry["first_propagation"]["wire"]["sha256"]] = state
        if state == "START_CONFLICT":
            explanation = first_mismatched_read(packet, chosen["q"], fixed)
            assert explanation is not None
            conflicts[explanation["message"], explanation["tick"]] += 1
            if rank == 1:
                first_conflict_trace = explanation
        if counters["plaintext"] == 0 and grade["text_only_rank"] is None:
            grade["text_only_rank"] = rank
        if counters["plaintext"] == counters["reset"] == 0 and grade["planted_rank"] is None:
            grade["planted_rank"] = rank
        if chosen["q"] == plant["q"] and chosen["T"] == plant["T"] and grade["exact_key_rank"] is None:
            grade["exact_key_rank"] = rank
        if counters["reset"] == 0 and not wrong and grade["planted_handoff_rank"] is None:
            grade["planted_handoff_rank"] = rank
        if state == "COMPLETE" and grade["full_equivalent_handoff_rank"] is None:
            # Step 1878 witnesses keep the text, reuse the fixed rows, and
            # fill the rest with the plant's rows. A failed witness is scoped.
            moves = [fixed.get(x, row) for x, row in enumerate(plant["T"])]
            try:
                audit(packet, dict(q=chosen["q"], T=moves, plaintext=plant["plaintext"]))
            except AssertionError:
                pass
            else:
                grade["full_equivalent_handoff_rank"] = rank
    sums = lambda c: dict(first=c[0], best=min(c), worst=max(c)) if c else None
    return {k: v for k, v in decision.items() if k != "choices"} | grade | dict(
        depth=PILOT[tag], first_propagation_counts=dict(counts),
        distinct_wire_propagation_counts=dict(Counter(same_profile.values())),
        first_conflicts=[dict(message=m, tick=t, classes=n) for (m, t), n in sorted(conflicts.items())],
        first_conflict_trace=first_conflict_trace,
        fixed_wrong_moves=fixed_mismatches, fixed_wrong_reset_slots=forced_reset_mismatches,
        prefix_applied_planted_rows_outside_menu=[x for x in sorted(used_rows) if plant["T"][x] not in menu[x]],
        reset_errors=sums(reset_errors), plaintext_errors=sums(text_errors),
        choices_sha256=decision["choices"]["sha256"])


def pilot():
    decision = read(OUT / "STAGE1_SEALED.json")
    assert decision["status"] == "SEALED" and set(decision["cases"]) == set(PILOT)
    text_seal = read(OUT / "STAGE1_TEXT_SEALED.json")
    if text_seal is None:
        return
    assert text_seal["status"] == "SEALED" and set(text_seal["cases"]) == set(PILOT)
    cases = {tag: grade_case(tag, row) for tag, row in decision["cases"].items()}
    text_only = {tag: grade_case(tag, row) for tag, row in text_seal["cases"].items()}
    top16 = [tag for tag in ("T1", "T3", "T4") if cases[tag]["planted_rank"] in range(1, 17)]
    checkpoint("STAGE1", "PASS" if len(top16) >= 2 else "GATE_CLOSED", required_top16=2, top16=top16,
               solver_cpu_seconds=round(sum(row["solver_cpu_seconds"] for row in
                                            (*cases.values(), *text_only.values())), 6),
               cases=cases, text_classes=text_only, sealed=pin(OUT / "STAGE1_SEALED.json"),
               text_sealed=pin(OUT / "STAGE1_TEXT_SEALED.json"))


if __name__ == "__main__":
    {"regression": regression, "pilot": pilot}[sys.argv[1]]()

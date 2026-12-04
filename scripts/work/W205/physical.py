"""Independent remove/insert reenactment and unanimous forecast audit."""

from anchors import DOSES
from common import HOLD, SIZE, oracle
from replay import complete_deck


def independent_frontier(cribs, wire, menu, budget):
    fits = {}
    for index, schedule in enumerate(menu):
        if index % 64 == 0:
            budget.check()
        conflict, rows = oracle.scan(cribs, wire, schedule, SIZE)
        if conflict is None:
            fits[index] = rows
    return fits


def literal_map(slot_ids, glyphs):
    forward, reverse = {}, {}
    for slot, glyph in zip(slot_ids, glyphs):
        forward.setdefault(slot, glyph)
        reverse.setdefault(glyph, slot)
        if forward[slot] != glyph or reverse[glyph] != slot:
            return None
    return forward


def literal_witness(cribs, calibration, text, wire, schedule, slot_ids, labels, counts):
    horizon = len(wire)
    deck = complete_deck((slot, glyph, None) for slot, glyph in labels.items())
    assert sorted(deck) == list(range(SIZE))
    for tokens, expected in zip(cribs, calibration):
        assert oracle.trace(tokens, deck, schedule)[0] == expected
        counts["cells"] += len(tokens)
    emitted, _ = oracle.trace(text[:horizon + HOLD], deck, schedule)
    assert emitted[:horizon] == wire
    counts["cells"] += horizon
    counts["witnesses"] += 1
    unused = sorted(set(range(SIZE)) - set(labels.values()))
    possibilities = []
    for i, slot in enumerate(slot_ids[horizon:]):
        if slot in labels:
            assert emitted[horizon + i] == labels[slot]
            possibilities.append({emitted[horizon + i]})
        else:
            for extreme in {unused[0], unused[-1]}:
                alternative = deck.copy()
                old = alternative.index(extreme)
                alternative[old], alternative[slot] = alternative[slot], alternative[old]
                projected, _ = oracle.trace(text[:horizon + i + 1], alternative, schedule)
                assert projected[:horizon] == wire and projected[-1] == extreme
                counts["extreme_checks"] += 1
            possibilities.append({unused[0], unused[-1]})
    return possibilities


def collapse(witnesses):
    votes = [set() for _ in range(HOLD)]
    for row in witnesses:
        for choices, cell in zip(votes, row):
            choices.update(cell)
    return [next(iter(options)) if len(options) == 1 else None for options in votes]


def audit(packet, reported, menu, budget, counts):
    cribs, calibration = packet["cribs"], packet["calibration"]
    fits = independent_frontier(cribs, calibration, menu, budget)
    observed = {idx: {slot: glyph for slot, glyph, _ in rows} for idx, rows in fits.items()}
    assert observed == {index: dict(values) for index, values in packet["fits"]}
    counts["calibration_trials"] += len(menu)
    for horizon, wire in packet["targets"]:
        actual = reported[str(horizon)]
        for arm, kind, n in DOSES:
            budget.check()
            anchors = packet[kind][:n] if kind else []
            if len(anchors) != n:
                assert actual[arm] is None
                continue
            kept = [[] for _ in packet["candidates"]]
            all_options = [[] for _ in kept]
            for idx, base in fits.items():
                schedule = menu[idx]
                for name, tokens in enumerate(packet["candidates"]):
                    ids, _ = oracle.trace(tokens[:horizon + HOLD], range(SIZE), schedule)
                    pairs = [*(row[:2] for row in base), *anchors]
                    anchor_slots, anchor_glyphs = zip(*pairs)
                    labels = literal_map((*ids[:horizon], *anchor_slots), (*wire, *anchor_glyphs))
                    counts["candidate_trials"] += 1
                    if labels is None:
                        continue
                    kept[name].append(idx)
                    all_options[name].append(literal_witness(
                        cribs, calibration, tokens, wire, schedule, ids, labels, counts,
                    ))
            assert actual[arm] == {
                "schedules": kept, "candidate_consensus": [collapse(rows) for rows in all_options],
                "joint_consensus": collapse(row for rows in all_options for row in rows),
            }


def historical_endpoint(cribs, wire, wrong, target, schedule, horizon):
    conflict, _ = oracle.scan([*cribs, wrong], [*wire, target], schedule, SIZE)
    assert conflict is not None and conflict[1] == len(cribs) * len(cribs[0]) + horizon
    rejected, bindings = oracle.scan([*cribs, wrong[:horizon]], [*wire, target[:horizon]], schedule, SIZE)
    assert rejected is None
    deck = complete_deck(bindings)
    assert oracle.trace(wrong[:horizon], deck, schedule)[0] == target[:horizon]
    return {"schedule": schedule, "prefix": horizon, "conflict": conflict}

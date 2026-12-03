"""Verify the full supplied charts and score every sparse-control edit again."""

from collections import Counter
import hashlib
import json
from time import perf_counter

from followup_replay import equality_prefix
from replay import CONTROL_ROWS, ORDER, OUT, ROOT, full_edges, matched_positions, window


def verify_chart(bodies, edit, marker, pair, arm, cardinality):
    row = edit["row"]
    _, bounds = next(item for item in CONTROL_ROWS if item[0] == row)
    tagged = edit["tag_side"]
    focal = bounds[tagged]
    opposite = bounds[1 - tagged]
    panel, a, b = focal
    seq = bodies[panel]
    other, c, d = opposite
    supplied = dict(edit["chart"])
    backward = {v: k for k, v in supplied.items()}
    assert set(supplied) == set(backward) == set(range(83))
    assert len(set(seq[a:b])) == cardinality and marker in seq[a:b]
    assert [supplied[g] for g in seq[a:b]] == bodies[other][c:d]
    assert [backward[g] for g in bodies[other][c:d]] == seq[a:b]
    direction = edit["direction"]
    edge = b if direction == "right" else a - 1
    sign = 1 if direction == "right" else -1
    edit_index, marker_index = edit["edit_index"], edit["marker_index"]
    deletion = (edit_index - edge) * sign
    assert 0 <= deletion < 8 and edit["tagged_panel"] == panel
    assert seq[marker_index] == marker
    if arm != "ordinary":
        assert seq[marker_index + 1:marker_index + 3] == pair
    clean = edit["clean_flank"]
    inserted = edit["carrier_inserted"]
    if arm == "predecessor":
        assert edit_index == marker_index - 1 and inserted not in seq[a:b]
    else:
        assert marker_index == edit_index and inserted == marker
    recorded_tagged = [seq[edge + sign * i] for i in range(8)]
    new = [*clean[:deletion], inserted, *clean[deletion:]][:8]
    assert recorded_tagged == new
    far_edge = d if sign == 1 else c - 1
    recorded_reference = [bodies[other][far_edge + sign * i] for i in range(8)]
    assert [backward[g] for g in recorded_reference] == clean[:8]
    return set(pair) <= set(seq[a:b]), (panel, edit_index)


def grade(bodies, marker, pair, true_positions, relaxed):
    hits = 0
    wins = []
    predecessor_trials = predecessor_wins = paired_marker_wins = 0
    arb_trials = arb_wins = examined = 0
    for _, bounds in CONTROL_ROWS:
        panel_pair = tuple(sorted(x[0] for x in bounds))
        registered = full_edges(*(bodies[panel][a:b] for panel, a, b in bounds))
        for direction in ("left", "right"):
            flanks = window(bodies, bounds, direction)
            if relaxed:
                baseline = equality_prefix(registered, list(zip(*flanks)), None)[0]
            else:
                baseline = len(matched_positions(*flanks, registered))
            for side, (panel, _, _) in enumerate(bounds):
                source = bodies[panel]
                frontier = min(len(flanks[side]) - 1, len(flanks[1 - side]))
                legal = set()
                repairs = set()
                for position, _ in flanks[side]:
                    examined += 1
                    trimmed = [[entry for entry in end if s != side or entry[0] != position]
                               for s, end in enumerate(flanks)]
                    possible = [i for i, _ in trimmed[side][:frontier]]
                    crossed = [i for i in possible if (i > position) == (direction == "right")]
                    if not crossed or len(possible) < baseline + 2:
                        continue
                    legal.add(position)
                    if relaxed:
                        n, known, _, _ = equality_prefix(registered, list(zip(*trimmed)), None)
                        aligned = [cells[side][0] for cells in list(zip(*trimmed))[:n]]
                    else:
                        decoded = matched_positions(*flanks, registered, (side, position))
                        n = len(decoded)
                        known = len({
                            (bodies[bounds[0][0]][i], bodies[bounds[1][0]][j])
                            for i, j in decoded
                        })
                        aligned = [sites[side] for sites in decoded]
                    if n >= baseline + 2 and known >= 2 and any(i in crossed for i in aligned):
                        repairs.add(position)
                tagged = [
                    i for i in legal if i >= 24 and source[i] == marker
                    and source[i + 1:i + 3] == pair
                ]
                if not tagged:
                    continue
                hits += len(tagged)
                arb_trials += len(legal)
                arb_wins += len(repairs)
                for index in tagged:
                    if index in repairs:
                        wins.append((panel_pair, (panel, index)))
                    if index - 1 in legal:
                        predecessor_trials += 1
                        predecessor_wins += index - 1 in repairs
                        paired_marker_wins += index in repairs
    distinct = any(a != b and p != q for a, p in wins for b, q in wins)
    locations = {site for _, site in wins}
    correct = len(locations & true_positions)
    arb = len(wins) * arb_trials > arb_wins * hits
    pred = not predecessor_trials or paired_marker_wins > predecessor_wins
    call = distinct and arb and pred
    return {"marker_calls": len(locations), "correct_sites": correct, "two_distinct_pairs": distinct,
            "passes_arbitrary": arb, "passes_predecessor": pred, "call": call,
            "exact": bool(call and correct >= 2)}, examined


def main():
    begun = perf_counter()
    receipt = json.loads((OUT / "sparse.json").read_text())
    bulk = receipt["bulk"]
    packet_path = ROOT / bulk["path"]
    assert packet_path.stat().st_size == bulk["bytes"]
    cohorts = {}
    coverage = {}
    case_order = Counter()
    replays = Counter()
    digest = hashlib.sha256()
    with packet_path.open("rb") as stream:
        for line in stream:
            digest.update(line)
            packet = json.loads(line)
            law, marker, pair = packet["law"], packet["marker"], packet["pair"]
            assert packet["case"] == case_order[law]
            case_order[law] += 1
            summary = cohorts.setdefault(law, {})
            for arm, view in packet["arms"].items():
                bodies = view["bodies"]
                assert set(bodies) == set(ORDER[6:])
                assert all(a != b for body in bodies.values() for a, b in zip(body, body[1:]))
                truth = set()
                covered = []
                for edit, d in zip(view["edits"], (22, 25, 26)):
                    witnessed, site = verify_chart(bodies, edit, marker, pair, arm, d)
                    truth.add(site)
                    covered.append(witnessed)
                    replays["physical_edits"] += 1
                if arm == "collision":
                    assert covered == packet["covered"]
                    coverage.setdefault(law, Counter())[sum(covered)] += 1
                effects = summary.setdefault(arm, {})
                for kind in ("strict", "relaxed"):
                    outcome, masks = grade(bodies, marker, pair, truth, kind == "relaxed")
                    assert outcome == packet["scores"][arm][kind]
                    effects.setdefault(kind, Counter()).update(outcome)
                    replays["masks"] += masks
                replays["arm_packets"] += 1
    assert digest.hexdigest() == bulk["sha256"]
    assert set(cohorts) == set(receipt["laws"])
    for law, results in cohorts.items():
        assert case_order[law] == receipt["cases_per_law"]
        assert results == receipt["laws"][law]["summary"]
        assert sorted(coverage[law].items()) == [tuple(rec) for rec in receipt["laws"][law]["covered_pair_by_count"]]
    (OUT / "sparse_replay.json").write_text(json.dumps(replays, sort_keys=True) + "\n")
    print(json.dumps({**replays, "seconds": perf_counter() - begun}))


if __name__ == "__main__":
    main()

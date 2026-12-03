"""Fresh planted graph to calibrate the strict W084 topology diagnostic."""
from __future__ import annotations

import argparse
from collections import Counter
import itertools
import json
import random

import conditioned_depths
import histogram_null
import replay
import slots

CAP = 1024
COUNT = 64


def plant_motif(bodies, members, start_range, rng, diverse):
    n = rng.randint(25, 29)
    motif = rng.sample(range(slots.GLYPHS), n)
    if diverse:
        for _ in range(1024):
            points = rng.sample(range(n), 6)
            ties = list(zip(points[::2], points[1::2]))
            if all(abs(a - b) > 1 for a, b in ties):
                break
        else:
            raise RuntimeError("Repeat layout choice cap")
        for a, b in ties:
            motif[b] = motif[a]
    else:
        motif[-3:] = [motif[3], motif[1], motif[0]]
    starts = rng.sample(start_range, len(members))
    for j, s in zip(members, starts):
        row = bodies[j]
        end = s + n
        assert end <= len(row)
        row[s:end] = [(v + j + 1) % slots.GLYPHS for v in motif]
        if row[s - 1] == row[s]:
            row[s - 1] = rng.choice([v for v in range(83) if v not in (row[s - 2], row[s])])
        if end < len(row) and row[end] == row[end - 1]:
            forbidden = {row[end - 1]}
            if end + 1 < len(row):
                forbidden.add(row[end + 1])
            row[end] = rng.choice([v for v in range(83) if v not in forbidden])
    return {"members": list(zip(members, starts)), "length": n}


def generate(offset, diverse):
    heads = random.Random(840701 + offset)
    profiles = random.Random(840702 + offset)
    tails = random.Random(840703 + offset)
    motifs = random.Random(840704 + offset)
    counts, packets = Counter(), []
    for proposal in range(1, CAP + 1):
        counts["proposals"] += 1
        head = heads.randrange(slots.GLYPHS)
        made = conditioned_depths.profiles(profiles)
        if made is None:
            counts["profile_collision"] += 1
            continue
        prefixes, roles = made
        if any(head == p[0] or any(x == y for x, y in zip(p, p[1:])) for p in prefixes):
            counts["opening_double"] += 1
            continue
        bodies = [
            list(p + slots.no_double(tails, length - len(p), p[-1]))
            for p, length in zip(prefixes, slots.LENGTHS)
        ]
        a, b, c = motifs.sample(roles[0][1], 3)
        singletons = sorted(set(range(9)) - set(roles[0][1]) - set(roles[1][1]))
        clique = roles[1][1] + [motifs.choice(singletons)]
        insertions = [
            plant_motif(bodies, [a, b], range(28, 36), motifs, diverse),
            plant_motif(bodies, [b, c], range(66, 70), motifs, diverse),
            plant_motif(bodies, clique, range(36, 66), motifs, diverse),
        ]
        if slots.inventory(head, bodies) != slots.GLYPHS:
            counts["missing_inventory"] += 1
            continue
        record = slots.packet_record(proposal, head, bodies)
        record["depth_groups"] = roles
        record["insertions"] = insertions
        packets.append(record)
        if len(packets) == COUNT:
            break
    return counts, packets


def truth(record):
    known = set()
    for insertion in record["insertions"]:
        n = insertion["length"]
        for (i, s), (j, t) in itertools.combinations(insertion["members"], 2):
            assert s != t
            left, right = record["bodies"][i][s:s + n], record["bodies"][j][t:t + n]
            assert len(left) == len(right) == n
            assert replay.equal_kernel(left, right) and replay.repeat_labels(left) == 3
            assert all(x != y for x, y in zip(left, right))
            known.add(tuple(sorted((i, j))))
    assert len(known) == 8
    return known


def cross_aliases(record, row, truth_edges):
    def containing_motif(body, start, span):
        for i, insertion in enumerate(record["insertions"]):
            for j, left in insertion["members"]:
                if j == body and left <= start and start + span <= left + insertion["length"]:
                    return i
        return None

    extra = aliases = 0
    for i, j, hit in row["pair_witnesses"]:
        if (i, j) in truth_edges or "nonliteral" not in hit:
            continue
        extra += 1
        s, t, n = hit["nonliteral"]
        a, b = containing_motif(i, s, n), containing_motif(j, t, n)
        aliases += a is not None and b is not None and a != b
    return extra, aliases


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--diverse", action="store_true")
    args = parser.parse_args()
    offset = 10 if args.diverse else 0
    name = "graph_power_diverse" if args.diverse else "graph_power"
    counts, planted = generate(offset, args.diverse)
    rng = random.Random(840705 + offset)
    shuffled = []
    caps = []
    for parent in planted:
        control, calls, _ = histogram_null.match(parent, rng)
        counts["shuffle_draws"] += sum(calls)
        if control is None:
            caps.append(parent["proposal"])
            continue
        control["depth_groups"] = parent["depth_groups"]
        shuffled.append(control)
    cohorts = {"graph_planted": planted, "graph_shuffled": shuffled}
    scores, summaries = {}, {}
    truth_edges = extra_edges = recorded_aliases = 0
    for arm, cohort in cohorts.items():
        scores[arm] = []
        for pos, record in enumerate(cohort):
            row = conditioned_depths.grade(record, pos)
            scores[arm].append(row)
            if arm == "graph_planted":
                edges = {(a, b) for a, b, witness in row["pair_witnesses"] if "nonliteral" in witness}
                known = truth(record)
                assert known <= edges and row["zero_pairs"] >= 8
                truth_edges += len(known)
                false, aliases = cross_aliases(record, row, known)
                extra_edges += false
                recorded_aliases += aliases
        rows = scores[arm]
        proposed = [{"inventory": slots.GLYPHS, "opening": True} for _ in rows]
        summaries[arm] = slots.summarize(arm, proposed, rows, COUNT)
        for key in ("graph", "graph_linked", "sharp_hit"):
            summaries[arm][key] = sum(row[key] for row in rows)
    sealed = slots.seal_packets(name, cohorts)
    receipt = {"seed_range": [840701 + offset, 840705 + offset], "carrier_cap": CAP,
               "counts": counts, "shuffle_caps": caps, "truth_edges_replayed": truth_edges,
               "summary": summaries, "scores": scores, "packets": sealed}
    if args.diverse:
        same_layout = slots.load_packets("graph_power")["graph_planted"]
        base = json.loads((slots.RESULTS / "graph_power.json").read_text())["scores"]["graph_planted"]
        assert len(base) == len(same_layout)
        earlier = [cross_aliases(record, row, truth(record))
                   for record, row in zip(same_layout, base)]
        receipt.update({"extra_nonliteral_edges": extra_edges,
                        "recorded_cross_motif_aliases": recorded_aliases,
                        "same_layout_extra_edges": sum(x for x, _ in earlier),
                        "same_layout_recorded_cross_motif_aliases": sum(y for _, y in earlier)})
    slots.save_json(slots.RESULTS / f"{name}.json", receipt)
    print(json.dumps({k: v for k, v in receipt.items() if k != "scores"}, indent=2))


if __name__ == "__main__":
    main()

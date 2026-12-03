"""Intersect chart-free endpoint declarations across independent synthetic carriers."""

import argparse
import hashlib
import random
from collections import Counter
from itertools import product

import boundary_screen as sc
from audit import literal_source, mask_contains, mismatch_counts
from frontier import maximize
from scripts.work.W154.replay import coordinate_graph, graph_summary

PUBLIC = sc.WORK / "replicated_public.json"
PRIVATE = sc.WORK / "replicated_truth.json"
SEALED = sc.WORK / "replicated_sealed.json"
OUTPUT = sc.RESULTS / "replicated_geometry.json"
CHECKPOINTS = (1, 2, 4, 8)
ARMS = ("two", "one")
REPLICAS = 8
ATTEMPTS = 16


def protocol_pin():
    section = sc.NOTE.read_text().split("### Follow-up 6 — Ask whether independent copies with shared geometry resolve the endpoints\n", 1)[1]
    section = section.split("\n## Results\n", 1)[0].split("\n### Follow-up ", 1)[0]
    return hashlib.sha256(section.encode()).hexdigest()


def generate():
    received, groups = [], []
    menu = sc.plant_menu()
    for setting, periods in enumerate(sc.PERIODS):
        for occurrence in range(8):
            group = setting * 8 + occurrence
            absent = 2 - group % 2
            geom = random.Random(202612031820000 + group)
            tracts = [geom.choice(menu) for _ in range(2)]
            shifts = [b - a for a, b, _ in tracts]
            group_counts = []
            for replica in range(REPLICAS):
                for attempt in range(ATTEMPTS):
                    seed = 202612031821000 + 128 * group + 16 * replica + attempt
                    sample = sc.draw(menu, seed, absent, tracts)
                    if sample is not None:
                        break
                group_counts.append({"replica": replica, "attempts": attempt + 1, "kept": sample is not None})
                if sample is None:
                    continue
                _, bank, sources, match = sample
                for arm in ARMS:
                    source = sources[arm]
                    rows, chart = sc.encode(source, periods, (0, 0, 0), seed)
                    received.append(({"rows": rows, "tuple": periods, "shifts": shifts},
                                     {"group": group, "tuple_index": setting, "replica": replica,
                                      "seed": seed, "arm": arm, "absent": None if arm == "two" else absent,
                                      "tracts": tracts, "source": source, "bank": bank,
                                      "chart": chart, "match": match}))
            groups.append({"group": group, "tracts": tracts, "tuple": periods, "counts": group_counts})
    random.Random(202612031829999).shuffle(received)
    sc.write(PUBLIC, [{"id": n, **public} for n, (public, _) in enumerate(received)])
    sc.write(PRIVATE, {"groups": groups, "packets": [
        {"id": n, **truth} for n, (_, truth) in enumerate(received)]})
    return {"groups": len(groups), "packets": len(received),
            "attempts": sum(r["attempts"] for g in groups for r in g["counts"])}


def menus(shifts):
    return tuple(tuple(w for w in sc.plant_menu() if w[1] - w[0] == shift) for shift in shifts)


def first_mask(rows, periods, available):
    slots = [sc.prior.prior.inverse_slots(row, period) for row, period in zip(rows, periods)]

    def add(state, receiver, window):
        a, b, width = window
        state.add_copy(slots[0][a:a + width], slots[receiver][b:b + width], (0, width), 0)

    mask = 0
    left, right = available
    for i, first in enumerate(left):
        prefix = sc.prior.prior.Closure(83)
        add(prefix, 1, first)
        if prefix.summarize()["rejected"]:
            continue
        for j, second in enumerate(right):
            joint = sc.prior.prior.Closure(83)
            joint.parents = prefix.parents.copy()
            add(joint, 2, second)
            if not joint.summarize()["rejected"]:
                mask |= 1 << (i * len(right) + j)
    return mask


def seal():
    packets = []
    tested = 0
    for packet in sc.read(PUBLIC):
        available = menus(packet["shifts"])
        mask = first_mask(packet["rows"], packet["tuple"], available)
        packets.append({"id": packet["id"], "mask": mask})
        tested += len(available[0]) * len(available[1])
    sc.write(SEALED, {"public": sc.digest(PUBLIC), "protocol": protocol_pin(), "packets": packets})
    return {"packets": len(packets), "closed_pairs": tested, "sealed": sc.digest(SEALED)}


def graph_mask(rows, periods, available):
    chart = [(None,) * 3] * 83
    legs = []
    for row, local_menu in enumerate(available):
        edges = []
        for window in local_menu:
            pair = [None, None]
            pair[row] = window
            edge_sets, _ = coordinate_graph(rows, periods, pair, chart)
            edges.append(edge_sets[row])
        legs.append(edges)
    mask = 0
    for i, edge_sets in enumerate(product(*legs)):
        if not graph_summary(edge_sets)["rejected"]:
            mask |= 1 << i
    return mask


def verify_draws(cases, group_truth):
    base_menu = sc.plant_menu()
    for group in group_truth:
        index = group["group"]
        rng = random.Random(202612031820000 + index)
        tracts = [base_menu[rng.randrange(len(base_menu))] for _ in range(2)]
        assert list(map(list, tracts)) == group["tracts"]
        for replica in group["counts"]:
            rep = replica["replica"]
            assert 0 < replica["attempts"] <= ATTEMPTS
            for num in range(replica["attempts"]):
                seed = 202612031821000 + 128 * index + 16 * rep + num
                candidate = sc.draw(base_menu, seed, 2 - index % 2, tracts)
                assert (candidate is not None) == (replica["kept"] and num + 1 == replica["attempts"])
            for arm in ARMS:
                assert (rep in cases.get((index, arm), {})) == replica["kept"]
            if not replica["kept"]:
                continue
            _, bank, sources, match = candidate
            for arm in ARMS:
                truth = cases[index, arm][rep]["truth"]
                assert truth["seed"] == seed and truth["match"] == match
                assert truth["bank"] == list(map(list, bank))
                assert truth["source"] == [[list(cell) for cell in row] for row in sources[arm]]


def verify():
    public, truths, sealed = map(sc.read, (PUBLIC, PRIVATE, SEALED))
    assert sealed["public"] == sc.digest(PUBLIC) and sealed["protocol"] == protocol_pin()
    assert len(public) == len(truths["packets"]) == len(sealed["packets"])
    cohorts = {}
    replayed = 0
    permutation_checks = 0
    for packet, truth, score in zip(public, truths["packets"], sealed["packets"]):
        assert packet["id"] == truth["id"] == score["id"]
        group, replica, arm = truth["group"], truth["replica"], truth["arm"]
        rows, periods = packet["rows"], packet["tuple"]
        assert periods == list(sc.PERIODS[truth["tuple_index"]])
        assert packet["shifts"] == [b - a for a, b, _ in truth["tracts"]]
        source = literal_source(rows, periods, truth["chart"], tuple(map(tuple, truth["bank"])))
        assert source == [list(map(tuple, row)) for row in truth["source"]]
        mismatches = mismatch_counts(source, truth["tracts"])
        absent = truth["absent"]
        assert absent == (None if arm == "two" else 2 - group % 2)
        assert [bool(n) for n in mismatches] == [absent == 1, absent == 2]
        available = menus(packet["shifts"])
        assert [list(m) for m in available] == [
            [w for w in sc.GEOMETRIES if w[2] <= 18 and w[1] - w[0] == shift and mask_contains(w, "hinted")]
            for shift in packet["shifts"]]
        independent = graph_mask(rows, periods, available)
        assert independent == score["mask"]
        replayed += len(available[0]) * len(available[1])
        if group % 8 == 0 and replica == 0:
            mapping = random.Random(202612031830000 + packet["id"]).sample(range(83), 83)
            renamed = [[mapping[label] for label in row] for row in rows]
            assert graph_mask(renamed, periods, available) == first_mask(renamed, periods, available) == independent
            permutation_checks += 1
        members = cohorts.setdefault((group, arm), {})
        assert replica not in members
        members[replica] = {"truth": truth, "mask": independent}

    verify_draws(cohorts, truths["groups"])
    summary = {k: Counter() for k in CHECKPOINTS}
    records = []
    for group in truths["groups"]:
        tracts = tuple(map(tuple, group["tracts"]))
        group_id = group["group"]
        available = menus([b - a for a, b, _ in tracts])
        pair_catalog = list(product(*available))
        universe = (1 << len(pair_catalog)) - 1
        scores = {}
        for arm in ARMS:
            records_by_replica = cohorts.get((group_id, arm), {})
            scores[arm] = {}
            common = universe
            surviving = set(pair_catalog)
            for replica in range(REPLICAS):
                if replica not in records_by_replica:
                    break
                packet_mask = records_by_replica[replica]["mask"]
                common &= packet_mask
                surviving &= {pair for i, pair in enumerate(pair_catalog) if packet_mask >> i & 1}
                prefix = replica + 1
                if prefix not in CHECKPOINTS:
                    continue
                assert surviving == {pair for i, pair in enumerate(pair_catalog) if common >> i & 1}
                maximal = maximize(surviving)
                if arm == "two":
                    assert tracts in surviving
                    summary[prefix]["unique_exact"] += maximal == [tracts]
                    summary[prefix]["true_maximal"] += tracts in maximal
                    summary[prefix]["true_scored"] += 1
                else:
                    summary[prefix]["control_survives"] += bool(surviving)
                    summary[prefix]["control_scored"] += 1
                scores[arm][prefix] = {"survivor_count": len(surviving), "frontier": maximal}
        records.append({"group": group_id, "tuple": group["tuple"], "tracts": tracts,
                        "menu_size": len(pair_catalog), "checkpoints": scores})
    last = summary[REPLICAS]
    qualified = (last["true_scored"] == last["control_scored"] == 48
                 and last["unique_exact"] >= 40 and last["control_survives"] <= 4)
    output = {"groups": len(records), "wire_pairs_replayed": replayed,
              "permutation_checks": permutation_checks, "prefixes": summary,
              "qualified_at_eight": qualified, "pins": {path.name: sc.digest(path) for path in (PUBLIC, PRIVATE, SEALED)}}
    sc.write(OUTPUT, {**output, "records": records, "draws": truths["groups"]})
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal", "verify"))
    args = parser.parse_args()
    sc.run_stage(f"replicated_{args.stage}", {"generate": generate, "seal": seal, "verify": verify}[args.stage])

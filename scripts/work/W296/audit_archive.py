"""Replay signed supports, subset coverage, and occurrence/placement witnesses."""

from collections import Counter
import json
from time import process_time

from abelian import signed_witness
from algebra import cancel_witness, pair_count, xor_columns
from geometry_width import literal_replay
from inputs import GLYPHS, RESULTS, configurations, eyes, save
from scopes import lift


def read(name):
    return json.loads((RESULTS / name).read_text())


def subset_truth(row_count):
    width = 1 << row_count
    all_masks = (1 << width) - 1
    patterns = []
    for row in range(row_count):
        run = 1 << row
        block = ((1 << run) - 1) << run
        size = run * 2
        while size < width:
            block |= block << size
            size *= 2
        patterns.append(block)
    return all_masks, patterns


def subset_truth_count(row_count, conflicts, survivors):
    all_masks, contains = subset_truth(row_count)
    no = yes = 0
    for kept in conflicts:
        clause = all_masks
        for row in kept:
            clause &= contains[row]
        no |= clause
    for kept in survivors:
        clause = all_masks
        for row, pattern in enumerate(contains):
            if row not in kept:
                clause &= all_masks ^ pattern
        yes |= clause
    assert (no | yes) == all_masks and (no & yes) == 0
    return bin(yes).count("1")


def core_frontiers(physical, catalogue, passages, count):
    reports = read("frontier.json")["eyes"]
    for trim, arm in reports.items():
        available = {i for i, a in enumerate(physical)
                     if int(trim) <= a.offset < passages[a.row].length - int(trim)}
        for obstruction in arm["minimal_obstructions"]:
            rows = set(obstruction["rows"])
            ids = {i for i in available if physical[i].row in rows}
            cancel_witness(physical, ids, obstruction["incidences"], obstruction["pair"])
            count["shared_frontier_supports"] += 1
        total = subset_truth_count(len(passages), [x["rows"] for x in arm["minimal_obstructions"]],
                                    arm["maximal_survivors"])
        assert total == sum(v[1] for v in arm["by_retained_rows_excluded_then_surviving"].values())
        count["frontier_configurations"] += arm["menus"]

    grid = [(int(item["row"][1:]) - 1, item["offset"],
             [(c["panel"], c["body"], c["label"]) for c in item["cells"]])
            for item in catalogue["incidences_by_id"]]
    lifted, nodes = lift(grid, "panel")
    node_index = {(p, label): i for i, (p, _, label) in enumerate(nodes)}
    for trim, arm in read("scoped_frontier.json")["eyes"].items():
        available = {i for i, a in enumerate(physical)
                     if int(trim) <= a.offset < passages[a.row].length - int(trim)}
        for field in ("xor", "abelian"):
            r = arm[field]
            total = subset_truth_count(len(passages), [x["rows"] for x in r["minimal_obstructions"]],
                                        r["maximal_survivors"])
            assert total == sum(v[1] for v in r["excluded_and_survived_by_retained_size"].values())
            count["frontier_configurations"] += r["menu"]
            for obstruction in r["minimal_obstructions"]:
                rows = set(obstruction["rows"])
                ids = {i for i in available if physical[i].row in rows}
                pair = [node_index[obstruction["panel"], g] for g in obstruction["glyphs"]]
                if field == "xor":
                    cancel_witness(lifted, ids, obstruction["support"], pair)
                else:
                    signed_witness(lifted, ids, dict(obstruction["support"]), *pair)
                count["scoped_frontier_supports"] += 1


def physical_capacity(physical, catalogue, passages, count):
    geometries = read("geometry_width.json")["atlas_geometry_only"]
    repairs = read("cell_repair.json")["physical_position_bounds"]
    for (trim, omitted, ids), g, r in zip(configurations(physical, passages), geometries, repairs):
        assert g["trim_from_each_end"] == r["trim_from_each_end"] == trim
        assert g["omitted_row"] == r["omitted_row"] == (None if omitted < 0 else passages[omitted].name)
        if g["witnessed"]:
            layout = [(physical[i].row, physical[i].offset,
                       tuple((c["panel"], c["body"]) for c in catalogue["incidences_by_id"][i]["cells"]))
                      for i in ids]
            tags = {(p, at): v for p, at, v in g["tags"]}
            masks = {int(row): value for row, value in g["row_masks"].items()}
            assert literal_replay(layout, tags, masks) == len(ids)
            count["geometry_incidence_replays"] += len(ids)
        used = set()
        for witness in r["witnesses"]:
            cancel_witness(physical, set(ids), witness["incidences"], witness["glyphs"])
            actual = {(c["panel"], c["trigram"]) for i in witness["incidences"]
                      for c in catalogue["incidences_by_id"][i]["cells"]}
            assert actual == set(map(tuple, witness["physical_trigrams"])) and not actual & used
            used.update(actual)
            count["disjoint_position_witnesses"] += 1


def main():
    begin = process_time()
    passages, _, physical, catalogue = eyes()
    stored = read("physical.json")
    assert json.loads(json.dumps(catalogue)) == stored
    count = Counter()
    a = read("abelian.json")["eye"]
    x = read("eye.json")["branches"]
    assert len(a) == len(x) == 38
    for (_, _, ids), signed, binary in zip(configurations(physical, passages), a, x):
        assert signed["trim_from_each_end"] == binary["trim_from_each_end"]
        assert signed["omitted_row"] == binary["omitted_row"]
        groups = [c["glyphs"] for c in signed["classes"]]
        assert groups == [c["glyphs"] for c in binary["xor"]["classes"]] == binary["z83"]["classes"]
        assert pair_count(groups) == signed["forced_pairs"]
        for group, info in zip(groups, signed["classes"]):
            assert len(info["anchor_to_each_later_glyph"]) == len(group) - 1
            for b, support in zip(group[1:], info["anchor_to_each_later_glyph"]):
                signed_witness(physical, set(ids), dict(support), group[0], b)
                count["archived_signed_anchors"] += 1
    core_frontiers(physical, catalogue, passages, count)
    physical_capacity(physical, catalogue, passages, count)

    if (RESULTS / "boundary_propagation.json").exists():
        for report in read("boundary_propagation.json")["results"]:
            if report["status"] != "witnessed":
                continue
            length = report["length"]
            starts = report["starts_by_row"]
            assert len(starts) == len(passages) and starts.count(-1) <= 1
            ids = [i for i, a in enumerate(physical) if starts[a.row] >= 0
                   and starts[a.row] <= a.offset < starts[a.row] + length]
            assert ids == report["kept_incidence_ids"]
            assert not xor_columns(physical, GLYPHS, len(passages), ids[::-1])[1]
            count["refined_boundary_incidence_replays"] += len(ids)

    close = read("close_checks.json")
    zero = close["zero_omission_length_seven"]
    if zero["status"] == "witnessed":
        begins = zero["witness_starts"]
        assert len(begins) == len(passages) and all(0 <= start <= p.length - 7 for start, p in zip(begins, passages))
        ids = [i for i, a in enumerate(physical) if begins[a.row] <= a.offset < begins[a.row] + 7]
        assert len(ids) == 7 * len(passages) and ids == zero["witness_incidences"]
        assert not xor_columns(physical, GLYPHS, len(passages), ids[::-1])[1]
        count["all_row_boundary_incidence_replays"] = len(ids)

    for trim in (0, 4):
        r = read(f"repeat_trim{trim}.json")
        release = {tuple(r["optional_positions"][i]) for i in r["released"]}
        number = 1
        for group in close["repeat_release_symmetry"][str(trim)]["fully_exchangeable_repeat_groups"]:
            ids = set(map(tuple, group))
            definitions = {(p, label) for p, _, label in ids}
            assert len(ids) == len(group) and len(definitions) == 1
            by_label = {(p, i, letter) for p, i, letter in map(tuple, r["optional_positions"])
                        if (p, letter) in definitions}
            assert ids == by_label and len(ids - release) == 1
            number *= len(ids)
            count["repeat_symmetry_group_replays"] += 1
        assert number == close["repeat_release_symmetry"][str(trim)]["multiplicity_lower_bound"]

    data = {"verified": dict(count), "cpu_seconds": process_time() - begin}
    save("archive_audit.json", data)
    print(data)


if __name__ == "__main__":
    main()

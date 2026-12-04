"""Run and archive the W296 qualification, Eye menu and certificate replay."""

import argparse
import json
import resource
from time import monotonic, process_time

from algebra import cancel_witness, pair_count, set_bits, verify_xor, verify_z83, xor_columns
from inputs import ATLAS, GLYPHS, RESULTS, atlas_passages, configurations, eyes, save
from qualify import large_controls, tiny_control


def run_qualification():
    passages = atlas_passages(ATLAS.read_text())
    return {"tiny": tiny_control(), "shape_matched": large_controls(passages)}


def run_eye():
    with (RESULTS / "qualification.json").open() as handle:
        q = json.load(handle)
    assert q["tiny"]["equation_subsets"] == 2 ** 14
    assert len(q["shape_matched"]["packets"]) == 72

    passages, arrows, physical, catalogue = eyes()
    branches = []
    for trim, omitted, ids in configurations(arrows, passages):
        rank, groups, traces = verify_xor(arrows, physical, GLYPHS, len(passages), ids, ids[::-1])
        z_rank, z_groups = verify_z83(arrows, physical, GLYPHS, len(passages), ids, ids[::-1])
        active = GLYPHS + len(passages) - (omitted != -1)
        branches.append({
            "trim_from_each_end": trim,
            "omitted_row": None if omitted == -1 else passages[omitted].name,
            "incidences_retained": len(ids),
            "xor": {
                "rank": rank, "active_nullity": active - rank,
                "forced_pairs": pair_count(groups),
                "classes": [
                    {"glyphs": group, "anchor_to_each_later_glyph": [list(set_bits(t)) for t in t_group]}
                    for group, t_group in zip(groups, traces)
                ],
            },
            "z83": {
                "rank": z_rank, "active_nullity": active - z_rank,
                "forced_pairs": pair_count(z_groups), "classes": z_groups,
            },
        })

    assert len(branches) == 38
    save("physical.json", catalogue)
    return {"branches": branches, "registered_rows": len(passages), "eye_incidences": len(arrows)}


def replay_eye():
    passages, _, physical, fresh_catalogue = eyes()
    stored_catalogue = json.loads((RESULTS / "physical.json").read_text())
    # Tuples are serialized as lists in the archive.
    assert json.loads(json.dumps(fresh_catalogue)) == stored_catalogue
    cases = json.loads((RESULTS / "eye.json").read_text())["branches"]
    assert len(cases) == 38
    checked_anchors = checked_pairs = 0
    for (trim, omitted, ids), case in zip(configurations(physical, passages), cases):
        assert case["trim_from_each_end"] == trim
        assert case["omitted_row"] == (None if omitted == -1 else passages[omitted].name)
        assert case["incidences_retained"] == len(ids)
        active = GLYPHS + len(passages) - (omitted != -1)
        rank, groups = xor_columns(physical, GLYPHS, len(passages), ids[::-1])
        x = case["xor"]
        assert x["rank"] == rank and x["active_nullity"] == active - rank
        assert x["forced_pairs"] == pair_count(groups)
        assert [c["glyphs"] for c in x["classes"]] == groups
        kept = set(ids)
        for entry in x["classes"]:
            group = entry["glyphs"]
            paths = [set(), *map(set, entry["anchor_to_each_later_glyph"])]
            assert len(paths) == len(group)
            for i, left in enumerate(group):
                for j, right in enumerate(group[i + 1:], i + 1):
                    cancel_witness(physical, kept, sorted(paths[i] ^ paths[j]), (left, right))
                    checked_pairs += 1
                    checked_anchors += i == 0
        z_rank, z_groups = verify_z83(physical, physical, GLYPHS, len(passages), ids, ids[::-1])
        z = case["z83"]
        assert z == {"rank": z_rank, "active_nullity": active - z_rank,
                     "forced_pairs": pair_count(z_groups), "classes": z_groups}
    return {
        "archive_configurations": len(cases), "physical_aligned_incidences": len(physical),
        "physical_eye_coordinate_slots": 6 * len(physical),
        "direct_anchor_witnesses": checked_anchors, "direct_pair_witnesses": checked_pairs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualification", "eye", "replay"))
    stage = parser.parse_args().stage
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    wall, cpu = monotonic(), process_time()
    task = {"qualification": run_qualification, "eye": run_eye, "replay": replay_eye}[stage]
    result = task()
    result["timing"] = {"elapsed_seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}
    save(stage + ".json", result)
    print(stage, result["timing"])


if __name__ == "__main__":
    main()

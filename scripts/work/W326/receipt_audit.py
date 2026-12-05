"""Re-encrypt every compact primary witness and attest source/input boundaries."""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path


WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
ALLOWED_FILES = {
    ROOT / "scripts/corpus.py",
    ROOT / "scripts/latin_homophonic_search.py",
    ROOT / "scripts/work/W170/plants.py",
    ROOT / "scripts/work/W279/row_pairs.py",
    ROOT / "notes/work/WORK_W326.md",
}
ALLOWED_FILES.update(ROOT / f"scripts/work/{arm}/{name}.py"
                     for arm in ("W004", "W170", "W222", "W279")
                     for name in ("trial", "replay"))
ALLOWED_DIRECTORIES = (WORK, ROOT / "results/work/W326", ROOT / "generated/work_W326")
OBSERVED = set()


def audit_open(event, args):
    if event != "open" or isinstance(args[0], int):
        return
    path = Path(args[0]).resolve()
    if not path.is_relative_to(ROOT):
        return
    if path not in ALLOWED_FILES and not any(path.is_relative_to(d) for d in ALLOWED_DIRECTORIES):
        raise AssertionError(f"source boundary violation: {path.relative_to(ROOT)}")
    OBSERVED.add(path)


sys.addaudithook(audit_open)

from adapters import ADAPTERS, ROOT, decode, encode, menu
from audit import ARMS, BULK, NOTE, OUTPUT, admissible, fixture_raw, fixtures, ordinary, write_json
from corpus import triangles
from reference import Trace, changed_positions, physical_check


def pin(path):
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def same_shape_replay(arm, geom, setting, chart, raw, original, witness):
    changed = list(original)
    positions = witness["output_indices"]
    assert "".join(original[i] for i in positions) == witness["output_before"]
    assert positions == sorted(set(positions)) and len(positions) == len(witness["output_after"])
    for i, char in zip(positions, witness["output_after"]):
        changed[i] = char
    text = "".join(changed)
    rebuilt = encode(arm, geom, setting, chart, text, raw[0])
    indices = witness["raw_indices"]
    assert changed_positions(raw, rebuilt) == indices
    assert [raw[i] for i in indices] == witness["raw_before"]
    assert [rebuilt[i] for i in indices] == witness["raw_after"]
    assert len(indices) == 1
    assert ordinary(text, arm) - ordinary(original, arm) == witness["ordinary_delta"]

    swaps = ADAPTERS["W222"].replay
    old_rows = swaps.scatter(raw, geom.stencil)
    new_rows = swaps.scatter(rebuilt, geom.stencil)
    affected_pupils = {(r, c) for r, (a, b) in enumerate(zip(old_rows, new_rows))
                       for c, (old, new) in enumerate(zip(a, b)) if old != new}
    assert affected_pupils and affected_pupils <= set(geom.sites[indices[0]])
    assert [entry["value"] for entry in triangles(old_rows)] == raw
    assert [entry["value"] for entry in triangles(new_rows)] == rebuilt
    assert admissible(rebuilt, chart, arm)


def audit_primary():
    main = json.loads((OUTPUT / "primary_all.json").read_text())
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    assert hashlib.sha256(protocol.encode()).hexdigest() == main["protocol_sha256"]
    assert pin(BULK / "synthetic_stubs_all.json") == main["stub_examples"]
    assert tuple(main["scope"]) == ARMS
    tally = []
    for arm, summary in zip(ARMS, main["arms"]):
        receipt_path = OUTPUT / f"{arm.lower()}.json"
        assert summary["receipt"] == pin(receipt_path)
        receipt = json.loads(receipt_path.read_text())
        declared = menu(arm)
        assert tuple(tuple(row["setting"]) for row in receipt["settings"]) == declared
        packets = list(fixtures(arm))
        assert len(packets) == len(receipt["packets"]) == 12
        for (chart, panels), shape in zip(packets, receipt["packets"]):
            assert chart == tuple(shape["chart"])
            assert [p[1] for p in panels] == shape["frames"]
            assert [list(p[0].widths) for p in panels] == shape["physical_widths"]
        totals = Counter()
        for setting, row in zip(declared, receipt["settings"]):
            counts = row["counts"]
            assert counts["known_key_panels"] == 24 and counts["score_compensated_pairs"] == 12
            assert counts["point_mutations"] == sum(len(p[0].row_ids) - 1
                                                    for _, panels in packets for p in panels)
            assert counts["point_mutations"] == counts["point_ordinary_ties"] + counts["point_ordinary_changes"]
            assert set(row["witnesses"]) == set(row["roles"])
            assert row["roles"]["first_mutable"] == len(packets) * 2
            baseline = {}
            for witness in row["witnesses"].values():
                serial, leg = witness["packet"] - 1, witness["panel"] - 1
                chart, panels = packets[serial]
                p = panels[leg]
                if (serial, leg) not in baseline:
                    baseline[serial, leg] = fixture_raw(arm, p[0], setting, chart, *p[1:])
                raw, text, _ = baseline[serial, leg]
                same_shape_replay(arm, p[0], setting, chart, raw, text, witness)
                totals["replayed_point_roles"] += 1
            chart, panels = packets[0]
            p = panels[0]
            raw, text, trace = fixture_raw(arm, p[0], setting, chart, *p[1:])
            frame = row["frame_and_marker"]
            assert raw[0] == frame["raw_before"]
            changed_frame = [frame["raw_after"], *raw[1:]]
            amended = decode(arm, p[0], setting, chart, changed_frame)
            assert encode(arm, p[0], setting, chart, amended, changed_frame[0]) == changed_frame
            assert len(changed_positions(text, amended)) == frame["text_changes"]
            totals["replayed_frame_examples"] += 1
            if arm == "W004":
                assert counts["marker_rejected_by_decode"] == 24
            else:
                changed_marker = [raw[0], frame["direct_marker"]["replacement"], *raw[2:]]
                marker_text = decode(arm, p[0], setting, chart, changed_marker)
                assert encode(arm, p[0], setting, chart, marker_text, raw[0]) == changed_marker
                assert changed_positions(text, marker_text) == frame["direct_marker"]["output_indices"]
                totals["replayed_marker_examples"] += 1
            comp = row["score_compensation"]
            comp_raw = raw.copy()
            for index, old, newer in zip(comp["raw_indices"], comp["raw_before"], comp["raw_after"]):
                assert comp_raw[index] == old
                comp_raw[index] = newer
            comp_text = Trace(arm, p[0], setting, chart, raw[0]).decode(comp_raw)
            assert changed_positions(text, comp_text) == comp["changed_output_indices"]
            assert text != comp_text and ordinary(text, arm) == ordinary(comp_text, arm)
            assert encode(arm, p[0], setting, chart, comp_text, raw[0]) == comp_raw
            physical_check(comp_raw, p[0])
            hist = row["matched_histogram"]
            swapped = raw.copy()
            a, b = hist["raw_indices"]
            assert [raw[a], raw[b]] == hist["raw_before"]
            swapped[a], swapped[b] = raw[b], raw[a]
            swapped_text = decode(arm, p[0], setting, chart, swapped)
            assert changed_positions(text, swapped_text) == hist["output_indices"]
            assert encode(arm, p[0], setting, chart, swapped_text, raw[0]) == swapped
            totals["replayed_compensations"] += 1
            totals["replayed_histogram_controls"] += 1
        aggregate = sum((Counter(row["counts"]) for row in receipt["settings"]), Counter())
        assert aggregate == receipt["total"] == summary["total"]
        tally.append({"arm": arm, **totals})
    return tally


def check_other_receipts():
    admission = json.loads((OUTPUT / "admission.json").read_text())
    assert len(admission["reader_admission"]) == 8
    assert len(admission["decoder_admission"]) == 5
    output = json.loads((OUTPUT / "response_controls.json").read_text())
    assert sum(map(len, output["key_only_replay_collision"].values())) == 53
    assert all(len(entry["stable_ties_changes_in_text"]) == len(entry["selector_only_dependence"])
               for entry in output["numeric_selection_controls"].values())
    masked = json.loads((OUTPUT / "masked_controls.json").read_text())
    assert masked["W279"]["completed_draws"] == 6 and masked["W279"]["capped"]["draw_one_based"] == 7
    assert masked["W279-balanced"]["completed_draws"] == 39
    scores = json.loads((OUTPUT / "score_certificate.json").read_text())
    assert len(scores["W279"]) == 30
    assert all(sum(count for _, _, count in entry["histogram"]) == entry["total_legal_pairs"]
               for entry in scores["W279"])
    pupils = json.loads((OUTPUT / "pupils.json").read_text())
    full_total = 0
    for item in pupils["arms"]:
        pathway = item["arm"]
        artifact = OUTPUT / f"pupils_{pathway.lower()}.json"
        assert item["receipt"] == pin(artifact)
        separate = json.loads(artifact.read_text())
        assert separate["total"] == item["total"]
        nominated_total = sum(sum(role[-1] for role in entry["roles"]) for entry in separate["settings"])
        full_total += nominated_total
        assert nominated_total == len(menu(pathway)) * sum(map(sum, separate["synthetic_row_pair_lengths"])) * 3 * 4
    assert full_total == 133560
    faults = json.loads((OUTPUT / "partial_faults.json").read_text())
    assert sum(map(len, faults["arms"].values())) == 53
    assert all(not case["touched_interval"]["independent_exact_replay"]
               and case["disjoint_interval"]["independent_exact_replay"]
               for records in faults["arms"].values() for case in records)
    key_controls = json.loads((OUTPUT / "key_controls.json").read_text())
    assert sum(map(len, key_controls["frame_preserving_wrong_key"].values())) == 53
    full_carry = json.loads((OUTPUT / "finite_certificate.json").read_text())
    assert len(full_carry["W170"]["different_rank_labels"]) == 21
    assert len(full_carry["W279_full_width_propagation"]) == 8
    reproduction = json.loads((OUTPUT / "reproduction.json").read_text())
    assert reproduction["stub_bytes_identical"]
    assert tuple(reproduction["arm_receipts"]) == ARMS
    for pathway, entry in reproduction["arm_receipts"].items():
        assert entry["all_fields_except_runtime_equal"]
        observed = pin(BULK / "primary_reproduction/receipts" / f"{pathway.lower()}.json")
        assert observed == {"bytes": entry["bytes"], "sha256": entry["sha256"]}
    return {"physical_single_pupil_interventions": full_total, "score_roles": 30,
            "wrong_key_no_reframe_declarations": 53, "partial_substitution_declarations": 53}



def main():
    start = time.monotonic()
    report = {"primary_witnesses": audit_primary(), "cross_checks": check_other_receipts()}
    allowed_sources = sorted(path for path in ALLOWED_FILES if path.suffix == ".py")
    report["historical_source_hashes"] = {str(path.relative_to(ROOT)): pin(path) for path in allowed_sources}
    results = sorted(path for path in OUTPUT.iterdir() if path.name != "verification.json")
    assert all(path.is_file() for path in results)
    sizes = {path.name: pin(path) for path in results}
    assert all(value["bytes"] < 1024 ** 2 for value in sizes.values())
    assert sum(value["bytes"] for value in sizes.values()) < 5 * 1024 ** 2
    report["compact_artifacts"] = sizes
    report["audit_hook_paths"] = sorted(str(path.relative_to(ROOT)) for path in OBSERVED)
    report["runtime_seconds"] = time.monotonic() - start
    print(write_json(OUTPUT / "verification.json", report), report["runtime_seconds"], flush=True)
    print(report["primary_witnesses"], flush=True)


if __name__ == "__main__":
    main()

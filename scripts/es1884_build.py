"""Verify the committed Eye geometry and write the uncalibrated supply."""

from collections import defaultdict
from datetime import datetime, timezone
import csv
from io import StringIO
import json
import resource
import shutil
import time

from es1884_load import CELLS, INDEX, LENGTHS, NAMES, OUT, ROOT, WORK, digest, labels_for, pin, read
from es1884_rebuild import Detectors, WINDOW_FIELDS, rebuild
from fs1883_geometry import scan, trim

RECEIPTS = {
    "glyphs": "data/derived/trigrams.csv",
    "opening": "results/treescan_1875_20261126/ts1875_stage0.json",
    "fork": "results/forklang_1881_20261127/STAGE0.json",
    "window": "results/fieldshift_1883_20261127/STAGE0.json",
    "trim1761": "results/commtrim_1761_20261125/STAGE3.json",
    "soft": "results/postfork_1874_20261126/EYE_TIES.json",
    "header": "results/headerin_1827_20261126/STAGE3.json",
    "header_frame": "results/headerin_1827_20261126/STAGE0.json",
    "guard": "results/gapsupport_1861_20261126/gs1861_constraints.json",
    "guard_observed": "results/gapsupport_1861_20261126/gs1861_eye.json",
    "contract": "results/overlap_1251_20261110/REBUILT_CONTRACT.json",
    "contract_sensitivity": "results/overlap_1251_20261110/BACKGROUND_SENSITIVITY.json",
}


def write(path, data, *, compact=False):
    path = OUT / path
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, sort_keys=True, indent=None if compact else 2,
                               separators=(",", ":") if compact else None, allow_nan=False) + "\n")
    temp.replace(path)


def cpu():
    readings = [resource.getrusage(mode) for mode in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return sum(r.ru_utime + r.ru_stime for r in readings)


def check(stage=None):
    start = read(OUT / "START.json")
    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["uptime_anchor"]
    if elapsed >= start["awake_cap"]:
        raise TimeoutError("Step 1884 reached its 2.5-hour awake limit")
    if shutil.disk_usage(ROOT).free < 6 * 2**30:
        raise RuntimeError("Repository disk fell below 6 GiB")
    if stage is not None:
        events = [json.loads(line) for line in (OUT / "CLOCK.jsonl").read_text().splitlines()]
        entered = next((row["awake_seconds"] for row in events
                        if row["event"] == f"stage{stage}_start"), elapsed)
        if elapsed - entered >= start["stage_limits"][stage]:
            raise TimeoutError(f"Step 1884 stage {stage} reached its awake limit")
    return elapsed


def event(name, stage=None, **fields):
    elapsed = check(stage)
    row = dict(event=name, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(elapsed, 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)


def committed_rows(raw):
    table = defaultdict(dict)
    for row in csv.DictReader(StringIO(raw.decode())):
        name, p, value = row["message"], int(row["index"]), int(row["value"])
        assert name in NAMES and p not in table[name] and 0 <= value < 83
        assert value == int(row["digits_base5"], 5)
        table[name][p] = value
    assert tuple(len(table[name]) for name in NAMES) == tuple(n + 1 for n in LENGTHS)
    headers = [table[name][0] for name in NAMES]
    bodies = [[table[name][p] for p in range(1, n + 1)] for name, n in zip(NAMES, LENGTHS, strict=True)]
    return headers, bodies


def json_ready(value):
    return json.loads(json.dumps(value))


def partition_report(records, classes):
    chosen = [r for r in records if r["class"] in classes]
    labels = labels_for(chosen)
    conflicts = [r["cells"] for r in records if r["class"] == "fork"
                 and len({labels[INDEX[tuple(cell)]] for cell in r["cells"]}) == 1]
    groups = defaultdict(list)
    for cell, label in zip(CELLS, labels, strict=True):
        groups[label].append(cell)
    # Independent graph traversal checks the DSU results, including all isolates.
    adj = defaultdict(set)
    for r in chosen:
        if r["relation"] == "letter_equal":
            a, b = map(tuple, r["cells"])
            adj[a].add(b)
            adj[b].add(a)
    visited = set()
    for cell in CELLS:
        if cell in visited:
            continue
        group = {cell}
        todo = [cell]
        while todo:
            for peer in adj[todo.pop()] - group:
                group.add(peer)
                todo.append(peer)
        visited.update(group)
        assert group == set(groups[labels[INDEX[cell]]])
    largest = sorted(groups.values(), key=lambda g: (-len(g), g))
    return dict(classes=len(groups), non_singletons=sum(len(g) > 1 for g in largest),
                largest=[dict(size=len(g), cells=g) for g in largest[:10]],
                contradictions=len(conflicts), contradicted_forks=conflicts)


def build():
    started = cpu()
    check(1)
    raw = (ROOT / RECEIPTS["glyphs"]).read_bytes()
    pins = {label: pin(path, raw if label == "glyphs" else None) for label, path in RECEIPTS.items()}
    src = {label: read(ROOT / path) for label, path in RECEIPTS.items() if label != "glyphs"}
    eye_headers, rows = committed_rows(raw)
    tree = src["opening"]["geometry"]
    win = src["window"]
    windows = [{k: w[k] for k in ("id", *WINDOW_FIELDS)} for w in win["windows_with_offsets"]]
    detectors = Detectors()
    found = rebuild(rows, detectors, headers=eye_headers, archived_windows=windows)
    records = found["records"]
    pairs = json_ready(found["pairs"])
    scanned = scan(rows)
    guards = src["guard"]
    overlap = found["overlaps"]
    minimal = set(found["minimal"])
    unpruned, unpruned_calls = detectors.minimal_clauses(rows, windows, found["pairs"], prune=False)
    clause_ref = {tuple(r["not_all"]) for r in src["contract"]["selections"]["S3"]["copy_flag_clauses"]}
    gap_ref = {tuple(r["not_all"]): r for r in guards["guarded_copy_flag_conflicts"]}
    actual_soft = {tuple(map(tuple, r["cells"])) for r in records if r["class"] == "soft"}
    soft_ref = {tuple((NAMES.index(name), p) for name, p in r["cells"]) for r in src["soft"]["pairs"]}
    offset_points = [r for r in records if r["relation"] == "offset0_gap_fixed_points"]
    offset_ref = src["guard_observed"]["E1_W1_offset0_gaps"]
    check_1881 = (json.dumps(pairs, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()

    checks = dict(
        glyph_pin=pins["glyphs"] in win["pins"],
        body_hash=digest(rows) == tree["body_sha256"],
        opening_36=pairs == tree["pairs"] == win["opening_pairs"] == src["header_frame"]["pairs"],
        fork_1881=pin(WORK / "1881_virtual_geometry.json", check_1881)["sha256"]
        == src["fork"]["geometry_seal"]["sha256"],
        all_tree_nodes=found["tree"] == tree["splits"] == win["opening_tree"]
        == src["header_frame"]["openings"],
        independent_window_scan=scanned == found["hits"],
        trimmed_18=sorted(trim(scanned)) == sorted(map(tuple, win["trimmed_windows"]))
        == sorted(map(tuple, tree["trimmed_windows"])) == sorted(map(tuple, src["trim1761"]["trimmed"])),
        soft_15=actual_soft == soft_ref == {((i, p), (j, p)) for i, j, p in tree["ties"]},
        distinct_header_glyphs=eye_headers == [src["header_frame"]["first_glyphs"][n] for n in NAMES]
        and len(set(eye_headers)) == 9 and all(row[0] == src["header_frame"]["common_next"] for row in rows),
        header_clause=src["header"]["status"] == "PASS" and len([r for r in records if r["class"] == "header"])
        == sum(n for _, _, n in pairs),
        s3_clauses=minimal == clause_ref,
        s3_interaction_pruning=minimal == unpruned,
        gap_raw_clauses={ids for ids, v in overlap.items() if v["raw_copy_conflict"]} == gap_ref.keys()
        and all(overlap[ids]["disagreeing_arrows"] == ref["forward_witnesses"]
                and overlap[ids]["inverse_disagreeing_arrows"] == ref["inverse_witnesses"]
                and overlap[ids]["conflict_after_allowance"] == ref["even_after_three_shared_source_drops"]
                for ids, ref in gap_ref.items()),
        gap_spans=found["spans"] == src["guard_observed"]["all_offset0_reagreement_ge3"],
        gap_fixed_points=len(offset_points) == len(offset_ref) == len(guards["guarded_offset0_fixed_points"])
        and all(r["gap"] == q["span"] == c["gap"]
                and r["observed_glyphs"] == q["later_glyphs" if i == 0 else "shared_glyphs"]
                == c["later_observed_glyphs" if i == 0 else "shared_glyphs"]
                for i, (r, q, c) in enumerate(zip(offset_points, offset_ref, guards["guarded_offset0_fixed_points"]))))
    discrepancies = dict(
        failed_checks=[k for k, v in checks.items() if not v],
        missing_clauses=sorted(clause_ref - minimal), extra_clauses=sorted(minimal - clause_ref),
        missing_soft=sorted(soft_ref - actual_soft), extra_soft=sorted(actual_soft - soft_ref))
    profiles = {name: partition_report(records, classes) for name, classes in (
        ("opening_only", {"opening"}), ("opening_and_soft", {"opening", "soft"}),
        ("all_unweighted_equalities", {"opening", "window"}),
        ("all_unweighted_equalities_with_soft", {"opening", "window", "soft"}))}
    steps = {"opening": 1875, "fork": 1881, "window": 1883, "soft": 1874, "header": 1827,
             "guard": 1861, "guard_observed": 1861, "contract": 1251}
    for number, item in enumerate(records):
        source = item["class"]
        if item["relation"] == "not_all_literal_windows":
            source = "contract" if item["minimal_chart_conflict"] else "guard"
        elif item["relation"] == "offset0_literal_identity":
            source = "guard_observed"
        item.update(id=f"es1884-{number:04d}", source_step=steps[source], source=source,
                    receipt_sha256=pins[source]["sha256"])
        if item.get("gap_overlap_witness") and source == "contract":
            item["corroboration"] = dict(source_step=1861, receipt_sha256=pins["guard"]["sha256"])

    bundle = dict(schema="es1884-v1", header=dict(
        indexing="Both message and position are zero based. Positions are in the body after the first glyph.",
        message_order=NAMES, lengths=LENGTHS, body_cells=len(CELLS), known_letters=0,
        opening_pairs=pairs, opening_tree=found["tree"], receipts=pins,
        frame="Opening/fork letter assertions assume a common body reset or equivalent shared state through their prefixes. HEADERIN instead assumes an encrypted first glyph and common hidden body prefixes.",
        window_scope="Nine cells trimmed at each end. A literal-window flag refers to the untrimmed span. A shared bundled edge can have several supporting window IDs.",
        guard_scope="For forbidden pairs and multi-flag guards the two cells are anchors. The operands are complete flagged windows; for offset-zero guards the operands are the listed chart points and premises.",
        physical_witness_scope="Eye glyphs only"), windows=windows, constraints=records)
    write("STAGE1.json", dict(
        checks=checks, discrepancies=discrepancies, counts={name: sum(r["class"] == name for r in records)
                                                            for name in steps if name != "contract"
                                                            and name != "guard_observed"},
        partitions=profiles, chart_oracle_calls=found["oracle_calls"],
        unpruned_chart_oracle_calls=unpruned_calls,
        correction="The initial arity-three replay omitted 21 order-four clauses. The exact arity-four replay extends the same algorithm through the full source scope.",
        eye_glyph_reads_this_replay=1, eye_glyph_reads_total=2))
    write(WORK / "bundle_draft.json", bundle, compact=True)
    event("stage1_checkpoint", 1, cpu_seconds=round(cpu() - started, 4),
          checks=checks, constraints=len(records))


if __name__ == "__main__":
    build()

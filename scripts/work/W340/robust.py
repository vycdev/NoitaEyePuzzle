"""Verify disjoint exact-copy obstructions and robustness to a missing window."""

import argparse
import gzip
import hashlib
import json
import random
import shutil
import time
from collections import Counter

import copies
import phases
import trial

FIELD = 83
COMMON_CAP = 420
INDEPENDENT_CAP = 1200
CONFIGS = tuple(config for config in copies.CONFIGS if not config.shared and config.route != "alternating")
OMIT_INDEPENDENT = ("P01", "P02", "P03", "P04", "P05", "P09", "P18")
GROUPS = copies.GROUPS[:2]


def group_for(window):
    return GROUPS[0] if int(window[1:]) <= 5 else GROUPS[1]


def disjoint_proofs(equations, reference, edges, cell_disjoint):
    live = equations.copy()
    proofs = []
    charged = set()
    while proof := copies.certify(live, FIELD, FIELD):
        copies.verify(proof, reference, FIELD)
        edge_ids = {index for index, _ in proof["terms"]}
        assert edge_ids <= live.keys()
        endpoints = {cell for i in edge_ids for cell in edges[i]}
        new = endpoints if cell_disjoint else edge_ids
        assert not (new & charged)
        charged.update(new)
        proofs.append(proof)
        if cell_disjoint:
            live = {i: row for i, row in live.items() if not endpoints.intersection(edges[i])}
        else:
            live = {i: row for i, row in live.items() if i not in edge_ids}
    return proofs


def controls(windows, edges, edge_index):
    lengths = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))["raw_lengths"]
    lookup = dict(enumerate(range(FIELD)))
    endpoints = sorted({cell for comparison in edges for cell in comparison})
    receipts = []
    for case in range(24):
        rng = random.Random(f"W340/robust/{case}")
        setting = CONFIGS[rng.randrange(len(CONFIGS))]
        inverse = rng.sample(list(range(FIELD)), FIELD)
        slopes = tuple(rng.sample(range(1, FIELD), 2))
        origins = {name: (rng.randrange(FIELD), rng.randrange(FIELD)) for name in trial.NAMES}
        source = dict(copies.copy_sources(lengths, edges, setting, rng))
        headers = {}
        lead = int(setting.bits()[setting.phase])
        for i, name in enumerate(trial.NAMES):
            headers[name] = [i] if setting.start == 1 else [i, 66]
            if setting.start == 1:
                source[name][0] = (inverse[66] - origins[name][lead]) % FIELD
        corrupt = {name: row.copy() for name, row in source.items()}
        mutated = set(rng.sample(endpoints, 1 + case % 2))
        for name, i in mutated:
            p = i - setting.start + 1
            corrupt[name][p] = (source[name][p] + 1) % FIELD
        row = {"case": case, "setting": setting, "mutated_cells": sorted(mutated)}
        for arm, text in (("positive", source), ("corrupted", corrupt)):
            raw = copies.encode_source(text, inverse, setting, slopes, origins, FIELD, headers)
            assert all(seq[1] == 66 for seq in raw.values())
            lhs, rhs = copies.build_systems(raw, None, lookup, edges, setting, FIELD)["free"]
            arms = []
            for group in GROUPS:
                scopes = {edge_index[e] for e in windows[group]}
                active = {i: eq for i, eq in lhs.items() if i in scopes}
                edge_bound = len(disjoint_proofs(active, rhs, edges, False))
                cell_bound = len(disjoint_proofs(active, rhs, edges, True))
                false_copies = 0
                supporting_cells = set()
                for (a, i), (b, j) in windows[group]:
                    if text[a][i - setting.start + 1] != text[b][j - setting.start + 1]:
                        false_copies += 1
                        supporting_cells.update({(a, i), (b, j)} & mutated)
                assert edge_bound <= false_copies
                assert cell_bound <= len(supporting_cells)
                if arm == "positive":
                    assert not false_copies and edge_bound == cell_bound == 0
                arms.append({"group": group, "false_copies": false_copies,
                             "altered_endpoints_of_false_copies": len(supporting_cells),
                             "comparison_bound": edge_bound, "cell_bound": cell_bound})
            row[arm] = arms
        receipts.append(row)
    return receipts


def compress_proofs(metadata):
    source = trial.ROOT / metadata["path"]
    if metadata["bytes"] < 4 * 1024 * 1024:
        return None
    compressed = source.with_suffix(source.suffix + ".gz")
    if source.is_file():
        temporary = compressed.with_suffix(".gz.part")
        with source.open("rb") as src, temporary.open("wb") as target:
            with gzip.GzipFile(filename="", mode="wb", fileobj=target, compresslevel=1, mtime=0) as zipped:
                shutil.copyfileobj(src, zipped, length=1024 * 1024)
        temporary.replace(compressed)
    digest, size = hashlib.sha256(), 0
    with gzip.open(compressed, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    assert size == metadata["bytes"] and digest.hexdigest() == metadata["sha256"]
    info = trial.pin(compressed)
    source.unlink(missing_ok=True)
    return info


def common(windows):
    started = time.perf_counter()
    deadline = started + COMMON_CAP
    assert len(CONFIGS) == 120
    edges = windows["all"]
    edge_index = {e: k for k, e in enumerate(edges)}
    cohorts = {group: [edge_index[e] for e in windows[group]] for group in GROUPS}
    windows_by_id = {window: {edge_index[e] for e in windows[window]}
                     for window in windows if window.startswith("P") and len(window) == 3}
    checks = controls(windows, edges, edge_index)
    control_pin = trial.save(trial.RESULTS / "robust_controls.json", {"plants": checks, "utc": trial.utc()})
    raw, physical, chart = trial.read_eye()
    lookup = {value: i for i, value in enumerate(chart)}
    matrices = trial.BULK / "robust_omission_matrices.txt"
    expected = []
    records, proof_records = [], []
    with matrices.open("w", encoding="ascii") as file:
        for config in CONFIGS:
            if time.perf_counter() > deadline - 35:
                break
            eq, independent = copies.build_systems(raw, physical, lookup, edges, config, FIELD)["free"]
            row = {"config": config, "disjoint": {}, "omissions": {}}
            proofs = {"config": config, "disjoint": {}, "omissions": {}}
            for group, comparisons in cohorts.items():
                active = {i: eq[i] for i in comparisons}
                for arm, by_cell in (("comparison", False), ("cell", True)):
                    pack = disjoint_proofs(active, independent, edges, by_cell)
                    row["disjoint"].setdefault(group, {})[arm] = len(pack)
                    proofs["disjoint"].setdefault(group, {})[arm] = pack
            for window, excluded in windows_by_id.items():
                retained = [i for i in cohorts[group_for(window)] if i not in excluded]
                active = {i: eq[i] for i in retained}
                reference = {i: independent[i] for i in retained}
                proof = copies.certify(active, FIELD, FIELD)
                kind = "open"
                if proof:
                    copies.verify(proof, reference, FIELD)
                    assert proof["kind"] == "tie"
                    kind = "tie"
                    proofs["omissions"][window] = proof
                row["omissions"][window] = kind
                copies.write_reference(file, reference, FIELD, FIELD, "free")
                expected.append(kind)
            records.append(row)
            proof_records.append(proofs)
    copies.reference_check(matrices, expected, trial.BULK / "copy_matrix")
    result_path = trial.BULK / "robust_common_proofs.json"
    proof_pin = trial.save(result_path, proof_records)
    summary = {
        "common_configurations": len(CONFIGS), "computed_configurations": len(records),
        "independent_omission_decisions": len(expected), "controls": control_pin, "proofs": proof_pin,
        "omission_counts": {w: dict(Counter(r["omissions"][w] for r in records)) for w in windows_by_id},
        "disjoint_bounds": {
            group: {arm: dict(Counter(row["disjoint"][group][arm] for row in records))
                    for arm in ("comparison", "cell")} for group in GROUPS
        },
        "rows": records, "utc": trial.utc(), "wall_seconds": time.perf_counter() - started,
    }
    trial.save(trial.RESULTS / "robust_common.json", summary)
    print(json.dumps({key: summary[key] for key in ("common_configurations", "computed_configurations",
                     "independent_omission_decisions", "omission_counts", "disjoint_bounds", "wall_seconds")}))


def independent(windows, omissions, report_name, wall_cap):
    began = time.perf_counter()
    deadline = began + wall_cap
    assert (trial.RESULTS / "robust_common.json").is_file()
    raw, layouts, chart = trial.read_eye()
    records = []
    phases.WORK.mkdir(exist_ok=True)
    for window in omissions:
        group = group_for(window)
        missing = set(windows[window])
        fresh = tuple(e for e in windows[group] if e not in missing)
        for route in ("printed", "reversed"):
            label = f"omit_{window}_{route}"
            if time.perf_counter() + phases.SOLVER_SECONDS + phases.REPLAY_SECONDS > deadline:
                records.append({"label": label, "group": group, "window": window, "route": route,
                                "status": "UNEXAMINED"})
                continue
            _, answer, _ = phases.native_pass(raw, layouts, chart, fresh, label, route, 1, range(30))
            compressed = compress_proofs(answer["proof_file"])
            if compressed is not None:
                answer["compressed_proof"] = compressed
            records.append({**answer, "group": group, "window": window, "removed_edges": len(missing)})
    receipt = {"cases": records, "utc": trial.utc(), "wall_seconds": time.perf_counter() - began,
               "total_wall_cap": wall_cap}
    trial.save(trial.RESULTS / report_name, receipt)


def archive_phase_proofs():
    source = trial.RESULTS / "independent_phases.json"
    report = json.loads(source.read_text(encoding="utf-8"))
    stored = []
    for row in report["groups"]:
        proof = row["proof_file"]
        archive = compress_proofs(proof)
        if archive is not None:
            stored.append({"original": proof, "archive": archive})
    trial.save(trial.RESULTS / "phase_proof_storage.json",
               {"source": trial.pin(source), "stored": stored, "utc": trial.utc()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("common", "independent", "archive", "influential"))
    args = parser.parse_args()
    if args.mode == "archive":
        archive_phase_proofs()
    else:
        windows, _ = copies.atlas_windows()
        if args.mode == "common":
            common(windows)
        elif args.mode == "independent":
            independent(windows, OMIT_INDEPENDENT, "robust_independent.json", INDEPENDENT_CAP)
        else:
            independent(windows, ("P06", "P07", "P08"), "robust_influential.json", 1500)

"""Supply no chart and prove only palette-cardinality bounds."""

from collections import Counter
import json
from pathlib import Path
from runpy import run_path
from time import perf_counter, process_time

PRIMARY = run_path(str(Path(__file__).with_name("run.py")))
BULK, NOTE, RESULTS, WIDTHS = (PRIMARY[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (PRIMARY[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
from feasibility import PERIOD, SIZE, START_OFFSET, starts
from controls import protocol, replay
import capacity395
from matching350 import matching
from replay_infer350 import verify_proof

CPU_CAP = 600
PER_QUERY_CAP = 1.5
HELPERS = (protocol.popcount, matching, verify_proof)


def body_fragments(wire):
    return [[(1, row[1:])] for row in wire]


def menus(first, second, n):
    native = capacity395.fast_supports(body_fragments(first[:n]), PERIOD)
    literal = capacity395.independent_supports(body_fragments(second[:n]), PERIOD)
    for mask in range(0, 256, 1 << (9 - n)):
        shifts = starts(mask, n)
        alternate_shifts = [START_OFFSET * int(bit) for bit in f"0{mask:08b}"[:n]]
        assert shifts == alternate_shifts
        compact = capacity395.phase_supports(native, shifts, PERIOD)
        explicit = capacity395.shift_supports(literal, alternate_shifts, PERIOD)
        assert compact == [sum(1 << x for x in col) for col in explicit]
        yield mask, compact, explicit


def graph_decision(bits, explicit, width, end):
    start = process_time()
    limit = min(start + PER_QUERY_CAP, end)
    if start >= limit:
        return {"decision": "cap", "certified_checks": 0}
    out = capacity395.check_mask(bits, width, lambda: limit - process_time(), *HELPERS[:2])
    out["certified_checks"] = capacity395.assert_mask(out, explicit, width, verify_proof)
    return out


def bounds(bits, explicit, queries, end):
    """Certify a finite bottleneck threshold or retain its checked interval."""
    max_unique = max(map(len, explicit))

    def test(width):
        if width not in queries:
            queries[width] = graph_decision(bits, explicit, width, end)
        return queries[width]["decision"]

    low, high = max_unique - 1, SIZE
    assert test(low) in ("excluded", "cap")
    if test(high) == "cap":
        return low + 1, high
    assert test(high) == "survives"
    while high - low > 1:
        middle = (low + high) // 2
        verdict = test(middle)
        if verdict == "cap":
            break
        if verdict == "excluded":
            low = middle
        else:
            assert verdict == "survives"
            high = middle
    assert queries[high]["decision"] == "survives"
    assert queries[low]["decision"] in ("excluded", "cap")
    return low + 1, high


def compact_queries(queries):
    return {width: {"decision": out["decision"], "certified_checks": out["certified_checks"],
                    "type": next((key for key in ("overfull", "odd_component", "pairs", "proof")
                                  if key in out), "cap")}
            for width, out in queries.items()}


def support_view(first, second, n, widths, end, threshold):
    records, proofs, counts = [], {}, {w: {"single": Counter(), "pair": Counter()} for w in widths}
    for mask, numerical, literal in menus(first, second, n):
        queries = {w: graph_decision(numerical, literal, w, end) for w in widths}
        maximum = max(map(len, literal))
        for w, verdict in queries.items():
            counts[w]["single"]["survives" if maximum <= w else "excluded"] += 1
            counts[w]["pair"][verdict["decision"]] += 1
        bounds_width = bounds(numerical, literal, queries, end) if threshold else None
        row = {"mask": mask, "maximum_column_glyphs": maximum, "queries": compact_queries(queries)}
        if threshold:
            row["pair_threshold_bounds"] = bounds_width
            proofs[mask] = queries
        records.append(row)
    result = {"menu": len(records), "counts": counts, "records": records}
    if threshold:
        result["ranges"] = {
            "maximum_column_glyphs": extent(r["maximum_column_glyphs"] for r in records),
            "minimum_width_lower_end": extent(r["pair_threshold_bounds"][0] for r in records),
            "minimum_width_upper_end": extent(r["pair_threshold_bounds"][1] for r in records),
            "inexact_thresholds": sum(r["pair_threshold_bounds"][0] != r["pair_threshold_bounds"][1] for r in records),
        }
    return result, proofs


def extent(values):
    rows = list(values)
    return [min(rows), max(rows)]


def control_audit(cases, end):
    outcomes, summary = [], {n: {} for n in (6, 9)}
    for case in cases:
        out = {k: case[k] for k in ("language", "index", "status")}
        outcomes.append(out)
        if case["status"] != "complete":
            continue
        width = 26 if case["language"] == "EN" else 28
        for arm, wire in case["wires"].items():
            for n in (6, 9):
                result, _ = support_view(wire, wire, n, (width,), end, False)
                planted = case["true_mask"] & ~((1 << (9 - n)) - 1)
                check = next(row for row in result["records"] if row["mask"] == planted)
                single = check["maximum_column_glyphs"] <= width
                paired = check["queries"][width]["decision"]
                out.setdefault(str(n), {})[arm] = {"native_width": width, "counts": result["counts"],
                                                   "single_at_true_mask": single, "pair_at_true_mask": paired}
                tallies = summary[n].setdefault(arm, {"any_single": 0, "any_pair": 0, "cap_pair": 0,
                                                       "true_single": 0, "true_pair": 0})
                counts = result["counts"][width]
                tallies["any_single"] += counts["single"].get("survives", 0) > 0
                tallies["any_pair"] += counts["pair"].get("survives", 0) > 0
                tallies["cap_pair"] += counts["pair"].get("cap", 0) > 0
                tallies["true_single"] += single
                tallies["true_pair"] += paired == "survives"
    qualified = all(view.get("paired", {}).get("true_pair", 0) == 8
                    and view.get("dual", {}).get("true_pair", 0) == 8
                    and view.get("nearest", {}).get("true_single", 0) == 8
                    for view in summary.values())
    return {"controls": outcomes, "summary": summary, "qualified": qualified}


def main():
    before, cpu = perf_counter(), process_time()
    end = cpu + CPU_CAP
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    protocol_note = NOTE.read_text().split("### Follow-up B", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "capacity_freeze.json", {"utc": now(), "protocol": "### Follow-up B" + protocol_note,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "W395_capacity_sha256": digest(Path(capacity395.__file__)),
         "cpu_cap": CPU_CAP, "per_query_cpu_cap": PER_QUERY_CAP})
    tiny = capacity395.tiny(HELPERS, replay.partitions)
    result = control_audit(json.loads(path.read_text()), end)
    raw, csv, _ = carriers()
    result["eyes"], proofs = {}, {}
    for n in (6, 9):
        result["eyes"][n], proofs[n] = support_view(raw, csv, n, WIDTHS, end, True)
    bulk = BULK / "capacity_proofs.json"
    save(bulk, proofs)
    result.update(tiny=tiny, cpu_seconds=process_time() - cpu, wall_seconds=perf_counter() - before,
                  bulk_proofs={"sha256": digest(bulk), "bytes": bulk.stat().st_size})
    save(RESULTS / "capacity.json", result)
    print(result["summary"], flush=True)
    print({n: (view["counts"], view["ranges"]) for n, view in result["eyes"].items()}, flush=True)


if __name__ == "__main__":
    main()

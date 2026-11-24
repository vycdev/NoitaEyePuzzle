"""Check archived proposal identity, including ordered menus, weights and selection."""

import hashlib
import json
import sys

from fp1737_checks import OUT, WORK, checkpoint
from fp1737_propose import COMPARISONS, archived
from ft1578_runtime import ROOT, environment, pin, read
from ji1728_run import choose
from se1731_panel import checked


CLOCK_FIELDS = {"cpu_s", "seconds"}


def stable(value):
    if isinstance(value, dict):
        return {key: stable(item) for key, item in value.items() if key not in CLOCK_FIELDS}
    if isinstance(value, list):
        return [stable(item) for item in value]
    return value


def stable_bytes(path):
    return json.dumps(stable(read(path)), sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii")


def first_difference(left, right, path=""):
    if type(left) is not type(right):
        return path
    if isinstance(left, dict):
        if left.keys() != right.keys():
            return path
        for key in left:
            result = first_difference(left[key], right[key], f"{path}/{key}")
            if result is not None:
                return result
    elif isinstance(left, list):
        if len(left) != len(right):
            return path
        for index, (a, b) in enumerate(zip(left, right)):
            result = first_difference(a, b, f"{path}/{index}")
            if result is not None:
                return result
    elif left != right:
        return path
    return None


def stock_limits(row):
    index = row["index"]
    timing = row["timing"]
    if timing["status"] != "FINISHED":
        return dict(complete=False, status=timing["status"])
    proposal = read(checked(row["proposal"]))
    if index < 16:
        iterations = proposal["stats"].get("iterations")
        return dict(complete=iterations == 160, iterations=iterations,
                    cpu_cap_seconds=timing["cap_cpu_seconds"])
    trace = read(checked(row["trace"]))
    if index < 18:
        complete = trace[-1]["iterations"] == 76 and len(trace) == (4 if index == 16 else 2)
        return dict(complete=complete, stages=stable(trace), last_round_cpu=trace[-1]["cpu_s"],
                    internal_cpu_cap=83)
    finished_tree = trace["tree"][-1]["iterations"]
    last_sweep = trace["polish"][-1]
    last_cpu = last_sweep["cpu_s"]
    complete = finished_tree == 96 and last_sweep["changed_rows"] == 0 and last_cpu < 116
    return dict(complete=complete, tree_iterations=finished_tree,
                polish_sweeps=len(trace["polish"]), last_sweep=last_sweep,
                polish_cpu_cap=116, tree_checkpoints=[r["iterations"] for r in trace["tree"]])


def compare(mode="fast", checkpoint_name="STAGE1"):
    source = read(WORK / "bench-progress.json")
    comparisons, selections, scores = {}, {}, {}
    for tag, index in COMPARISONS:
        _, suite = archived(tag)
        old = suite["starts"]
        reference = next(row for row in old if row["index"] == index)
        rows = {row["mode"]: row for row in source if row["case"] == tag and row["index"] == index}
        stock, fast = rows["benchmark"], rows[mode]
        stock_bytes, fast_bytes = (stable_bytes(checked(row["proposal"])) for row in (stock, fast))
        traces = [stable_bytes(checked(row["trace"])) if "trace" in row else None for row in (stock, fast)]
        weights = [checked(row["soft"]).read_bytes() for row in (stock, fast)]
        stock_score = (stock["hits"], float(stock["loss"]).hex())
        fast_score = (fast["hits"], float(fast["loss"]).hex())
        archive_score = (reference["hits"], float(reference["loss"]).hex())
        score_match = stock_score == fast_score == archive_score
        work = stock_limits(stock)
        archived_artifact = ROOT / reference["proposal"]["path"]
        archive_payload = (stable_bytes(checked(reference["proposal"])) == stock_bytes
                           if archived_artifact.is_file() else None)
        stock_cpu, fast_cpu = (row["timing"]["cpu_seconds"] for row in (stock, fast))
        row = dict(proposal_identical=stock_bytes == fast_bytes,
                   proposal_sha256=hashlib.sha256(stock_bytes).hexdigest(),
                   first_difference=first_difference(json.loads(stock_bytes), json.loads(fast_bytes)),
                   weights_identical=weights[0] == weights[1], trace_identical=traces[0] == traces[1],
                   archive_payload_identical=archive_payload, score_identical=score_match,
                   stock_score=stock_score, optimized_score=fast_score, archive_score=archive_score,
                   stock_cpu_seconds=stock_cpu, optimized_cpu_seconds=fast_cpu,
                   speedup=stock_cpu / fast_cpu, stock_work=work,
                   stock=stock, optimized=fast)
        comparisons[f"{tag}/{index}"] = row
        if tag not in scores:
            scores[tag] = old, {}, {}
        scores[tag][1][index], scores[tag][2][index] = stock, fast
    for tag, (old, stock, fast) in scores.items():
        indices = {}
        for name, replacement in (("stock", stock), ("fast", fast), ("archived", {})):
            indices[name] = choose([replacement.get(row["index"], row) for row in old])["index"]
        selections[tag] = indices | {"identical": len(set(indices.values())) == 1,
                                    "archived_cpu_capped_indices": [r["index"] for r in old
                                                                   if r["timing"]["status"] == "CPU_CAP"],
                                    "new_starts": sorted(stock)}
    ratios = [r for r in comparisons.values()]
    stock_cpu = sum(row["stock_cpu_seconds"] for row in ratios)
    fast_cpu = sum(row["optimized_cpu_seconds"] for row in ratios)
    factor = stock_cpu / fast_cpu
    payload_match = all(row["proposal_identical"] and row["weights_identical"] and row["trace_identical"]
                        and row["score_identical"] and row["archive_payload_identical"] is not False
                        for row in ratios) and all(row["identical"] for row in selections.values())
    completed = all(row["stock_work"]["complete"] for row in ratios)
    budget_pass = completed and all(not row["archived_cpu_capped_indices"] for row in selections.values())
    passed = payload_match and budget_pass and factor >= 2
    profiles = {f"{r['case']}/{r['index']}": r["timing"]["log"] for r in source if r["mode"] == "profile"}
    checkpoint(checkpoint_name, status="PASS" if passed else "DID_NOT_PASS",
               identical_payloads_and_selection=payload_match, checked_starts_ended_without_cutoff=completed,
               full_schedule_budget_identical=budget_pass, comparisons=comparisons, selections=selections,
               speedup=factor, stock_cpu_seconds=stock_cpu, optimized_cpu_seconds=fast_cpu, profiles=profiles,
               clock_fields_excluded=sorted(CLOCK_FIELDS),
               work_budget=dict(proposal_cpu_seconds=2242, legacy_cpu_per_start=420,
                                joint_cpu_per_start=95, continuation_cpu=125),
               library=pin(WORK / "kernels.dylib"))


if __name__ == "__main__":
    environment(WORK / "tmp")
    compare(*sys.argv[1:])

"""Resume sealed proofs from byte-matching RUP-verified prefixes."""

import argparse

from common import OLD_RESULTS, RESULTS, cpu, load, reference, save
from final_audit import optional
from incremental_rup import verify
from native_replay import archived_formula, guarded_formula
from prefix_native import qualify, resume
from search import PHASES, archived, bounds, geometry, suffix


def useful(grid, matrix, lo, hi, row):
    phase = row["phase"]
    covered = grid[row["cutoff"], phase]
    return any(not matrix[c][phase] and suffix(covered, grid[c, phase]) for c in range(lo + 1, hi))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--total", type=float, default=540)
    opts = parser.parse_args()
    start = cpu()
    packet, physical, _ = reference()
    grid = geometry(packet, physical)
    primary = load(RESULTS / "primary.json")["records"]
    native = optional("native_replay").get("records", [])
    projected = optional("projection").get("records", [])
    history = optional("archive").get("records", [])
    result = {"qualification": qualify(), "records": []}
    target = RESULTS / "continuation.json"
    archived_tail, = load(OLD_RESULTS / "tail_audit.json")["candidates"]
    older = [r for r in history if r["replay"]["status"] == "UNKNOWN" and
             (r["cutoff"], r["phase"]) == (62, 1)]
    for r in older:
        assert archived_tail["proof"] == r["proof"] and archived_tail["formula_sha256"] == r["formula_sha256"]
    order = [(r, archived_formula, archived_tail["replay"]["additions"], 55) for r in older]
    priority = ((59, 0), (63, 2))

    def rank(row):
        pair = row["cutoff"], row["phase"]
        if pair in priority:
            return 0, priority.index(pair), 0
        return 1, -row["cutoff"], PHASES.index(row["phase"])

    new = [
        (r, guarded_formula, r["replay"]["additions"], 235)
        for r in sorted(primary, key=rank) if r["status"] == "UNKNOWN" and r.get("proof")
        and r["replay"]["reason"] == "incremental replay CPU allowance"
    ]
    old_phase2 = next((r for r in history if (r["cutoff"], r["phase"]) == (62, 2)
                       and r["replay"]["status"] == "UNKNOWN"), None)
    if old_phase2 is not None:
        for i, (row, _, prefix, _) in enumerate(new):
            if (row["cutoff"], row["phase"]) != (63, 2):
                continue
            assert grid[62, 2] == grid[63, 2]
            old_prefix = old_phase2["replay"]["additions"]
            if old_prefix > prefix and old_phase2["proof"]["bytes"] < row["proof"]["bytes"]:
                new.insert(i, (old_phase2, archived_formula, old_prefix, 235))
            break
    order.extend(new)
    for r, rebuild, prefix, cap in order:
        records = archived() + primary + native + projected + result["records"]
        (lo, hi), matrix = bounds(grid, records)
        if hi - lo == 1:
            break
        if not useful(grid, matrix, lo, hi, r):
            continue
        allowance = min(cap, opts.total - (cpu() - start) - 3)
        if allowance < 2:
            break
        formula, top, path = rebuild(grid, r)
        archive_tail = (r["cutoff"], r["phase"]) == (62, 1) and rebuild is archived_formula
        replay = (verify(formula, top, path, allowance, prefix) if archive_tail
                  else resume(formula, top, path, allowance, prefix))
        record = {"phase": r["phase"], "cutoff": r["cutoff"], "proof_sha256": r["proof"]["sha256"],
                  "formula_sha256": r.get("checked_formula_sha256", r.get("formula_sha256")),
                  "origin": "checked prefix continuation", "status": replay["status"], "replay": replay}
        result["records"].append(record)
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print("continuation", r["cutoff"], r["phase"], replay, flush=True)
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()

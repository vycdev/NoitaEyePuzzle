"""Record sizes and digests for W334's frozen bulk outputs and compact receipts."""

import hashlib
from pathlib import Path

from cohort import GEN, RESULTS, ROOT
from packets316 import dump, utc

BULK = {
    ".": ("witness_search", "radius_search", "radius3_search", "radius_reach", "protocol.md", "predraw.json", "commitment.json",
          "packets.json", "evaluator/answers.json", "outputs.json", "outputs_seal.json", "audit.json", "audit_seal.json"),
    "followup": ("protocol.md", "freeze.json", "predraw.json"),
    "followup/main": ("outputs.json", "outputs_seal.json", "audit.json", "audit_seal.json"),
    "followup/natural": ("packets.json", "evaluator/answers.json", "outputs.json", "outputs_seal.json", "audit.json",
                         "audit_seal.json"),
    "cut_control": ("protocol.md", "predraw.json", "freeze.json", "packets.json", "evaluator/answers.json",
                    "outputs.json", "outputs_seal.json", "audit.json", "audit_seal.json"),
    "cut_bench": ("protocol.md", "freeze.json", "output.json", "seal.json", "audit.json", "audit_seal.json"),
    "proof_depth": ("protocol.md", "seal.json"),
    "widen": ("protocol.md", "seal.json", "outputs.json", "outputs_seal.json"),
    "prospective": ("protocol.md", "predraw.json", "freeze.json", "packets.json", "evaluator/answers.json",
                    "outputs.json", "outcome_seal.json", "audit.json", "audit_seal.json"),
    "hybrid": ("protocol.md", "predraw.json", "freeze.json", "schedule.md", "schedule_freeze.json", "packets.json",
               "evaluator/answers.json", "outputs.json", "outcome_seal.json", "audit.json", "audit_seal.json"),
}
PROOF_DIRS = ("proofs", "followup/main/proofs/exact", "followup/natural/proofs/coupled",
              "followup/natural/proofs/exact", "cut_control/proofs", "cut_bench/proofs")
COMPACT = ("qualification.json", "exact_qualification.json", "benchmark.json", "attribution.json", "natural.json",
           "cut_control.json", "cut_cost.json", "cut_proof_depth.json", "widen_qualification.json", "widen.json",
           "prospective.json", "hybrid.json", "budget_paths.json", "reach_cost.json")


def describe(path):
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest}


def main():
    bulk = [describe(GEN / directory / filename) for directory, files in BULK.items() for filename in files]
    proofs = [describe(path) for directory in PROOF_DIRS for path in sorted((GEN / directory).glob("*.gz"))]
    compact = [describe(RESULTS / filename) for filename in COMPACT]
    data = {"utc": utc(), "bulk": bulk, "proofs": proofs, "compact": compact,
            "regeneration": {
                "build": "clang++ -std=c++20 -O3 -Wall -Wextra -pedantic SOURCE -o OUTPUT",
                "runtime": "TMPDIR=$PWD/generated/work_W334 ~/eyeloop/venv/bin/python -B scripts/work/W334/SCRIPT STAGE",
                "stage_order": "notes/work/WORK_W334.md#what-was-run",
                "seeded_draws": {
                    "main": "cohort.generate(benchmark.json truth.seed)",
                    "natural": "followup.generate_natural(natural.json truth.seed)",
                    "cut": "cut_control.generate(cut_control.json truth.seed)",
                    "wide": "prospective.generate(prospective.json truth.natural.seed, truth.matched.seed)",
                    "hybrid": "prospective.generate(hybrid.json truth.natural.seed, truth.matched.seed)"}}}
    target = RESULTS / "manifest.json"
    dump(target, data)
    results = [*compact, describe(target)]
    total = sum(row["bytes"] for row in results)
    largest = max(row["bytes"] for row in results)
    if largest >= 1024**2 or total >= 5 * 1024**2:
        raise ValueError(f"compact artifacts exceed the registered budget: {largest=} {total=}")
    print(f"compact results {len(results)} files, {total:,} bytes total, largest {largest:,} bytes")
    print(f"ignored bulk {len(bulk)} files and {len(proofs)} proof transcripts, "
          f"{sum(r['bytes'] for r in [*bulk, *proofs]):,} bytes")


if __name__ == "__main__":
    main()

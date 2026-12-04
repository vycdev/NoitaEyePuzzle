"""Rebuild Eye formulas and verify the W203 result and ignored-proof inventory."""

import gzip
import hashlib
import importlib.metadata
import json
from subprocess import check_output
import sys

import exceptions
import phase
from replay import physical_eyes, read
from screen import GENERATED, NAMES, RESULTS, ROOT, write_json
from shadow import body_tapes, encode

RESULT_NAMES = (
    "eyes", "eye_replay", "synthetic", "synthetic_replay", "tiny", "local_eyes", "local_eyes_replay",
    "local_synthetic", "local_synthetic_replay", "local_tiny", "stress", "shadow_eyes",
    "shadow_eyes_prefix", "shadow_synthetic", "shadow_tiny", "phase_eyes", "phase_eyes_prefix",
    "phase_subsets", "phase_pair_deletions", "phase_trims", "phase_joint_tiny", "phase_joint_omission", "phase_joint_witness", "phase_synthetic", "phase_planted_audit", "phase_tiny", "exceptions_eyes", "exceptions_eyes_prefix",
    "exceptions_synthetic", "exceptions_tiny", "rup_replay",
)


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def pin(path):
    payload = path.read_bytes()
    return {"file": str(path.relative_to(ROOT)), "bytes": len(payload), "sha256": sha(payload)}


def verify_formula(clauses, names, receipt):
    raw = "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses).encode()
    if (len(clauses), names, sha(raw)) != (receipt["clauses"], receipt["variables"],
                                           receipt["formula_sha256"]):
        raise ValueError(f"rebuilt proof formula differs: {receipt}")


def check_eye_formulas(records):
    bodies, _ = physical_eyes()
    labels = sorted({glyph for body in bodies for glyph in body})
    counts = {}
    for family in ("shadow_eyes", "phase_eyes", "phase_subsets", "phase_pair_deletions", "phase_trims", "phase_joint_omission", "exceptions_eyes"):
        if family not in records:
            continue
        rows = records[family]["new_proofs" if family == "phase_pair_deletions" else "results"]
        if isinstance(rows, dict):
            rows = list(rows.values())
        rows = [row for row in rows if "formula_sha256" in row]
        counts[family] = len(rows)
        for row in rows:
            if family == "shadow_eyes":
                clauses, nvars, *_ = encode(body_tapes(bodies, row["phase"]))
            elif family == "phase_eyes":
                groups = phase.groupings(len(bodies), row["kind"])
                clauses, nvars, _ = phase.assemble(bodies, labels, phase.ANCHOR, groups, [0, 1, 2])
            elif family in ("phase_subsets", "phase_pair_deletions"):
                chosen = [bodies[NAMES.index(name)] for name in row["members"]]
                groups = phase.groupings(len(chosen), "common")
                clauses, nvars, _ = phase.assemble(chosen, labels, phase.ANCHOR, groups, [row["phase"]])
            elif family == "phase_joint_omission":
                groups = phase.groupings(len(bodies), "body")
                clauses, nvars, _ = phase.assemble(bodies, labels, phase.ANCHOR, groups, [0, 1, 2],
                                                   allow_omission=True)
            elif family == "phase_trims":
                groups = phase.groupings(len(bodies), "common")
                clauses, nvars, _ = phase.assemble(bodies, labels, phase.ANCHOR, groups, [row["phase"]], row["trim"])
            else:
                clauses, nvars, _ = exceptions.assemble(body_tapes(bodies, row["phase"]), labels,
                                                        phase.ANCHOR, row["budget"])
            verify_formula(clauses, nvars, row)
    return counts


def proof_receipts(tree):
    if isinstance(tree, dict):
        if "certificate" in tree:
            yield tree["certificate"]
        for node in tree.values():
            yield from proof_receipts(node)
    elif isinstance(tree, list):
        for node in tree:
            yield from proof_receipts(node)


def main():
    records = {name: read(RESULTS / f"{name}.json") for name in RESULT_NAMES}
    audits = check_eye_formulas(records)
    proofs = []
    for case in proof_receipts(records):
        path = ROOT / case["file"]
        if path.parent != GENERATED:
            raise ValueError("unexpected proof artifact path")
        item = pin(path)
        if item["bytes"] != case["bytes"] or item["sha256"] != case["sha256"]:
            raise ValueError("proof artifact digest differs")
        if sha(gzip.decompress(path.read_bytes())) != case["uncompressed_sha256"]:
            raise ValueError("uncompressed proof digest differs")
        proofs.append(item)
    source_files = [ROOT / f"scripts/work/W203/{name}.py" for name in
                    ("artifacts", "exceptions", "local", "phase", "replay", "rup_replay", "screen", "shadow", "stress")]
    sources = source_files + [ROOT / p for p in ("scripts/work/W049/screen.py",
                                                 "data/derived/messages.json", "data/derived/trigrams.csv")]
    compact = [pin(RESULTS / f"{name}.json") for name in records]
    bulk = [pin(GENERATED / "primary_packets.json"), *sorted(proofs, key=lambda row: row["file"])]
    payload = {
        "checked_at_utc": check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        "python": sys.version.split()[0],
        "libraries": {name: importlib.metadata.version(name) for name in ("numpy", "scipy", "python-sat")},
        "regenerated_eye_formulas": audits, "source_and_inputs": [pin(p) for p in sources],
        "compact_reports": compact, "ignored_bulk": bulk,
    }
    manifest = json.dumps(payload, separators=(",", ":")).encode() + b"\n"
    if max([item["bytes"] for item in compact] + [len(manifest)]) >= 1024 ** 2:
        raise ValueError("a result file exceeds the compact budget")
    if len(manifest) + sum(item["bytes"] for item in compact) >= 5 * 1024 ** 2:
        raise ValueError("total result files exceed the compact budget")
    write_json(RESULTS, "artifact_manifest.json", payload)
    print(f"Matched {sum(audits.values())} Eye formula digests and {len(proofs)} proof digests.")


if __name__ == "__main__":
    main()

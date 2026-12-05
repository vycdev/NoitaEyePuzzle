"""Verify W359 receipts and record the regenerable trial artifacts."""

import subprocess
from pathlib import Path

from framing import GEN, RESULTS, ROOT, digest, read, save


def proofs(item):
    if isinstance(item, dict):
        if {"path", "bytes", "sha256"} <= item.keys() and item["path"].endswith(".rup.gz"):
            yield item
        for value in item.values():
            yield from proofs(value)
    if isinstance(item, list):
        for value in item:
            yield from proofs(value)


def describe(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": digest(path)}


def main():
    manifest = RESULTS / "manifest.json"
    receipts = [p for p in sorted(RESULTS.glob("*.json")) if p != manifest]
    verified = {}
    for path in receipts:
        receipt = read(path)
        for proof in proofs(receipt):
            artifact = ROOT / proof["path"]
            if artifact.parent != GEN or describe(artifact) != proof:
                raise ValueError(f"{path.name} has an invalid proof commitment")
            verified[proof["path"]] = proof
        if "witness_sha256" in receipt or "projection" in receipt:
            target = GEN / f"{path.stem}_projection.json"
            want = receipt.get("witness_sha256") or receipt["projection"]["witness_sha256"]
            if digest(target) != want:
                raise ValueError(f"{path.name} has an invalid binary witness commitment")
        if "witness_sha256" in receipt.get("complement", {}):
            target = GEN / f"{path.stem}_complement.json"
            if digest(target) != receipt["complement"]["witness_sha256"]:
                raise ValueError(f"{path.name} has an invalid three-class witness commitment")
        if "full_witness_sha256" in receipt:
            target = GEN / f"{path.stem}_complement.json"
            if digest(target) != receipt["full_witness_sha256"]:
                raise ValueError(f"{path.name} has an invalid flexible witness commitment")
    owned = Path(__file__).parent
    sources = sorted(owned.glob("*.py")) + sorted(owned.glob("*.cpp")) + [
        ROOT / "scripts/work/W203" / name
        for name in ("shadow.py", "rup_replay.py", "screen.py", "replay.py", "artifacts.py")
    ] + [ROOT / "scripts/work/W251/check_rup.cpp"]
    bulk = [describe(p) for p in sorted(GEN.iterdir()) if p.is_file() and p.name != ".gitignore"]
    commit = {
        "utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        "sources": [describe(p) for p in sources],
        "compact_receipts": [describe(p) for p in receipts],
        "checked_proof_commitments": len(verified),
        "bulk": bulk,
        "bulk_bytes": sum(item["bytes"] for item in bulk),
    }
    save(manifest, commit)
    compact = [p.stat().st_size for p in (*receipts, manifest)]
    if max(compact) >= 1024**2 or sum(compact) >= 5 * 1024**2:
        raise ValueError("compact artifact budget exceeded")
    print(f"{len(compact)} compact receipts, {sum(compact)} bytes, largest {max(compact)} bytes")
    print(f"{len(verified)} verified proof hashes, {len(bulk)} generated files, {commit['bulk_bytes']} bytes")


if __name__ == "__main__":
    main()

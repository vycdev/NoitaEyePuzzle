"""Record compact receipts for this task's ignored data."""
import argparse
import json
import subprocess

from cr1391_common import BULK, COPY, RECEIPTS, ROOT, check, digest, load, matches, save, stamp


def inventory(directory):
    manifest = directory / "SHA256_MANIFEST.jsonl"
    bytes_count = 0
    files_count = 0
    with manifest.open("w") as stream:
        for path in sorted(directory.rglob("*")):
            relative = path.relative_to(directory)
            if ("cache" in relative.parts or "tmp" in relative.parts
                    or path == manifest or not path.is_file()):
                continue
            if path.is_symlink():
                raise ValueError(f"Bulk archive retained a dependency on its source clone: {path}")
            pin = digest(path)
            stream.write(json.dumps(pin, sort_keys=True) + "\n")
            bytes_count += pin["bytes"]
            files_count += 1
    return {"directory": str(directory.relative_to(ROOT)), "manifest": digest(manifest),
            "files": files_count, "bulk_bytes": bytes_count}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle-base")
    args = parser.parse_args()
    stamp("closeout_start")
    seal_history = None
    if args.bundle_base:
        # Keep the original local commit chronology checkable if another lane's
        # push requires main to be rebased during closeout.
        bundle = BULK / "pre_rebase_seal_history.bundle"
        subprocess.run(["git", "-c", "pack.threads=1", "bundle", "create", str(bundle),
                        "refs/heads/main", f"^{args.bundle_base}"], cwd=ROOT, check=True)
        subprocess.run(["git", "bundle", "verify", str(bundle)], cwd=ROOT, check=True)
        seal_history = digest(bundle)
    historical = load(RECEIPTS / "PORTFOLIO_SEALS.json")
    check(ROOT / historical["result"]["path"], historical["result"])
    continuation = load(COPY / "FREEZE.json")
    runtime_sources = []
    for pin in continuation["runtime_sources"]:
        path = ROOT / pin["path"]
        if not matches(path, pin):
            # The running job preserved its original launcher. The main checkout
            # contains the subsequent startup-race repair.
            path = COPY / "source_pins" / pin["path"]
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.is_file():
                path.write_bytes(subprocess.check_output(
                    ["git", "show", f"6b5902713:{pin['path']}"], cwd=ROOT))
        check(path, pin)
        runtime_sources.append(digest(path))
    audits = [inventory(directory) for directory in (COPY, BULK)]
    selected = load(RECEIPTS / "CORRECTNESS.json")["pinned_dependencies"]
    for pin in selected:
        check(ROOT / pin["path"], pin)
    save(RECEIPTS / "BULK_MANIFEST.json", {
        "archives": audits, "skipped": ["cache directories", "tmp directories"],
        "continuation_runtime_sources_verified": runtime_sources,
        "pre_rebase_seal_history": seal_history,
        "prior_1390_pins_rechecked": len(selected),
        "reports": "See REPRODUCE.md for exact stage commands; copied long-job data are archived locally.",
        "checkpoint": stamp("closeout_checkpoint"),
    })


if __name__ == "__main__":
    main()

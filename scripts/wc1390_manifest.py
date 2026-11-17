"""Write a compact inventory of ignored WORDCRIB outputs."""
import json

from wc1390_run import BULK, RECEIPTS, digest, save, stamp


def main():
    entries = [digest(path) for path in sorted(BULK.rglob("*"))
               if path.is_file() and path.name != ".gitignore"]
    manifest = {"fields": ["path", "bytes", "sha256"], "total_bytes": sum(x["bytes"] for x in entries),
                "files": [[x["path"], x["bytes"], x["sha256"]] for x in entries]}
    packed = json.dumps(manifest, separators=(",", ":")) + "\n"
    if len(packed) > 990_000:
        full = BULK / "full_manifest.json"
        full.write_text(packed)
        manifest = {"full_manifest": digest(full), "total_bytes": manifest["total_bytes"],
                    "files_in_full_manifest": len(entries)}
        packed = json.dumps(manifest, indent=2) + "\n"
    (RECEIPTS / "BULK_MANIFEST.json").write_text(packed)
    save(RECEIPTS / "CLOSEOUT.json", {"file_count": len(entries),
                                    "bulk_bytes": manifest["total_bytes"],
                                    **stamp("research_closeout")})


if __name__ == "__main__":
    main()

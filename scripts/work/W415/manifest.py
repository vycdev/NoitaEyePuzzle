"""Pin W415 deliverables and exact regenerable bulk artifacts."""

from support import GEN, OUT, ROOT, save, sha


def entry(path):
    return {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size, "sha256": sha(path)}


def main():
    report = ROOT / "notes/work/WORK_W415.md"
    scripts = sorted((ROOT / "scripts/work/W415").iterdir())
    receipts = sorted(path for path in OUT.glob("*.json") if path.name != "manifest.json")
    bulk = sorted(path for path in GEN.iterdir() if path.is_file())
    assert all(path.suffix in {".py", ".cpp"} for path in scripts)
    results = list(map(entry, receipts))
    assert all(item["bytes"] < 1024**2 for item in results)
    assert sum(item["bytes"] for item in results) < 5 * 1024**2
    data = {"note": entry(report), "scripts": list(map(entry, scripts)), "results": results,
            "generated": list(map(entry, bulk)),
            "commands_from_repository_root": [
                'export TMPDIR="$PWD/generated/work_W415"',
                'mkdir -p "$TMPDIR" results/work/W415',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/pinned.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/packets.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/calibrate.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/sealed.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/euler_orbit.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/later.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/walk.py --qualify',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/alternate.py --qualify',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/alternate.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/walk.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/summarize.py',
                '~/eyeloop/venv/bin/python -B scripts/work/W415/manifest.py',
            ]}
    target = OUT / "manifest.json"
    save(target, data)
    assert target.stat().st_size < 1024**2
    assert target.stat().st_size + sum(item["bytes"] for item in results) < 5 * 1024**2
    print(len(results) + 1, "compact receipts;", len(bulk), "regenerable bulk artifacts")


if __name__ == "__main__":
    main()

"""Manifest task-owned artifacts and retain the frozen practice handoff."""
import stat

from ft1578_runtime import pin, read
from ps1792_run import OUT, ROOT, WORK, checkpoint, init, meter


def close():
    init()
    started = meter()
    if (OUT / "RETENTION.json").exists():
        raise FileExistsError("Keep the original retention receipt")

    pinned_locks = {}
    for name in ("STAGE3_INPUTS", "PROBE600_INPUTS", "SEALED_INPUTS", "SEALED_SEEDS"):
        row = read(OUT / f"{name}.json") or {}
        for spec in row.get("answers", {}).values():
            pinned_locks[ROOT / spec["path"]] = spec
        if "seed_file" in row:
            spec = row["seed_file"]
            pinned_locks[ROOT / spec["path"]] = spec

    keep_folders = {"assets", "sources", "sealed-packets", "sealed-seeds", "sealed-evaluator"}
    keep_case_artifacts = {
        "replay-S1-1773-en0.json", "replay-S2-1753-en1.json", "replay-original-S1-1739-en0.json",
        "1739-en0.S0.witness.json", "evidence-controls.json",
    }
    for name in ("STAGE1", "STAGE3", "PROBE600"):
        row = read(OUT / f"{name}.json") or {}
        for trial in row.get("cases", {}).values():
            for leg in trial["legs"].values():
                for key in ("output", "rankings"):
                    if leg.get(key):
                        keep_case_artifacts.add((ROOT / leg[key]["path"]).name)

    miss_inputs = set()
    opened = read(OUT / "STAGE3.json") or {}
    for tag, trial in opened.get("cases", {}).items():
        if tag.endswith("-shuffle") or trial["grade"].get("qualifies"):
            continue
        for spec in (trial["proposal"], trial["soft"], trial["pick"],
                     *(trial["input"][kind] for kind in ("packet", "root", "prefix"))):
            miss_inputs.add(ROOT / spec["path"])
    kept, removed = [], []
    for path in sorted(p for p in WORK.rglob("*") if p.is_file()):
        relative = path.relative_to(WORK)
        mode = stat.S_IMODE(path.stat().st_mode)
        if mode:
            record = pin(path)
        else:
            record = pinned_locks.get(path, dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size))
        keep = (relative.parts[0] in keep_folders or path == WORK / ".gitignore"
                or path in miss_inputs or relative.parts[0] == "workers" and path.name in keep_case_artifacts)
        if keep:
            kept.append(record)
        else:
            removed.append(record)
    checkpoint("RETENTION", status="MANIFESTED", kept=kept, removed=removed,
               kept_bytes=sum(row["bytes"] for row in kept),
               removed_bytes=sum(row["bytes"] for row in removed),
               kept_miss_inputs=sorted(str(path.relative_to(ROOT)) for path in miss_inputs),
               regeneration_commands=["~/eyeloop/venv/bin/python -B scripts/ps1792_run.py " + step
                                      for step in ("stage0", "plan", "controls", "develop", "freeze", "opened")],
               regeneration_note="Use an isolated task directory and a new awake clock. "
               "The pushed protocol records the open seeds. The sealed packets have private seeds.",
               cpu_seconds=meter() - started)
    for row in removed:
        path = ROOT / row["path"]
        assert path.is_relative_to(WORK)
        path.unlink()
    checkpoint("CLOSEOUT", status="COMPLETE", retained_bytes=sum(row["bytes"] for row in kept),
               removed_bytes=sum(row["bytes"] for row in removed),
               task_owned_scratch_only=True, cpu_seconds=meter() - started)


if __name__ == "__main__":
    close()

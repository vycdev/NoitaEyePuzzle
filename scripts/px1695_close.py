"""Verify retained puzzle files and record the measured worker totals."""

from px1695_runtime import (ASSETS, EVALUATOR, INPUTS, OUT, ROOT, RUNS, TMP, WORK, boundary,
                            checkpoint, committed, pin, read, setup, timings, verify, write)

GIB = 1 << 30


def run():
    boundary("CLOSEOUT")
    panel = read(OUT / "STAGE3.json")
    pilot = read(OUT / "STAGE2.json")
    assert len(pilot["cases"]) == 7 and panel["status"] in {"SEALED_ONLY", "PASS", "DID_NOT_PASS"}
    manifest_path = OUT / "SEALED43_INPUTS.json"
    manifest = read(manifest_path)
    sealed_answers = {spec["path"]: spec for spec in manifest["answer_commitments"].values()}
    parts = (ASSETS, EVALUATOR, INPUTS, RUNS, TMP, WORK / "sources")
    files = sorted(path for part in parts for path in part.rglob("*") if path.is_file())
    scratch_bytes = sum(path.stat().st_size for path in files if path.is_relative_to(TMP))
    removed = []
    if scratch_bytes > GIB:
        # The reduced root domains and source pins are already in the packet manifests.
        for path in sorted(TMP.glob("*.export.json"), key=lambda item: -item.stat().st_size):
            if scratch_bytes <= GIB:
                break
            receipt = pin(path)
            scratch_bytes -= receipt["bytes"]
            path.unlink()
            removed.append(receipt)
        files = [path for path in files if path.exists()]

    retained = []
    for path in files:
        relative = str(path.relative_to(ROOT))
        # A retained sealed answer gets its original evaluator pin without being reopened.
        retained.append(sealed_answers[relative] if relative in sealed_answers else pin(path))
    assert all((ROOT / spec["path"]).stat().st_size == spec["bytes"] for spec in sealed_answers.values())
    records = {spec["path"]: spec for spec in retained}
    assert len(records) == len(retained)

    def confirm(spec):
        assert records[spec["path"]] == spec

    for spec in manifest["inputs"].values():
        for field in ("packet", "root"):
            confirm(spec[field])
    for row in pilot["cases"].values():
        for field in ("native", "original", "repaired", "payload"):
            confirm(row["proposal"][field])
        for arm in row["attempts"].values():
            if arm.get("snapshot"):
                confirm(arm["snapshot"])
    for spec in read(OUT / "FREEZE.json")["dependencies"]:
        if spec["path"].startswith(str(WORK.relative_to(ROOT)) + "/"):
            confirm(spec)
        else:
            verify(spec)

    uses = timings()
    assert all(row["reaped"] for row in uses)
    prior_seals = {name: committed(OUT / name) for name in ("FREEZE.json", "SEALED43_INPUTS.json")}
    if (OUT / "SEALED43_DECISIONS.json").exists():
        prior_seals["SEALED43_DECISIONS.json"] = committed(OUT / "SEALED43_DECISIONS.json")
    write(OUT / "REPLAY_MANIFEST.json", dict(
        files=retained, removed=removed, retained_logical_bytes=sum(spec["bytes"] for spec in retained),
        sealed_answers="Original evaluator hashes copied without reopening during closeout",
        seals=prior_seals,
        regeneration=dict(preflight="python -B scripts/px1695_preflight.py",
                          freeze="python -B scripts/px1695_checks.py freeze",
                          diagnostics="python -B scripts/px1695_checks.py diagnostic",
                          opened="python -B scripts/px1695_run.py pilot",
                          panel="python -B scripts/px1695_run.py panel",
                          execution="macOS arm64, ~/eyeloop/venv Python 3.12, frozen 1691 binaries, "
                                    "pinned source bodies and seeds, clang++ using FREEZE.json",
                          note="Use the committed source and packet receipts for exact input replay. "
                               "Timed native paths can complete differing work on another run.")))
    checkpoint("CLOSEOUT", status="PASS", children=len(uses),
               reaped_child_cpu_seconds=sum(row["cpu_seconds"] for row in uses),
               peak_child_rss_bytes=max(row["peak_rss_bytes"] for row in uses),
               peak_child_threads=max(row["peak_sampled_threads"] for row in uses),
               watchdogs=[dict(label=row["label"], reason=row["watchdog"]) for row in uses if row["watchdog"]],
               retained_files=len(retained), removed_scratch_bytes=sum(row["bytes"] for row in removed),
               retained_logical_bytes=sum(spec["bytes"] for spec in retained),
               manifest=pin(OUT / "REPLAY_MANIFEST.json"))


if __name__ == "__main__":
    setup()
    run()

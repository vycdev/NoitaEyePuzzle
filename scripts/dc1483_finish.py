"""Record ignored DECKCLAUSE artifacts without committing puzzle texts or keys."""
from dc1483_watch import OUT, WORK, checkpoint, setup
from sc1409_replay_io import pin, read


def closeout():
    stage0 = read(OUT / "STAGE0.json")
    stage1 = read(OUT / "STAGE1.json") if (OUT / "STAGE1.json").exists() else None
    paths = [WORK / name for name in ("root_export", "root_export.cpp", "root_export.o", "start.json")]
    for directory in ("inputs", "answers", "outputs"):
        paths.extend(path for path in (WORK / directory).iterdir() if path.is_file())
    files = [pin(path) for path in sorted(paths) if path.is_file()]
    checkpoint("BULK_MANIFEST", status="RECORDED", files=files, bytes=sum(row["bytes"] for row in files),
               pins=pin(OUT / "PINS.json") if (OUT / "PINS.json").exists() else None,
               regenerate=dict(
                   entry_point="/Users/vycdev/eyeloop/venv/bin/python -B scripts/dc1483_run.py",
                   stage0="Run all0 with no previous generated/dc1483/start.json. "
                          "Use the exact opened CLAUSELEAN inputs and roots pinned in STAGE0_START.",
                   stage1="Run practice after Stage 0 passes. The 1457 PLANTS receipt pins each "
                          "opened input. ROOT_BUILD pins the native source and local build commands.",
                   timing="Replay uses the same solver and bounded settings. Time and RSS receipts may differ.",
               ))
    stop = bool(stage1 and stage1["status"] == "STOP_SAME_WALL")
    checkpoint("CLOSEOUT", status="RESEARCH_COMPLETE", stage0=stage0["status"],
               stage1=stage1["status"] if stage1 else "WITHHELD",
               remaining_stages_withheld_by_pilot=stop,
               restricted_inputs_opened=False, actual_eye_input=False,
               source_discovery_scope="A filename-only results listing used source-manifest name filters; "
                                      "historical packet contents were opened only at exact allowed paths.",
               files_owned=["notes/DECKCLAUSE_20261119.md", "notes/pending/step1483_IDEAS_ROWS.md",
                            "scripts/dc1483_*.py", "results/deckclause_1483_20261119/",
                            "generated/dc1483/"])


if __name__ == "__main__":
    setup()
    closeout()

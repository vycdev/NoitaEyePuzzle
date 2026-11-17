"""Seal trained weights, apply the owner's learning-curve rule, index bulk."""
from ls1339_precheck import *


def read(path):
    return json.loads(Path(path).read_text())


def freeze():
    clock("stage1_complete_before_stage2")
    done = read(R / "TRAINING_DONE.json")
    assert pin(done["weights"]["path"]) == done["weights"]
    sources = ["ls1339_network.py", "ls1339_soft.py", "ls1339_solver.py", "ls1339_search.cpp"]
    write(R / "WEIGHTS_FREEZE.json", dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        weights=done["weights"], samples=done["samples"], training_seconds=done["seconds"],
        settings=pin(R / "TRAINING_PROTOCOL.json"), source_isolation=pin(R / "DATA_ISOLATION.json"),
        code=[pin(ROOT / "scripts" / name) for name in sources],
        native=pin(G / "search"), language_tables=[pin(G / f"lm_{language}.bin") for language in ("en", "fi")],
        no_training_after_freeze_in_this_run=True))
    curve = read(R / "LEARNING_CURVE.json")["curve"]
    final = curve[-1]
    before = min(curve, key=lambda point: abs(point["seconds"] - (final["seconds"] - 1800)))
    assert abs(before["seconds"] - (final["seconds"] - 1800)) < 5, "MISSING_LAST_30_MINUTE_POINT"
    rows = []
    for language in ("en", "fi"):
        a = next(row for row in before["rows"] if row["language"] == language)
        b = next(row for row in final["rows"] if row["language"] == language)
        delta = b["network_accuracy"] - a["network_accuracy"]
        rows.append(dict(language=language, before_accuracy=a["network_accuracy"], final_accuracy=b["network_accuracy"],
            gain_percentage_points=100 * delta, trigger=delta >= .01,
            wrong_key_accuracy=b["wrong_key_accuracy"], unknown_letters=b["unknown_letters"]))
    write(R / "LONGJOB_TRIGGER.json", dict(request_required=any(row["trigger"] for row in rows), rows=rows,
        first_seconds=before["seconds"], last_seconds=final["seconds"], interval_seconds=final["seconds"] - before["seconds"],
        threshold_percentage_points=1, owner_rule="Either language gaining >=1pp over the last30minutes makes this a first look, not a verdict"))
    clock("stage1_complete_checkpoint")


def manifest():
    clock("closeout_manifest_before")
    important = []
    patterns = ["training/*.npz", "training/STATE.json", "validation_*.npz", "books/*.txt", "books/*.html",
                "inputs/*.json", "evaluation/*.json", "outputs/*", "source_audit.json", "search", "lm_*.bin", "lm_*.npz",
                "mlx-v0.32.4.tar.gz", "mlx_cpu_build/libmlx.dylib", "cpu_python/mlx/core*.so",
                "archive/*", "tmp/inference_failed_*.log", "tmp/onehot*.warm"]
    seen = set()
    for pattern in patterns:
        for path in sorted(G.glob(pattern)):
            if path.is_file() and path not in seen:
                seen.add(path)
                important.append(pin(path))
    write(R / "BULK_MANIFEST.json", dict(files=important, storage="generated/ls1339; ignored",
        python=PY, dependencies=dict(mlx="0.32.4 CPU-only source build with installed frontend", numpy="installed", scipy="installed", compiler="clang++ -O3 -std=c++17"),
        reproducibility="All key, text, validation and solver seeds in committed protocols. Restore exact source bodies by frozen SOURCES IDs and verify hashes; do not rerun source selection against a later reservation ledger.",
        commands=["python -B scripts/ls1339_backend.py", "python -B scripts/ls1339_data.py restore", "python -B scripts/ls1339_data.py fast-check", "python -B scripts/ls1339_network.py validation", "clang++ -O3 -std=c++17 scripts/ls1339_search.cpp -o generated/ls1339/search", "python -B scripts/ls1339_solver.py setup", "python -B scripts/ls1339_regenerate.py run", "python -B scripts/ls1339_finish.py freeze", "python -B scripts/ls1339_solver.py controls", "python -B scripts/ls1339_solver.py solve <dev_tag> W", "python -B scripts/ls1339_solver.py solve null25 W", "python -B scripts/ls1339_solver.py grade", "python -B scripts/ls1339_replay.py"],
        later_task_clock="Set LS1339_TASK_START_UTC to the new owner's task start; per-call1200s settings remain frozen. No override was used in1339.",
        owned_code=[pin(path) for path in sorted((ROOT / "scripts").glob("ls1339_*")) if path.is_file()]))
    clock("closeout_manifest_checkpoint")


if __name__ == "__main__":
    {"freeze": freeze, "manifest": manifest}[sys.argv[1]]()

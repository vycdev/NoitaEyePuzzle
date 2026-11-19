"""Hash task-local outputs and prepare the reproduction manifest."""
import gzip
import json
import shutil

from rm1478_core import ROOT, WORK, OUT, clock, pin, write

SMALL_AND_BULK = (
    "corpus.jsonl", "corpus.bin", "source_index.jsonl", "source_members.jsonl",
    "length.tsv", "length_rows.tsv", "length_geometry.tsv", "length_by_source.jsonl",
    "length_candidates.jsonl", "multi_source_fits.tsv.gz",
    "repeat.tsv", "repeat_rows.tsv", "repeat_geometry.tsv", "joint_candidates.jsonl",
    "offset_near_misses.jsonl", "refrain_catalog.jsonl", "plant.bin", "plant.tsv",
    "plant_rows.tsv", "plant_geometry.tsv", "null.tsv", "null_distributions.jsonl",
    "ranked_cribs.json", "eye_verdict_rows.json",
)


def compress_spacings():
    path = WORK/"multi_source_fits.tsv"
    result = path.with_suffix(".tsv.gz")
    if not path.is_file():
        assert result.is_file()
        return
    with path.open("rb") as source, result.open("wb") as stream:
        with gzip.GzipFile(filename="",mode="wb",fileobj=stream,mtime=0,compresslevel=3) as zipped:
            shutil.copyfileobj(source,zipped,1024*1024)
    # Keep the archive only after verifying an independent streaming decode.
    with path.open("rb") as source, gzip.open(result,"rb") as zipped:
        while True:
            block = source.read(1024*1024)
            assert block == zipped.read(1024*1024)
            if not block:
                break
    path.unlink()


def main():
    clock("closeout_before")
    compress_spacings()
    with (WORK/"source_members.jsonl").open("w") as output:
        for path in sorted((WORK/"sources").rglob("*")):
            if path.is_file():
                output.write(json.dumps(pin(path),sort_keys=True)+"\n")
    command = (
        "mkdir -p generated/rm1478",
        "printf '*\\n' > generated/rm1478/.gitignore",
        "export PYTHONDONTWRITEBYTECODE=1 RM1478_REPLAY=1",
        "~/eyeloop/venv/bin/python scripts/rm1478_core.py",
        "~/eyeloop/venv/bin/python scripts/rm1478_run.py stage1",
        "~/eyeloop/venv/bin/python scripts/rm1478_near.py",
        "~/eyeloop/venv/bin/python scripts/rm1478_repeats.py",
        "~/eyeloop/venv/bin/python scripts/rm1478_controls.py",
        "~/eyeloop/venv/bin/python scripts/rm1478_pilot.py stage4",
        "~/eyeloop/venv/bin/python scripts/rm1478_manifest.py",
    )
    bulk = [pin(WORK/name) for name in SMALL_AND_BULK if (WORK/name).is_file()]
    write(OUT/"MANIFEST.json",dict(regenerate=command, dependencies=[
        "Apple Silicon macOS with libproc and kqueue", "Python 3.12 in ~/eyeloop/venv",
        "clang++ with C++17", "Local WAK archives and ignored sources in SOURCES.json",
        "Opened step 1470 public-book bodies named 1475 opened receipts and historical source model",
    ], timestamp_note="The commands write replay outputs under generated/rm1478/replay and start a separate awake clock.",
    inputs=[pin(path) for path in [ROOT/"scripts/historical_wak_source.py",
           *sorted((ROOT/"scripts").glob("rm1478_*"))]], generated=bulk,
    game_raw_files="source_members.jsonl pins every extracted member by local size and SHA-256.",
    storage="Generated text, candidate lists and copies of local game members are ignored.",
    budget=dict(awake_seconds=10800,max_workers=2,worker_rss_bytes=4294967296,
                solver_start_free_bytes_min=5368709120)))
    clock("closeout_after", generated_pins=len(bulk))


if __name__ == "__main__":
    main()

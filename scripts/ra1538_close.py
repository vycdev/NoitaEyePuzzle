"""Inventory the finished ROWAGREE29 run and preserve replayable certificates."""
from collections import Counter
import gzip
import json
from pathlib import Path
import shutil

import bg1535_run as controller
from ra1538_inputs import BG, HIT, OUT, P3, SHUFFLE, SP, WORK, verify_record
from ra1538_run import configure
from sc1409_replay_io import parse, pin, read, verify

GIB = 1 << 30


def matched_shuffle(specs):
    plant, shuffled = [parse(verify(specs[label]["packet"])["path"]) for label in (P3, SHUFFLE)]
    assert plant.crib == shuffled.crib and plant.ciphertext != shuffled.ciphertext
    prefix = 0
    for known, body, null in zip(plant.crib, plant.ciphertext, shuffled.ciphertext, strict=True):
        length = known.index(None)
        assert body[:length] == null[:length] and Counter(body[length:]) == Counter(null[length:])
        prefix += length
    return dict(messages=len(plant.crib), prefix_characters=prefix,
                per_message_suffix_histograms_equal=True)


def closeout():
    configure()
    start = read(OUT / "START.json")["awake_clock"]
    assert controller.awake() < start + 12600
    controller.checkpoint("CLOSEOUT_START", status="RUNNING")
    preflight = read(OUT / "STAGE0.json")
    stage2 = read(OUT / "STAGE2.json")
    stage3 = read(OUT / "STAGE3.json")
    timings = [check["timing"] for check in preflight["controls"].values()]
    arms = list(stage2.get("arms", {}).values())
    if stage3["status"] == "DONE":
        arms.append(stage3["arm"])
    specs = read(WORK / "manifest.json")
    hit_key = read(verify(specs[HIT]["answer"])["path"])
    hit_pins = read(OUT / "STAGE2_SELECTION.json")["hit_pins"]
    hit_compatible = sum(hit_key["T"][letter] == row for letter, row in hit_pins)
    solutions = []
    for arm in arms:
        result = read(verify(arm["result"])["path"])
        raw_path = Path(verify(arm["raw"])["path"])
        raw = read(raw_path)
        case = parse(verify(specs[arm["root"]]["packet"])["path"])
        for record in raw["certificates"]:
            verify_record(case, record)
        timings.append(result["timing"])
        solutions.append(dict(raw=arm["raw"], certificates=len(raw["certificates"]),
                              messages_replayed=9 * len(raw["certificates"])))

    assert all(timing["reaped"] and timing["free_bytes_before"] >= 6 * GIB for timing in timings)
    sources = read(OUT / "ARCHIVED_REPLAY.json")["sources"]
    for item in sources.values():
        verify(item["source"])
        verify(item["copy"])
    verify(read(BG / "391-EN0.json")["raw"])
    assert read(SP / "RETAINED.json")["status"] == "CLEAN"

    outputs = WORK / "outputs"
    bulk = sorted(path for path in outputs.iterdir() if path.is_file())
    bytes_before = sum(path.stat().st_size for path in bulk)
    discarded, compact_certificates = [], []
    if bytes_before > GIB:
        folder = WORK / "certificates"
        folder.mkdir(exist_ok=True)
        for item in solutions:
            path = Path(item["raw"]["path"])
            saved = folder / f"{path.stem}.jsonl.gz"
            with gzip.open(saved, "wt", encoding="utf-8") as stream:
                for row in read(path)["certificates"]:
                    stream.write(json.dumps(row, separators=(",", ":")) + "\n")
            compact_certificates.append(pin(saved))
        for path in bulk:
            discarded.append(pin(path))
            path.unlink()

    assert controller.awake() < start + 12600
    controller.checkpoint("CLOSEOUT", status="CLEAN", children=len(timings), all_reaped=True,
                          peak_rss_bytes=max(timing["peak_rss_bytes"] for timing in timings),
                          lowest_launch_free_bytes=min(timing["free_bytes_before"] for timing in timings),
                          closing_free_bytes=shutil.disk_usage(WORK).free,
                          memory_stops=sum(timing["watchdog"] == "memory" for timing in timings),
                          working_bytes=sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file()),
                          output_bytes_before_cleanup=bytes_before, removed=discarded,
                          compact_certificates=compact_certificates, arm_replays=solutions,
                          matched_shuffle=matched_shuffle(specs),
                          hit_pins_matching_archived_exact_witness=hit_compatible, total_hit_pins=len(hit_pins),
                          archived_pools_preserved_and_reverified=len(sources))


if __name__ == "__main__":
    closeout()

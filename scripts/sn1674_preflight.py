"""Verify the inherited puzzle commitments and diagnose the opened English pilot."""

import argparse
from datetime import datetime, timezone

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from hp1668_runtime import FREEZE, OUT as OLD_OUT, TIMER, WORK as OLD_WORK, committed, verify_frozen
from nj1606_common import setup

WORK = ROOT / "generated/suffixnogood37_1674"
OUT = ROOT / "results/suffixnogood37_1674_20261123"
MANIFEST = OLD_OUT / "PACKETS.json"
HARD_CAP = 14_400
RESERVE = 240


def remaining():
    return read(OUT / "START.json")["start_uptime_raw"] + HARD_CAP - awake()


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_seconds=round(HARD_CAP - remaining(), 3),
               remaining_awake_seconds=round(remaining(), 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(name):
    disk = free_disk()
    if remaining() <= RESERVE:
        raise TimeoutError("Measured awake budget reached the closeout reserve")
    checkpoint(f"{name}_START", status="RUNNING", disk_free_bytes=disk)


def configure():
    free_disk()
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    setup(WORK / "tmp")


def run(start_utc=None):
    configure()
    path = OUT / "START.json"
    assert not path.exists()
    sample = datetime.now(timezone.utc)
    start = datetime.fromisoformat(start_utc) if start_utc else sample
    assert start.tzinfo is not None and start <= sample
    write(path, dict(start_utc=start.isoformat(), first_recorded_sample_utc=sample.isoformat(),
                     start_uptime_raw=awake() - (sample - start).total_seconds(),
                     hard_awake_seconds=HARD_CAP, clock="CLOCK_UPTIME_RAW",
                     start_basis="Conservative UTC second before the first disk and repository checks"))
    begin("STAGE0")
    manifest = read(MANIFEST)
    manifest_commit = committed(MANIFEST)
    old_policy = verify(manifest["protocol"])
    assert committed(OLD_OUT / "PROTOCOL.json") == manifest["pre_generation_commit"]
    inherited = verify_frozen()
    assert verify(read(ROOT / old_policy["path"])["prior_freeze"]) == inherited["freeze"]
    inherited["decoder_dependencies"] = [
        verify(spec) for spec in read(ROOT / inherited["historical_decoder"]["path"])["dependencies"]
    ]
    assert verify(manifest["dependencies"]["bridge"]) == verify(inherited["native_timer"], TIMER)
    selector = [verify(spec) for spec in manifest["dependencies"]["selector"]]

    old_receipts = {}
    orders = []
    for name in ("STAGE1_DECISIONS", "STAGE2_DECISIONS", "STAGE1", "STAGE2", "STAGE3"):
        previous = OLD_OUT / f"{name}.json"
        saved = read(previous)
        old_receipts[name] = dict(pin=pin(previous), commit=committed(previous))
        if name.endswith("_DECISIONS"):
            orders.extend(saved["order"])
            assert set(saved["order"]) == set(saved["decisions"])
    assert set(orders) == {"pilot-en-960", "fi0-960", "fi0-960-shuffle", "fi1-960", "fi1-960-shuffle"}
    assert read(OLD_OUT / "STAGE1.json")["status"] == "STOP"
    assert read(OLD_OUT / "STAGE2.json")["omitted_english"]
    assert read(OLD_OUT / "STAGE3.json")["status"] == "SKIPPED"
    for label in ("en0", "en1"):
        for suffix in ("", "-shuffle"):
            for artifact in ("snapshot.json", "decision.json", "log"):
                assert not (OLD_WORK / f"solver/{label}-960{suffix}.{artifact}").exists()
        # Stat keeps sealed answer contents out of the preflight process.
        spec = manifest["answers"][label]
        assert (ROOT / spec["path"]).stat().st_size == spec["bytes"]

    inputs = {}
    for tag, entry in manifest["inputs"].items():
        packet, root = (verify(entry[field]) for field in ("packet", "root"))
        data = read(ROOT / packet["path"])
        seen = {glyph for line, crib in zip(data["ciphertext"], data["crib"], strict=True)
                for glyph, letter in zip(line, crib, strict=True) if letter is not None}
        assert len(seen) == data["n"] == 37
        inputs[tag] = dict(packet=packet, root=root, glyphs_in_supplied_prefix=sorted(seen))
    opened = {label: verify(manifest["answers"][label]) for label in ("pilot-en", "fi0", "fi1")}
    sealed = {label: manifest["answers"][label] for label in ("en0", "en1")}

    pilot = read(OLD_OUT / "STAGE1_DECISIONS.json")["decisions"]["pilot-en-960"]
    snapshot, log = (verify(pilot[field]) for field in ("search_seal", "log"))
    counters = read(ROOT / snapshot["path"])
    assert counters["status"] == "TIME_CAP" and counters["prefix_models"] == 0
    assert counters["unreadable_prefix_models"] == 0 and counters["certificate"] is None
    n, a = 37, 27
    checkpoint("STAGE0", status="PASS", manifest=pin(MANIFEST), manifest_commit=manifest_commit,
               policy=old_policy, prior_receipts=old_receipts, prior_dispatch=orders,
               frozen=inherited, selector=selector, bridge=pin(TIMER), inputs=inputs,
               opened_answer_pins=opened, sealed_answer_manifest_pins=sealed,
               sealed_pin_method="Committed digest and on-disk size only. Neither answer content was opened.",
               baseline_blocking=dict(rule="Block every selected reset cell and move cell",
                                      full_key_cells=n * (a + 1), move_cells=n * a,
                                      existing_smaller_block=False),
               english_diagnosis=dict(snapshot=snapshot, log=log,
                   watchdog_awake_seconds=pilot["timing"]["awake_seconds"],
                   setup_and_partition_awake_s=counters["partition_finished_s"],
                   search_interval_awake_s=counters["elapsed"] - counters["partition_finished_s"],
                   elapsed_to_final_snapshot_s=counters["elapsed"], replay_failure_awake_s=0,
                   prefix_models=0, failed_replays=0, roots_closed=counters["root_closed"],
                   roots_total=counters["root_total"],
                   conclusion="Replay clauses cannot help before the first prefix key."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-utc", help="Conservative recorded UTC start when setup already began")
    run(parser.parse_args().start_utc)

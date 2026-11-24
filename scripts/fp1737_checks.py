"""Check the archived puzzle runner and publish the pre-read rule."""

from datetime import datetime
import os
from pathlib import Path
import signal
import subprocess
import sys

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, utc, write

OUT = ROOT / "results/fastprop83_1737_20261124"
WORK = ROOT / "generated/fastprop83_1737"
START_UTC = "2026-11-24T17:32:59+00:00"
FREEZE = "67a36f7b2"
LIMIT = 14400
CUTOFF = 30


def deadline():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def checkpoint(name, **fields):
    left = deadline() - awake()
    write(OUT / f"{name}.json", dict(utc=utc(), awake_seconds=round(LIMIT - left, 3),
                                    remaining_awake_seconds=round(left, 3), **fields))
    print(name, fields.get("status"), round(left, 2), flush=True)


def pre_read(packet, guess):
    # The language terms in the archived routine do not affect its path.
    from collections import Counter
    from se1736_scores import hidden

    counts = hidden(packet, guess, (Counter(), Counter(), None))
    lengths = counts["hidden_lengths"]
    return dict(hidden_lengths=lengths, hidden_positions=sum(lengths),
                hidden_total=counts["hidden_total"], plant_like=sum(lengths) >= CUTOFF)


def run():
    from ji1728_precheck import OUT as PRIOR
    from nj1606_common import replay
    from sc1409_replay_io import text_hash
    from se1731_panel import DEFAULT_ORDER, PROTOCOL, checked, confirm_pushed, git, publish
    from se1736_grade import decision, pair, selection
    from sh1727_panel import probe

    if not (OUT / "START.json").exists():
        age = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=awake() - age,
                                      clock="CLOCK_UPTIME_RAW", hard_awake_seconds=LIMIT))
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    git("fetch", "origin", "main")
    freeze = git("rev-parse", FREEZE).stdout.decode().strip()
    assert confirm_pushed(PROTOCOL, freeze) == freeze
    assert confirm_pushed(PROTOCOL) == freeze
    protocol = read(PROTOCOL)
    for spec in protocol["code"]:
        confirm_pushed(checked(spec), freeze)
    for field in ("continuation", "inherited", "memory_correction", "read_compatibility",
                  "opened_feasibility", "original"):
        checked(protocol[field])
    inherited = read(checked(protocol["inherited"]))
    correction = read(checked(protocol["memory_correction"]))
    assets = (*inherited["code"].values(), *inherited["assets"].values(), *inherited["launcher"],
              inherited["schedule"], *correction["code"], *correction["assets"])
    for spec in assets:
        checked(spec)

    prior = read(PRIOR / "STAGE3_INPUTS.json")["inputs"]["en900"]
    known = replay(read(checked(prior["packet"])), read(checked(prior["answer"])), "L1249")
    assert known["messages"] == 9 and known["letters"] == 1027
    old = decision("en1")
    key = read(checked(old["witness"]))
    witness = replay(read(checked(old["packet"])), key, "L1249")
    witness["text_sha256"] = text_hash(key["plaintext"])
    assert witness == old["replay"]

    control_end = min(deadline(), awake() + 40)
    normal = probe(5 * GIB // (1 << 20), "footprint-probe", control_end)
    fatal = probe(64, "footprint-probe", control_end)
    assert normal["returncode"] == 0 and fatal["returncode"] == -signal.SIGKILL

    old_path = ROOT / "results/portv6_83_1736_20261124/PRE_READ.json"
    confirm_pushed(old_path)
    historical = read(old_path)
    counts = {}
    for tag in DEFAULT_ORDER:
        data = read(pair(tag)[0])
        guess = read(checked(selection(tag)["proposal"]))
        counts[tag] = pre_read(data, guess)
        assert counts[tag]["hidden_lengths"] == historical["scores"][tag]["hidden_lengths"]
        assert counts[tag]["hidden_positions"] == historical["scores"][tag]["hidden_readable_positions"]
    checkpoint("STAGE0", status="PASS", protocol=pin(PROTOCOL), freeze_commit=freeze,
               inherited_pins=len(assets), known=known, archived_witness=witness,
               witness_pin=old["witness"], footprint_5gib=normal, over_limit_control=fatal)
    cutoff_path = OUT / "PREREAD_CUTOFF.json"
    write(cutoff_path, dict(status="FROZEN_BEFORE_DRAW", utc=utc(), cutoff=CUTOFF,
                            rule="Plant-like if the nine hidden-prefix lengths sum to at least 30.",
                            metric="Replay supplied letters as given even if the emitted glyph disagrees. "
                                   "For each message count hidden letters until its first glyph has no read site. "
                                   "Sum over the nine messages. The count uses no language model.",
                            basis=pin(old_path), reference_counts=counts, scope="Report only",
                            prior_proposer_freeze=freeze))
    paths = [Path(__file__).resolve(), *(OUT / f"{name}.json" for name in
              ("START", "STAGE0_START", "STAGE0", "PREREAD_CUTOFF"))]
    publish("Freeze the 83-card pre-read cutoff before fresh draws", paths)
    assert confirm_pushed(cutoff_path)


if __name__ == "__main__":
    environment(WORK / "tmp")
    run()

"""Restore the named synthetic sources, packets and frozen ranker in this workspace."""

from hashlib import sha256
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
import ho1783_run as h
import jr1787_stage0 as prior

WORK = ROOT / "generated/sitepath_1788"
OUT = ROOT / "results/sitepath_1788_20261125"
JOINT = ROOT / "results/jointrepair_1787_20261125"


def stage(name, cap=None):
    start = read(OUT / "START.json")
    now = awake()
    h.ACTIVE = start["start_awake"] + start["hard_awake_seconds"] - 120
    if cap is not None:
        h.ACTIVE = min(h.ACTIVE, (start["start_awake"] if name == "STAGE0" else now) + cap)
    h.require_time()
    clock_path = OUT / f"{name}_START.json"
    if not clock_path.exists():
        h.checkpoint(name + "_START", status="RUNNING", deadline_awake=h.ACTIVE, free_bytes=free_disk())
    else:
        h.ACTIVE = read(clock_path)["deadline_awake"]
        h.require_time()


def configure():
    h.WORK, h.OUT, h.ASSETS = WORK, OUT, WORK / "assets"
    h.setup()
    h.adapter.WORKER = ROOT / "scripts/sp1788_worker.py"


def seed(label):
    return int.from_bytes(sha256(f"SITEPATH_1788/{label}".encode()).digest()[:8], "big")


def draw(tag, practice, books, seeds):
    language = tag.split("-")[1]
    with patch.object(h.plants, "seed", seed):
        packet, key, info = h.plants.draw(practice, books[language], "L1249", "no-adjacent", tag)
    i = info["attempts"] - 1
    expected = seeds["cases"][tag]
    assert (info["seed"], info["reader_seed"], info["key_seed"]) == (
        expected["prose"], expected["layout"][i], expected["key"][i])
    return packet, key, info


def save_case(tag, packet, key):
    packet_path = WORK / "inputs" / f"{tag}.packet.json"
    key_path = WORK / "inputs" / f"{tag}.key.json"
    write(packet_path, packet)
    write(key_path, key)
    return dict(packet=pin(packet_path), evaluator=pin(key_path))


def replay():
    configure()
    stage("STAGE0", 1500)
    committed = h.git("show", "b0b0cc603:results/sitepath_1788_20261125/SEEDS.json")
    assert committed == (OUT / "SEEDS.json").read_bytes()
    assert h.git("merge-base", "--is-ancestor", "b0b0cc603", "origin/main") == b""
    seeds = read(OUT / "SEEDS.json")
    rule, builds = prior.frozen()
    try:
        with patch.object(prior, "WORK", WORK):
            cases, restored = prior.replay(rule)
        previous = read(JOINT / "REPLAYS.json")["replays"]
        for name, specs in restored["replays"].items():
            for kind, spec in specs.items():
                verify(previous[name][kind], ROOT / spec["path"])
        for tag, (packet, key) in cases.items():
            save_case(tag, packet, key)
        practice, books = h.practice(rule["books"])
        tag, = seeds["groups"]["fresh-stage0"]
        packet, key, info = draw(tag, practice, books, seeds)
        fresh = save_case(tag, packet, key) | {"draw": info}
        assert info["stats"]["doubles"] == 0
    except (AssertionError, OSError, ValueError) as error:
        h.checkpoint("STAGE0", status="REPLAY_FAILED", error=repr(error))
        raise

    h.checkpoint("REPLAYS", status="MATCH", upstream=pin(JOINT / "REPLAYS.json"),
                 replays=restored["replays"], source_pins=restored["public_sources"], fresh=fresh)
    def build_metadata(path):
        row = read(path)
        return row | {"upstream": row["origin"]} if path == OUT / "START.json" else row

    with patch.object(h.adapter, "read", build_metadata):
        built = h.build()
    previous_native = read(JOINT / "BUILDS.json")["rebuilt"]["reader"]["native"]
    native = {}
    for name, expected in builds["reader"]["native"].items():
        actual = ROOT / built["reader"]["native"][name]["actual"]["path"]
        native[name] = verify(expected["actual"], actual)
        verify(previous_native[name]["actual"], actual)
    h.checkpoint("STAGE0", status="PASS", seed_commit="b0b0cc603", pins={
        name: pin(JOINT / name) for name in ("REPRODUCE.md", "STAGE0.json", "REPLAYS.json", "BUILDS.json")},
        native=native, ranker=built["layout_freeze"], reader=built["reader_freeze"],
        replays=pin(OUT / "REPLAYS.json"))


if __name__ == "__main__":
    replay()

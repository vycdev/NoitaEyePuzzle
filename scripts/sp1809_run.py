"""Run the step 1809 synthetic support-menu checks on macOS."""

from datetime import datetime
from hashlib import sha256
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
import wd1806_data as archive

WORK = ROOT / "generated/support6_1809"
OUT = ROOT / "results/support6_1809_20261126"
PREVIOUS = ROOT / "results/wide6_1806_20261126"
ARCHIVE_COMMIT = "53657e595"
STAGE_LIMITS = (1200, 4500, 4500)


def setup():
    environment(WORK / "tmp")
    for child in ("inputs", "solve", "logs"):
        (WORK / child).mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    used = awake() - start["start_awake"]
    write(OUT / f"{label}.json", dict(utc=utc(), awake_seconds=round(used, 3),
                                      remaining_awake_seconds=round(start["hard_awake_seconds"] - used, 3),
                                      **fields))
    print(label, fields.get("status"), round(used, 3), flush=True)


def stage(number):
    begin = OUT / f"STAGE{number}_START.json"
    if not begin.exists():
        start = read(OUT / "START.json")
        checkpoint(begin.stem, status="RUNNING", free_bytes=free_disk(),
                   deadline_awake=min(awake() + STAGE_LIMITS[number],
                                      start["start_awake"] + start["hard_awake_seconds"] - 180))
    deadline = read(begin)["deadline_awake"]
    if awake() >= deadline:
        raise TimeoutError(f"Stage {number} exceeded its awake time limit")
    return deadline


def inspect_overlap():
    terms = ("support-first", "return-path", "1806-W6", "1758-CLIMB", "WIDE6_1806")
    hits = {}
    for relative in ("notes/IDEAS.md", "data/research-map.json"):
        lines = (ROOT / relative).read_text().splitlines()
        hits[relative] = {term: [i for i, line in enumerate(lines, 1) if term.lower() in line.lower()]
                          for term in terms}
    return dict(queries=hits, prior_steps=[1595, 1598, 1806],
                twist="Test the earlier support-first idea at W6/83 with fixed readers, cross-message "
                      "constraints from the common deck and per-letter support menus instead of full-table proposals.")


def preflight():
    from nj1775_run import parse_body

    deadline = stage(0)
    overlap = inspect_overlap()
    tracked = subprocess.check_output([
        "git", "ls-tree", "-r", "--name-only", ARCHIVE_COMMIT, str(PREVIOUS.relative_to(ROOT)),
        "scripts/wd1806_closeout.py", "scripts/wd1806_data.py", "scripts/wd1806_oracle.py",
        "scripts/wd1806_run.py", "scripts/wd1806_sat.py",
    ], text=True).splitlines()
    for relative in tracked:
        expected = subprocess.check_output(["git", "show", f"{ARCHIVE_COMMIT}:{relative}"])
        assert (ROOT / relative).read_bytes() == expected, relative
    retention = read(PREVIOUS / "RETENTION.json")["files"]
    for spec in retention:
        assert (ROOT / spec["path"]).is_relative_to(archive.WORK)
        verify(spec)

    earlier = read(PREVIOUS / "STAGE0.json")
    freeze = read(ROOT / verify(earlier["freeze"])["path"])
    direct = list(archive.recursive_pins(freeze))
    inherited = []
    for name in ("baseline", "exact_settings", "start_schedule"):
        parent = read(ROOT / freeze[name]["path"])
        for field in ("code", "inherited_code", "assets"):
            inherited.extend(archive.recursive_pins(parent.get(field, [])))
    assert (len(direct), len(inherited)) == (earlier["direct_pins"], earlier["inherited_pins"])

    development = read(PREVIOUS / "DEV_INPUTS.json")["inputs"]
    checked = {}
    for tag in archive.DEVELOPMENT:
        if tag.startswith("w6-"):
            original = read(archive.ARCHIVE / f"INPUT_{tag}.json")
            packet_spec, key_spec = original["packet"], original["evaluator_commitment"]
        else:
            packet_spec, key_spec = (development[tag][name] for name in ("packet", "evaluator"))
        packet = read(ROOT / verify(packet_spec)["path"])
        key = read(ROOT / verify(key_spec)["path"])
        checked[tag] = dict(packet=packet_spec, answer=key_spec, replay=archive.replay(packet, key))

    w4 = read(archive.ARCHIVE / "DECISION_w4-en.json")["witness"]
    w4_packet = read(archive.ARCHIVE / "INPUT_w4-en.json")["packet"]
    checked["archive-w4"] = dict(packet=w4_packet, answer=w4,
                                 replay=archive.replay(read(ROOT / verify(w4_packet)["path"]),
                                                       read(ROOT / verify(w4)["path"]), width=4))
    book = freeze["sources"]["en0"]
    raw = book["source"]
    _, body = parse_body((ROOT / raw["path"]).read_text(encoding="utf-8-sig"))
    book = dict(book, raw=raw, normalized_sha256=sha256(body.encode()).hexdigest())
    fresh = archive.draw(book, 18090001)[2]
    assert awake() < deadline
    checkpoint("STAGE0", status="PASS", overlap=overlap, archive_commit=ARCHIVE_COMMIT,
               tracked_records_and_scripts=len(tracked), retained_pins=len(retention),
               direct_historical_pins=len(direct), inherited_historical_pins=len(inherited),
               replays=checked, fresh_w6=fresh, free_bytes=free_disk())


def main():
    setup()
    command, *args = sys.argv[1:]
    if command == "preflight":
        try:
            preflight()
        except Exception as error:
            checkpoint("STAGE0", status="STOP", error=f"{type(error).__name__}: {error}")
            raise
    elif command == "support":
        from sp1809_panel import support_panel

        support_panel(stage(1))
    elif command == "worker":
        from sp1809_panel import worker

        worker(*args)
    else:
        raise ValueError(f"Unknown step 1809 command {command!r}")


if __name__ == "__main__":
    main()

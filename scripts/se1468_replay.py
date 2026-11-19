"""Verify the opened practice controls and the exact STYLETRANS29 search pins."""
import signal
from pathlib import Path

from lb1394_common import parse_packet
from se1468_grade import grade, rules_pin
from se1468_packets import render, replay
from se1468_runtime import (
    BINARY, OUT, begin, checkpoint, children, committed, interrupt, load, native_path, pin, verify,
)

FG = Path("results/freshgate716c_1412_20261118")
ST = Path("results/styletrans29_1465_20261119")
FRONTIER = 3215
CAP = 600
SUFFIXES = ("", ".certificates.jsonl", ".texts.jsonl", ".expansions.jsonl", ".observation.json",
            ".letters.json", ".ancestry.tsv")


def packet_from(path):
    raw = parse_packet(path)
    return dict(n=29, a=27, readers=[29 * x // 27 for x in range(27)],
                language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                crib=[[None if x == -1 else x for x in row] for row in raw["crib"]]), raw


def opened(item):
    packet, raw = packet_from(Path(verify(item["input"])["path"]))
    truth = load(verify(item["answer"])["path"])
    assert len(replay(packet, truth)) == 1027
    return packet, truth, raw["seed"]


def pins():
    previous = committed("f48edd7e4", ST / "PINS.json")
    assert previous["f1_frontier"] == FRONTIER and rules_pin() == previous["C1"]
    for item in [previous["binary"], previous["source"], *previous["tables"].values(),
                 *previous["records"]]:
        verify(item)
    assert Path(previous["binary"]["path"]) == BINARY
    sources = [pin(Path("scripts") / f) for f in ("st1465_grade.py", "st1465_packets.py",
                                                 "lb1394_common.py")]
    for name in ("grade", "packets"):
        original = Path(f"scripts/st1465_{name}.py").read_text().replace("from st1465_", "from se1468_")
        assert Path(f"scripts/se1468_{name}.py").read_text() == original
    return dict(prior=pin(ST / "PINS.json"), binary=previous["binary"], source=previous["source"],
                tables=previous["tables"], C1=previous["C1"], frontier=FRONTIER, extra_code=sources)


def outputs(tag):
    return [pin(path) for suffix in SUFFIXES if (path := native_path(tag, suffix)).is_file()]


def terminal(tag, timing):
    if timing["watchdog"] or timing["returncode"] or not native_path(tag).is_file():
        return None
    row = load(native_path(tag))
    assert row["status"] in {"ALL", "UNSAT", "CAPPED", "BEAM_EXHAUSTED"}
    assert not row["root_consistent"] or row["frontier_cap"] == FRONTIER
    return row


def stage0():
    begin("STAGE0")
    info = pins()
    checkpoint("PINS", status="VERIFIED", **info)
    book = load(ST / "PINS.json")["historical_opened"][0]
    verse = committed("f48edd7e4", ST / "SEALED_INPUTS.json")["cases"]["fi0"]
    assert book["case"] == "en0"
    plan = {"replay_1412_en0": opened(book), "replay_1465_fi0": opened(verse)}
    jobs = []
    for tag, (packet, _, seed) in plan.items():
        inp = render(tag, packet, CAP, seed)
        jobs.append((tag, [BINARY, inp, native_path(tag), f"--frontier-{FRONTIER}"], CAP))
    timing = children(jobs)
    checkpoint("REPLAY_SEAL", status="SEALED", cases={tag: outputs(tag) for tag in plan})
    rows = {}
    for tag, (packet, truth, _) in plan.items():
        row = terminal(tag, timing[tag])
        selected = grade(tag, packet, truth, CAP, row, info["C1"]) if row else {}
        pick = selected.get("C1")
        rows[tag] = dict(passed=bool(pick and pick["correct"] == 1027 and pick["reencrypted_messages"] == 9),
                         timing=timing[tag], first_certificate_seconds=row and row["first_certificate_seconds"],
                         certificates=row and row["distinct_texts"], selected=selected)
    passed = all(row["passed"] for row in rows.values())
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", cases=rows)
    if not passed:
        raise RuntimeError("Mandatory exact practice replay failed")


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupt)
    signal.signal(signal.SIGHUP, interrupt)
    try:
        stage0()
    except (Exception, KeyboardInterrupt) as exc:
        if not (OUT / "STAGE0.json").exists():
            checkpoint("STAGE0", status="FAIL", reason=f"{type(exc).__name__}: {exc}")
        raise

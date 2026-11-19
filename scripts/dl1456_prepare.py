"""Verify the frozen puzzle lineage and replay the opened 29-card baseline."""
from itertools import chain
from pathlib import Path
import sys

from lb1394_common import parse_packet
from dl1456_grade import FLOOR, grade, rules_pin
from dl1456_packets import graph, render, replay
from dl1456_runtime import (BINARY, OUT, WORK, begin, checkpoint, committed, invoke,
                            load, pin, verify)

FG = Path("results/freshgate716c_1412_20261118")
WM = Path("results/widemask43_1439_20261118")
TT = Path("results/tieturn43_1443_20261119")
CASES = ("en0", "en1", "fi0", "fi1")
FG_SEAL = "141d96d7f"
FG_GRADE = "58db3541a"
WM_FREEZE = "d94ae5e00"
TT_AUDIT = "c9e0256bc"
BASE_CAP = 600


def opened(item):
    packet_path = verify(item["input"])["path"]
    truth = load(verify(item["answer"])["path"])
    raw = parse_packet(Path(packet_path))
    packet = dict(n=29, a=27, readers=[29*x//27 for x in range(27)],
                  language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                  crib=[[None if x == -1 else x for x in row] for row in raw["crib"]])
    assert truth["source_id"] == item["source_id"] and item["language"] == packet["language"]
    assert len(replay(packet, truth)) == 1027
    from lb1394_common import prefix_graph
    assert graph(packet) == prefix_graph(raw["ciphertext"], raw["crib"])
    return packet, truth, raw["seed"]


def tracker(tag, key):
    path = WORK / "inputs" / f"{tag}.truth"
    path.write_text(" ".join(map(str, chain(key["q"], *key["T"]))) + "\n")
    return path


def stage0():
    begin("STAGE0")
    wide = committed(WM_FREEZE, WM / "RUN_FREEZE.json")
    build = committed(WM_FREEZE, WM / "CHECK_PINS_BUILD.json")["result"]
    assert wide["solver"] == build["binary"] and BINARY == Path(build["binary"]["path"])
    build_pins = [verify(build[field]) for field in ("binary", "wide_source", "frozen_source")]
    assert (wide["beam_width"], wide["beam_limit_bytes"], wide["order"], wide["search_flags"]) == (
        20000, 256 << 20, "frequent", [])
    verify(next(item for item in wide["sources"] if Path(item["path"]).name == "wm1439_grade.py"))
    frozen = committed(FG_SEAL, FG / "RUN_FREEZE.json")
    assert frozen["score"] == dict(rule="R2", top=20, agreement=.98, readability_floor=-2.46)
    assert (frozen["beam_width"], frozen["beam_bytes"], frozen["runtime_flags"]) == (20000, 256 << 20, [])
    fg_pins = [verify(item) for item in [*frozen["assets"], *frozen["code"]]]
    selection = rules_pin()
    assert selection == wide["selection"] and selection["floor"] == FLOOR
    verify(selection["source"])
    seal = committed(FG_SEAL, FG / "SEALED_INPUTS.json")
    graded = committed(FG_GRADE, FG / "JOB_GRADE.json")
    assert graded["status"] == "PASS" and graded["cutoffs"][0]["seconds"] == 1200
    assert graded["cutoffs"][0]["plants_passing"] == 4 and graded["cutoffs"][0]["null_clean"]
    items = [item for item in seal["rows"] if item["case"] in CASES]
    assert tuple(item["case"] for item in items) == CASES
    for item in items:
        opened(item)
        assert graded["cases"][item["case"]][0]["correct"] == 1027
    tag = "baseline_29_en0"
    packet, truth, seed = opened(items[0])
    inp = render(tag, packet, BASE_CAP, seed, tracker=tracker("29_en0", truth))
    native, timing = invoke(tag, BINARY, inp, BASE_CAP)
    output = [pin(path) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                                       ".expansions.jsonl", ".observation.json")
              if (path := WORK / "outputs" / f"{tag}.json{suffix}").is_file()]
    checkpoint("BASELINE_SEAL", status="SEALED", output=output, timing=timing)
    scores = grade(tag, packet, truth, BASE_CAP, native, selection)
    selected = scores["C1"]
    assert selected and selected["correct"] == 1027 and selected["reencrypted_messages"] == 9, scores
    checkpoint("STAGE0", status="PASS", build=build_pins, fg1412_pins=fg_pins, inputs=items,
               source_commits=dict(wm1439=WM_FREEZE, fg1412_seal=FG_SEAL, fg1412_grade=FG_GRADE),
               input=pin(inp), tracker=pin(tracker("29_en0", truth)), native_status=native["status"],
               nodes=native["nodes"], certificates=native["certified_completions"],
               native_seconds=native["elapsed_seconds"], timing=timing, selection=selection,
               **scores)


if __name__ == "__main__" and sys.argv[1:] == ["baseline"]:
    if (OUT / "STAGE0.json").exists() or (WORK / "outputs/baseline_29_en0.launch.json").exists():
        raise SystemExit("Preserve the existing baseline. Regeneration needs a fresh task-local replay directory.")
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", error=repr(exc))
        raise

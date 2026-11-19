"""Pin opened synthetic inputs and reproduce the frozen supplied-reader control."""
from shutil import copy2

from fg1412_common import runtime_packet
from fg1412_sources import audit_null
from lb1394_common import evaluate_witness, parse_packet, rows, select_r2
from lf1458_common import (
    ANSWERS, ASSETS, HISTORY, LANE3, NULL, PACKETS, RDPINS, ROOT, WORK,
    checkpoint, load, pin, setup, succeeded, verify_pin,
)


def copy(source, target, expected):
    verify_pin(expected, source)
    copy2(source, target)
    return verify_pin(expected, target)


def main():
    setup()
    checkpoint("STAGE0_START")
    history = load(RDPINS)
    for spec in (*history["historical"], *history["selection"]):
        verify_pin(spec)
    freeze = load(HISTORY / "RUN_FREEZE.json")
    assert freeze["score"] == dict(agreement=.98, readability_floor=-2.46, rule="R2", top=20)
    assets = [copy(ROOT / "generated/pt1436/assets" / name, ASSETS / name, spec)
              for spec in freeze["assets"] for name in [spec["path"].split("/")[-1]]]
    inputs = {}
    for row in history["cases"]:
        case = row["case"]
        inputs[case] = {}
        for role, directory, suffix in (("packet", PACKETS, "txt"), ("answer", ANSWERS, "json")):
            if role in row:
                spec = row[role]
                target = directory / f"{case}.{suffix}"
                inputs[case][role] = copy(LANE3 / spec["path"], target, spec)
    audit_null(parse_packet(PACKETS / "en0.txt"), parse_packet(PACKETS / f"{NULL}.txt"),
               load(HISTORY / "GENERATION_FREEZE.json")["null_seed"])
    checkpoint("STAGE0_PINS", assets=assets, inputs=inputs, selection=history["selection"])
    directory = WORK / "baseline"
    directory.mkdir(exist_ok=True)
    runtime, native = directory / "input.txt", directory / "native.json"
    runtime_packet(PACKETS / "en0.txt", runtime, 600, "en", ASSETS, enum_limit=1)
    receipt = succeeded([ASSETS / "refill", runtime, native], directory, 620)
    meta, = rows(native.with_suffix(".json.certificates.jsonl"))
    witness, = rows(native.with_suffix(".json.texts.jsonl"))
    packet = parse_packet(PACKETS / "en0.txt")
    actual = evaluate_witness(witness["witness"], packet)
    truth = evaluate_witness(load(ANSWERS / "en0.json"), packet)
    historical = load(RDPINS.with_name("STAGE0.json"))["certificate"]
    assert actual == truth and len(actual) == 1027
    assert select_r2([(meta, actual)]) == meta
    assert all(meta[field] == historical[field] for field in ("text_sha256", "S", "old4"))
    checkpoint("STAGE0_REPLAY", status="PASS", correct=len(actual), exact_messages=9,
               certificate=meta, child=receipt, output=pin(native))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        checkpoint("STAGE0", status="FAIL", error=repr(exc))
        raise

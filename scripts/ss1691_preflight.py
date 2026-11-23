"""Verify the carried solver and both opened 43-card practice keys."""
from pathlib import Path

from ss1691_packets import answer_path, build, select_sources
from ss1691_runtime import (ASSETS, LANE1, NATIVE, OUT, ROOT, STOCK, TIMER, TMP, awake, boundary,
                            checkpoint, child, copy, inputs, pin, read, setup, success, verify, write)

PRIOR = ROOT / "results/smoothseed37_1686_20261123/FREEZE.json"
ORIGIN = ROOT / "results/sealed37_1668_20261123/PACKETS.json"
SPLIT = ROOT / "results/split43_1665_20261123/STAGE0.json"
OPENED = ("43-fi-960", "43-pilot-en-960")


def assets():
    import pysolvers

    unchanged = read(PRIOR)
    stock = read(STOCK)
    built = unchanged["sources"]
    assert built["bridge"]["sha256"] == stock["native_timer"]["sha256"]
    roots = read(ORIGIN)["dependencies"]
    local_assets = (ROOT / built["native"]["path"]).parent
    files = [copy(ROOT / built["native"]["path"], NATIVE, built["native"]),
             copy(ROOT / built["bridge"]["path"], TIMER, built["bridge"]),
             copy(LANE1 / roots["exporter"]["path"], ASSETS / "root_export", roots["exporter"])]
    for spec in roots["selector"]:
        name = Path(spec["path"]).name
        if name in {"lm_en.bin", "S_en.bin", "lm_fi.bin", "S_fi.bin"}:
            files.append(copy(local_assets / name, ASSETS / name, spec))
    assert len(files) == 7
    return files + [verify(built["native_sat"], pysolvers.__file__),
                    *map(verify, unchanged["scripts"]), *map(verify, stock["scripts"]),
                    verify(stock["historical_decoder"])]


def run():
    start = read(OUT / "STAGE0_START.json")
    end = start["deadline_awake"] if start else boundary("STAGE0")
    inherited = assets()
    origin = read(SPLIT)["copied"]["43-fi-960"]
    tag = OPENED[0]
    packet, root = inputs(tag)
    opened_fi = {field: copy(LANE1 / origin[field]["path"], target, origin[field])
                 for field, target in (("packet", packet), ("root", root), ("answer", answer_path(tag)))}
    src = OUT / "PILOT_SOURCES.json"
    select_sources(("pilot-en",), src)
    prepared = TMP / "pilot-build.json"
    build(43, src, prepared, end, matched=False)
    pilot = read(prepared)
    checks = {}
    for tag in OPENED:
        packet, root = inputs(tag)
        result = TMP / f"{tag}.known-key.json"
        timing = child("sp1665_checks.py", ("keyed", result, packet, root, answer_path(tag)),
                       f"known-{tag}", min(180, end-awake()))
        success(timing)
        record = read(result)
        assert record["status"] == "PASS" and record["planted_prefix_sat"] and record["changed_prefix_unsat"]
        assert record["physical"] == dict(messages=9, letters=1027, decoded=True, forward=True, reverse=True)
        assert sum(x is not None for body in read(packet)["crib"] for x in body) == 960
        checks[tag] = record | dict(timing=timing, supplied=960)
    tiny = TMP / "tiny.json"
    timing = child("ss1686_checks.py", (tiny,), "tiny", min(240, end-awake()))
    success(timing)
    audit = read(tiny)
    assert audit["status"] == "PASS" and len(audit["cases"]) >= 8
    checkpoint("STAGE0", status="PASS", checks=checks, tiny=audit | dict(timing=timing),
               inputs={OPENED[0]: opened_fi, OPENED[1]: pilot["inputs"][OPENED[1]]},
               english_builder=pilot, inherited=inherited)


if __name__ == "__main__":
    setup()
    run()

"""Verify the retained synthetic packets, output seals and selected puzzle reads."""

import json
from pathlib import Path

from ft1578_runtime import ROOT, pin, read, verify, write
from mi2060_run import DEV, OUT, WORK
from dr2012_model import CELLS, SPACE, replay

PACKET_KEYS = {"deck", "glyphs", "space", "seed", "max_width"}


def check(stage):
    receipt = read(OUT / f"{stage}.json")
    seals = read(OUT / f"{stage}_SEAL.json")["cases"]
    assert set(receipt["rows"]) == set(seals)
    pin_count, legal, exact = 0, 0, 0
    for tag, result in receipt["rows"].items():
        files = seals[tag]["files"]
        for f in files:
            verify(f)
            pin_count += 1
        packet_file = next(f for f in files if Path(f["path"]).name == "packet.json")
        packet = read(ROOT / packet_file["path"])
        assert set(packet) == PACKET_KEYS
        assert len(packet["deck"]) == 83 and len(packet["glyphs"]) == 9
        assert result["holes"] == [p for p, g in enumerate(packet["deck"]) if g < 0]
        assert result["cpu_s"] <= result["budget_cpu_s"] + 0.1
        if stage == "STAGE1":
            assert packet["max_width"] == read(OUT / "GATE_B.json")["max_width"]
        if result.get("answer"):
            from sz1996_practice import digest
            truth = read(ROOT / verify(result["answer"])["path"])
            assert digest(truth) == seals[tag]["answer_sha256"]
            assert packet["glyphs"] == truth["glyphs"]
        if result["legal"]:
            legal += 1
            found = read(ROOT / verify(result["selected"])["path"])
            if packet["space"] is not None:
                assert found["key"]["sites"][SPACE] == packet["space"]
            assert all(g < 0 or g == f for g, f in zip(
                packet["deck"], found["key"]["physical"], strict=True))
            assert len(replay(found["key"], found["plaintext"], packet["glyphs"])) == 9
            if result["role"] == "plant":
                hits = sum(g == p for row, text in zip(truth["plain"], found["plaintext"], strict=True)
                           for g, p in zip(row, text, strict=True))
                assert result["correct"] == hits
                assert result["exact"] == (hits == CELLS)
        exact += result["exact"]
    return dict(cases=len(seals), files_verified=pin_count, exact=exact, legal=legal, status=receipt["status"])


def main():
    baseline, pilot = check("GATE_B"), check("STAGE1")
    freeze_file = OUT / "FREEZE.json"
    freeze = read(freeze_file)
    for item in freeze["sources"] + freeze["inputs"] + freeze["builds"]:
        verify(item)
    outputs = {"GATE_B": baseline, "STAGE1": pilot}
    if pilot["status"] == "PASS":
        outputs["STAGE2"] = check("STAGE2")
        if outputs["STAGE2"]["status"] == "PASS":
            for stage in ("STAGE3_H16-HIDDEN-SITE", "STAGE3_H24", "STAGE3_H32"):
                outputs[stage] = check(stage)
    else:
        assert not (WORK / "p5").exists()
        assert not (WORK / "stage3").exists()
        assert read(OUT / "STAGE2B.json")["status"] == "COMPLETE"
        assert baseline["status"] == "FAIL" or baseline["cases"] == len(DEV)
    retained = []
    for path in sorted(WORK.rglob("*")):
        if (path.is_file() and path != WORK / "manifest.json"
                and "tmp" not in path.relative_to(WORK).parts):
            retained.append(pin(path))
    summary = dict(file_count=len(retained), bytes=sum(item["bytes"] for item in retained),
                   primary=[item for item in retained if Path(item["path"]).name in
                            ("packet.json", "answer.json", "ranked.json", "dh2054-diagnostic")],
                   full_manifest=pin_manifest(retained),
                   regeneration="See REPRODUCE.md; the CPU-timed search can yield a different list.")
    write(OUT / "RETAINED.json", summary)
    write(OUT / "CHECKS.json", dict(status="PASS", results=outputs, freeze=pin(freeze_file)))
    print(json.dumps(outputs, sort_keys=True))


def pin_manifest(retained):
    path = WORK / "manifest.json"
    write(path, retained)
    return pin(path)


if __name__ == "__main__":
    main()

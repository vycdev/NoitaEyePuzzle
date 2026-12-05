"""Verify retained protocol text, source pins, and the complete readout inventory."""

import json
import re
from collections import Counter

from wheel import GENERATED, HERE, HEAD, MENU, NOTE, RESULTS, ROOT, SIZES, sha, utc, write_json

RECEIPTS = (
    "primary", "relabel", "capacity", "copy_certificate", "source_repairs",
    "support", "copy_robustness", "copy_null", "copy_omissions",
)
ALLOWED_INPUTS = {
    "data/derived/trigrams.csv", "data/derived/messages.json",
    "data/reference_texts/kalevala_english_pg5186.txt",
    "data/reference_texts/kalevala_finnish_pg7000.txt",
    "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
}


def frozen_sections(note):
    section = note.split("## Test as fixed before running\n", 1)[1]
    section = section.split("## What was run\n", 1)[0].strip()
    return [piece.strip() for piece in re.split(r"^### Follow-up [1-8]", section, flags=re.M)]


def verified_bulk_file(original):
    if original.is_file():
        return original.read_bytes()
    return (GENERATED / "reproduced/bulk" / original.name).read_bytes()


def check_review(primary):
    totals = Counter()
    read_roster = []
    for setting, entry in zip(MENU, primary["reading_files"]):
        expected = GENERATED / f"reading_{setting.name}.json"
        assert entry["path"] == str(expected.relative_to(ROOT))
        data = verified_bulk_file(expected)
        assert sha(data) == entry["sha256"] and len(data) == entry["bytes"]
        lines = json.loads(data)
        assert len(lines) == 30
        for arm, offset in (("eye", 0), ("histogram", 10), ("euler", 20)):
            group = lines[offset:offset + 10]
            assert arm.lower() in group[0].lower()
            labels, decorated = zip(*(line.split(" | ", 1) for line in group[1:]))
            assert labels == ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
            assert tuple(map(len, decorated)) == SIZES
            assert len("".join(decorated)) == 1018
            count = sum(c in HEAD for body in decorated for c in body)
            if arm == "eye":
                score = primary["eye"][setting.name]["letters_spaces"]
            else:
                selected = primary["selections"][arm][setting.name]
                assert f"| {arm} {selected['serial']} |" in group[0]
                score = selected["letters_spaces"]
            assert score == count
            totals[arm] += len(decorated)
        read_roster.append(entry)
    assert totals == {"eye": 72, "histogram": 72, "euler": 72}
    return dict(totals), read_roster


def main():
    note = NOTE.read_text()
    sections = frozen_sections(note)
    assert len(sections) == len(RECEIPTS)
    summary_rule = r"WORK_SUMMARY id=W419 verdict=NOTHING readable=no gate=none eye_data=yes minutes=\d+"
    assert re.fullmatch(summary_rule, note.splitlines()[-1])
    assert note.count("WORK_SUMMARY id=W419") == 1
    allowed_scripts = {file.name for file in HERE.glob("*.py")}
    input_hashes = {name: sha((ROOT / name).read_bytes()) for name in sorted(ALLOWED_INPUTS)}
    stored = {}
    for basename, protocol in zip(RECEIPTS, sections):
        path = RESULTS / (basename + ".json")
        payload = path.read_bytes()
        assert len(payload) < 1024 * 1024
        packet = json.loads(payload)
        freeze = packet["freeze"]
        assert sha(protocol.encode()) == freeze["protocol_sha256"], basename
        scripts = freeze.get("scripts", freeze.get("sources"))
        for name, signature in scripts.items():
            assert name in allowed_scripts
            assert sha((HERE / name).read_bytes()) == signature, (basename, name)
        for name, digest in packet.get("hashes", packet.get("source", {})).items():
            assert input_hashes[name] == digest, (basename, name)
        stored[basename] = dict(bytes=len(payload), sha256=sha(payload))
    scripts = {}
    for name in sorted(allowed_scripts):
        path = HERE / name
        payload = path.read_bytes()
        compile(payload, str(path), "exec")
        scripts[name] = sha(payload)
    primary = json.loads((RESULTS / "primary.json").read_bytes())
    totals, read_roster = check_review(primary)
    assert len(primary["bulk"]) == 1
    bulk = primary["bulk"][0]
    bulk_path = GENERATED / "null_exposures.json"
    assert bulk["path"] == str(bulk_path.relative_to(ROOT))
    bulk_payload = verified_bulk_file(bulk_path)
    assert bulk["bytes"] == len(bulk_payload) and bulk["sha256"] == sha(bulk_payload)
    actual_bytes = sum(entry["bytes"] for entry in stored.values())
    assert actual_bytes < 5 * 1024 * 1024
    regeneration = GENERATED / "reproduced/comparison.json"
    if regeneration.is_file():
        replayed = json.loads(regeneration.read_bytes())
        assert tuple(replayed["equal_receipts"]) == RECEIPTS
    else:
        replayed = None
    result = dict(
        utc=utc(), protocols=len(sections), receipts=stored, primary_reading_inventory=totals,
        readings=read_roster, bulk_manifest=bulk, input_hashes=input_hashes,
        scripts=scripts, result_bytes_before_this_verification=actual_bytes, reproduction=replayed,
    )
    print(write_json(RESULTS / "verification.json", result))


if __name__ == "__main__":
    main()

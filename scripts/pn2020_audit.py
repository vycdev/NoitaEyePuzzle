"""Check the retained synthetic seals and create compact closeout receipts."""

from importlib.metadata import version
import subprocess
import sys

from pn2020_runtime import OUT, ROOT, START, WORK, checkpoint, hard_deadline, awake, pin, read, verify, write
from pn2020_grade_a import physical_check
from dr2012_model import make_key, replay, support
from jl1966_cases import at_zero, pattern
from jc1962_cases import replay as replay_join
from sz1996_practice import digest


def verify_panel(label):
    result = read(OUT / f"{label}.json")
    if result is None or "rows" not in result:
        return None
    inputs = read(OUT / f"{label}_PACKETS.json")
    seal = read(OUT / f"{label}_SEAL.json")
    for timer in ("_START",):
        assert read(OUT / f"{label}{timer}.json")["awake_seconds"] <= seal["awake_seconds"]
    assert seal["awake_seconds"] <= result["awake_seconds"]
    assert result["reads"] == sum(row["read"] for row in result["rows"].values())
    assert result["controls_with_legal_keys"] == sum(
        bool(row["legal_keys"]) for row in result["rows"].values() if row["role"] != "plant")
    counts = dict(packets=0, answers=0, selected=0, bodies_replayed=0)
    for tag, personal in result["rows"].items():
        case = seal["cases"][tag]
        for field in ("input", "glyph_sha256", "answer_commitment_sha256"):
            assert case[field] == inputs["cases"][tag][field]
        verify(case["input"])
        counts["packets"] += 1
        for item in case["outputs"].values():
            verify(item)
        answer = read(ROOT / verify(personal["answer"])["path"])
        assert digest(answer) == case["answer_commitment_sha256"]
        assert digest(answer["glyphs"]) == case["glyph_sha256"]
        counts["answers"] += 1
        if label != "B":
            payload = read(ROOT / case["input"]["path"])
            depth = result["pattern_cells_per_body"]
            assert payload["ciphertext"] == answer["glyphs"]
            assert payload["pattern"] == pattern([row[:depth] for row in answer["answer"]["plaintext"]], 26)[0]
            if "witnesses.json" in case["outputs"]:
                witness_path = ROOT / case["outputs"]["witnesses.json"]["path"]
                witness = read(witness_path)[0]
                replay_join(at_zero(payload), witness)
                key = make_key(witness["q"], 1, witness["sites"], witness["separator_row"])
                counts["bodies_replayed"] += physical_check(key, witness["plaintext"], answer["glyphs"])
        else:
            payload = (ROOT / case["input"]["path"]).read_text().splitlines()
            header = payload[0].split()
            assert len(header) == 5 and header[0] == "0"
            assert int(header[1]) == answer["key"]["advance"] and int(header[3]) == 1200
            assert list(map(int, payload[1].split())) == answer["key"]["physical"]
            assert [list(map(int, line.split())) for line in payload[2:]] == [
                [len(line), *line] for line in answer["glyphs"]]
        if personal.get("selected"):
            selected = read(ROOT / verify(personal["selected"])["path"])
            if label == "B" or personal.get("completed_bank_universally_zero_double", True):
                counts["bodies_replayed"] += len(replay(selected["key"], selected["plaintext"], answer["glyphs"]))
            else:
                counts["bodies_replayed"] += physical_check(selected["key"], selected["plaintext"], answer["glyphs"])
            counts["selected"] += 1
            assert support(selected["key"]) == personal["recovered_size"]
            if personal["role"] == "plant":
                truth = answer["plain"] if label == "B" else answer["answer"]["plaintext"]
                correct = sum(a == b for x, y in zip(selected["plaintext"], truth, strict=True)
                              for a, b in zip(x, y, strict=True))
                assert correct == personal["correct_characters"]
                if personal["read"]:
                    assert correct >= 1007 and support(selected["key"]) == personal["planted_size"]
    return counts


def manifest():
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    return dict(root=str(WORK.relative_to(ROOT)), files=files, bytes=sum(f["bytes"] for f in files),
                reproduction="~/eyeloop/venv/bin/python -B scripts/pn2020_run.py run")


def tracked_rows():
    output = []
    for label, reader, supplied, budget in (
        ("A", "js2005-v1", "No key fields. Thirty opening equality cells per body.", 1800),
        ("B", "co2012-v1", "The starting deck and advance. No crib cells.", 1200),
    ):
        result = read(OUT / f"{label}.json") or {}
        row = dict(panel=label, reader=reader, supplied=supplied, cpu_cap_seconds=budget,
                   data="fresh sealed synthetic", result=result.get("status", "UNRUN"),
                   reads=result.get("reads"), sheets=4, control_keys=result.get("controls_with_legal_keys"),
                   controls=2, case_cpu_seconds={tag: entry["process"].get("process_cpu_seconds")
                                                for tag, entry in result.get("rows", {}).items()})
        if label == "B":
            row["size_draw_range"] = [22, 35]
            row["sizes"] = {tag: [entry["planted_size"], entry.get("recovered_size")]
                            for tag, entry in result.get("rows", {}).items() if entry["role"] == "plant"}
        output.append(row)
    write(OUT / "TRACKED_ROWS.json", output)


def main():
    if awake() >= hard_deadline():
        raise TimeoutError("Reached the hard awake limit before closeout")
    tracked_rows()
    audits = {label: verify_panel(label) for label in ("B", "A", "A27")}
    retained = manifest()
    write(OUT / "LOCAL_MANIFEST.json", retained)
    checkpoint("CLOSEOUT", "VERIFIED", readable_panels=[
        label for label in ("A", "B", "A27") if (read(OUT / f"{label}.json") or {}).get("reads", 0)
    ], gate_replay_audit=audits,
       retained_bytes=retained["bytes"], start=pin(START), stage1=pin(OUT / "FREEZE.json"),
       toolchain=dict(python=sys.version.split()[0], scipy=version("scipy"),
                      python_sat=version("python-sat"), numpy=version("numpy"),
                      clang=subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]))


if __name__ == "__main__":
    main()

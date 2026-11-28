"""Hash-checked synthetic archive replays for the step 2007 puzzle experiment."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess

from dc2006_model import coordinate_key, legal_unit, physical_replay, reverse_replay
from ft1578_runtime import ROOT, pin, read, verify
from fs1883_geometry import scan
from sz1996_practice import digest
from wj1969_windows import Detector


def replay_reader(work):
    directory = "results/cipheronly_2000_20261128"
    receipt = ROOT / directory
    origin = ROOT.with_name("NoitaEyePuzzle-lane3")
    manifest = read(receipt / "STAGE1_SEAL.json")["cases"]["en1"]
    protocol = read(receipt / "PROTOCOL.json")
    selected = read(receipt / "STAGE1.json")["rows"]["en1"]["candidates"]["selected"]
    work.mkdir(parents=True, exist_ok=True)
    pinned = {"binary": protocol["executable"], "model": protocol["model_pins"]["en"]["pin"],
              "input": manifest["input"], "witness": manifest["output"]}
    files = {}
    for label, spec in pinned.items():
        candidates = [base / spec["path"] for base in (ROOT, origin, ROOT.with_name("NoitaEyePuzzle"))]
        dst = work / Path(spec["path"]).name
        if not dst.is_file():
            available = next(source for source in candidates if source.is_file())
            verify(spec, available)
            shutil.copy2(available, dst)
        files[label] = verify(spec, dst)
    input_lines = (ROOT / files["input"]["path"]).read_text().splitlines()
    bodies = [list(map(int, line.split()))[1:] for line in input_lines[2:]]
    assert digest(bodies) == manifest["glyph_sha256"]
    witness = (ROOT / files["witness"]["path"]).read_text().splitlines()
    unit_deck, readers, row = [list(map(int, line.split())) for line in witness[3:6]]
    key, advance = selected["key"], manifest["advance"]
    assert int(input_lines[0].split()[1]) == advance == key["advance"]
    assert list(map(int, input_lines[1].split())) == key["physical"]
    assert unit_deck == [key["physical"][i * advance % 83] for i in range(83)]
    assert (readers, row) == (key["sites"], key["row"])
    assert legal_unit(unit_deck, readers, row)
    wire = "\n".join([f"-1 {advance} 0 0 0", *input_lines[1:],
                      " ".join(map(str, readers)), " ".join(map(str, row)), ""])
    result = subprocess.run([str(ROOT / files["binary"]["path"]), str(ROOT / files["model"]["path"])],
                            input=wire, capture_output=True, text=True, check=True, timeout=10)
    header, values = result.stdout.splitlines()
    kind, coverage, score = header.split()
    assert kind == "decode" and int(coverage) == 1027
    assert abs(float(score) - selected["model_bits"]) < 1e-8
    decoded = iter(map(int, values.split()))
    plaintext = [[next(decoded) for _ in body] for body in bodies]
    assert next(decoded, None) is None
    assert digest(plaintext) == selected["plaintext_sha256"]
    assert reverse_replay(bodies, unit_deck, readers, row) == plaintext
    physical = coordinate_key(unit_deck, 1, readers, row, advance)
    assert physical[0] == key["physical"]
    assert physical_replay(plaintext, *physical, 26) == bodies
    return dict(archive_files=files, selected_text_sha256=digest(plaintext),
                stdout_sha256=sha256(result.stdout.encode()).hexdigest(),
                exact_bodies=9, characters=1027, matches_planted=1025,
                mode="Frozen reader's deterministic replay mode on the archived selected read")


def replay_detector(detector):
    folder = ROOT / "results/windowjoin_1969_20261128"
    receipt = read(folder / "STAGE1.json")
    archive = folder / "DETECTOR_PACKETS.json"
    verify(receipt["detection_ciphertexts"], archive)
    cases = read(archive)
    pilots = read(folder / "PILOT_CIPHERTEXT.json")
    for label, record in pilots.items():
        cases[label] = record["ciphertext"]
    assert cases.keys() == receipt["cases"].keys()
    old, new = {}, {}
    for label, cipher in sorted(cases.items()):
        old[label] = receipt["cases"][label]["detected"]
        new[label] = detector(cipher)
        assert new[label] == scan(cipher)
        assert list(map(list, new[label])) == old[label]
    assert digest(new) == digest(old)
    return dict(archive=pin(archive), output_sha256=digest(new), receipt_windows_sha256=digest(old),
                hash_encoding="Canonical JSON of the ten ordered detector window lists",
                sheets=len(new), windows=sum(map(len, new.values())),
                aligned_cells=receipt["totals"]["detected_cells"])

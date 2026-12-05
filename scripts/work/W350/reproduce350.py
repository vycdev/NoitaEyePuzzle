"""Regenerate W350 in an empty repository-local sandbox and compare its evidence."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
BULK = Path("generated/work_W350")
RESULTS = Path("results/work/W350")
SCRIPTS = Path("scripts/work/W350")
STEPS = ("primary", "dose", "phase", "infer", "alias", "balance", "cross", "homophone", "smooth")
AUTHORED = (
    "design350.py", "generate350.py", "score350.py", "replay350.py", "dose350.py", "replay_dose350.py",
    "phase_controls350.py", "replay_phase350.py", "infer350.py", "matching350.py", "replay_infer350.py",
    "aliases350.py", "balance350.py", "replay_balance350.py", "cross350.py", "replay_cross350.py",
    "homophones350.py", "replay_homophones350.py", "smooth350.py", "rational350.py",
)
DEPENDENCIES = (
    "data/reference_texts/kalevala_english_pg5186.txt", "data/reference_texts/kalevala_finnish_pg7000.txt",
    "scripts/class_xgak.py", "scripts/lag4_isomorph_precision.py", "scripts/work/W129/phase.py",
    "scripts/work/W223/audit.py", "scripts/work/W223/comb.py", "scripts/work/W223/detectors.py",
    "scripts/work/W223/histogram.py", "scripts/work/W223/networks.py", "scripts/work/W223/panel.py",
    "scripts/work/W223/robust.py", "scripts/work/W223/run.py", "scripts/work/W276/model.py",
)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        handle.write(content)


def no_timing(value):
    if isinstance(value, dict):
        return {key: no_timing(item) for key, item in value.items()
                if not key.endswith("_seconds") and key != "cpu_seconds_total"}
    if isinstance(value, list):
        return [no_timing(item) for item in value]
    return value


def scientific_digest(path):
    value = json.dumps(no_timing(read(path)), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def regenerate(destination, resume=False):
    start = perf_counter()
    parent = ROOT / BULK
    parent.mkdir(parents=True, exist_ok=True)
    ignore = parent / ".gitignore"
    if not ignore.exists():
        write(ignore, "*\n")
    replica = parent / destination
    if resume:
        assert (replica / "commands.log").is_file() and not (replica / "reproduction_audit.json").exists()
    else:
        replica.mkdir()
    (replica / RESULTS).mkdir(parents=True, exist_ok=True)
    (replica / BULK).mkdir(parents=True, exist_ok=True)
    snapshots = read(ROOT / RESULTS / "frozen_protocols.json")
    provenance = ROOT / RESULTS / "artifact_manifest.json"
    expected = read(provenance)["bulk"] if provenance.exists() else {}
    for path, data in snapshots["files"].items():
        if not (replica / path).exists():
            write(replica / path, data["text"])
        assert digest(replica / path) == data["sha256"]
    dependencies = {}
    for path in (*map(SCRIPTS.joinpath, AUTHORED), *map(Path, DEPENDENCIES)):
        (replica / path).parent.mkdir(parents=True, exist_ok=True)
        if not (replica / path).exists():
            shutil.copyfile(ROOT / path, replica / path)
        dependencies[str(path)] = digest(replica / path)
        assert dependencies[str(path)] == digest(ROOT / path)

    verified = {"byte_equal": [], "equal_except_timing": [], "time_seconds": {},
                "reused_stages": [], "dependencies": dependencies}
    actions = {
        "primary": [("generate350.py",), ("score350.py", "primary"), ("replay350.py",)],
        "dose": [("dose350.py", "generate"), ("dose350.py", "score"), ("replay_dose350.py",)],
        "phase": [("phase_controls350.py",), ("score350.py", "phase"), ("replay_phase350.py",)],
        "infer": [("infer350.py", "generate"), ("infer350.py", "select"), ("infer350.py", "score"),
                  ("replay_infer350.py",)],
        "alias": [("aliases350.py",)],
        "balance": [("balance350.py",), ("replay_balance350.py",)],
        "cross": [("cross350.py",), ("score350.py", "cross"), ("replay_cross350.py",)],
        "homophone": [("homophones350.py",), ("score350.py", "homophone"), ("replay_homophones350.py",)],
        "smooth": [("smooth350.py", "score"), ("smooth350.py", "audit")],
    }
    with (replica / "commands.log").open("a" if resume else "x", encoding="utf-8") as log:
        for stem in STEPS:
            stage_start = perf_counter()
            freeze_path = RESULTS / f"{stem}_freeze.json"
            protocol = read(ROOT / freeze_path)
            for name, old in protocol["sha256"].items():
                path = Path(name)
                if path == SCRIPTS / "replay_dose350.py" and stem == "dose":
                    assert digest(replica / BULK / "replay_dose350.initial.py") == old
                elif name in verified["equal_except_timing"]:
                    protocol["sha256"][name] = digest(replica / path)
                else:
                    assert digest(replica / path) == old, name
            if (replica / freeze_path).exists():
                assert read(replica / freeze_path) == protocol
            else:
                write(replica / freeze_path, json.dumps(protocol, indent=2) + "\n")

            audit = RESULTS / f"{stem}_audit.json"
            if resume and (replica / audit).exists():
                verified["reused_stages"].append(stem)
            else:
                for script, *args in actions[stem]:
                    if script == "score350.py":
                        args = [str(BULK / f"{stem}_packets.json"), str(RESULTS / f"{stem}_scores.json"),
                                str(RESULTS / f"{stem}_seal.json")]
                    command = [sys.executable, "-B", str(SCRIPTS / script), *args]
                    log.write(" ".join(command) + "\n")
                    log.flush()
                    subprocess.run(command, cwd=replica, stdout=log, stderr=subprocess.STDOUT, check=True)

            files = [BULK / f"{stem}_{suffix}.json" for suffix in ("packets", "answers", "scores")]
            if stem == "infer":
                files.extend([BULK / "infer_training.json", BULK / "infer_holdout.json"])
            files.append(RESULTS / f"{stem}_scores.json")
            for path in files:
                original = ROOT / path
                pin = expected.get(str(path), {}).get("sha256")
                if original.is_file() or pin is not None:
                    assert digest(replica / path) == (pin or digest(original)), path
                    verified["byte_equal"].append(str(path))
            names = [audit]
            if stem == "infer":
                names.append(BULK / "infer_selection.json")
            seal_file = RESULTS / f"{stem}_seal.json"
            if (ROOT / seal_file).is_file():
                names.append(seal_file)
            for name in names:
                original = ROOT / name
                pin = expected.get(str(name), {}).get("scientific_sha256")
                assert scientific_digest(replica / name) == (pin or scientific_digest(original)), name
                verified["equal_except_timing"].append(str(name))
            verified["time_seconds"][stem] = perf_counter() - stage_start
            print(f"Reproduced {stem} in {verified['time_seconds'][stem]:.3f}s", flush=True)

        rational = RESULTS / "rational_tail_audit.json"
        if not (replica / rational).exists():
            command = [sys.executable, "-B", str(SCRIPTS / "rational350.py")]
            log.write(" ".join(command) + "\n")
            log.flush()
            subprocess.run(command, cwd=replica, stdout=log, stderr=subprocess.STDOUT, check=True)
        assert digest(replica / rational) == digest(ROOT / rational)
        verified["byte_equal"].append(str(rational))

    verified["total_seconds"] = perf_counter() - start
    write(replica / "reproduction_audit.json", json.dumps(verified, indent=2) + "\n")
    return verified


if __name__ == "__main__":
    assert len(sys.argv) <= 3
    name = sys.argv[1] if len(sys.argv) >= 2 else "reproduction"
    assert name and Path(name).name == name and name not in {".", ".."}
    resume = len(sys.argv) == 3
    assert not resume or sys.argv[2] == "--resume"
    regenerate(name, resume=resume)

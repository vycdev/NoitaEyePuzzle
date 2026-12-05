"""Rebuild W376 suites in an isolated ignored directory and compare results."""

from hashlib import sha256
import importlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CANONICAL_BULK = ROOT / "generated/work_W376"
CANONICAL_RESULTS = ROOT / "results/work/W376"
SOURCE = Path(__file__).resolve()
MODULES = ("replay", "protocol", "predictor", "ablate", "distinct", "exposure", "calibrate", "transfer",
           "shape", "congruence")

STAGES = {
    "primary": (("protocol", "generate"), ("predictor", "select", "primary"), ("predictor", "score", "primary"),
                ("replay", "primary")),
    "ablation": (("ablate", "select"), ("ablate", "audit")),
    "distinct": (("distinct", "generate"), ("predictor", "select", "distinct"), ("predictor", "score", "distinct"),
                 ("distinct", "audit")),
    "exposure": (("exposure", "generate"), ("exposure", "select"), ("exposure", "score"), ("exposure", "audit")),
    "calibration": (("calibrate", "select"), ("calibrate", "score"), ("calibrate", "audit")),
    "transfer": tuple(("transfer", stage) for stage in ("generate", "select", "register", "score", "audit")),
    "shape": (("shape", "select"), ("shape", "score"), ("shape", "audit")),
    "congruence": (("congruence", "calibrate"), ("congruence", "generate"),
                   ("predictor", "select", "congruence"), ("predictor", "score", "congruence"),
                   ("congruence", "separate"), ("congruence", "audit")),
}
DEPENDENCIES = {"ablation": ("primary",), "calibration": ("primary",), "shape": ("distinct",),
                "congruence": ("distinct",)}
BULK_NAMES = {
    "primary": ("primary_training.json", "primary_holdout.json", "primary_answers.json", "primary_selection.json"),
    "ablation": ("ablation_selection.json",),
    "distinct": ("distinct_training.json", "distinct_holdout.json", "distinct_answers.json", "distinct_selection.json"),
    "exposure": ("exposure_training.json", "exposure_holdout.json", "exposure_answers.json", "exposure_selection.json"),
    "calibration": ("calibration_selection.json",),
    "transfer": ("transfer_training.json", "transfer_holdout.json", "transfer_answers.json",
                 "transfer_registration.json", "transfer_selection.json", "transfer_registered.json"),
    "shape": ("shape_selection.json",),
    "congruence": ("congruence_training.json", "congruence_holdout.json", "congruence_answers.json",
                   "congruence_selection.json"),
}
RESULT_NAMES = {
    "primary": ("primary_generation.json", "primary_selection_seal.json", "primary_scores.json",
                "primary_score_seal.json", "primary_audit.json"),
    "ablation": ("ablation_seal.json", "ablation_audit.json"),
    "distinct": ("distinct_generation.json", "distinct_selection_seal.json", "distinct_scores.json",
                 "distinct_score_seal.json", "distinct_audit.json"),
    "exposure": ("exposure_generation.json", "exposure_selection_seal.json", "exposure_scores.json",
                 "exposure_score_seal.json", "exposure_audit.json"),
    "calibration": ("calibration_selection_seal.json", "calibration_scores.json",
                    "calibration_score_seal.json", "calibration_audit.json"),
    "transfer": ("transfer_generation.json", "transfer_registration_input.json", "transfer_selection_seal.json",
                 "transfer_registration_seal.json", "transfer_scores.json", "transfer_score_seal.json", "transfer_audit.json"),
    "shape": ("shape_selection_seal.json", "shape_scores.json", "shape_score_seal.json", "shape_audit.json"),
    "congruence": ("congruence_cutoffs.json", "congruence_generation.json", "congruence_selection_seal.json",
                   "congruence_scores.json", "congruence_score_seal.json", "congruence_discrepancies.json",
                   "congruence_discrepancy_seal.json", "congruence_audit.json"),
}
RUNTIME_FIELDS = {"seconds", "cpu_seconds", "aggregate_cpu", "aggregate_cpu_seconds"}
DERIVED_HASH_FIELDS = {"selection_sha256", "registrations_sha256", "primary_choice_sha256",
                       "primary_pick_sha256", "selector_sha256", "cutoff_sha256"}


def directory(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        raise ValueError(f"invalid directory name: {name}")
    return CANONICAL_BULK / name


def configure(parent):
    # Loading replay before the other modules avoids a same-basename W129 import.
    for name in MODULES:
        sys.path.insert(0, str(HERE))
        module = importlib.import_module(name)
        if hasattr(module, "BULK"):
            module.BULK = parent / "bulk"
        if hasattr(module, "RESULTS"):
            module.RESULTS = parent / "results"


def stage(name, module, action, *arguments):
    configure(directory(name))
    function = getattr(importlib.import_module(module), action)
    if module == "predictor":
        from protocol import OFFSET
        function(*arguments, OFFSET)
    else:
        function(*arguments)


def scientific(value):
    if isinstance(value, dict):
        return {key: scientific(item) for key, item in value.items()
                if key not in RUNTIME_FIELDS | DERIVED_HASH_FIELDS}
    if isinstance(value, list):
        return [scientific(item) for item in value]
    return value


def scientific_digest(value):
    encoded = json.dumps(scientific(value), sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(encoded.encode()).hexdigest()


def suites_in_order(suites):
    ordered = []
    for suite in suites:
        for needed in (*DEPENDENCIES.get(suite, ()), suite):
            if needed not in ordered:
                ordered.append(needed)
    return ordered


def launch(name, *requested):
    from protocol import read, sha, store
    parent = directory(name)
    suites = suites_in_order(requested)
    if not suites:
        raise ValueError("specify one or more suite names")
    CANONICAL_BULK.mkdir(parents=True, exist_ok=True)
    ignore = CANONICAL_BULK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# W376 generated packets, certificates, and executables.\n*\n", encoding="utf-8")
    (parent / "bulk").mkdir(parents=True, exist_ok=True)
    (parent / "results").mkdir(exist_ok=True)
    for code in ("weights", "replay_weights"):
        binary = parent / "bulk" / code
        if not binary.exists():
            subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                            str(HERE / f"{code}.cpp"), "-o", str(binary)], check=True)
    report_path = parent / "replay_tracking.json"
    completed = set(read(report_path)) if report_path.exists() else set()
    for suite in suites:
        for step in STAGES[suite]:
            key = ".".join(step)
            if key not in completed:
                subprocess.run([sys.executable, "-B", str(SOURCE), "stage", name, *step], check=True)
                completed.add(key)
                candidate = parent / "replay_tracking_next.json"
                store(candidate, sorted(completed))
                candidate.replace(report_path)
    manifest_path = CANONICAL_RESULTS / "artifact_manifest.json"
    pins = read(manifest_path)["paths"] if manifest_path.exists() else {}
    verified = {}
    for suite in suites:
        for bucket, canonical, files in (("bulk", CANONICAL_BULK, BULK_NAMES[suite]),
                                         ("results", CANONICAL_RESULTS, RESULT_NAMES[suite])):
            for filename in files:
                original, regenerated = canonical / filename, parent / bucket / filename
                key = f"{bucket}/{filename}"
                if original.exists() and sha(original) == sha(regenerated):
                    verified[key] = "identical"
                elif original.exists():
                    old_data, fresh_data = read(original), read(regenerated)
                    assert scientific(old_data) == scientific(fresh_data), key
                    verified[key] = "scientific content identical"
                else:
                    pin = pins[original.relative_to(ROOT).as_posix()]
                    if pin["sha256"] == sha(regenerated):
                        verified[key] = "identical to manifest"
                    else:
                        assert pin["scientific_sha256"] == scientific_digest(read(regenerated)), key
                        verified[key] = "scientific content identical to manifest"
    receipt = {"suites": suites, "verified": verified, "stages": sorted(completed),
               "completed_utc": subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()}
    store(parent / "verification.json", receipt)
    print(f"Regenerated and verified {len(verified)} W376 artifacts")


if __name__ == "__main__":
    operation, *args = sys.argv[1:]
    {"stage": stage, "launch": launch}[operation](*args)

"""Verify W184 artifacts and record the precise reproduction order."""

import ast
import subprocess
from fractions import Fraction

from common import GEN, HERE, RESULTS, ROOT, W150, digest, read, utc, w150, write
from rune_null import holm

DRIVERS = (
    "alias_limits.py", "attainable.py", "catalogue.py", "common.py", "crossfit.py", "disclosure.py",
    "fit.py", "generate.py", "line_bounds.py", "line_prior.py", "manifest.py", "offset.py",
    "rates.cpp", "replicate.py", "rune_null.py", "seed_replay.py", "stress.py", "verify.py",
)
EDITION_RECEIPTS = (
    "primary", "attainable", "stress", "catalogue", "crossfit", "offset", "disclosure", "replicate", "seed_replay",
)
SHARED_RECEIPTS = (
    "freeze", "tiny", "seal", "attainable_seal", "stress_seal", "catalogue_seal", "offset_seal",
    "disclosure_tiny", "disclosure_seal", "hall_validation", "alias_limits", "replicate_seal",
    "rune_null", "line_prior", "line_prior_seal", "line_bounds", "line_bounds_seal",
)
REPRODUCE = (
    "Create empty generated/work_W184 and results/work/W184 directories and add a local * ignore to generated.",
    "fit.py build; verify.py tiny; fit.py freeze",
    "generate.py EN/FI; fit.py train EN/FI uncertain; fit.py train EN/FI exact; fit.py seal; verify.py grade EN/FI",
    "attainable.py run EN/FI; attainable.py seal; attainable.py grade EN/FI",
    "stress.py generate EN/FI; stress.py predict EN/FI; stress.py seal; stress.py grade EN/FI",
    "catalogue.py run EN/FI; catalogue.py seal; catalogue.py grade EN/FI",
    "crossfit.py EN/FI",
    "offset.py generate EN/FI; offset.py run EN/FI; offset.py seal; offset.py grade EN/FI",
    "disclosure.py tiny; disclosure.py prepare EN/FI; disclosure.py run EN/FI 3/2/1/0; disclosure.py seal; disclosure.py grade EN/FI",
    "alias_limits.py build; alias_limits.py run",
    "replicate.py generate EN/FI; replicate.py predict EN/FI 4/2; replicate.py seal; replicate.py grade EN/FI",
    "rune_null.py",
    "line_prior.py prepare EN/FI; line_prior.py run EN/FI; line_prior.py seal; line_prior.py grade",
    "line_bounds.py run EN/FI; line_bounds.py seal; line_bounds.py grade",
    "seed_replay.py EN/FI",
    "manifest.py",
)


def describe(paths):
    return {str(path.relative_to(ROOT)): dict(sha256=digest(path), bytes=path.stat().st_size) for path in paths}


def outputs():
    names = [f"{stem}.json" for stem in SHARED_RECEIPTS]
    names += [f"{stem}_{edition}.json" for stem in EDITION_RECEIPTS for edition in w150.ALPHABET]
    return [RESULTS / name for name in names]


def generated():
    names = ["primary", "audit", "rates", "hall/solve", "hall/audit", "hall/validate"]
    for ed in w150.ALPHABET:
        names += [f"primary_{ed}_{name}.json" for name in (
            "enrollment", "input", "answer", "starts", "uncertain_sealed", "exact_sealed")]
        for stem, roles in (
            ("attainable", ("sealed",)),
            ("stress", ("inputs", "answers", "sealed")),
            ("catalogue", ("sealed",)),
            ("offset", ("inputs", "answers", "sealed")),
            ("disclosure", tuple(f"{role}_{dose}" for role in ("inputs", "sealed") for dose in (3, 2, 1, 0))),
            ("replicate", ("enrolled", "answers", "inputs_4", "inputs_2", "sealed_4", "sealed_2")),
            ("line_prior", ("inputs", "charts", "sealed")),
            ("line_bounds", ("sealed",)),
        ):
            names += [f"{stem}_{ed}_{role}.json" for role in roles]
    return [GEN / name for name in names]


def check_sources(frozen):
    updates = {}
    acceptable = {"notes/work/WORK_W184.md", "scripts/work/W184/verify.py"}
    for path, old in frozen["sha256"].items():
        present = digest(ROOT / path)
        if present != old:
            updates[path] = dict(before=old, after=present)
    assert updates.keys() <= acceptable, updates.keys()
    return updates


def work_summaries():
    contrasts = {}
    cross = {}
    work = {}
    for edition in w150.ALPHABET:
        primary = read(RESULTS / f"primary_{edition}.json")
        for scope in ("full_cut", "first12"):
            contrasts[f"{edition}:{scope}"] = primary["contrasts"][scope]["p_exact"]
        runner = read(RESULTS / f"crossfit_{edition}.json")
        for arm, tests in runner["pooled"].items():
            for scope in ("full_cut", "first12"):
                cross[f"{edition}:{arm}:{scope}"] = tests[scope]["p_exact"]
        bands = {}
        for mode in ("exact", "uncertain"):
            plants = [row["modes"][mode]["variable"] for row in primary["rows"] if row["arm"] == "variable"]
            nulls = [row["modes"][mode]["variable"] for row in primary["rows"] if row["arm"] == "stochastic"]
            bands[mode] = dict(
                passes=sum(row["suitable"] for row in plants),
                null_calls=sum(bool(row["calls"]) for row in nulls),
                correct_calls=sum(sum(call["correct"] for call in row["calls"]) for row in plants),
            )
        work[edition] = bands
    return work, holm({key: Fraction(p) for key, p in contrasts.items()}), holm({
        key: Fraction(p) for key, p in cross.items()
    })


def run():
    artifacts = generated()
    bulk = describe(artifacts)
    assert all(subprocess.run(["git", "check-ignore", "--quiet", str(path.relative_to(ROOT))],
                              cwd=ROOT).returncode == 0 for path in artifacts)
    receipts = describe(outputs())
    assert all(item["bytes"] < 1024 ** 2 for item in receipts.values())
    assert sum(item["bytes"] for item in receipts.values()) < 5 * 1024 ** 2
    updates = check_sources(read(RESULTS / "freeze.json"))
    scripts = [HERE / name for name in DRIVERS]
    for path in scripts:
        source = path.read_text()
        if path.suffix == ".py":
            ast.parse(source, filename=str(path), feature_version=(3, 9))
        assert all(line.rstrip() == line for line in source.splitlines())
    direct = [W150 / name for name in ("prepare.py", "run.py", "shadows.py", "hall_search.py",
                                       "solve.cpp", "audit.cpp", "wire.hpp", "hall.hpp", "hall_validation.cpp")]
    direct += [W150.parent / "W012/screen.py"] + [ROOT / path for path in w150.CORPUS.values()]
    primary, correction, crossfit = work_summaries()
    write(RESULTS / "manifest.json", dict(
        time=utc(), interpreter="python3 -B", compiler="c++ -std=c++17 -O3",
        reproduction=REPRODUCE, source=describe(scripts + direct), bulk=bulk,
        receipts=receipts, frozen_grader_and_note_updates=updates, primary=primary,
        primary_holm=correction, crossfit_holm=crossfit,
        receipt_bytes_before_manifest=sum(item["bytes"] for item in receipts.values()),
    ))


if __name__ == "__main__":
    run()

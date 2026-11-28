"""Run the frozen space-move size pilot for the Noita Eye Messages."""

import argparse
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path
from shutil import disk_usage
from statistics import mean, median
from subprocess import check_output
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime

from ft1578_runtime import ROOT, pin, utc, verify
from sz1996_estimator import DEV_SIZES, Estimator, SIZES, fit
from sz1996_practice import (BOOKS, BOOK_PROTOCOL, GEOMETRY, LANGUAGES, Practice,
                             Statistics, book_specs, corpora, digest, geometry, read)

OUT = Path("results/spacesize_1996_20261128")
INTAKE = (2, 4, 8, 16, 24, 35)
PILOT = (4, 8, 16, 24, 32)
CONTROLS = ("W4", "L1249", "shuffle")
EYE = Path("data/derived/messages.json")


def save(name, value):
    with (OUT / name).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def save_rows(name, rows):
    with (OUT / name).open("x") as stream:
        for row in rows:
            print(json.dumps(row, separators=(",", ":"), allow_nan=False), file=stream)


def load_rows(name):
    return [json.loads(line) for line in (OUT / name).read_text().splitlines()]


@cache
def start():
    return read(OUT / "START.json")


def check():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start()["awake_anchor"]
    if elapsed >= start()["hard_awake_seconds"]:
        raise TimeoutError("Step 1996 reached its 9,000-second awake limit")
    return round(elapsed, 3)


def checkpoint(stage, event, **details):
    raw = dict(stage=stage, event=event, utc=utc(), awake_seconds=check(), **details)
    if event == "start":
        free = disk_usage(".").free
        if free < 6 * (1 << 30):
            raise OSError(f"Only {free} free bytes, below the 6 GiB floor")
        raw["free_bytes"] = free
    with (OUT / "CLOCK.jsonl").open("a") as stream:
        print(json.dumps(raw), file=stream)
    print(raw, flush=True)


def draws(phase, sizes, count):
    return [
        dict(language=lang, m=m, index=index, seed_label=f"{phase}/{lang}/{m}/{index:02}")
        for lang, m, index in product(LANGUAGES, sizes, range(count))
    ]


def statistics_audit(stats, glyphs):
    # Slow count on the same three exposures, plus an arbitrary bijective relabeling.
    flat = {(i, t): value for i, row in enumerate(glyphs) for t, value in enumerate(row)}
    found = [sum(flat[a] == flat[b] for a, b in edges) for edges in stats.edges]
    assert found == stats(glyphs) == stats([[(29 * x + 17) % 83 for x in line] for line in glyphs])


def intake():
    checkpoint(0, "intake_checks_start")
    for phase in ("development", "pilot"):
        corpora(phase)
    data = Practice("intake", check)
    stats = Statistics(geometry())
    rows = []
    for draw in draws("intake", INTAKE, 1):
        glyphs, meta, _ = data.family(draw, size=draw["m"], independent=True)
        statistics_audit(stats, glyphs)
        rows.append(dict(**draw, **meta, glyph_sha256=digest(glyphs), features=stats(glyphs)))
    save("STAGE0.json", dict(status="passed", shapes=geometry()["frame"]["lengths"],
                              books=book_specs(), exposures=stats.exposures, round_trips=len(rows),
                              glyphs_replayed=len(rows) * sum(geometry()["frame"]["lengths"]),
                              records=rows))
    checkpoint(0, "complete", round_trips=len(rows))


def development():
    checkpoint(1, "start")
    intake_data = read(OUT / "STAGE0.json")
    assert intake_data["status"] == "passed"
    fragments = [h for row in intake_data["records"] for h in row["fragment_sha256"]]
    source = Practice("development", check, fragments)
    stats = Statistics(geometry())
    records = []
    for draw in draws("development", DEV_SIZES, 20):
        glyphs, meta, _ = source.family(draw, size=draw["m"])
        del meta["fragment_sha256"]
        records.append(dict(**draw, **meta, glyph_sha256=digest(glyphs), features=stats(glyphs)))
    save_rows("DEVELOPMENT.jsonl", records)
    checkpoint(1, "development_complete", sheets=len(records))
    diagnostic = {f"{lang}/{m}": [round(mean(v), 3) for v in zip(*[
        row["features"] for row in records if row["language"] == lang and row["m"] == m
    ])] for lang, m in product(LANGUAGES, DEV_SIZES)}
    print(diagnostic)


def git(*args):
    return check_output(["git", "-c", "pack.threads=1", *map(str, args)],
                        text=True, cwd=ROOT, timeout=30).strip()


def freeze():
    checkpoint(1, "freeze_start")
    records = load_rows("DEVELOPMENT.jsonl")
    assert len(records) == 320
    assert Counter((row["language"], row["m"]) for row in records) == {
        (lang, m): 20 for lang, m in product(LANGUAGES, DEV_SIZES)
    }
    save("ESTIMATOR.json", fit(records))
    code = {Path(module.__file__).resolve() for module in tuple(sys.modules.values())
            if getattr(module, "__file__", None) and
            Path(module.__file__).resolve().is_relative_to(ROOT / "scripts")}
    code.add(ROOT / "scripts/eg1279_generator.py")  # Loaded as a function by practice_recipe.
    sources = [next(entry[label] for label in ("raw", "source_pin")
                    if (ROOT / entry[label]["path"]).is_file())
               for entry in book_specs().values()]
    for spec in sources:
        verify(spec)
    save("PROTOCOL.json", dict(
        step=1996, version="sz1996-v1", stage2_drawn=False, workers=1,
        input_pins=[pin(ROOT / path) for path in
                    (GEOMETRY, BOOK_PROTOCOL, OUT / "STAGE0.json", OUT / "DEVELOPMENT.jsonl",
                     OUT / "ESTIMATOR.json")],
        source_pins=sources,
        code_pins=[pin(path) for path in sorted(code)],
        books=BOOKS, python=sys.version, numpy=sys.modules["numpy"].__version__,
        seed_rule=("SHA-256 big-endian integer sz1996-v1/<seed_label>/<purpose>. "
                   "Tree source uses inherited SHA-256 namespace pl1988-v1 instead. "
                   "Purpose strings as in sz1996_practice.py, source and move retries start at 0."),
        development=dict(draws=draws("development", DEV_SIZES, 20), languages_pooled=True),
        pilot=dict(draws=draws("pilot", PILOT, 40), paired_control_parent=16, controls=CONTROLS,
                   control_draws_per_arm_per_language=40),
        source_law=("Edited middle-half A27 books, step 1988 P opening tree and 18 literal shifted copies. "
                    "Reject repeated canonical source fragments within phase, including intake for dev. "
                    "Exact nine lengths, one key with a common per-body reset."),
        family_law=("ws1993 uniform separated reader bank, uniform reset and size-m derangement. "
                    "Reject a space row that allows any adjacent double for the fixed bank."),
        control_law=("W4 and L1249 from pl1988 with the 16-card parent's exact text, reset and bank. "
                     "Per-body rejection shuffle preserves glyph counts, each opening through its deepest "
                     "fork glyph, and zero adjacent equalities."),
        features=dict(
            names=Statistics.names, exposures=Statistics(geometry()).exposures,
            mask="Exclude either cell in the committed step 1850 copy masks. Deduplicate shared-prefix cells.",
            early="Equal glyphs at same clock 1–24 cells after the pair's first differing glyph.",
            late="Equal glyphs at same clock 25 or more cells after that fork.",
            wrap="Equal glyphs at clocks 83 apart, both same and different bodies."),
        estimator=dict(
            sizes=SIZES.tolist(), profile="Gaussian generalized likelihood, pooled languages.",
            means=("Size-specific mean per feature, nonincreasing weighted least squares, "
                   "linear interpolation, endpoint slope extrapolation with floor zero."),
            covariance=("Half class covariance, half pooled within-size covariance, plus I. "
                        "Linear interpolation with nearest endpoint outside the dev sizes."),
            threshold=("At each dev size take the ceil(.90*(40+1)) order statistic of the "
                       "leave-one-out likelihood-ratio deviance against the best size on 2–35. "
                       "Interpolate and carry endpoint thresholds. Keep sizes at or below their threshold."),
            guard=("If nearest Mahalanobis squared distance exceeds the pooled 95% leave-one-out "
                   "quantile, report all 34 sizes."),
            priority="Rank surviving sizes by Gaussian likelihood, breaking ties by smaller size."),
        gate=dict(coverage_at_least=180, narrow_at_least=100, family_denominator=200,
                  max_shuffled_narrow=4, shuffled_denominator=40, max_narrow_width=17,
                  all_thresholds_per_language=True, other_law_widths_descriptive=True),
        eye=dict(path=str(EYE), allowed_reads=1, allowed_only_after="both languages pass Stage 2",
                 unexamined=("Size inference with these three fixed equality counts. Previously published "
                             "all-nine lengths, opening tree, shifted copy geometry, and same-clock "
                             "agreement informed the design."),
                 framing="Sort by engine_id and drop one leading glyph per message.",
                 explanation="Largest one-coordinate marginal deviance contrast against the best excluded size.",
                 key_fitting=False)))
    checkpoint(1, "frozen_locally", pilot_drawn=False)


def verified_protocol():
    plan = read(OUT / "PROTOCOL.json")
    for spec in plan["input_pins"] + plan["source_pins"] + plan["code_pins"]:
        verify(spec)
    return plan


def confirm_origin():
    revision = git("log", "-1", "--format=%H", "--", OUT / "PROTOCOL.json")
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    assert json.loads(git("show", f"{revision}:{OUT / 'PROTOCOL.json'}")) == read(OUT / "PROTOCOL.json")
    return revision


def published():
    verified_protocol()
    revision = confirm_origin()
    save("ORIGIN_FREEZE.json", dict(revision=revision, origin_main=git("rev-parse", "refs/remotes/origin/main"),
                                   protocol=pin(ROOT / OUT / "PROTOCOL.json"), before_pilot_draw=True,
                                   utc=utc(), awake_seconds=check()))
    checkpoint(1, "complete", revision=revision, pilot_drawn=False)


def control_summary(rows):
    widths = Counter(row["width"] for row in rows)
    narrow = sum(count for width, count in widths.items() if width <= 17)
    return dict(count=len(rows), narrow=narrow, narrow_rate=narrow / len(rows),
                minimum=min(widths), median=median(row["width"] for row in rows),
                maximum=max(widths), histogram=widths,
                typicality_fallbacks=sum(row["typicality_guard"] for row in rows))


def grade(plan, rows):
    counts = plan["gate"]
    expected = {(draw["seed_label"], "family"): draw for draw in plan["pilot"]["draws"]}
    expected.update({(draw["seed_label"], law): draw
                     for draw in plan["pilot"]["draws"] if draw["m"] == 16
                     for law in CONTROLS})
    receipts = {(row["seed_label"], row["arm"]): row for row in rows}
    assert len(receipts) == len(rows) == len(expected) == 640 and receipts.keys() == expected.keys()
    assert all(row["width"] == len(set(row["size_set"])) and set(row["size_set"]).issubset(range(2, 36))
               for row in rows)
    analysis = {}
    for lang in LANGUAGES:
        arms = {arm: [dict(receipts[tag], m=draw["m"]) for tag, draw in expected.items()
                      if tag[1] == arm and draw["language"] == lang] for arm in ("family", *CONTROLS)}
        family = arms["family"]
        assert len(family) == counts["family_denominator"]
        assert all(len(arms[arm]) == counts["shuffled_denominator"] for arm in CONTROLS)
        by_size = {}
        for m in PILOT:
            items = [row for row in family if row["m"] == m]
            by_size[m] = dict(**control_summary(items), covered=sum(m in row["size_set"] for row in items))
        covered = sum(row["covered"] for row in by_size.values())
        narrow = sum(row["narrow"] for row in by_size.values())
        controls = {arm: control_summary(arms[arm]) for arm in CONTROLS}
        checks = dict(coverage=covered >= counts["coverage_at_least"], narrowing=narrow >= counts["narrow_at_least"],
                      shuffle=controls["shuffle"]["narrow"] <= counts["max_shuffled_narrow"])
        analysis[lang] = dict(family=control_summary(family), covered=covered, coverage=covered / len(family),
                              by_size=by_size, controls=controls, checks=checks, passed=all(checks.values()))
    return dict(by_language=analysis, passed=all(row["passed"] for row in analysis.values()))


def pilot():
    checkpoint(2, "start")
    plan = verified_protocol()
    revision = confirm_origin()
    published_freeze = read(OUT / "ORIGIN_FREEZE.json")
    assert published_freeze["revision"] == revision and published_freeze["before_pilot_draw"]
    verify(published_freeze["protocol"])
    source = Practice("pilot", check)
    stats = Statistics(geometry())
    model = Estimator(read(OUT / "ESTIMATOR.json"))
    rows = []

    def record(draw, arm, glyphs, meta):
        features = stats(glyphs)
        statistics_audit(stats, glyphs)
        outcome = model.estimate(features)
        del outcome["size_order"]
        rows.append(dict(seed_label=draw["seed_label"], arm=arm, glyph_sha256=digest(glyphs),
                         features=features, **meta, **outcome))

    for draw in plan["pilot"]["draws"]:
        family, meta, parent = source.family(draw, size=draw["m"])
        del meta["fragment_sha256"]
        record(draw, "family", family, meta)
        if draw["m"] == plan["pilot"]["paired_control_parent"]:
            for arm, glyphs, meta in source.controls(draw, family, parent):
                record(draw, arm, glyphs, meta)
    save_rows("PILOT_SHEETS.jsonl", rows)
    sheets = pin(ROOT / OUT / "PILOT_SHEETS.jsonl")
    save("PILOT_SEAL.json", dict(receipt=sheets, sheets=len(rows), utc=utc(), awake_seconds=check()))
    result = grade(plan, load_rows("PILOT_SHEETS.jsonl"))
    save("STAGE2.json", dict(**result, receipt=sheets, raw_eye_reads=0, readable_text=False,
                             key_fitted=False, freeze_revision=revision))
    checkpoint(2, "complete", passed=result["passed"], sheets=len(rows))
    print({lang: dict(covered=row["covered"], narrow=row["family"]["narrow"],
                      shuffle_narrow=row["controls"]["shuffle"]["narrow"], checks=row["checks"])
           for lang, row in result["by_language"].items()})


def eye():
    checkpoint(3, "start")
    plan = verified_protocol()
    result = read(OUT / "STAGE2.json")
    assert confirm_origin() == result["freeze_revision"]
    verify(result["receipt"])
    recalculated = grade(plan, load_rows("PILOT_SHEETS.jsonl"))
    assert json.loads(json.dumps(recalculated)) == {k: result[k] for k in recalculated}
    if not result["passed"]:
        save("STAGE3.json", dict(status="GATED", raw_eye_reads=0, eye_size_set=None,
                                 reason="Stage 2 failed at least one frozen threshold",
                                 readable_text=False, key_fitted=False))
        checkpoint(3, "gated", raw_eye_reads=0)
        return

    detail = geometry()
    model = Estimator(read(OUT / "ESTIMATOR.json"))
    # Reserve the single read durably before touching the target path.
    save("EYE_ACCESS.json", dict(status="ONE_EXPLORATORY_READ_RESERVED", path=str(EYE), utc=utc()))
    physical = sorted(read(EYE)["messages"].items(), key=lambda row: row[1]["engine_id"])
    assert [name for name, _ in physical] == detail["names"]
    glyphs = [row["values"][1:] for _, row in physical]
    assert digest(glyphs) == detail["body_sha256"]
    stats = Statistics(detail)
    features = stats(glyphs)
    observed = model.estimate(features)
    explanation = model.explain(features, observed, stats.names)
    save("STAGE3.json", dict(status="EXPLORATORY", raw_eye_reads=1, readable_text=False,
                             key_fitted=False, features=dict(zip(stats.names, features, strict=True)),
                             **observed, **explanation))
    save("HANDOFF.json", dict(status="EXPLORATORY", allowed_sizes_in_order=observed["size_order"],
                              width=observed["width"], changes_recovery_gate=False,
                              source="step 1996 Stage 3",
                              follow_up=("Pre-register independent held-out English and Finnish books and test "
                                         "coverage at every size inside and immediately outside the Eye bracket.")))
    checkpoint(3, "complete", raw_eye_reads=1, width=observed["width"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = dict(intake=intake, development=development, freeze=freeze,
                    published=published, pilot=pilot, eye=eye)
    parser.add_argument("stage", choices=commands)
    commands[parser.parse_args().stage]()

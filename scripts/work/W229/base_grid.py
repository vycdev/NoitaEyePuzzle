"""Run and independently check each base grid against the original score seal."""
import hashlib
import math
import subprocess
from statistics import median
from time import perf_counter

import experiment as e
from replay import Replayer, direct_encode, parse_runes


METHODS = ("relative4", "relative_blend")
INDEPENDENT_CASES = (0, 7, 15, 23)
GRID_SIZE = e.MOD ** 3


def selection_input():
    released, scores, _ = e.checked_scores("qualification")
    evaluator = e.load(e.BULK / "qualification_answers.json")
    original = {}
    for case, truth in evaluator.items():
        if truth["kind"] != "natural":
            continue
        rebased = e.opaque_id(truth["language"], "qualification", truth["index"], "rebased")
        packet = released[case]
        assert packet["charts"] == released[rebased]["charts"]
        rng = e.stream(case, "base-grid")
        sampled = []
        for packed in rng.sample(range(GRID_SIZE), 64):
            prefix, c = divmod(packed, e.MOD)
            a, b = divmod(prefix, e.MOD)
            sampled.append([a, b, c])
        bases = [[evaluator[name]["bases"][index] for index in e.TEST] for name in (case, rebased)]
        chart_index = packet["charts"].index(truth["chart"])
        planted_drift = e.DRIFTS.index(truth["drift"])
        swapped = [3*index + planted_drift for index, role in enumerate(truth["types"]) if role == "swap"]
        score_column = e.ARMS.index("relative4")
        lead = max(swapped, key=lambda index: (scores[case]["scores"][index][score_column], -index))
        original[case] = dict(
            language=truth["language"], index=truth["index"], rebased=rebased, charts=packet["charts"],
            families=truth["types"], chart_index=chart_index, drift_index=planted_drift, rival=lead,
            swap=truth["swaps"][lead // 3], sample=bases + sampled,
            source=[truth["source"][index] for index in e.TEST],
        )
    return original, scores


def write_input(path, language, cases, ids, cutoffs):
    with path.open("xb") as out:
        out.write(e.training_path(language).read_bytes())
        out.write((" ".join(str(cutoffs[arm]) for arm in METHODS) + f" {len(ids)}\n").encode())
        for name in ids:
            row = cases[name]
            charts = row["charts"]
            header = [len(charts), row["chart_index"], row["drift_index"], row["rival"],
                      int(row["index"] in INDEPENDENT_CASES)]
            out.write((" ".join(map(str, header)) + "\n").encode())
            for chart in charts:
                out.write((" ".join(map(str, chart)) + "\n").encode())
            for body in row["source"]:
                out.write((" ".join(map(str, (len(body), *body))) + "\n").encode())
            for triple in row["sample"]:
                out.write((" ".join(map(str, triple)) + "\n").encode())
            out.write((" ".join(map(str, row["swap"])) + "\n").encode())


def run():
    begin = perf_counter()
    cases, _ = selection_input()
    cutoffs = e.verify_cutoffs()
    digests = {}
    protocol = e.NOTE.read_text().split("### Follow-up 6", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0].rstrip()
    for language in e.BOOKS:
        case_ids = sorted(name for name, row in cases.items() if row["language"] == language)
        native = e.BULK / f"base_grid_{language}.in"
        result = e.BULK / f"base_grid_{language}.out"
        write_input(native, language, cases, case_ids, cutoffs)
        start = perf_counter()
        with native.open("rb") as input_file, result.open("xb") as output_file:
            subprocess.run([str(e.BULK / "base_grid")], stdin=input_file, stdout=output_file,
                           check=True, timeout=600)
        digests[language] = dict(input=e.digest(native), output=e.digest(result), cases=case_ids,
                                 duration=perf_counter() - start)
    e.save(e.RESULTS / "base_grid_seal.json", dict(
        utc=e.utc(), time_seconds=perf_counter() - begin, files=digests,
        protocol_sha256=hashlib.sha256(protocol.encode()).hexdigest(),
        source_sha256=e.digest(e.CODE / "base_grid.cpp"), binary_sha256=e.digest(e.BULK / "base_grid"),
        script_sha256=e.digest(e.CODE / "base_grid.py"),
    ))


def score_body(model, encoded, chart, drift):
    values = [(chart[glyph] - drift * index) % e.MOD for index, glyph in enumerate(encoded)]
    scores = []
    for a, b, c, d in zip(values, values[1:], values[2:], values[3:]):
        scores.append(model.relative_terms(((b - a) % e.MOD, (c - a) % e.MOD, (d - a) % e.MOD))[1:])
    return tuple(map(math.fsum, zip(*scores)))


def audit():
    begin = perf_counter()
    inputs, orig_scores = selection_input()
    seal = e.load(e.RESULTS / "base_grid_seal.json")
    reports = {}
    max_saved_error = 0.0
    max_sample_error = 0.0
    recounted = 0
    literal_checks = 0
    for language in e.BOOKS:
        model = Replayer(parse_runes(language)[:25])
        receipt = seal["files"][language]
        assert receipt["input"] == e.digest(e.BULK / f"base_grid_{language}.in")
        path = e.BULK / f"base_grid_{language}.out"
        assert receipt["output"] == e.digest(path)
        case_rows = []
        with path.open() as handle:
            for name in receipt["cases"]:
                row = inputs[name]
                counts = {}
                for method in METHODS:
                    losses, ties, below, kept, skipped = map(int, handle.readline().split())
                    assert losses + ties + below + kept == GRID_SIZE
                    counts[method] = dict(losses=losses, ties=ties, wins_below_cut=below,
                                          retained=kept, ruled_out_opponents=skipped)
                geometries = tuple(map(int, handle.readline().split()))
                chart = row["charts"][row["chart_index"]]
                anchors = {chart[index] for index in row["swap"]}
                drift = e.DRIFTS[row["drift_index"]]
                independent = []
                for source in row["source"]:
                    used = {((coordinate - plaintext - position * drift) % e.MOD)
                            for coordinate in anchors for position, plaintext in enumerate(source)}
                    independent.append(e.MOD - len(used))
                assert tuple(independent) == geometries
                for case in (name, row["rebased"]):
                    reference = orig_scores[case]["scores"]
                    for candidate_values in reference:
                        literal_outputs = tuple(map(float, handle.readline().split()))
                        errors = [abs(result - candidate_values[e.ARMS.index(method)])
                                  for method, result in zip(METHODS, literal_outputs)]
                        max_saved_error = max(max_saved_error, *errors)
                        literal_checks += len(errors)
                for triple in row["sample"][2:]:
                    first, margin4, second, margin_blend = handle.readline().split()
                    body_set = [direct_encode(source, chart, drift, base) for source, base in zip(row["source"], triple)]
                    origin = tuple(map(math.fsum, zip(*(score_body(model, body, chart, drift) for body in body_set))))
                    for arm, (runner, margin) in enumerate(((int(first), float(margin4)), (int(second), float(margin_blend)))):
                        challenger_chart = row["charts"][runner // 3]
                        challenger_drift = e.DRIFTS[runner % 3]
                        candidate = math.fsum(score_body(model, body, challenger_chart, challenger_drift)[arm]
                                              for body in body_set)
                        max_sample_error = max(max_sample_error, abs(origin[arm] - candidate - margin))
                        literal_checks += 1
                recounted += (row["index"] in INDEPENDENT_CASES) * 2 * GRID_SIZE
                case_rows.append(dict(
                    id=name, original_index=row["index"], counts=counts, invisible_per_body=independent,
                    observable_tie_opportunities=math.prod(independent), swap=row["swap"],
                ))
            assert handle.readline() == ""
        reports[language] = dict(
            cases=case_rows,
            aggregates={
                arm: dict(
                    grids_meeting_90_pct_retention=sum(10 * row["counts"][arm]["retained"] >= 9 * GRID_SIZE
                                                       for row in case_rows),
                    median_retained=median(row["counts"][arm]["retained"] / GRID_SIZE for row in case_rows),
                    median_unique_true=median(1 - (row["counts"][arm]["ties"]+row["counts"][arm]["losses"]) / GRID_SIZE
                                              for row in case_rows),
                    min_retained=min(row["counts"][arm]["retained"] / GRID_SIZE for row in case_rows),
                    max_retained=max(row["counts"][arm]["retained"] / GRID_SIZE for row in case_rows),
                    total_lost=sum(row["counts"][arm]["losses"] for row in case_rows),
                    total_tied=sum(row["counts"][arm]["ties"] for row in case_rows),
                )
                for arm in METHODS
            },
        )
    assert max(max_saved_error, max_sample_error) <= e.TOLERANCE
    e.save(e.RESULTS / "base_grid.json", dict(
        utc=e.utc(), elapsed=perf_counter() - begin, grid_per_case=GRID_SIZE, result=reports,
        independently_full_recounted=recounted, literal_score_checks=literal_checks,
        max_original_score_error=max_saved_error, max_sample_margin_error=max_sample_error,
    ))


if __name__ == "__main__":
    import sys

    {"run": run, "audit": audit}[sys.argv[1]]()

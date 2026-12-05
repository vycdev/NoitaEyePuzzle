"""Recount reported W427 tails, check cutoff arithmetic, and verify artifact pins."""

import csv
import hashlib
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path("scripts/work/W427")
RESULTS = Path("results/work/W427")
BULK = Path("generated/work_W427")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
STATS = ("pooled_full", "pooled_trimmed", "panel_sum_full")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eye_ranks():
    stored = {name: [] for name in NAMES}
    with Path("data/derived/trigrams.csv").open(newline="", encoding="utf-8") as fh:
        for record in csv.DictReader(fh):
            values = stored[record["message"]]
            assert len(values) == int(record["index"])
            values.append(int(record["value"]))
    words = [stored[name][1:] for name in NAMES]
    n = sum(map(len, words))
    m = math.lcm(*map(len, words))
    full = Counter(x for word in words for x in word)
    trimmed = Counter(x for word in words for x in word[1:])
    a = sum(x * x for x in full.values())
    b = sum(x * x for x in trimmed.values())
    c = sum(sum(x * x for x in Counter(word).values()) * (m // len(word)) for word in words)
    return (a, b, c), [sum(value ** 2 for value in (full - Counter(word)).values()) for word in words], (n, n - len(words), m)


def chisq_sf_even(x, df):
    term = total = 1.0
    for j in range(1, df // 2):
        term *= x / (2 * j)
        total += term
    return math.exp(-x / 2) * total


def ranks_file(name, keep=True):
    with np.load(BULK / (name + ".npz"), allow_pickle=False) as receipt:
        key = "rank" if "rank" in receipt else "ranks"
        ranks = receipt[key]
        return ranks[receipt["complete"]] if keep else ranks


def exact_tail(vals, threshold):
    hits = sum(int(v) >= int(threshold) for v in vals)
    return Fraction(1 + hits, 1 + len(vals)), hits


def exact_holm(probs):
    biggest = Fraction()
    corrected = list(probs)
    for i, index in enumerate(sorted(range(len(probs)), key=probs.__getitem__)):
        biggest = max(biggest, min(Fraction(1), (len(probs) - i) * probs[index]))
        corrected[index] = biggest
    return corrected


def near(value, expected):
    assert math.isclose(value, float(expected), rel_tol=0, abs_tol=1e-12), (value, expected)


def check_full(path, observed):
    checks = 0
    for j, endpoint in enumerate(STATS):
        near(path["cells"][endpoint]["eye_inclusive_p"], exact_tail(observed[0][:, j], observed[1][j])[0])
        checks += 1
    exact = [exact_tail(observed[0][:, j], observed[1][j])[0] for j in range(len(STATS))]
    for endpoint, expected in zip(STATS, exact_holm(exact)):
        near(path["cells"][endpoint]["eye_holm_p"], expected)
        checks += 1
    return checks


def check_pooled(report, values, observed, field="eye_hits"):
    probability, hits = exact_tail(values, observed)
    assert report[field] == hits
    near(report["eye_inclusive_p"], probability)
    return probability


def validate():
    ranks, removed, denominators = eye_ranks()
    main = read(RESULTS / "calibration.json")
    assert main["eye"]["ranks"] == list(ranks)
    assert main["rank_denominators"] == list(denominators)
    for x, df in zip(main["cutoffs_95"], main["dfs"]):
        near(chisq_sf_even(x, df), .05)

    checks = 0
    for method, tag in (("primary", "primary"), ("independent", "audit")):
        for law, section in main[method]["laws"].items():
            for subset in ("unconditional", "full_coverage"):
                reference = ranks_file(f"{tag}_{law}", subset == "full_coverage")
                checks += check_full(section[subset], (reference, ranks))

    refined = read(RESULTS / "refinement.json")
    opening = read(RESULTS / "opening.json")
    profiles = read(RESULTS / "profiles.json")
    triples = read(RESULTS / "triples.json")
    atlas = read(RESULTS / "atlas.json")
    named = read(RESULTS / "named_occurrences.json")

    for method in ("primary", "independent"):
        for law, section in refined["fresh_banks"][method].items():
            for subset in ("unconditional", "full_coverage"):
                reference = ranks_file(f"refine_{method}_{law}", subset == "full_coverage")
                checks += check_full(section[subset], (reference, ranks))
        for subset in ("unconditional", "full_coverage"):
            reference = ranks_file(f"opening_{method}_null", subset == "full_coverage")
            checks += check_full(opening["methods"][method][subset], (reference, ranks))
        check_pooled(profiles["methods"][method]["full_coverage"], ranks_file(f"profile_{method}"),
                     ranks[0], field="eye_at_least")
        checks += 1

        triple_rows = triples["methods"][method]
        triple_prob = []
        for label in ("independent_panels", "triple_held"):
            values = ranks_file(f"triples_{method}_{label}")
            triple_prob.append(check_pooled(triple_rows[label]["full"], values[:, 0], ranks[0]))
            if label == "independent_panels":
                for i, (name, threshold) in enumerate(zip(NAMES, removed), 1):
                    check_pooled(triple_rows[label]["leave_one_out"][name], values[:, i], threshold)
                    checks += 1
        for label, p in zip(("independent_panels", "triple_held"), exact_holm(triple_prob)):
            near(triple_rows[label]["full"]["holm_p"], p)
            checks += 2

        atlas_rows = atlas["methods"][method]
        atlas_prob = [
            check_pooled(atlas_rows[label]["full_coverage"], ranks_file(f"atlas_{method}_{label}"), ranks[0])
            for label in ("grouped", "bridge")
        ]
        for label, p in zip(("grouped", "bridge"), exact_holm(atlas_prob)):
            near(atlas_rows[label]["full_coverage"]["holm_p"], p)
            checks += 2
        check_pooled(named["methods"][method]["full_coverage"], ranks_file(f"named_{method}_null"), ranks[0])
        checks += 1

    results = sorted(RESULTS.glob("*.json"))
    manifest = {}
    for path in results:
        obj = read(path)
        if isinstance(obj, dict):
            for name, metadata in obj.get("generated_rank_banks", {}).items():
                assert name not in manifest
                target = BULK / name
                assert target.stat().st_size == metadata["bytes"]
                assert digest(target) == metadata["sha256"]
                manifest[name] = metadata
    assert set(manifest) == {file.name for file in BULK.glob("*.npz")}
    sizes = {file.name: file.stat().st_size for file in results if file.name != "verification.json"}
    assert max(sizes.values()) < 2 ** 20 and sum(sizes.values()) < 5 * 2 ** 20
    for file in HERE.glob("*.py"):
        compile(file.read_text(encoding="utf-8"), str(file), "exec")

    sources = (
        "data/derived/trigrams.csv",
        "data/derived/messages.json",
        "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md",
    )
    out = {
        "checked_numeric_tail_or_holm_cells": checks,
        "raw_banks_with_matching_sha256_and_size": len(manifest),
        "raw_bank_total_bytes": sum(file["bytes"] for file in manifest.values()),
        "primary_cutoffs_checked_by_finite_gamma_series": len(main["dfs"]),
        "source_sha256": {name: digest(Path(name)) for name in sources},
        "script_sha256": {path.name: digest(path) for path in sorted(HERE.glob("*.py"))},
        "compact_receipt_bytes_before_this_verification": sizes,
    }
    path = RESULTS / "verification.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. {checks} exact rank-recount or Holm checks, {len(manifest)} raw-bank pins.")


if __name__ == "__main__":
    validate()

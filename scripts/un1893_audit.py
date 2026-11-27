"""Replay all toy seeds and audit the arithmetic used in the hand-off."""

from collections import Counter, defaultdict
from math import ceil, isclose, log2
from time import process_time

from un1893_core import OUT, WORK, clock, eye_geometry, pin, read, receipt, start_stage
from un1893_source import toy_frame, toy_models
from un1893_toy import ALPHABETS, CPU_LIMIT, DECKS, DOSES, FAMILIES, SEEDS, interval, seed_replay, summarize


def audited_intervals(primary, supplemental):
    """Bracket selected crossings with independent exact results, outside the gate."""
    main = {(r["family"], r["lang"], r["n"], r["a"], r["seed"], r["arm"]): r for r in primary}
    runs = defaultdict(dict)
    for row in supplemental.get("points", ()):
        key = tuple(row[f] for f in ("family", "lang", "deck", "alphabet", "seed", "arm"))
        assert row["ciphertext_sha256"] == main[key]["ciphertext_sha256"]
        runs[key][row["dose"]] = row
    outcomes = []
    for key, extra in runs.items():
        record = main[key]
        joined = []
        for point in record["curve"]:
            k = point["independent_letters"]
            merged = dict(point)
            if k in extra:
                e = extra[k]
                if e["exact"]:
                    assert e["named"] >= point["named"]
                    if point["complete"]:
                        assert e["named"] == point["named"] and e["model_top"] == point["model_top"]
                    merged.update(model_top=e["model_top"], named=e["named"], complete=True)
                elif e.get("model_top") == "loses":
                    assert point["model_top"] in ("unknown", "loses")
                    merged.update(model_top="loses")
            joined.append(merged)
        lo, hi = interval(joined)
        outcomes.append(dict(case=list(key), predicted=record["predicted"], crossing=[lo, hi],
                             exact_points=sum(r["complete"] for r in joined),
                             full_named=joined[-1]["named"] if joined[-1]["complete"] else None,
                             full_model_top=joined[-1]["model_top"]))
    return outcomes


def audit():
    start_stage("STAGE3")
    start = process_time()
    stage1 = read(OUT / "un1893_STAGE1.json")
    extra = read(OUT / "un1893_SUPPLEMENT.json")
    stage2 = read(OUT / "un1893_STAGE2.json")
    frame, _ = toy_frame(eye_geometry()[0])
    rows = []
    for family in FAMILIES:
        rows += read(OUT / f"un1893_CURVES_{family.upper()}.json")["curves"]
    assert len(rows) == 198 == stage1["cases"]
    identifiers = {tuple(row[f] for f in ("family", "lang", "n", "a", "seed", "arm"))
                   for row in rows}
    assert len(identifiers) == len(rows)
    assert all((f, l, n, a, seed, "natural") in identifiers
               for f in FAMILIES for l in ("EN", "FI") for n in DECKS
               for a in ALPHABETS for seed in SEEDS)
    assert all((f, l, n, a, 0, "shuffle") in identifiers
               for f in FAMILIES[:2] for l in ("EN", "FI") for n in DECKS for a in ALPHABETS)
    assert summarize(rows)["passes"] == stage1["passes"] == stage2["calibration_passed"]
    dose_counts = Counter()
    diagnostics = defaultdict(Counter)
    max_score_error = 0.0
    for row in rows:
        family, lang, n, a, seed, arm = (row[k] for k in ("family", "lang", "n", "a", "seed", "arm"))
        plain, _, fingerprint = seed_replay(frame, n, a, family, lang, seed, arm)
        assert fingerprint == row["ciphertext_sha256"]
        model = toy_models(lang, a)[int(arm == "shuffle")]
        assert [point["independent_letters"] for point in row["curve"]] == list(DOSES)
        cell = diagnostics[family, lang, arm]
        cell["plants"] += 1
        cell["full_projection_exact"] += row["curve"][-1]["complete"]
        cell["full_false_text_beats_true"] += row["curve"][-1]["better"] > 0
        cell["full_false_text_ties_true"] += row["curve"][-1]["tied_other"] > 0
        cell["has_certified_loss_at_or_above_predicted_1p5"] += (
            row["interval"][0] > 1.5 * row["predicted"])
        cell["predicted_at_or_below_203"] += row["predicted"] <= 203
        for point in row["curve"]:
            k = point["independent_letters"]
            direct = -frame.source_logscore(plain[:k], model)
            error = abs(direct - point["true_source_bits"])
            max_score_error = max(max_score_error, error)
            assert error < 0.000001
            assert point["observations"] == frame.end_at[k]
            assert point["named"] >= point["projected"] >= 1
            assert point["named"] >= 1 + point["better"] + point["tied_other"]
            assert (point["stop"] == "exhausted") == point["complete"]
            dose_counts[f"{arm}/" + ("exact" if point["complete"] else "capped")] += 1
            if point["complete"]:
                dose_counts[f"dose {k}/exact"] += 1
    savings = 0
    for row in stage2["rows"]:
        redundancy = log2(stage2["a"]) - row["source_bits_per_class"]
        assert isclose(redundancy, row["redundancy_bits_per_class"], abs_tol=1e-10)
        same = row["estimates"]
        for value in same.values():
            bits = value["key_bits"]
            assert isclose(row["independent_letters"] * redundancy - bits, value["margin_bits"])
            assert ceil(bits / redundancy) == value["crossing_letters"]
        expected = stage2["reduction"]["by_language"][row["lang"]]
        assert isclose(same["algebraic"]["key_bits"] -
                       same["if_1878_reduction_applied"]["key_bits"], expected)
        if row["family"] == "L1249":
            assert same["study_primary"] == same["if_1878_reduction_applied"]
            savings += 1
        else:
            assert same["study_primary"] == same["algebraic"]
    development = read(OUT / "un1893_NATIVE_DEV.json")["cpu_seconds"]
    cpu = stage1["cpu_seconds"] + extra["cpu_seconds"] + development
    assert cpu <= CPU_LIMIT
    labs = {"/".join(key): dict(d) for key, d in diagnostics.items()}
    receipts = [pin(OUT / f"un1893_{art}.json") for art in
                ("START", "STAGE0", "FREEZE", "STAGE1", "CURVES_L1249", "CURVES_W4", "CURVES_FREE",
                 "SUPPLEMENT_PROTOCOL", "SUPPLEMENT_PROTOCOL_V2", "SUPPLEMENT_PROTOCOL_V3", "NATIVE_DEV",
                 "SUPPLEMENT", "STAGE2")]
    # Once the compact curves agree, the partial stream and local executable
    # can both be reproduced and carry no additional evidence.
    removed = {}
    for path in (WORK / "un1893_partial_curves.jsonl", WORK / "un1893_project"):
        if path.exists():
            removed[path.name] = path.stat().st_size
            path.unlink()
    return receipt("STAGE3", **clock(), exactness_pass=True, toy_diagnostic=labs, doses=dose_counts,
                   seed_replays=len(rows), score_points=stage1["points"],
                   max_abs_replay_score_error=max_score_error, margin_rows=len(stage2["rows"]),
                   l1249_adjusted_rows=savings, toy_and_supplement_cpu_seconds=round(cpu, 3),
                   supplemental_crossing_diagnostics=audited_intervals(rows, extra),
                   removed_regenerable_scratch_bytes=removed, result_files=receipts,
                   cpu_seconds=round(process_time() - start, 3))


if __name__ == "__main__":
    print(audit())

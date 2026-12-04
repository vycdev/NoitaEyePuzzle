"""Fit the cutoff and exercise the full tap menu on pre-gate rune folds."""

import argparse
import time
from collections import Counter

from audit import (
    audit_books, audit_models, audit_result, audit_score, direct_inverse,
    euler_preflight, forward_y, paired_null_checks, triples,
)
from core import (
    BULK, FOLDS, LENGTHS, MOD, OUT, PALETTES, TAPS, TRAIN, glyph_text,
    read, rng_for, utc, write,
)
from solve import budgeted_solve, compile_models, score_text
from source import (
    EulerSampler, Exhausted, encrypt, load_books, matched_rows, plant, random_key,
    train, trigram_decoy,
)
from lag4_isomorph_precision import tree_enumeration


def diff(left, right):
    return sum(x != y for p, q in zip(left, right) for x, y in zip(p, q))


def distinct_texts(candidates):
    return len({tuple(map(bytes, item["text"])) for item in candidates})


def case_metrics(result, row):
    candidates = result["candidates"]
    best = candidates[0] if candidates else None
    expected = [item for item in candidates if item["key"] == list(row["key"])
                and item["language"] == row["language"]]
    if result["status"] == "complete":
        assert len(expected) == 1 and expected[0]["text"] == row["text"]
    delta = diff(best["text"], row["text"]) if best else None
    return {
        "status": result["status"], "offered": result["offered"],
        "candidates": len(candidates), "distinct_texts": distinct_texts(candidates),
        "candidate_taps": len({tuple(item["key"][:4]) for item in candidates}),
        "score": best["score"] if best else None,
        "planted_score": expected[0]["score"] if expected else None,
        "best_key": best["key"] if best else None,
        "best_language": best["language"] if best else None,
        "diff": delta, "budget_cpu": result["cpu_seconds"],
        "passes_recovery": bool(result["offered"] and delta is not None
                                and 100 * (sum(LENGTHS) - delta) >= 98 * sum(LENGTHS)),
    }


def independent_profiles(books):
    independent = audit_books()
    assert independent == books
    return make_profiles(books, independent)


def make_profiles(books, independent):
    profiles = []
    for band in FOLDS:
        training = tuple(n for n in TRAIN if n not in band)
        counts = train(books, training)
        profiles.append((compile_models(counts), audit_models(independent, training, counts)))
    return profiles


def early_preflight():
    rng = rng_for("development", "early-history")
    trials = 0
    for taps in TAPS:
        i, j, u, v = taps
        key = random_key(rng, taps)
        _, _, _, _, a, b = key
        if b == 0:
            b = 1
            key = (*taps, a, b)
        for length in range(1, j + 3):
            p = [rng.randrange(MOD) for _ in range(length)]
            y = encrypt(p, key)
            assert list(y) == forward_y(p, key)
            A = pow(a, -1, MOD)
            B = -A * b % MOD
            c = [(value - b) * A % MOD for value in y]
            assert direct_inverse(c, i, j, u, v, range(MOD)) == p
            for t, value in enumerate(y):
                residual, k = value, 1
                if t >= i:
                    residual -= u * y[t-i]
                    k -= u
                if t >= j:
                    residual -= v * y[t-j]
                    k -= v
                assert (A * residual + B * k) % MOD == p[t]
            trials += 1
    return trials


def dev_select():
    started = utc()
    begin_cpu = time.process_time()
    books = load_books()
    profiles = independent_profiles(books)
    euler = euler_preflight(EulerSampler, tree_enumeration)
    early = early_preflight()
    rows = []
    for language in PALETTES:
        for fold, runes in enumerate(FOLDS):
            model, independent = profiles[fold]
            used = []
            for case in range(1, 3):
                label = f"{language}-{fold + 1}-{case}"
                key = random_key(rng_for("development", label, "key"))
                row = plant(books[language], runes, language, key,
                            rng_for("development", label, "source"), used)
                score = score_text(row["text"], model[language])
                assert abs(score - audit_score(row["text"], language, independent[language])) <= 1e-12
                rows.append((label, fold, row, score))
    cutoff = round(min(score for _, _, _, score in rows) - 0.20, 12)
    calibration, decoy_read = {}, {}
    for label, fold, row, score in rows:
        model, independent = profiles[fold]
        controls = {}
        for kind, packet in matched_rows(row, "development", label).items():
            y = packet["cipher"]
            result = budgeted_solve(y, model, cutoff)
            audit_result(y, independent, result, cutoff)
            if kind == "plant":
                controls[kind] = case_metrics(result, row)
            else:
                controls[kind] = {
                    **paired_null_checks(row["cipher"], y, kind == "euler"),
                    "candidates": len(result["candidates"]), "offered": result["offered"],
                    "budget_cpu": result["cpu_seconds"],
                }
        source_text, cipher, attempts = trigram_decoy(row, rng_for("development", label, "trigram"))
        language = row["language"]
        for original, alternate, encrypted in zip(row["text"], source_text, cipher):
            assert triples(original) == triples(alternate)
            assert original[:2] == alternate[:2] and original[-2:] == alternate[-2:]
            assert forward_y(alternate, row["key"]) == encrypted
        altered = diff(source_text, row["text"])
        assert score_text(source_text, model[language]) == score
        result = budgeted_solve(cipher, model, cutoff)
        audit_result(cipher, independent, result, cutoff)
        controls["trigram"] = {
            **case_metrics(result, {**row, "text": source_text}),
            "changed_source_cells": altered,
            "changed_bodies": sum(x != y for x, y in zip(source_text, row["text"])),
            "proposals": attempts,
        }
        calibration[label] = {"key": row["key"], "fold": fold + 1, "true_score": score,
                              "proposals": row["proposals"], **controls}
        decoy_read[label] = {"source_cells_changed": altered, "result": result}
    write(BULK / "dev_trigram_candidates.json", decoy_read)
    write(OUT / "development.json", {"start_utc": started, "end_utc": utc(),
          "cpu_seconds": round(time.process_time() - begin_cpu, 3),
          "cutoff": cutoff, "early_history_checks": early, "tiny_euler_checks": euler,
          "cases": calibration})
    print(f"Cutoff {cutoff}; independently checked 48 full development packets and {early} early cases.")


def stress():
    started = utc()
    begin_cpu = time.process_time()
    books = load_books()
    profiles = independent_profiles(books)
    cutoff = read(OUT / "development.json")["cutoff"]
    rows, aliases = {}, {}
    for index, taps in enumerate(TAPS):
        fold = index % len(FOLDS)
        model, independent = profiles[fold]
        for language in PALETTES:
            tag = f"{language}-{','.join(map(str, taps))}"
            key = random_key(rng_for("stress", tag, "key"), taps)
            group = "u+v=1" if taps[2] + taps[3] == 1 else "u=1" if taps[2] == 1 else "other"
            try:
                row = plant(books[language], FOLDS[fold], language, key,
                            rng_for("stress", tag, "source"))
            except Exhausted as exc:
                rows[tag] = {"status": "generation cap", "error": str(exc), "group": group}
                continue
            y = row["cipher"]
            result = budgeted_solve(y, model, cutoff)
            if result["status"] == "complete":
                audit_result(y, independent, result, cutoff, check_tail=False)
            rows[tag] = {**case_metrics(result, row), "group": group, "key": key,
                         "fold": fold + 1, "proposal_total": sum(row["proposals"]),
                         "proposal_max": max(row["proposals"])}
        if (index + 1) % 112 == 0:
            print(f"Stress audited {index + 1}/{len(TAPS)} tap tuples", flush=True)

    for j in (2, 3):
        for u, v in ((-1, 2), (2, -1)):
            for language in PALETTES:
                tag = f"{language}-1,{j},{u},{v}"
                taps = (1, j, u, v)
                key = random_key(rng_for("alias", tag, "key"), taps)
                fold = j - 2
                model, independent = profiles[fold]
                row = plant(books[language], FOLDS[fold], language, key,
                            rng_for("alias", tag, "source"), offset_alias=True)
                y = row["cipher"]
                a, b = key[-2:]
                alternative_key = [*taps, a, (b - a) % MOD]
                alternative = [[(value + (1 if t == 0 else 1-u if t < j else 0)) % MOD
                                for t, value in enumerate(body)] for body in row["text"]]
                assert all(forward_y(body, alternative_key) == packet
                           for body, packet in zip(alternative, y))
                assert diff(row["text"], alternative) == 9 * j
                result = budgeted_solve(y, model, cutoff)
                audit_result(y, independent, result, cutoff)
                assert any(item["key"] == alternative_key and item["text"] == alternative
                           and item["language"] == language for item in result["candidates"])
                aliases[tag] = {**case_metrics(result, row), "key": key,
                                "alternative_key": alternative_key,
                                "witness_differences": 9*j, "proposals": row["proposals"]}
    counts = Counter((row["group"], row["status"]) for row in rows.values())
    write(OUT / "stress.json", {"start_utc": started, "end_utc": utc(),
          "cpu_seconds": round(time.process_time() - begin_cpu, 3),
          "counts": [[*cell, count] for cell, count in sorted(counts.items())],
          "cases": rows, "engineered_aliases": aliases})
    print("Completed tap coverage and engineered-alias audits.")


def inspect_decoys():
    decoys = read(BULK / "dev_trigram_candidates.json")
    for language in PALETTES:
        label = min((name for name in decoys if name.startswith(language)),
                    key=lambda name: (-decoys[name]["source_cells_changed"], name))
        chosen = decoys[label]
        result = chosen["result"]
        print(label, chosen["source_cells_changed"], "source cells changed;", result["offered"])
        for body in result["candidates"][0]["text"]:
            print(glyph_text(body))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibrate", "stress", "inspect"))
    stage = parser.parse_args().stage
    {"calibrate": dev_select, "stress": stress, "inspect": inspect_decoys}[stage]()


if __name__ == "__main__":
    main()

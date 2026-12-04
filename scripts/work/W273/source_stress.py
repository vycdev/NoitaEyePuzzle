"""Full generating-key coverage with physical no-double source conditioning."""

import argparse
import time
from collections import Counter

from audit import check_null, check_scores, convolution, forward, head_weights, impulse, independent_census
from healing import order
from samples import Exhausted, draw_window, encrypt, load_books, make_null
from selector import models, solve_ticket
from spec import (
    BULK, KEYS, LENGTHS, MOD, OUT, PACKET_DRAWS, PALETTES, PREFIX, TRAIN,
    hamming, read, repeats, rng_for, utc, write,
)

ARMS = ("natural", "shared")


def source(runes, key, language, arm):
    rand = rng_for("source-stress", *key, language, arm)
    used = []
    window_trials = []
    head = []
    if arm == "shared":
        for attempt in range(1, PACKET_DRAWS + 1):
            interval, fragment = draw_window(runes, TRAIN, PREFIX, used, rand)
            if repeats(encrypt(fragment, key)) == 0:
                used.append(interval)
                head = list(fragment)
                window_trials.append(attempt)
                break
        else:
            raise Exhausted("Shared head proposal cap")

    plain, ciphers = [], []
    for body_index, length in enumerate(LENGTHS):
        for attempt in range(1, PACKET_DRAWS + 1):
            interval, fragment = draw_window(runes, TRAIN, length - len(head), used, rand)
            body = head + list(fragment)
            cipher = encrypt(body, key)
            if repeats(cipher) == 0:
                used.append(interval)
                plain.append(body)
                ciphers.append(cipher)
                window_trials.append(attempt)
                break
        else:
            raise Exhausted(f"Body proposal cap at {body_index}")

    independent_source = [list(runes[rune][start:end]) for rune, start, end in used]
    if arm == "shared":
        common, *tails = independent_source
        independent_source = [common + tail for tail in tails]
        assert len({tuple(body[:PREFIX]) for body in ciphers}) == 1
    assert independent_source == plain
    assert sum(map(len, plain)) == sum(LENGTHS)
    for i, (rune, start, end) in enumerate(used):
        assert all(rune != r or end <= lo or start >= hi for r, lo, hi in used[:i])
    assert [forward(body, key) for body in plain] == ciphers
    assert all(all(body[t] != body[t - 1] for t in range(1, len(body))) for body in ciphers)
    return plain, ciphers, window_trials


def candidate_pairs(ciphers):
    """Derive both unknown taps from a nonzero reset rank and two hypotheses."""
    palette = PALETTES["FI"]
    for body in ciphers:
        nonzero = next((t for t, rank in enumerate(body) if rank), len(body))
        if nonzero == len(body):
            continue
        if body[nonzero] not in palette:
            return set()
        if nonzero + 2 < len(body):
            p0, c1, c2 = body[nonzero:nonzero + 3]
            reciprocal = pow(p0, -1, MOD)
            keys = set()
            for p1 in palette:
                a = ((c1 - p1) * reciprocal) % MOD
                if a:
                    for p2 in palette:
                        b = ((c2 - p2 - a * p1) * reciprocal) % MOD
                        if b:
                            keys.add((a, b))
            return keys
    return None


def independent_from_anchor(ciphers):
    pairs = candidate_pairs(ciphers)
    if pairs is None:
        return independent_census(ciphers)
    largest = PALETTES["FI"]
    results = {lang: {} for lang in PALETTES}
    first = ciphers[0][:PREFIX]
    for key in pairs:
        weights = head_weights(key)
        for t in range(PREFIX):
            rank = sum(value * weight for value, weight in zip(first[t::-1], weights)) % MOD
            if rank not in largest:
                break
        else:
            plain = []
            weights = impulse(key, max(LENGTHS))
            for cipher in ciphers:
                body = convolution(cipher, weights)
                if not set(body) <= largest:
                    break
                plain.append(body)
            else:
                support = {rank for body in plain for rank in body}
                for lang, palette in PALETTES.items():
                    if support <= palette:
                        results[lang][key] = plain
    return results


def check(ciphers, result, counts, cutoffs):
    assert result["status"] == "complete"
    verified = independent_from_anchor(ciphers)
    for lang, independent in verified.items():
        actual = {tuple(row["key"]): row["text"] for row in result["census"]
                  if row["language"] == lang}
        assert actual == independent
        assert all([forward(body, key) for body in plain] == ciphers for key, plain in actual.items())
    check_scores(result["census"], counts, cutoffs, result["offer"])
    return verified


def null_key_sample():
    strata = {"short": [], "long": []}
    for key in KEYS:
        strata["short" if order(key) <= 110 else "long"].append(key)
    return {key for name, keys in strata.items()
            for key in rng_for("source-stress", "null-key-sample", name).sample(keys, 64)}


def run(lo, hi):
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    dev = read(BULK / "development.json")
    counts, cutoffs = dev["counts"], dev["cutoffs"]
    tables = models(counts)
    null_keys = null_key_sample()
    rows, nulls, offers, exceptions = [], [], {}, []
    cpu = {arm: Counter() for arm in ARMS}
    for key in KEYS:
        if not lo <= key[0] <= hi:
            continue
        language = "FI" if sum(key) % 2 else "EN"
        for arm in ARMS:
            try:
                plain, ciphers, draws = source(books[language], key, language, arm)
            except Exhausted as exc:
                rows.append([*key, language, arm, "source_cap"])
                exceptions.append({"key": key, "arm": arm, "error": str(exc)})
                continue
            result = solve_ticket(ciphers, tables, cutoffs)
            cpu[arm]["solve"] += result["cpu_seconds"]
            if result["status"] != "complete":
                rows.append([*key, language, arm, result["status"]])
                continue
            verified = check(ciphers, result, counts, cutoffs)
            assert verified[language][key] == plain
            distinct = {tuple(tuple(body) for body in texts)
                        for branch in verified.values() for texts in branch.values()}
            offer = result["offer"]
            n_correct = sum(LENGTHS) - hamming(offer["text"], plain) if offer else 0
            rows.append([*key, language, arm, "complete", len(distinct),
                         len(result["census"]), n_correct, sum(draws), max(draws)])
            if len(distinct) > 1 or n_correct < sum(LENGTHS):
                exceptions.append({
                    "key": key, "arm": arm, "correct": n_correct, "distinct": len(distinct),
                    "legal_keys": {lang: sorted(branch) for lang, branch in verified.items()},
                })

            if key not in null_keys:
                continue
            for kind in ("histogram", "euler"):
                label = f"{key[0]}-{key[1]}-{arm}-{kind}"
                rand = rng_for("source-stress", "null", *key, arm, kind)
                try:
                    made = make_null(ciphers, kind, rand)
                except RuntimeError as exc:
                    nulls.append({"label": label, "status": "incomplete", "error": str(exc)})
                    continue
                null = made["cipher"]
                check_null(ciphers, null, kind)
                found = solve_ticket(null, tables, cutoffs)
                if found["status"] == "complete":
                    check(null, found, counts, cutoffs)
                if found["offer"]:
                    offers[label] = found["offer"]
                nulls.append({
                    "label": label, "status": found["status"], "census": len(found["census"]),
                    "changed": hamming(ciphers, null), "draws": made["packet_draws"],
                    "proposals": made["body_proposals"], "offered": bool(found["offer"]),
                })

    receipt = {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "solver_cpu_seconds": {arm: runtime["solve"] for arm, runtime in cpu.items()},
        "a_range": [lo, hi], "null_key_sample": sorted(null_keys),
        "columns": ["a", "b", "language", "arm", "status", "distinct_plaintexts",
                    "legal_key_language_cells", "correct", "window_draws", "max_draws"],
        "rows": rows, "nulls": nulls, "exceptions": exceptions,
    }
    receipt["offered_texts_sha256"] = write(BULK / f"source_stress_{lo}_{hi}_offers.json", offers)
    write(OUT / f"source_stress_{lo}_{hi}.json", receipt)
    print("a range", lo, hi, "arms", len(rows), "exceptions", len(exceptions),
          "nulls", len(nulls), "offers", len(offers), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first_a", type=int)
    parser.add_argument("last_a", type=int)
    args = parser.parse_args()
    assert 1 <= args.first_a <= args.last_a < MOD
    run(args.first_a, args.last_a)


if __name__ == "__main__":
    main()

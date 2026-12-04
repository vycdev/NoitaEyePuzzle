"""Compare shared-head aliases with paired natural and edited source windows."""

import itertools
import math
import time

from audit import audit_result
from core import FOLDS, LENGTHS, MOD, OUT, PALETTES, no_doubles, read, rng_for, utc, write
from develop import case_metrics, diff, independent_profiles
from pressure import compare_relative
from solve import budgeted_solve, term_index
from source import Exhausted, draw_window, encrypt, load_books, random_key

ARMS = ("original", "first_cell", "full_head")


def build_group(book, runes, key, tag):
    head_length = key[1] + 2
    root_rng = rng_for("shared-head", tag, "root")
    for root_proposals in range(1, 257):
        root_site, root = draw_window(book, runes, head_length, [], root_rng)
        if no_doubles(encrypt(root, key)):
            break
    else:
        raise Exhausted("Shared root cap")
    used = [root_site]
    source_rng = rng_for("shared-head", tag, "bodies")
    bodies = {arm: {"text": [], "cipher": []} for arm in ARMS}
    proposals = []
    for length in LENGTHS:
        for attempt in range(1, 257):
            site, original = draw_window(book, runes, length, used, source_rng)
            texts = (original, root[:1] + original[1:], root + original[head_length:])
            ciphertexts = tuple(encrypt(body, key) for body in texts)
            if all(no_doubles(cipher) for cipher in ciphertexts):
                break
        else:
            raise Exhausted(f"Matched body cap at body {len(proposals) + 1}")
        used.append(site)
        proposals.append(attempt)
        for arm, text, cipher in zip(ARMS, texts, ciphertexts):
            bodies[arm]["text"].append(list(text))
            bodies[arm]["cipher"].append(list(cipher))
    return bodies, used, [root_proposals, *proposals]


def metrics(result, row, models, full_head):
    summary = case_metrics(result, row)
    if result["status"] != "complete":
        return summary
    source = row["text"]
    key = row["key"]
    i, j, u, v, a, b = key
    candidates = result["candidates"]
    summary["same_tap_cells"] = compare_relative(source, key, candidates)
    offsets = {tuple(candidate["key"]): candidate for candidate in candidates
               if candidate["key"][:5] == list(key[:5]) and candidate["key"][-1] != b
               and candidate["language"] == row["language"]}
    if u+v == 1 and full_head:
        n_terms = sum(LENGTHS)-2*len(LENGTHS)
        model = models[row["language"]]
        for candidate in offsets.values():
            trial = candidate["text"]
            d = (b-candidate["key"][-1])*pow(a, -1, MOD) % MOD
            assert diff(source, trial) == 9*j
            assert all(q == (p + d*(1 if t < i else 1-u if t < j else 0)) % MOD
                       for body, alt in zip(source, trial) for t, (p, q) in enumerate(zip(body, alt)))
            original, alternative = source[0], trial[0]
            margin = math.fsum(
                model[term_index(*alternative[t:t+3])] - model[term_index(*original[t:t+3])]
                for t in range(j)
            )
            actual = candidate["score"] - summary["planted_score"]
            assert abs(actual-9*margin/n_terms) < 2e-12
    texts = list({tuple(map(bytes, candidate["text"])) for candidate in candidates})
    summary.update({
        "same_scale_nonzero_offsets": len(offsets),
        "diameter": max((diff(p, q) for p in texts for q in texts), default=0),
    })
    return summary


def main():
    started = utc()
    start = time.process_time()
    books = load_books()
    profiles = independent_profiles(books)
    cutoff = read(OUT / "development.json")["cutoff"]
    cases = {}
    for index, lags in enumerate(itertools.combinations(range(1, 9), 2)):
        fold = index % len(FOLDS)
        models, independent = profiles[fold]
        for language in PALETTES:
            for coeffs in ((-1, 2), (1, -2)):
                tag = f"{language}-{','.join(map(str, (*lags, *coeffs)))}"
                key = random_key(rng_for("shared-head", tag, "key"), (*lags, *coeffs))
                try:
                    arms, windows, proposals = build_group(books[language], FOLDS[fold], key, tag)
                except Exhausted as exc:
                    cases[tag] = {"status": "generation cap", "error": str(exc)}
                    continue
                outcomes = {}
                for arm, row in arms.items():
                    result = budgeted_solve(row["cipher"], models, cutoff)
                    if result["status"] == "complete":
                        audit_result(row["cipher"], independent, result, cutoff, check_tail=False)
                    enriched = {**row, "key": key, "language": language}
                    outcomes[arm] = metrics(result, enriched, models, arm == "full_head")
                cases[tag] = {"status": "generated", "key": key, "source_windows": windows,
                              "proposals": proposals, "arms": outcomes}
    write(OUT / "shared_head.json", {
        "start_utc": started, "end_utc": utc(),
        "cpu_seconds": round(time.process_time()-start, 3), "cases": cases,
    })
    print("Completed paired shared-head challenge.")


if __name__ == "__main__":
    main()

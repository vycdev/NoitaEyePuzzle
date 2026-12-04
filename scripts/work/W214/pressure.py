"""Find natural verse windows where a legal reset alias outscores the plant."""

import math
import time

from audit import audit_result, audit_score, chart_candidates, forward_y
from core import BULK, FOLDS, LENGTHS, MOD, OUT, PALETTES, read, rng_for, utc, write
from develop import case_metrics, diff, independent_profiles
from solve import budgeted_solve, score_text, term_index
from source import Exhausted, encrypt, load_books, plant, random_key


def relative_census(plain, key):
    i, j, u, v, a, b = key
    phase = (1, 1-u, 1-u-v)
    segments = (slice(0, i), slice(i, j), slice(j, None))
    supports = [set(value for body in plain for value in body[segment]) for segment in segments]
    answer = {}
    for language, palette in PALETTES.items():
        for s in range(1, MOD):
            new_a = a * pow(s, -1, MOD) % MOD
            for d in range(MOD):
                if not all(all((s*p + d*k) % MOD in palette for p in support)
                           for k, support in zip(phase, supports)):
                    continue
                new_b = (b - new_a*d) % MOD
                text = [[(s*p + d*phase[(t >= i) + (t >= j)]) % MOD for t, p in enumerate(body)]
                        for body in plain]
                answer[(new_a, new_b, language)] = text
    return answer


def compare_relative(plain, key, candidates):
    relative = relative_census(plain, key)
    same_taps = {(*candidate["key"][4:], candidate["language"]): candidate["text"]
                 for candidate in candidates if candidate["key"][:4] == list(key[:4])}
    assert relative == same_taps
    return len(relative)


def shifted(body, j, u, d):
    return [(p + d * (1 if t == 0 else (1-u) if t < j else 0)) % MOD
            for t, p in enumerate(body)]


def window_menu(book, runes, j, u, d, palette, model):
    smallest = min(LENGTHS)
    entries = []
    for n in runes:
        body = book[n]
        for start in range(len(body) - smallest + 1):
            p = body[start:start+j+2]
            alt = shifted(p, j, u, d)
            if any(value not in palette for value in alt[:j]):
                continue
            margin = math.fsum(
                model[term_index(*alt[t:t+3])] - model[term_index(*p[t:t+3])]
                for t in range(j)
            )
            entries.append((-round(margin, 12), n, start))
    return sorted(entries)


def assemble(book, windows, key):
    chosen, alt_windows = [], []
    for length in LENGTHS:
        scored = 0
        for loss, n, start in windows:
            end = start + length
            if end > len(book[n]):
                continue
            if any(n == other and start < hi and lo < end for other, lo, hi in chosen):
                continue
            scored += 1
            p = list(book[n][start:end])
            y = list(encrypt(p, key))
            if all(y[t] != y[t-1] for t in range(1, len(y))):
                chosen.append((n, start, end))
                alt_windows.append((p, y, -loss, scored))
                break
            if scored >= 256:
                raise Exhausted("Pressure source cap")
        else:
            raise Exhausted("Pressure source menu exhausted")
    return chosen, alt_windows


def pressure():
    started = utc()
    start = time.process_time()
    books = load_books()
    profiles = independent_profiles(books)
    earlier = read(OUT / "stress.json")
    cutoff = read(OUT / "development.json")["cutoff"]
    relative_earlier = {}
    for tag, receipt in earlier["engineered_aliases"].items():
        language = tag.split("-")[0]
        key = receipt["key"]
        fold = key[1] - 2
        row = plant(books[language], FOLDS[fold], language, key,
                    rng_for("alias", tag, "source"), offset_alias=True)
        candidates = chart_candidates(row["cipher"], profiles[fold][1])
        assert len(candidates) == receipt["candidates"]
        relative_earlier[tag] = compare_relative(row["text"], key, candidates)

    controls, examples = {}, {}
    for fold, j in enumerate((2, 3, 8)):
        models, independent = profiles[fold]
        for language, palette in PALETTES.items():
            for u, v in ((-1, 2), (2, -1)):
                for d in (-1, 1):
                    tag = f"{language}:{u}:{v}:{j}:{d}"
                    key = random_key(
                        rng_for("source-pressure", language, u, v, j, d, "key"), (1, j, u, v)
                    )
                    a, b = key[-2:]
                    rival_key = [*key[:4], a, (b-a*d) % MOD]
                    windows = window_menu(books[language], FOLDS[fold], j, u, d, palette,
                                          models[language])
                    try:
                        selected, tests = assemble(books[language], windows, key)
                    except Exhausted as exc:
                        controls[tag] = {"status": "generation cap", "error": str(exc)}
                        continue
                    plain, cipher, margins, proposals = map(list, zip(*tests))
                    alternative = [shifted(body, j, u, d) for body in plain]
                    for original, alt, wire, margin in zip(plain, alternative, cipher, margins):
                        assert forward_y(original, key) == wire == forward_y(alt, rival_key)
                        direct = (
                            audit_score([alt], language, independent[language])
                            - audit_score([original], language, independent[language])
                        ) * (len(original)-2)
                        assert abs(direct-margin) < 2e-9
                    assert diff(plain, alternative) == 9*j
                    result = budgeted_solve(cipher, models, cutoff)
                    if result["status"] == "complete":
                        audit_result(cipher, independent, result, cutoff)
                        count = compare_relative(plain, key, result["candidates"])
                        assert any(row["key"] == rival_key and row["text"] == alternative
                                   and row["language"] == language for row in result["candidates"])
                    else:
                        count = None
                    controls[tag] = {
                        **case_metrics(result, {"language": language, "key": key, "text": plain}),
                        "key": key, "rival_key": rival_key, "window_menu_size": len(windows),
                        "windows": selected, "proposals": proposals, "relative_alias_cells": count,
                        "fixed_rival_diff": 9*j, "local_margins": margins,
                        "rival_score": score_text(alternative, models[language]),
                    }
                    examples[tag] = {"plant": plain, "rival": alternative, "selection": result}
    write(BULK / "source_pressure_texts.json", examples)
    write(OUT / "source_pressure.json", {
        "start_utc": started, "end_utc": utc(),
        "cpu_seconds": round(time.process_time()-start, 3),
        "engineered_cases_replayed": relative_earlier, "cases": controls,
    })
    print("Completed source-pressure challenge and relative-chart audits.")


if __name__ == "__main__":
    pressure()

"""Follow-up C. Key-conditioned controls with the frozen shuffle invariants."""

import itertools
import time

from audit import check_null, check_solution, independent_books, independent_counts
from audit import independent_scores, physical
from clock_search import models, score, solve_ticket
from protocol import (
    BASE, BULK, CALIBRATION, HALF, MOD, OUT, PALETTES, PERIOD, PREFIX, TRAIN,
    difference, read, rng_for, utc, write,
)
from sampling import encode, load_books, sample_key, sample_text, train

LAYOUTS = 24
MOVES = 4096
DISTANCE = {"histogram": 617, "euler": 206}


def shifts(length, second):
    return [BASE[t % HALF] + (second.get(t % HALF, 0) if t % PERIOD >= HALF else 0)
            for t in range(length)]


def local_matches(body, indices):
    affected = {edge for index in indices for edge in (index - 1, index)
                if 0 <= edge < len(body) - 1}
    return sum(body[edge] == body[edge + 1] for edge in affected)


def swap_legal(body, i, j, offsets, palette):
    return (
        body[i] != body[j] and (body[j] - offsets[i]) % MOD in palette
        and (body[i] - offsets[j]) % MOD in palette
    )


def scramble(body, second, palette, kind, rng):
    offsets = shifts(len(body), second)
    changed = list(body)
    suffix = range(PREFIX, len(body))
    interior = range(PREFIX + 1, len(body) - 1)
    accepted = {"transpositions": 0, "subtrail_swaps": 0}
    for move in range(MOVES):
        if kind == "histogram":
            i, j = rng.sample(suffix, 2)
            if not swap_legal(changed, i, j, offsets, palette):
                continue
            before = local_matches(changed, (i, j))
            changed[i], changed[j] = changed[j], changed[i]
            if local_matches(changed, (i, j)) == before:
                accepted["transpositions"] += 1
            else:
                changed[i], changed[j] = changed[j], changed[i]
        elif move % 2 == 0:
            i, j = rng.sample(interior, 2)
            if abs(i - j) >= 2 and changed[i - 1] == changed[j - 1] and changed[i + 1] == changed[j + 1] and (
                swap_legal(changed, i, j, offsets, palette)
            ):
                changed[i], changed[j] = changed[j], changed[i]
                accepted["transpositions"] += 1
        else:
            assert kind == "euler"
            i, j, k = sorted(rng.sample(suffix, 3))
            if not changed[i] == changed[j] == changed[k]:
                continue
            patch = changed[j + 1:k + 1] + changed[i + 1:j + 1]
            if patch == changed[i + 1:k + 1]:
                continue
            if all((value - offsets[t]) % MOD in palette for t, value in enumerate(patch, i + 1)):
                changed[i + 1:k + 1] = patch
                accepted["subtrail_swaps"] += 1
    return changed, accepted


def representatives(rows):
    selected = {}
    for language, kind in itertools.product(PALETTES, DISTANCE):
        group = sorted((row["distance"], row["ordinal"], ticket)
                       for ticket, row in rows.items()
                       if row["language"] == language and row["kind"] == kind
                       and row["distance"] and row["offer_score"] is not None)
        if not group:
            continue
        for label, index in (("minimum", 0), ("median-low", (len(group) - 1) // 2),
                             ("maximum", len(group) - 1)):
            selected[f"{language}-{kind}-{label}"] = group[index][2]
    return selected


def main():
    started = utc()
    cpu_start = time.process_time()
    books = load_books()
    counts = train(books, TRAIN)
    assert books == independent_books() and counts == independent_counts(books)
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    compact, outputs = {}, {}
    for language, palette in PALETTES.items():
        tallies = {kind: [] for kind in DISTANCE}
        for ordinal in range(1, LAYOUTS + 1):
            seed = ("legal-controls", language, ordinal)
            case = sample_text(books[language], CALIBRATION, [], rng_for(*seed, "source"))
            key = sample_key(rng_for(*seed, "key"))
            delta, phases = key
            second = dict.fromkeys(phases, delta)
            parent = [encode(body, second) for body in case["text"]]
            assert physical(case["text"], second) == parent
            parent_score = score(case["text"], tables[language])
            for kind in DISTANCE:
                ticket = f"{language}-{kind}-{ordinal:02d}"
                bodies = [
                    scramble(body, second, palette, kind, rng_for(*seed, kind, slot))
                    for slot, body in enumerate(parent)
                ]
                cipher = [body for body, _ in bodies]
                distance = difference(parent, cipher)
                if distance:
                    assert check_null(parent, cipher, kind) == distance
                row = solve_ticket(cipher, tables, cutoffs)
                assert row["status"] == "complete"
                check_solution(cipher, row, audit_tables, cutoffs, truth=key)
                supplied = next(c for c in row["census"]
                                if c["language"] == language and c["key"] == key)
                assert difference(supplied["text"], case["text"]) == distance
                offer = row["offer"]
                compact[ticket] = {
                    "language": language, "ordinal": ordinal, "kind": kind, "distance": distance,
                    "parent_score": parent_score, "supplied_key_score": supplied["score"],
                    "offer_score": offer["score"] if offer else None,
                    "offer_key": offer["key"] if offer else None,
                    "offer_language": offer["language"] if offer else None,
                    "offer_distance": difference(offer["text"], case["text"]) if offer else None,
                    "accepted_two_cell": sum(m["transpositions"] for _, m in bodies),
                    "accepted_subtrail": sum(m["subtrail_swaps"] for _, m in bodies),
                    "significant_scramble": distance >= DISTANCE[kind],
                    "window": case["windows"], "parent_key": key, "seconds": row["cpu_seconds"],
                }
                outputs[ticket] = row
                tallies[kind].append(distance)
        print(language, {kind: (min(sizes), max(sizes)) for kind, sizes in tallies.items()},
              flush=True)
    chosen = representatives(compact)
    review = {ticket: outputs[ticket] for ticket in sorted(set(chosen.values()))}
    write(OUT / "legal_controls.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "moves_per_body": MOVES, "thresholds": DISTANCE, "representatives": chosen,
        "review_sha256": write(BULK / "legal_control_review.json", {"rows": review}),
        "rows": compact,
    })


if __name__ == "__main__":
    main()

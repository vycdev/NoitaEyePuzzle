"""Non-gate paired stress for sparse foreign-rank heads and the head mask."""

from collections import Counter
from itertools import product
from math import prod
import signal
from time import process_time

import audit
from common import OUT, Starts, checked_books, forward, model, plant, rng_for, samples, w372_selector
import factor

OFFSETS = (0, 27, 54, 81)
HEAD_COUNTS = (1, 2, 4)
CAP = 600


def nominate_masked(rectangles, score):
    candidates = []
    for language, size in model.PALETTES.items():
        filtered = [(base, tuple(tuple(p for p in panel if max(p[1:]) < size) for panel in panels))
                    for base, panels in rectangles]
        peak, winners = factor.nominate(filtered, score, {language: len(model.ALPHABET)})
        if peak is not None:
            candidates.append((peak, winners))
    if not candidates:
        return None, ("empty", None)
    maximum = max(value for value, _ in candidates)
    all_winners = [row for value, winners in candidates if value == maximum for row in winners]
    return maximum, factor.choose(all_winners)


def independent_masked(rectangles, models):
    by_score = []
    for base, bodies in rectangles:
        for language, size in model.PALETTES.items():
            alternatives = []
            for panel in bodies:
                eligible = [text for text in panel if all(letter < size for letter in text[1:])]
                if not eligible:
                    break
                values = [(audit.literal_probability(text[1:], models[language]), text) for text in eligible]
                top = max(score for score, _ in values)
                alternatives.append((top, sorted(text for score, text in values if score == top)))
            else:
                value = prod(top for top, _ in alternatives)
                tied = [texts for _, texts in alternatives]
                by_score.append((value, base, language, tied))
    if not by_score:
        return None, ("empty", None)
    best = max(item[0] for item in by_score)
    choices = [(base, language, tied) for value, base, language, tied in by_score if value == best]
    distinct = {tuple(pool[0] for pool in tied) for _, _, tied in choices}
    if len(distinct) > 1 or any(len(pool) > 1 for _, _, tied in choices for pool in tied):
        return best, ("tie", None)
    text = distinct.pop()
    winner = min(((*base, *(p[0] for p in text)), language, text) for base, language, _ in choices)
    return best, ("selected", winner)


def wrong(selection, text, base):
    status, offered = selection
    if not offered:
        return status
    key, _, words = offered
    if words == text:
        return "exact"
    if all(p[1:] == q[1:] for p, q in zip(words, text)):
        return "head_only"
    if key[:3] == base:
        return "same_base_other_cells"
    return "different_base_other_cells"


def exercise(parent, base, panels, rare, position, counts, scorer, audited_scorer, strict):
    text = [body[:] for body in parent["plain"]]
    for i in panels:
        text[i][position] = rare
    wire = [model.encrypt(body, (*base, body[0])) for body in text]
    if not samples.full(wire) or len({body[0] for body in text}) < 3:
        return "ineligible", "ineligible", False
    model.packet_shape(wire)
    rectangles = factor.rectangle_rows(wire, model.RADIX, len(model.ALPHABET), model.BASE_KEYS)
    expected = tuple(map(bytes, text))
    assert all(p in bodies for p, bodies in zip(expected, dict(rectangles)[base]))
    standard, options = factor.nominate(rectangles, scorer, model.PALETTES)
    original = factor.choose(options)
    masked, diagnostic = nominate_masked(rectangles, lambda language, p: scorer(language, p[1:]))
    first, second = wrong(original, expected, base), wrong(diagnostic, expected, base)
    if strict or first != "exact" or second != "exact":
        independent = list(audit.rectangles(wire, model.RADIX, len(model.ALPHABET),
                                            model.BASE_KEYS, model.HEAD, reemit=False))
        assert rectangles == independent
        original_replay = audit.maximizers(independent, counts, model.PALETTES)
        assert (standard, original) == (original_replay[0], original_replay[2])
        assert (masked, diagnostic) == independent_masked(independent, audited_scorer)
        for _, pick in (original, diagnostic):
            if pick is not None:
                key, _, words = pick
                forward(wire, list(map(list, words)), key)
        strict = True
    return first, second, strict


def main():
    before = process_time()
    books, counts = checked_books()
    audited_scorer = audit.language_models(counts, model.PALETTES)
    bands = [Starts(books["EN"], band) for band in model.DEVELOPMENT]
    rows = Counter()
    parents = 0
    capped = False
    signal.signal(signal.SIGPROF, w372_selector.expire)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        for key, (band_i, starts), rep in product(
                ((k, a, b) for k, (a, b) in product(OFFSETS, model.TAPS)),
                enumerate(bands, 1), (1, 2)):
            seed = ("rare-initial", band_i, key, rep)
            parent = plant(starts, seed, key)
            scorer = factor.make_body_scorer(counts)
            panels = list(range(len(model.LENGTHS)))
            rng_for(*seed, "panel-order").shuffle(panels)
            enrollment = [("baseline", 0, None, 0)]
            enrollment += [(name, amount, rank, pos)
                           for (name, pos), amount, rank in product(
                               (("head", 0), ("interior", 24)), HEAD_COUNTS, (26, 27, 28))]
            for scheme, amount, rank, pos in enrollment:
                strict = key[0] in (0, 81)
                result = exercise(parent, key, panels[:amount], rank, pos, counts, scorer,
                                  audited_scorer, strict)
                rows[(scheme, amount, rank, *result)] += 1
                if scheme == "baseline":
                    copy = exercise({**parent, "plain": [body[:] for body in parent["plain"]]},
                                    key, (), None, 0, counts, scorer, audited_scorer, False)
                    assert copy[:2] == result[:2]
            parents += 1
    except w372_selector.Capped:
        capped = True
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    model.write(OUT / "rare_initial.json", {"utc": model.utc(), "parents_completed": parents,
              "cpu_seconds": process_time() - before, "capped": capped,
              "rows": [[*cell, n] for cell, n in rows.items()]})


if __name__ == "__main__":
    main()

"""Independent chart-list replay and an inverse anchored at the second cell."""

from collections import Counter
from itertools import product
import math

from model import ALPHABET, HEAD, KEYS, PALETTES, RADIX, TAPS, TERMS, TRAIN, packet_shape


def charts_for(radix):
    return [list(range(omit)) + list(range(omit + 1, radix + 1))
            for omit in range(radix + 1)]


def emit(text, key, radix=RADIX, head=HEAD, charts=None):
    k, a, b, h = key
    assert text[0] == h
    if charts is None:
        charts = charts_for(radix)
    tape = [0, (text[0] + head - h) % (radix + 1)]
    for t in range(1, len(text)):
        shift = k + a * text[t - 1] + b * tape[t - 1] + pow(tape[t], 2, radix)
        tape.append(charts[tape[t]][(text[t] + shift) % radix])
    return tape[1:]


def independent_census(wire, radix=RADIX, size=len(ALPHABET), taps=TAPS):
    charts = charts_for(radix)
    columns = [
        [(charts[body[t - 1]].index(body[t]) - pow(body[t - 1], 2, radix),
          body[t - 2] if t > 1 else 0)
         for t in range(1, len(body))]
        for body in wire
    ]
    first_values = [col[0][0] % radix for col in columns]
    anchor = first_values[0]
    # The first-cycle shifts agree across the nine bodies. Precompute the
    # allowed shared biases from the intersection of nine short intervals.
    valid_anchor_letters = [
        value for value in range(size)
        if all((value + bias - anchor) % radix < size for bias in first_values)
    ]
    if not valid_anchor_letters:
        return {}
    census = {}
    for (a, b), first, second in product(taps, range(size), valid_anchor_letters):
        k = (anchor - second - a * first) % radix
        text = []
        for column, bias in zip(columns, first_values):
            last = (second + bias - anchor) % radix
            body = [first, last]
            for rank, lag in column[1:]:
                # Check the only inverse in the full moving chart. No language
                # score is used until every body passes every palette cell.
                last = (rank - k - a * last - b * lag) % radix
                if last not in range(size):
                    break
                body.append(last)
            else:
                text.append(body)
                continue
            break
        else:
            census[k, a, b, first] = text
    return census


def recount(books):
    result = {language: Counter() for language in PALETTES}
    for language, runos in books.items():
        for number in TRAIN:
            runo = runos[number]
            for t in range(3, len(runo)):
                result[language][tuple(runo[t - 3:t + 1])] += 1
    return {language: [[*ranks, count] for ranks, count in sorted(tally.items())]
            for language, tally in result.items()}


def model_for(counts):
    model = {}
    for language, rows in counts.items():
        four = Counter({(a, b, c, d): weight for a, b, c, d, weight in rows})
        three = Counter()
        for word, weight in four.items():
            three[word[:-1]] += weight
        model[language] = (four, three)
    return model


def replay_score(text, model, language):
    four, three = model[language]
    size = PALETTES[language]
    terms = []
    for body in text:
        for i in range(len(body) - 3):
            word = tuple(body[i:i + 4])
            terms.append(math.log((four[word] + 1) / (three[word[:3]] + size)))
    assert len(terms) == TERMS
    return math.fsum(terms) / TERMS


def check(wire, output, models, full_replay=True):
    packet_shape(wire)
    assert output["decision"] != "cap" and output["searched"] == len(KEYS)
    census = independent_census(wire)
    assert sorted(census) == [tuple(key) for key in output["keys"]]
    classes = {}
    charts = charts_for(RADIX)
    for key, text in census.items():
        if full_replay:
            assert [emit(body, key, charts=charts) for body in text] == wire
        material = tuple(map(bytes, text))
        if material not in classes:
            classes[material] = min(text_key for text_key, words in census.items() if words == text)
    assert len(classes) == output["classes"]
    rows = []
    for material, key in classes.items():
        text = census[key]
        allowed = [(replay_score(text, models, language), language)
                   for language, size in PALETTES.items() if max(map(max, text)) < size]
        score, language = sorted(allowed, key=lambda x: (-x[0], x[1]))[0]
        rows.append((score, key, language, dict((n, m) for m, n in allowed), text))
    rows.sort(key=lambda row: -row[0])
    if not rows or len(rows) > 1 and rows[0][0] == rows[1][0]:
        assert output["offer"] is None
        assert output["decision"] == ("tie" if rows else "empty")
    else:
        score, key, language, scores, text = rows[0]
        assert output["decision"] == "selected"
        offer = output["offer"]
        assert offer == {"key": list(key), "language": language, "score": score,
                         "scores": scores, "text": text} or offer == {
                             "key": key, "language": language, "score": score,
                             "scores": scores, "text": text}
    return census

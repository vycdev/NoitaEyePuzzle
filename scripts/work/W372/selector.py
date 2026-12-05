"""Enumerate the complete legal key menu and select one plaintext, or abstain."""

from collections import Counter
import math
import signal
from time import process_time

from model import CPU_LIMIT, KEYS, PALETTES, TERMS, decode, decode_terms, packet_shape


class Capped(RuntimeError):
    pass


def expire(_signal, _frame):
    raise Capped


def tables_for(counts):
    tables = {}
    for language, size in PALETTES.items():
        total = Counter()
        for a, b, c, _d, count in counts[language]:
            total[a, b, c] += count
        values = {a_b_c: math.log(1 / (n + size)) for a_b_c, n in total.items()}
        for a, b, c, d, count in counts[language]:
            values[a, b, c, d] = math.log((1 + count) / (total[a, b, c] + size))
        tables[language] = values, math.log(1 / size)
    return tables


def mean_score(text, table):
    values, unseen = table
    terms = [values.get(quad, values.get(quad[:3], unseen))
             for body in text for quad in zip(body, body[1:], body[2:], body[3:])]
    assert len(terms) == TERMS
    return math.fsum(terms) / len(terms)


def rank_census(census, tables):
    classes = {}
    for key, text in census.items():
        fingerprint = tuple(map(bytes, text))
        if fingerprint in classes:
            row = classes[fingerprint]
            row["key"] = min(row["key"], key)
            continue
        maximum = max(map(max, text))
        scores = {language: mean_score(text, tables[language])
                  for language, size in PALETTES.items() if maximum < size}
        language = max(scores, key=scores.get)
        classes[fingerprint] = {"key": key, "text": text, "scores": scores,
                                "language": language, "score": scores[language]}
    return list(classes.values())


def decide(classes):
    if not classes:
        return "empty", None
    best = max(row["score"] for row in classes)
    winners = [row for row in classes if row["score"] == best]
    return ("selected", winners[0]) if len(winners) == 1 else ("tie", None)


def solve(wire, tables, cpu_limit=CPU_LIMIT):
    start = process_time()
    searched = 0
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, cpu_limit)
    try:
        packet_shape(wire)
        terms = [decode_terms(body) for body in wire]
        # Distinct next glyphs give earlier independent palette tests.
        order = sorted(range(len(wire)), key=lambda index: (wire[index][1], index))
        census = {}
        for key in KEYS:
            searched += 1
            text = [None] * len(wire)
            for index in order:
                body = decode(terms[index], key)
                if body is None:
                    break
                text[index] = body
            else:
                census[key] = text
        classes = rank_census(census, tables)
        status, offer = decide(classes)
        return {"decision": status, "searched": searched, "offer": offer,
                "keys": sorted(census), "classes": len(classes),
                "cpu_seconds": process_time() - start}
    except Capped:
        return {"decision": "cap", "searched": searched, "offer": None,
                "cpu_seconds": process_time() - start}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)

"""Independently audit the archived score competition and spelling support."""

from collections import Counter
import json
import math
from time import perf_counter, process_time

import literal
import w394_model as model
from w394_replay import emit

ORDINARY = frozenset(model.ALPHABET[:30])
PROSE = ORDINARY | frozenset("0123456789.,;:'\"!?-()")


def trigrams(text):
    return zip(text, text[1:], text[2:])


def string_models():
    tables = {}
    for language in model.LANGUAGES:
        source = model.text_of((model.halves(language)[0],))
        triples = Counter(trigrams(source))
        contexts = Counter((a, b) for a, b, _ in trigrams(source))
        tables[language] = triples, contexts
    return tables


def score(texts, tables):
    words = Counter(triplet for body in texts.values() for triplet in trigrams(body))
    count = sum(words.values())
    if count != 1000:
        raise AssertionError("Unexpected count of within-panel trigrams")
    return {language: math.fsum(
        copies * math.log((triples[triplet] + 1) / (contexts[triplet[:2]] + 83))
        for triplet, copies in words.items()) / count
            for language, (triples, contexts) in tables.items()}


def winner(rows):
    # Stable descending sort preserves the predeclared law and edition order.
    entries = [(name, lang, row[lang]) for name, row in rows.items() for lang in model.LANGUAGES]
    return sorted(entries, key=lambda x: -x[-1])[0]


def verify_winner(selected, archived):
    name, lang, value = selected
    if (name, lang) != (archived["law"], archived["language"]) or abs(value - archived["score"]) > 1e-12:
        raise AssertionError("Independent finite menu comparison differs")


def score_audit(receipt, offers):
    tables = string_models()
    differences = []
    compared = 0

    def audit_rows(texts, archived):
        rows = {name: score(panels, tables) for name, panels in texts.items()}
        for name, row in rows.items():
            differences.extend(abs(row[lang] - archived[name][lang]) for lang in row)
        return rows

    observed_rows = audit_rows(offers["real"], receipt["real_scores"])
    first = winner({law.name: observed_rows[law.name] for law in model.LAWS})
    verify_winner(first, receipt["literal_winner"])
    out = {}
    for kind in literal.SEEDS:
        checks = receipt["controls"][kind]
        rows = []
        for record, texts, (materials, labels) in zip(checks["draws"], offers[kind], literal.controls(kind)):
            parameter = [m.name for m in materials] if kind == "spelling" else list(labels)
            if parameter != record["parameter"]:
                raise AssertionError("Archived draw differs from seed replay")
            if kind == "spelling":
                if [Counter(m.name) for m in materials] != [Counter(m.name) for m in model.MATERIALS]:
                    raise AssertionError("Spelling draw changed literal letter counts")
            elif len(set(labels)) != 83 or labels[66] != 66:
                raise AssertionError("Relabeling changed fixed 66 or was not bijective")
            selected = winner(audit_rows(texts, record["scores"]))
            verify_winner(selected, record["winner"])
            rows.append(selected)
        if len(rows) != 99:
            raise AssertionError("Incomplete independent score audit")
        winner_draw = max(range(99), key=lambda i: rows[i][2])
        too_high = sum(row[2] >= first[2] for row in rows)
        verify_winner(rows[winner_draw], checks["maximum"]["winner"])
        if (winner_draw + 1, too_high) != (checks["maximum"]["draw"], checks["at_least_real"]):
            raise AssertionError("Independent maximum or inclusive rank differs")
        out[kind] = {"winner_draw": winner_draw + 1, "meets_or_exceeds": too_high}
        compared += len(rows) * 4 * 2
    if max(differences) > 1e-12:
        raise AssertionError("W060 independent count score differs")
    if len(differences) != compared + 12:
        raise AssertionError("A score escaped the replay")
    return {"scores_compared": len(differences), "max_absolute_difference": max(differences), "ranks": out}


def positions_for_material(material):
    literal_chart = model.chart(material)
    n = len(set(material.name))
    head = literal_chart[:n]
    tail = literal_chart[n:]
    symbolic = {c: frozenset(range(n)) for c in head}
    symbolic.update({c: frozenset((i + n,)) for i, c in enumerate(tail)})
    witnessed = {c: set() for c in model.IDENTITY}
    leftovers = "".join(c * (times - 1) for c, times in Counter(material.name).items())
    for key_symbol in head:
        rest = [label for label in head if label != key_symbol]
        for position in range(n):
            new_head = rest[:position] + [key_symbol] + rest[position:]
            spelling = "".join(model.ALPHABET[k] for k in new_head) + leftovers
            if Counter(spelling) != Counter(material.name):
                raise AssertionError("Invalid support witness")
            ordered = []
            for ch in spelling + model.ALPHABET:
                if ch not in ordered:
                    ordered.append(ch)
            for i, ch in enumerate(ordered):
                witnessed[model.RANKS[ch]].add(i)
    if witnessed != symbolic:
        raise AssertionError("Explicit spelling positions disagreed with the analytic bound")
    return symbolic, n * n


def support_audit(groups, wires, offers):
    cells = {}
    summaries = {}
    by_material = tuple(positions_for_material(m) for m in model.MATERIALS)
    chart_lookups = tuple(model.inverse_chart(m) for m in model.MATERIALS)
    for law in model.LAWS + model.NAME_CONTROLS:
        cells[law.name] = {}
        by_panel = {}
        for panel in model.PANELS:
            glyphs = tuple(g for pair, grp in enumerate(groups[panel])
                           for g in (grp if pair else grp[2:]))
            material_at = tuple(law.order[pair % 4] for pair, grp in enumerate(groups[panel])
                                for _ in range(len(grp) - (0 if pair else 2)))
            zeros = model.ALPHABET[0] * len(glyphs)
            phase_probes = emit(wires[panel], zeros, law)[2:]
            support = tuple(frozenset(model.ALPHABET[(p - chart_lookups[m][zero]) % 83]
                                      for p in by_material[m][0][g])
                            for g, m, zero in zip(glyphs, material_at, phase_probes))
            cells[law.name][panel] = support
            metrics = {"invariant": sum(len(choices) == 1 for choices in support),
                       "forced_outside_30": sum(not (choices & ORDINARY) for choices in support),
                       "forced_outside_prose": sum(not (choices & PROSE) for choices in support),
                       "actual_outside_30": sum(c not in ORDINARY for c in offers["real"][law.name][panel]),
                       "actual_outside_prose": sum(c not in PROSE for c in offers["real"][law.name][panel])}
            by_panel[panel] = metrics
        summaries[law.name] = {"panels": by_panel, "total": dict(sum(map(Counter, by_panel.values()), Counter()))}

    checked = 0
    variants = [offers["real"], *offers["spelling"]]
    for draws in variants:
        for name, panels in draws.items():
            for panel, text in panels.items():
                slots = cells[name][panel]
                if len(slots) != len(text) or any(c not in support for c, support in zip(text, slots)):
                    raise AssertionError("A decoded rank escaped the exact spelling support")
                checked += len(text)
    return {"legal_head_witnesses": sum(witnesses for _, witnesses in by_material),
            "rank_support_checks": checked, "schedules": summaries,
            "broad_prose_characters": "".join(c for c in model.ALPHABET if c in PROSE)}


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    input_path = model.RESULTS / "literal.json"
    offers_path = model.BULK / "literal_outputs.json"
    receipt = json.loads(input_path.read_bytes())
    if model.pin(offers_path) != receipt["outputs"][0]:
        raise AssertionError("Archived full decode packets changed")
    offers = json.loads(offers_path.read_bytes())
    scores = score_audit(receipt, offers)
    pair_values, wires = model.read_eye()
    support = support_audit(pair_values, wires, offers)
    data = {"utc_start": start, "audit_script": model.pin(model.HERE / "audit.py"),
            "input": model.pin(input_path), "score_audit": scores, "support": support,
            "wall_seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "audit.json", data)
    print(scores)
    print({name: row["total"] for name, row in support["schedules"].items()})
    print(data["utc_end"], data["wall_seconds"])


if __name__ == "__main__":
    main()

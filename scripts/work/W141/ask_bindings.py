"""Use only surviving chart explanations to choose the next synthetic binding."""

import argparse
import hashlib
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache

from anchors import (
    OUTPUT, ROOT, W012, Carriers, Catalogue, Filter, Placement, audit_menu, equal_pairs,
    extend_bindings, options, packet, verse_menu, witness, write_receipt,
)
from binding_screen import Controls
from leg_palettes import TwoPalettes
from price import profiles, read


@dataclass(frozen=True)
class LegState:
    history: tuple
    stream: tuple
    glyphs: tuple
    forwards: dict
    available: frozenset

    def replies(self, binding):
        fixed = self.forwards.get(binding)
        return (fixed,) if fixed is not None else self.available

    def bind(self, item, glyph):
        updated = self.forwards | {item: glyph}
        return LegState(self.history, self.stream, self.glyphs, updated, self.available - {glyph})


def counts_on_query(states, side, item, alphabet_size):
    support = [set() for _ in range(alphabet_size)]
    history_count = 0
    for text, legs in states:
        replies = legs[side].replies(item)
        history_count += len(replies)
        for glyph in replies:
            support[glyph].add(text)
    sizes = [len(texts) for texts in support]
    return max(sizes), sum(sizes), history_count


def selector(states, announced, order, alphabet_size):
    unqueried = tuple(side for side, leg in enumerate(announced) if not leg)
    sides = unqueried or tuple(side for side, leg in enumerate(announced) if len(leg) < 4)
    used = [{item for item, _ in leg} for leg in announced]
    _, priority, side = min(
        (counts_on_query(states, side, item, alphabet_size), rank, side)
        for rank, item in enumerate(order) for side in sides if item not in used[side]
    )
    return side, order[priority]


class OracleAudit:
    def __init__(self, carriers, locations, slots, order, *, fill_budget=False):
        self.carriers = carriers
        self.locations = locations
        self.slots = slots
        self.order = order
        self.fill_budget = fill_budget
        self.labels = frozenset(range(len(slots)))
        self.audit = Counter()
        self.digest = hashlib.sha256()

    def apply(self, states, side, item, value, announced):
        allowed = []
        seen = set()
        for text, pair in states:
            leg = pair[side]
            implied = leg.replies(item)
            signature = (text, leg.history)
            if signature not in seen:
                # Enumerating label completions independently audits the minimax menu.
                literal = {label for label in self.labels if extend_bindings(
                    leg.stream, leg.glyphs, (*announced[side], (item, label))
                ) is not None}
                assert literal == set(implied)
                seen.add(signature)
                self.audit["queried_history_domains"] += 1
            if value in implied:
                changed = leg.bind(item, value)
                allowed.append((text, (changed, pair[1]) if side == 0 else (pair[0], changed)))
        return allowed

    def replay(self, states, announced):
        recorded = set()
        for text, pair in states:
            if text in recorded:
                continue
            a, b = pair
            carriers = self.carriers.pair(self.carriers.small(text, (a.history,)),
                                          self.carriers.small(text, (b.history,)))
            assert carriers is not None
            for leg, carrier, constraints in zip(pair, carriers, announced):
                result = witness(self.locations[text], carrier, leg.glyphs, constraints, self.slots)
                self.digest.update(bytes(result["glyphs"]))
                self.audit["returned_body_witnesses"] += 1
            recorded.add(text)
        return tuple(sorted(recorded))

    def one(self, record):
        choices, secret = profiles(record, self.carriers, self.slots)
        states = []
        for text, pairings in choices.items():
            for pair in pairings:
                legs = tuple(LegState(leg.history, leg.stream, leg.observed, leg.forwards,
                                      self.labels - set(leg.forwards.values())) for leg in pair)
                states.append((text, legs))
        asked = []
        announced = [[], []]
        while states and len(asked) < 8:
            if not self.fill_budget and all(announced) and len({text for text, _ in states}) == 1:
                break
            side, item = selector(states, announced, self.order, len(self.slots))
            label = secret[side][item]
            states = self.apply(states, side, item, label, announced)
            announced[side].append((item, label))
            asked.append((side, item, label))
        assert all(len(leg) <= 4 for leg in announced)
        answer = self.replay(states, announced)
        return {"asked": asked, "answer": answer}

    def both(self, record):
        # All selector comparisons are invariant to a permutation of either glyph alphabet.
        n = len(self.slots)
        shifts = (3, 5)
        rotated = {
            "answers": {"zero": record["answers"]["zero"]},
            "observed": tuple(tuple((g + k) % n for g in leg)
                              for leg, k in zip(record["observed"], shifts)),
            "generating_charts": tuple(tuple((g + k) % n for g in leg)
                                       for leg, k in zip(record["generating_charts"], shifts)),
        }
        a = self.one(record)
        b = self.one(rotated)
        assert a["answer"] == b["answer"]
        assert [(side, item, (label + shifts[side]) % n) for side, item, label in a["asked"]] == b["asked"]
        self.audit["glyph_rename_replays"] += 1
        return a


class ControlPackets:
    def __init__(self, comparison, auditor):
        self.comparison = comparison
        self.auditor = auditor

    @lru_cache(maxsize=None)
    def run(self, texts):
        answers, _ = self.comparison.query(texts)
        if not answers["zero"]:
            return {"asked": [], "answer": ()}
        hosts = self.comparison.carriers.support.pair(*texts)
        original = tuple(self.comparison.filter.catalogue.locations[text][0] for text in texts)
        observed, _ = packet(original, hosts, self.comparison.names)
        candidates = {}
        for text in answers["zero"]:
            variants = options(text)
            candidates[text] = {"histories": tuple(
                tuple(history for history, stream in variants.items() if equal_pairs(stream) == equal_pairs(leg))
                for leg in observed
            )}
        record = {"answers": {"zero": candidates}, "observed": observed,
                  "generating_charts": tuple(tuple(table.values()) for table in self.comparison.names)}
        return self.auditor.both(record)


def analyze(historical, fresh, population, catalogue, carriers, slots, order, *, fill_budget=False):
    lookup = {text: rows[0] for text, rows in catalogue.locations.items()}
    audit = OracleAudit(carriers, lookup, slots, order, fill_budget=fill_budget)
    known = [row for row in historical["cases"] if len(row["answers"]["zero"]) > 1]
    heldout = [row["copy"] for row in fresh["roster"] if row["truth"]]
    copies = {}
    summary = {}
    for name, cases in (("historical", known), ("fresh", heldout)):
        copies[name] = []
        for case in cases:
            result = audit.both(case)
            text = case["sources"][0]["text"]
            assert text in result["answer"]
            withheld = dict(case)
            withheld["answers"] = {"zero": {key: value for key, value in case["answers"]["zero"].items()
                                              if key != text}}
            absent = audit.both(withheld)
            copies[name].append({"source": text, **result, "truth_withheld": absent})
        summary[name] = {"truths": len(cases),
                         "true_singletons": sum(len(row["answer"]) == 1 for row in copies[name]),
                         "missing_truth_false_singletons": sum(
                             len(row["truth_withheld"]["answer"]) == 1 for row in copies[name]
                         ),
                         "queries": Counter(len(row["asked"]) for row in copies[name])}
    checks = TwoPalettes(Filter(catalogue, carriers, slots), {"zero": ((), ())}, slots)
    candidates = ControlPackets(checks, audit)
    controls = Controls(catalogue, carriers)
    control_summary = []
    for report in population["matched_cases"]:
        truth = Placement(**report["source"])
        pairs = controls.match(truth)
        assert len(pairs) == report["pairs"]
        tally = Counter()
        for a, b in pairs:
            result = candidates.run((a.text, b.text))
            tally["empty"] += not result["answer"]
            tally["false_singletons"] += len(result["answer"]) == 1
            tally["multiple"] += len(result["answer"]) > 1
        control_summary.append({"source": report["source"], "pairs": len(pairs), **tally})
    false = (sum(Fraction(row["false_singletons"], row["pairs"]) for row in control_summary)
             / len(control_summary) if control_summary else None)
    summary["exact_matched"] = {"plant_count": len(control_summary),
                                "pairs": sum(row["pairs"] for row in control_summary),
                                "false_singletons": sum(row["false_singletons"] for row in control_summary),
                                "mean_exact": str(false) if false is not None else None}
    return {"summary": summary, "copy_cases": copies, "controls": control_summary, "audit": audit.audit,
            "witness_sha256": audit.digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    history, fresh, cohort = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                              for kind in ("historical", "fresh", "population"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    duplicate, audited = audit_menu(language, ROOT / path)
    assert duplicate == placements and audited == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    order = tuple(tuple(item) for item, _ in fresh["frequency_ranks"])
    order += tuple(item for item in slots if item not in order)
    comparison = Catalogue(placements, duplicate)
    carriers = Carriers(row for row in placements if row.rune <= 25)
    result = analyze(history, fresh, cohort, comparison, carriers, slots, order)
    report = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, **result}
    write_receipt(language, "adaptive", report)
    print(language, report["summary"], report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()

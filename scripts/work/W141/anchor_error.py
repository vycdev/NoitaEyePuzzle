"""Replay exact and single-deletion binding selectors on the frozen packets."""

import argparse
import hashlib
import time
from collections import Counter

from anchors import (
    OUTPUT, W012, Carriers, extend_bindings, verse_menu, witness, write_receipt,
)
from price import profiles, read


RULES = ("exact", "one_deletion", "least_disagreement")


def parse_bindings(data):
    return tuple(tuple((tuple(item), label) for item, label in leg) for leg in data)


def replacements(anchors, names, slots):
    for side, leg in enumerate(anchors):
        used = {item for item, _ in leg}
        for i, (item, _) in enumerate(leg):
            for other in slots:
                if other in used:
                    continue
                revised = leg[:i] + ((item, names[side][other]),) + leg[i + 1:]
                assert len({label for _, label in revised}) == len(revised)
                yield (revised, anchors[1]) if side == 0 else (anchors[0], revised)


def leg_deletions(leg, anchors):
    bad = [i for i, (item, label) in enumerate(anchors) if not leg.permits(item, label)]
    return len(bad), bad


def complete_legs(legs, anchors):
    """Keep the first witness for a text at its minimum binding-deletion cost."""
    best = None
    for a, b in legs:
        conflicts = tuple(leg_deletions(leg, rules) for leg, rules in zip((a, b), anchors))
        total = sum(n for n, _ in conflicts)
        if total > 1:
            continue
        if best is None or total < best[0]:
            keep = tuple(tuple(binding for i, binding in enumerate(rules) if i not in bad)
                         for (_, bad), rules in zip(conflicts, anchors))
            best = total, (a, b), keep
            if total == 0:
                return best
    return best


def direct_cost(legs, anchors):
    """Literal unchanged-or-single-deletion chart validation across carrier pairs."""
    removal = (None, *((side, i) for side, rules in enumerate(anchors) for i in range(len(rules))))
    for drop in removal:
        keep = tuple(tuple(pair for i, pair in enumerate(rules) if (side, i) != drop)
                     for side, rules in enumerate(anchors))
        for a, b in legs:
            if all(extend_bindings(leg.stream, leg.observed, rules) is not None
                   for leg, rules in zip((a, b), keep)):
                return int(drop is not None)
    return None


def selectors(feasible, withdrawn=None):
    best = {text: solution[0] for text, solution in feasible.items() if text != withdrawn}
    minimum = min(best.values(), default=None)
    return {
        "exact": tuple(text for text, cost in best.items() if cost == 0),
        "one_deletion": tuple(best),
        "least_disagreement": tuple(text for text, cost in best.items() if cost == minimum),
    }


def outcomes(answers, truth):
    return Counter(settings=1, retained=truth in answers,
                   true_singletons=len(answers) == 1 and truth in answers,
                   false_singletons=len(answers) == 1 and truth not in answers,
                   ambiguous=len(answers) > 1, empty=not answers)


class Check:
    def __init__(self, carriers, locations, slots):
        self.carriers = carriers
        self.locations = locations
        self.slots = slots
        self.witness_hash = hashlib.sha256()
        self.audit = Counter()

    def replay(self, solution, text, witnessed):
        cost, (a, b), retained = solution
        key = text, (a.history, b.history), retained
        if key in witnessed:
            return
        hosts = self.carriers.pair(self.carriers.small(text, (a.history,)),
                                   self.carriers.small(text, (b.history,)))
        assert hosts is not None
        for leg, host, anchors in zip((a, b), hosts, retained):
            realized = witness(self.locations[text], host, leg.observed, anchors, self.slots)
            self.witness_hash.update(bytes(realized["glyphs"]))
        witnessed.add(key)
        self.audit["re_encrypted_bodies"] += 2
        self.audit["witnesses_with_one_removed"] += cost == 1

    def answers(self, profile, anchors, witnessed):
        keep = {}
        for text, states in profile.items():
            option = complete_legs(states, anchors)
            literal = direct_cost(states, anchors)
            assert (option[0] if option else None) == literal
            self.audit["literal_deletion_oracles"] += 1
            if option:
                keep[text] = option
                self.replay(option, text, witnessed)
        return keep

    def measure(self, packet, genuine):
        profile, names = profiles(packet, self.carriers, self.slots)
        truth = packet["sources"][0]["text"] if genuine else None
        fixed = parse_bindings(packet["bindings"]["fixed_four"])
        swapped = parse_bindings(packet["bindings"]["swapped_one"])
        witnessed = set()
        perfect = self.answers(profile, fixed, witnessed)
        assert set(selectors(perfect)["exact"]) == set(packet["answers"]["fixed_four"])
        submitted = None
        exact_bad = {name: Counter() for name in RULES}
        missing_bad = {name: Counter() for name in RULES}
        for anchors in replacements(fixed, names, self.slots):
            compatible = self.answers(profile, anchors, witnessed)
            result = selectors(compatible)
            for name in RULES:
                exact_bad[name].update(outcomes(result[name], truth))
            if genuine:
                assert truth in result["one_deletion"]
                withheld = selectors(compatible, truth)
                for name in RULES:
                    missing_bad[name].update(outcomes(withheld[name], None))
            if anchors == swapped:
                assert set(result["exact"]) == set(packet["answers"]["swapped_one"])
                submitted = result
        assert submitted is not None
        return {"source": packet["sources"], "perfect": selectors(perfect),
                "perfect_absent": selectors(perfect, truth) if genuine else None,
                "swapped": submitted, "all_errors": exact_bad,
                "all_errors_absent": missing_bad if genuine else None}


def summarize(rows, genuine):
    report = {}
    for name in RULES:
        perfect, swapped, errors, absent, absent_perfect = (Counter() for _ in range(5))
        robust = 0
        for item in rows:
            truth = item["source"][0]["text"] if genuine else None
            perfect.update(outcomes(item["perfect"][name], truth))
            swapped.update(outcomes(item["swapped"][name], truth))
            observed = item["all_errors"][name]
            errors.update(observed)
            robust += observed["settings"] == observed["true_singletons"]
            if genuine:
                absent.update(item["all_errors_absent"][name])
                absent_perfect.update(outcomes(item["perfect_absent"][name], None))
        report[name] = {"perfect": perfect, "primary_swapped": swapped,
                        "every_single_error": errors, "all_errors_genuinely_unique": robust,
                        "perfect_absent": absent_perfect, "every_error_absent": absent}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    history, fresh = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                      for kind in ("historical", "fresh"))
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    carriers = Carriers(row for row in placements if row.rune <= 25)
    checker = Check(carriers, {row.text: row for row in reversed(placements)}, slots)
    groups = {
        "historical": [row for row in history["cases"] if len(row["answers"]["zero"]) > 1],
        "fresh": [row["copy"] for row in fresh["roster"] if row["truth"]
                  and len(row["copy"]["answers"]["zero"]) > 1],
        "unrelated": [row["control"] for row in fresh["roster"] if row["control"]],
    }
    results = {name: [checker.measure(row, name != "unrelated") for row in subset]
               for name, subset in groups.items()}
    summary = {name: summarize(rows, name != "unrelated") for name, rows in results.items()}
    report = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, "results": results, "summary": summary,
              "replay_digest": checker.witness_hash.hexdigest(), "audit": checker.audit}
    write_receipt(language, "errors", report)
    for name, stats in summary.items():
        print(language, name,
              {rule: (row["all_errors_genuinely_unique"], row["every_single_error"])
               for rule, row in stats.items()}, flush=True)
    print(language, report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()

"""Minimum append-only width-eight exposure under optimistic donor availability."""

import json
import time
from itertools import combinations_with_replacement, product

from geometry import gaps, packing
from replay import replay_votes, tally
from screen import EAST, NAMES, PREFIX, RESULTS, write_result


WIDTH = 8


def minimum_for_flank(support, against, donors, capacity, previously_registered):
    def distinct_after_deletions(groups):
        return all(len(set.union(*(g for i, g in enumerate(groups) if i != drop))) >= 2
                   for drop in range(len(groups)))

    floor = max(3, against + 2)
    for k in range(max(0, floor - len(support)), capacity + 1):
        options = []
        for assigned in combinations_with_replacement(donors, k):
            groups = support + [{d} for d in assigned]
            if distinct_after_deletions(groups):
                novel = tuple(sorted(set(assigned) - previously_registered))
                options.append((len(novel), novel, assigned))
        if options:
            return (k, *min(options))
    return None


def category_oracle(support, against, donors, capacity, previously_registered):
    candidates = []
    original = set().union(*support)
    for classes in product((0, 1, 2), repeat=len(donors)):
        added = {p for p, n in zip(donors, classes) if n}
        once = {p for p, n in zip(donors, classes) if n == 1}
        if len(original | added) < 2:
            continue
        if any(len((original | added) - {p}) < 2 for p in once if p not in original):
            continue
        if any(len(set().union(added, *(s for i, s in enumerate(support) if i != drop))) < 2
               for drop in range(len(support))):
            continue
        k = max(sum(classes), max(3, against + 2) - len(support))
        if k > capacity or (k > sum(classes) and 2 not in classes):
            continue
        candidates.append((k, len(added - previously_registered)))
    return min(candidates, default=None)


def check_witness(rows, flanks, cut, sign_before):
    proposed = [{"span": [a, b], "donors": {donor: []}}
                for flank in flanks for a, b, donor in flank["new_legs"]]
    spans = sorted(tuple(c["span"]) for c in rows + proposed)
    assert all(hi <= lo for (_, hi), (lo, _) in zip(spans, spans[1:]))
    groups = rows + proposed
    labels = replay_votes(groups, EAST)
    for deletion in (None, *range(len(groups))):
        score, _ = tally(groups, labels, cut, deletion)
        assert score * sign_before < 0


def main():
    begin = time.perf_counter()
    panels = json.loads((RESULTS / "geometry.json").read_text())["panels"]
    atlas = json.loads((RESULTS / "eye.json").read_text())["components"]
    docs = {}
    checked_witnesses = 0
    for p in NAMES:
        rows = atlas[p]
        original = {d for c in rows for d in c["donors"]}
        available = {s: [d for d in NAMES if d != p and EAST[d] == s] for s in (-1, 1)}
        occupied = [tuple(c["span"]) for c in rows]
        alternatives = []
        for boundary in panels[p]["native"]:
            cut = boundary["cut"]
            options = []
            for before in (-1, 1):
                flanks = []
                for (a, b), sign in zip(((PREFIX, cut), (cut, panels[p]["body_length"])),
                                         (before, -before)):
                    votes = [set(c["donors"]) for c in rows if a <= c["span"][0] and c["span"][1] <= b]
                    support = [v for v in votes if all(EAST[d] == sign for d in v)]
                    against = sum(all(EAST[d] == -sign for d in v) for v in votes)
                    new_slots = packing(gaps(a, b, occupied), WIDTH)
                    result = minimum_for_flank(support, against, available[sign], len(new_slots),
                                               original)
                    checked = category_oracle(support, against, available[sign], len(new_slots),
                                              original)
                    assert (result[:2] if result is not None else None) == checked
                    if result is None:
                        flanks.append(None)
                    else:
                        k, _, novel, assignment = result
                        flanks.append({
                            "new_legs": [[*span, donor]
                                         for span, donor in zip(new_slots[:k], assignment)],
                            "new_donors": novel, "existing_support": [sorted(v) for v in support],
                            "existing_against": against,
                        })
                if all(flanks):
                    check_witness(rows, flanks, cut, before)
                    checked_witnesses += 1
                options.append({"sign_before": before, "flanks": flanks})
            alternatives.append({"cut": cut, "orientations": options})
        feasible = [(
            sum(len(f["new_legs"]) for f in orientation["flanks"]),
            sum(len(f["new_donors"]) for f in orientation["flanks"]),
            row["cut"], orientation["sign_before"],
        ) for row in alternatives for orientation in row["orientations"] if all(orientation["flanks"])]
        docs[p] = {"registered_E": sorted(d for d in original if EAST[d] == 1),
                   "registered_W": sorted(d for d in original if EAST[d] == -1),
                   "best_append_only": min(feasible, default=None), "menu": alternatives}
    print("minimum additions and novel donor counts:",
          [(p, docs[p]["best_append_only"]) for p in NAMES])
    write_result("additional_exposure", {"window_width": WIDTH, "panels": docs,
                                         "checked_witnesses": checked_witnesses}, begin)


if __name__ == "__main__":
    main()

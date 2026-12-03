"""Frozen W114 comparison of two independently named, deterministic tagged windows."""

import argparse
import hashlib
import json
import random
import sys
import time
from collections import Counter, defaultdict
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W099"))
from model import ROOT, W012, WINDOWS, Placement, chart, pattern, tagged, verse_menu
from audit import audit_body, audit_menu, direct_types, induced_bijection
from clean_false_copies import CleanCarriers, carrier_labels, compatible
from known_overlap import OVERLAP
from registration import strict_sources

EXTENDED = (slice(2, 32), slice(2, 30))
SPANS = (*WINDOWS, *EXTENDED)
SETTINGS = {"old": (0, 1), "left": (2, 1), "right": (0, 3), "both": (2, 3)}
NEW_POSITIONS = ((28, 29, 30, 31), (2, 3, 4, 5))
AUDIT_CASES = (1, 7, 13, 19)
CASES = 24
HISTORICAL = ROOT / "results/work/W099"
RESULTS = ROOT / "results/work/W114"


class Catalog:
    def __init__(self, placements):
        self.spots = defaultdict(list)
        self.by_overlap = defaultdict(list)
        self.indexes = tuple(defaultdict(set) for _ in SPANS)
        for row in placements:
            self.spots[row.text].append(row)
        for source in self.spots:
            stream = tagged(source)
            for index, span in zip(self.indexes, SPANS):
                index[pattern(stream[span])].add(source)
        for row in placements:
            self.by_overlap[pattern(tagged(row.text)[OVERLAP])].append(row)

    def views(self, glyphs):
        return tuple(index.get(pattern(window), set())
                     for index, window in zip(self.indexes, glyphs))

    def locations(self, sources):
        return [row for source in sorted(sources) for row in self.spots[source]]


def clean_pair(support, left, right):
    return support.pair(left.text, right.text)


def inventory(alphabet):
    return tuple((letter, tag) for letter in alphabet for tag in range(3))


def full_body(row, host):
    return host[:16] + row.text + host[16:]


def encode(row, host, names):
    body = full_body(row, host)
    glyphs = tuple(names[item] for item in tagged(body))
    audit_body(body, glyphs, names, None)
    assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
    return glyphs


def windows_from(physical, right_shift=0):
    return tuple(physical[i % 2][
        16 + span.start + (i % 2) * right_shift:16 + span.stop + (i % 2) * right_shift
    ] for i, span in enumerate(SPANS))


def verify_packet(observed):
    assert observed[0] == observed[2][:26] and observed[1] == observed[3][4:]
    left_common = observed[0][4:]
    right_common = observed[1][:len(left_common)]
    return pattern(left_common) == pattern(right_common)


def added_binding(source, old, large, side):
    """Use exact old bindings, then prove extension or return its first conflict."""
    stream = direct_types(source)
    forward = induced_bijection(stream[WINDOWS[side]], old)
    assert forward is not None
    reverse = {label: item for item, label in forward.items()}
    conflict = None
    for pos in NEW_POSITIONS[side]:
        item, label = stream[pos], large[pos - EXTENDED[side].start]
        if item in forward and forward[item] != label:
            conflict = {"position": pos, "glyph": label, "type": item, "bound_glyph": forward[item]}
            break
        if label in reverse and reverse[label] != item:
            conflict = {"position": pos, "glyph": label, "type": item, "bound_type": reverse[label]}
            break
        forward[item] = label
        reverse[label] = item
    assert (conflict is None) == (induced_bijection(stream[EXTENDED[side]], large) is not None)
    return forward, conflict


def finish_chart(slots, partial):
    free_slots = [item for item in slots if item not in partial]
    free_labels = sorted(set(range(len(slots))) - set(partial.values()))
    assert len(free_slots) == len(free_labels)
    return partial | dict(zip(free_slots, free_labels))


def receipt_pair(witness, slots):
    sources = tuple(Placement(**row) for row in witness["sources"])
    carriers = witness["carrier_texts"]
    assert compatible(*((host[14:16], host[16:]) for host in carriers))
    names = tuple(dict(zip(slots, labels)) for labels in witness["full_charts_in_inventory_order"])
    observed = windows_from(tuple(encode(*args) for args in zip(sources, carriers, names)))
    assert observed[:2] == tuple(map(tuple, witness["window_glyphs"]))
    return sources, observed


def replay_historical_case(case, catalog, support, slots):
    supplied = case["witness"]
    copied, physical = receipt_pair(supplied["copy"], slots)
    impostors, old_replay = receipt_pair(supplied["replacement"], slots)
    assert physical[:2] == old_replay[:2] and copied[0] == copied[1]
    assert impostors[0].text[OVERLAP] != impostors[1].text[OVERLAP]
    truth = copied[0].text
    assert truth == case["original_true_window_source"]
    assert case["original_has_clean_pair"] and clean_pair(support, *copied)
    views = catalog.views(physical)
    assert truth in views[2] & views[3]
    for side in range(2):
        bindings, conflict = added_binding(truth, physical[side], physical[side + 2], side)
        assert conflict is None and finish_chart(slots, bindings)
    pools = tuple(catalog.locations(view - {truth}) for view in views[:2])
    previous = 0
    survivors = Counter(dict.fromkeys(SETTINGS, 0))
    split = Counter(dict.fromkeys(("neither", "left_only", "right_only", "both"), 0))
    certificates = tuple({} for _ in range(2))
    pair_digest = hashlib.sha256()
    examples = {}
    prior_witness_found = False
    for a in pools[0]:
        for b in pools[1]:
            if a.overlaps(b) or a.text[OVERLAP] == b.text[OVERLAP]:
                continue
            previous += 1
            hosts = clean_pair(support, a, b)
            if hosts is None:
                continue
            rows = a, b
            survivors["old"] += 1
            prior_witness_found |= rows == impostors
            for side, row in enumerate(rows):
                if row.text not in certificates[side]:
                    certificates[side][row.text] = added_binding(
                        row.text, physical[side], physical[side + 2], side,
                    )
            verdicts = tuple(certificates[side][row.text][1] is None
                             for side, row in enumerate(rows))
            assert verdicts == (a.text in views[2], b.text in views[3])
            left, right = verdicts
            survivors["left"] += left
            survivors["right"] += right
            survivors["both"] += left and right
            outcome = {(False, False): "neither", (True, False): "left_only",
                       (False, True): "right_only", (True, True): "both"}[verdicts]
            split[outcome] += 1
            pair_digest.update(f"{a.rune}/{a.offset} {b.rune}/{b.offset} {outcome}\n".encode())
            for side, (row, host, extended) in enumerate(zip(rows, hosts, verdicts)):
                partial, conflict = certificates[side][row.text]
                if not extended:
                    continue
                cipher = encode(row, host.text, finish_chart(slots, partial))
                span = EXTENDED[side]
                assert cipher[16 + span.start:16 + span.stop] == physical[side + 2]
            if outcome not in examples:
                examples[outcome] = {
                    "sources": tuple(map(asdict, rows)),
                    "conflicts": [certificates[side][row.text][1] for side, row in enumerate(rows)],
                    "carriers": [host.text for host in hosts],
                }
    assert prior_witness_found
    assert previous == case["different_core_replacement_pairs"]
    assert survivors["old"] == case["different_core_pairs_with_both_models_clean"]
    return {
        "source": asdict(copied[0]), "prior_singleton": case["singleton_plant"],
        "old_role_pool_sizes": list(map(len, pools)), "old_different_core_pairs": previous,
        "legal_survivors": dict(survivors), "split": dict(split), "pairs_sha256": pair_digest.hexdigest(),
        "explicit_role_bindings": list(map(len, certificates)), "observations": physical,
        "copy_lists": {name: len(views[a] & views[b]) for name, (a, b) in SETTINGS.items()},
        "examples": examples,
    }


def historical_summary(rows):
    totals = {name: sum(row["legal_survivors"][name] for row in rows) for name in SETTINGS}
    return {"placements": len(rows), "survivors": totals,
            "cases_with_survivor": {name: sum(row["legal_survivors"][name] > 0 for row in rows)
                                    for name in SETTINGS},
            "old_pairs_before_legality": sum(row["old_different_core_pairs"] for row in rows),
            "role_bindings": sum(sum(row["explicit_role_bindings"]) for row in rows),
            "passes_pair_elimination": 4 * totals["both"] <= totals["old"]}


def old_draws(placements, historical, primary, registration):
    selected = {(row["source"]["rune"], row["source"]["line"], row["source"]["text"])
                for row in primary["cases"]}
    selected.update((row["rune"], row["line"], row["source"])
                    for row in registration["cases"] if row["cohort"] == "fresh" and row["arm"] == "copy")
    known = [row for row in placements if row.word == 0 and row.rune >= 26]
    direct = [row for row in known if (row.rune, row.line, row.text) in selected]
    assert len(direct) == len(selected) == 48
    strict = strict_sources(known)
    assert all(any(row.text == case["original_true_window_source"] and row.line == case["line"]
                   for row in strict) for case in historical["cases"])
    return known, direct, set(strict)


def separated(row, others):
    return all(row.text != other.text and not row.overlaps(other) for other in others)


def control_pool(catalog, support, truth):
    shared = pattern(tagged(truth.text)[OVERLAP])
    population = catalog.by_overlap[shared]
    available = [row for row in population if row.text != truth.text]
    eligible = [row for row in available if support.for_source(row.text)]
    return eligible, (len(population), len(available), len(eligible))


def legal_controls(rows, support):
    """Yield both orientations in menu order, using pair symmetry for legality."""
    cores = [row.text[OVERLAP] for row in rows]
    for i, a in enumerate(rows):
        for j in range(i + 1, len(rows)):
            b = rows[j]
            if cores[i] != cores[j] and not a.overlaps(b) and clean_pair(support, a, b):
                yield a, b
                yield b, a


def select_truths(catalog, support, known, direct, strict, rng):
    order = list(known)
    rng.shuffle(order)
    included = []
    unpaired = []
    counts = Counter()
    for row in order:
        counts["examined"] += 1
        if row in strict:
            counts["old_strict"] += 1
        elif not separated(row, direct):
            counts["old_selected"] += 1
        elif not separated(row, included):
            counts["roster_overlap"] += 1
        elif not clean_pair(support, row, row):
            counts["no_clean_carrier_pair"] += 1
        else:
            pool, _ = control_pool(catalog, support, row)
            if next(legal_controls(pool, support), None) is None:
                counts["unsupported_control"] += 1
                unpaired.append(row)
            else:
                counts["supported_control"] += 1
                included.append(row)
                if len(included) == CASES:
                    break
    for row in unpaired:
        if len(included) == CASES:
            break
        if separated(row, included):
            included.append(row)
            counts["unsupported_fill"] += 1
    return included, dict(counts)


def draw_control(pool, support, rng):
    # The pool rank counts physical placements, preserving multiplicity of repeated texts.
    size = sum(1 for _ in legal_controls(pool, support))
    if not size:
        return None, 0, None
    rank = rng.randrange(size)
    picked = next(pair for i, pair in enumerate(legal_controls(pool, support)) if i == rank)
    return picked, size, rank


def live_packet(rows, support, alphabet, rng):
    hosts = clean_pair(support, *rows)
    assert hosts is not None
    names = tuple(chart(alphabet, rng) for _ in range(2))
    physical = tuple(encode(row, host.text, mapping) for row, host, mapping in zip(rows, hosts, names))
    return physical, tuple(host.text for host in hosts)


def score(views, truth, support):
    result = {}
    for name, (a, b) in SETTINGS.items():
        match = views[a] & views[b]
        eligible = {text for text in match if support.pair(text, text)}
        result[name] = {"candidates": len(match), "truth": truth in match,
                        "singleton": next(iter(match)) if len(match) == 1 else None,
                        "clean_candidates": len(eligible), "clean_truth": truth in eligible,
                        "clean_singleton": next(iter(eligible)) if len(eligible) == 1 else None}
    return result


def verify_fresh_menu(placements, observed, catalog):
    """Scan four fresh physical menus per language without using canonical signatures."""
    results = {arm: tuple(set() for _ in SPANS) for arm in observed}
    for row in placements:
        stream = direct_types(row.text)
        for arm, glyphs in observed.items():
            for i, (span, window) in enumerate(zip(SPANS, glyphs)):
                if induced_bijection(stream[span], window) is not None:
                    results[arm][i].add(row.text)
    for arm, expected in results.items():
        assert expected == catalog.views(observed[arm])
    return len(placements) * len(SPANS) * len(observed)


def fresh(catalog, support, placements, independent, alphabet, known, direct, strict, seed):
    roster, scan = select_truths(catalog, support, known, direct, strict, random.Random(seed))
    match_rng, chart_rng = random.Random(seed + 1), random.Random(seed + 2)
    output = []
    audit_total = 0
    for case, truth in enumerate(roster, 1):
        candidates, pools = control_pool(catalog, support, truth)
        rival, pair_count, rank = draw_control(candidates, support, match_rng)
        physical, hosts = live_packet((truth, truth), support, alphabet, chart_rng)
        observations = {"copy": windows_from(physical), "displaced": windows_from(physical, 1)}
        alternate = None
        if rival:
            alternative, other_hosts = live_packet(rival, support, alphabet, chart_rng)
            observations["unrelated"] = windows_from(alternative)
            alternate = {"sources": tuple(map(asdict, rival)), "carriers": other_hosts}
        overlap = {arm: verify_packet(glyphs) for arm, glyphs in observations.items()}
        assert overlap["copy"] and (rival is None or overlap["unrelated"])
        if case in AUDIT_CASES:
            audit_total += verify_fresh_menu(independent, observations, catalog)
        output.append({
            "case": case, "truth": asdict(truth), "carriers": hosts, "pool_sizes": pools,
            "eligible_pairs": pair_count, "selected_pair_rank": rank, "alternative": alternate,
            "observations": observations, "old_alleged_overlap_agrees": overlap,
            "grades": {arm: score(catalog.views(glyphs), truth.text, support)
                       for arm, glyphs in observations.items()},
            "brute_checked": case in AUDIT_CASES,
        })
    return {"roster_scan": scan, "cases": output, "independent_physical_bindings": audit_total,
            "source_line_starts": len(known), "dictionary_placements": len(placements),
            "candidate_strings": len(catalog.spots), "carrier_placements": len(support.early)}


def summarize_fresh(rows):
    out = {}
    for arm in ("copy", "unrelated", "displaced"):
        out[arm] = {}
        for name in SETTINGS:
            tested = [row["grades"][arm][name] for row in rows if arm in row["grades"]]
            out[arm][name] = {"tested": len(tested), "nonempty": sum(x["candidates"] > 0 for x in tested),
                              "truths": sum(x["truth"] for x in tested),
                              "singletons": sum(x["singleton"] is not None for x in tested),
                              "truth_singletons": sum(x["truth"] and x["singleton"] is not None for x in tested),
                              "clean_singletons": sum(x["clean_singleton"] is not None for x in tested)}
    return out


def edition(language, inputs, receipts):
    history, primary, registration = (report["editions"][language] for report in receipts)
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, other_alphabet = audit_menu(language, ROOT / path)
    assert placements == independent and set(alphabet) == other_alphabet
    catalog = Catalog(placements)
    support = CleanCarriers(row for row in placements if row.rune <= 25)
    assert len(support.early) == history["carrier_placements"]
    rows = [replay_historical_case(case, catalog, support, inventory(alphabet)) for case in history["cases"]]
    baseline = historical_summary(rows)
    assert baseline["survivors"]["old"] == history["eligible_false_pairs"]
    known, direct, strict = old_draws(placements, history, primary, registration)
    seed = {"EN": 114001, "FI": 114101}[language]
    new = fresh(catalog, support, placements, independent, alphabet, known, direct, strict, seed)
    new["summary"] = summarize_fresh(new["cases"])
    copy, unrelated, displaced = (new["summary"][arm]["both"] for arm in ("copy", "unrelated", "displaced"))
    qualified = (copy["tested"] == unrelated["tested"] == displaced["tested"] == CASES
                 and copy["truths"] >= 18 and copy["truth_singletons"] >= 12
                 and unrelated["singletons"] <= 2 and displaced["singletons"] <= 2
                 and baseline["passes_pair_elimination"])
    support.for_source.cache_clear()
    support.for_joins.cache_clear()
    return {"historical": {"summary": baseline, "cases": rows}, "fresh": new, "qualified": qualified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    receipts = []
    for name in ("clean_false_copies.json", "primary.json", "registration.json"):
        path = (HISTORICAL / name).relative_to(ROOT).as_posix()
        receipts.append(json.loads(W012.read_input(path, inputs)))
    data = edition(args.language, inputs, receipts)
    for report in receipts:
        source_path = W012.CORPORA[args.language]
        assert inputs[source_path] == report["inputs"][source_path]
    data.update(start=began, finish=W012.utc(), seconds=time.perf_counter() - clock, inputs=inputs)
    path = RESULTS / f"extension_{args.language}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(args.language, data["historical"]["summary"], data["fresh"]["summary"],
          data["fresh"]["roster_scan"], data["qualified"], data["seconds"], flush=True)


if __name__ == "__main__":
    main()

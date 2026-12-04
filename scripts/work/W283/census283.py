"""Exhaust the held-out W283 control menus and the missing-anchor geometry."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from itertools import product
from math import fsum
from pathlib import Path

from primary283 import (
    ANCHORS, CONDITION, CPU_CAP, FLANK, OUT, READS, RESULTS, SEEDS, Capped, Donors,
    Menu, Placement, budget, chart, clock, encode, fingerprint, observation, overlaps_roster,
    pattern, read, tagged, used_truths, write,
)
from replay283 import Literal, binding, clean, direct_mask, distinct_homes, whole

GAP = tuple(product(range(2, 12), range(32, 40)))
ALIGNED = tuple((i, i) for i in range(12, 30))
CROSS = tuple(product(range(2, 32), range(12, 40)))
LENGTHS = (1, 2, 4, 8, 16, 18)
SETTINGS = ("zero", "two", "six", "all_zero", "gap", "full_cross",
            *(f"aligned_{i}" for i in LENGTHS))
COHORTS = ("copy", "removed", "strict_overlap", "full_strict", "full_same_core")


def packed(types):
    """Pack every position-pair equality directly, independently of first names."""
    earlier = {}
    offset = answer = 0
    for i, symbol in enumerate(types):
        used = earlier.get(symbol, 0)
        answer |= used << offset
        earlier[symbol] = used | (1 << i)
        offset += i
    return answer


def cross_profile(left, third, left_positions, right_positions):
    """Represent each cross-chart row by its matching columns in the third view."""
    columns = {}
    for n, pos in enumerate(right_positions):
        symbol = third[pos]
        columns[symbol] = columns.get(symbol, 0) | (1 << n)
    width = len(right_positions)
    return sum(columns.get(left[pos], 0) << (n * width) for n, pos in enumerate(left_positions))


def profiles(left, third):
    return (
        direct_mask(left, third),
        cross_profile(left, third, range(2, 12), range(32, 40)),
        direct_mask(left, third, ALIGNED),
        cross_profile(left, third, range(2, 32), range(12, 40)),
    )


def control_settings(candidates, signature, reference):
    found = {key: [] for key in SETTINGS}
    fixed, gap, aligned, full = signature
    for text in candidates:
        expect, want_gap, want_aligned, want_full = reference[text]
        found["zero"].append(text)
        if expect & 3 == fixed & 3:
            found["two"].append(text)
        if expect == fixed:
            found["six"].append(text)
        if expect == 0:
            found["all_zero"].append(text)
        if want_gap == gap:
            found["gap"].append(text)
        if want_full == full:
            found["full_cross"].append(text)
        for n in LENGTHS:
            bits = (1 << n) - 1
            if want_aligned & bits == aligned & bits:
                found[f"aligned_{n}"].append(text)
    return found


def check_joint(literal, first, third, base, retained):
    a, _, _ = literal.windows[first]
    _, _, c = literal.windows[third]
    joined = packed(a + c)
    certified = []
    for text in base:
        left, _, right = literal.windows[text]
        if packed(left + right) == joined:
            certified.append(text)
    assert certified == retained


class Coverage:
    def __init__(self):
        self.rows = {key: Counter() for key in SETTINGS}
        self.masks = [Counter() for _ in range(64)]
        self.actual = Counter()
        self.trials = 0

    def empty(self, signature):
        self.trials += 1
        self.actual[signature] += 1

    def nonempty(self, candidate, signature, expected, truth, arm):
        self.empty(signature[0])
        choices = control_settings(candidate, signature, expected)
        original = len(candidate)
        for name, texts in choices.items():
            row = self.rows[name]
            row["any"] += bool(texts)
            row["singletons"] += len(texts) == 1
            row["returns_truth"] += texts == [truth]
            row["eliminated_baseline"] += original == 1 and not texts
            row["new_singleton"] += original > 1 and len(texts) == 1
            row["any_list_change"] += len(texts) != original
        gaps = [expected[text][0] ^ signature[0] for text in candidate]
        for subset, result in enumerate(self.masks):
            remains = sum(not bits & subset for bits in gaps)
            result["sole"] += remains == 1
            if arm == "copy":
                result["sole_truth"] += remains == 1 and any(
                    text == truth and not (bits & subset) for text, bits in zip(candidate, gaps)
                )
            result["eliminated_baseline"] += original == 1 and remains == 0
            result["new_singleton"] += original > 1 and remains == 1
        assert self.masks[3]["sole"] == self.rows["two"]["singletons"]
        assert self.masks[63]["sole"] == self.rows["six"]["singletons"]
        return choices

    def merge(self, other):
        self.trials += other.trials
        self.actual.update(other.actual)
        for name in SETTINGS:
            self.rows[name].update(other.rows[name])
        for old, new in zip(self.masks, other.masks):
            old.update(new)


class Catalog:
    def __init__(self, menu, literal, prior):
        self.menu, self.literal = menu, literal
        self.donors = Donors(menu, prior)
        self.reference, self.readings, self.keys, self.occurrences = {}, {}, {}, {}
        self.window_index = tuple(defaultdict(set) for _ in READS)
        self.strict_index = defaultdict(list)
        self.flank_index = defaultdict(list)
        self.stats = Counter()
        for text, stream in literal.codes.items():
            views = literal.windows[text]
            keys = tuple(packed(view) for view in views)
            for pool, key in zip(self.window_index, keys):
                pool[key].add(text)
            self.reference[text] = profiles(stream, stream)
            canonical = tagged(text)
            self.readings[text] = tuple(pattern(canonical[span]) for span in READS)
            self.keys[text] = keys
            rows = menu.index.occurrences[text]
            allowed = [row for row in rows if not overlaps_roster(row, prior)]
            self.occurrences[text] = allowed
            if allowed:
                self.strict_index[packed(stream[CONDITION])].append(text)
                self.flank_index[keys[2]].append(text)

    def old_choices(self, truth):
        a = self.window_index[0][self.keys[truth][0]]
        b = self.window_index[1][self.keys[truth][1]]
        indexed_a = self.menu.index.indexes[0][self.readings[truth][0]]
        indexed_b = self.menu.index.indexes[1][self.readings[truth][1]]
        assert a == indexed_a and b == indexed_b and a <= b
        return a & b

    def old_third(self, old, third):
        indexed = self.menu.index.indexes[2][self.readings[third][2]]
        packed_set = self.window_index[2][self.keys[third][2]]
        assert indexed == packed_set
        literal = {text for text in old if binding(
            self.literal.windows[text][2], self.literal.windows[third][2],
        ) is not None}
        assert literal == old & indexed
        self.stats["nonempty_role_bucket_audits"] += 1
        return sorted(literal)

    def mixed_legal(self, truth, donor):
        a = self.literal.homes[truth]
        c = self.literal.homes[donor]
        if any(distinct_homes(homes) for homes in product(a, a, c)):
            self.stats["independent_three_home_proofs"] += 1
            return True
        self.stats["independent_exhaustive_mixed_home_scans"] += 1
        early = sorted(self.literal.early)
        a = [host for host in early if clean(whole(truth, host))]
        for host in early:
            if clean(whole(donor, host)) and any(
                    distinct_homes((first, second, host)) for first, second in product(a, a)):
                return True
        return False

    def eligible(self, truth):
        typed = self.literal.codes[truth.text]
        strict, matched_same = {}, {}
        for text in self.strict_index[packed(typed[CONDITION])]:
            if text[CONDITION] == truth.text[CONDITION]:
                continue
            location = next((p for p in self.occurrences[text] if p.rune != truth.rune), None)
            if location is not None:
                strict[text] = location
        earlier = {p.text: p for p in self.donors.matching(truth)}
        assert strict == earlier
        for text in self.flank_index[self.keys[truth.text][2]]:
            if text[CONDITION] != truth.text[CONDITION] or text[32:40] == truth.text[32:40]:
                continue
            location = next((p for p in self.occurrences[text] if p.rune != truth.rune), None)
            if location is not None:
                matched_same[text] = location
        return strict, matched_same

    def possible(self, old):
        partitions = defaultdict(list)
        for text in old:
            partitions[self.keys[text][2]].append(text)
        return dict(partitions)


class Witnesses:
    def __init__(self, catalog, rng, file):
        self.catalog, self.rng, self.file = catalog, rng, file
        self.digest = hashlib.sha256()
        self.examples, self.counts = {}, Counter()

    def verify(self, truth, third, carriers, choices, expected, signature, arms):
        menu, literal = self.catalog.menu, self.catalog.literal
        texts = (truth.text, truth.text, third.text)
        names = tuple(chart(menu.alphabet, self.rng) for _ in READS)
        generating = encode(texts, carriers, names)
        views = observation(generating)
        from_labels = tuple(literal.audit(texts, generating, views, pairs)
                            for pairs in (ANCHORS, GAP, ALIGNED, CROSS))
        assert from_labels == signature
        original_models = {text for values in choices.values() if len(values) == 1 for text in values}
        if "copy" in arms:
            original_models.add(truth.text)
        if "removed" in arms and any(len(v) == 1 for v in expected.values()):
            original_models.update(text for values in expected.values() if len(values) == 1 for text in values)
        fitted = {}
        for text in sorted(original_models):
            models = literal.render(text, views)
            actual = tuple(literal.audit((text,) * 3, models, views, pairs)
                           for pairs in (ANCHORS, GAP, ALIGNED, CROSS))
            assert actual == self.catalog.reference[text]
            fitted[text] = models
        record = {"truth": vars(truth), "third": vars(third), "arms": arms,
                  "options": choices, "removed_options": expected, "profiles": signature,
                  "generating": generating, "fitted": fitted}
        data = (json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
        self.file.write(data)
        self.digest.update(data)
        self.counts["records"] += 1
        self.counts["generating_bodies"] += 3
        self.counts["fitted_bodies"] += 3 * len(fitted)
        for arm in arms:
            view = expected if arm == "removed" else choices
            if len(view["zero"]) == 1:
                self.counts[f"{arm}_baseline"] += 1
                for setting in ("six", "gap", "full_cross"):
                    outcome = "retained" if view[setting] else "eliminated"
                    if arm != "copy":
                        self.examples.setdefault(f"{arm}_{setting}_{outcome}", record)
            elif any(len(row) == 1 for row in view.values()):
                self.counts[f"{arm}_new_sole_case"] += 1


def truth_case(truth, catalog, witnesses):
    coverage = {arm: Coverage() for arm in COHORTS}
    effects = []
    menu, literal, refs = catalog.menu, catalog.literal, catalog.reference
    old = catalog.old_choices(truth.text)
    candidates = catalog.old_third(old, truth.text)
    assert truth.text in candidates
    remainder = [text for text in candidates if text != truth.text
                 and any(row.rune != truth.rune for row in menu.index.occurrences[text])]
    signature = refs[truth.text]
    keep = coverage["copy"].nonempty(candidates, signature, refs, truth.text, "copy")
    drop = coverage["removed"].nonempty(remainder, signature, refs, truth.text, "removed")
    check_joint(literal, truth.text, truth.text, candidates, keep["full_cross"])
    check_joint(literal, truth.text, truth.text, remainder, drop["full_cross"])
    assert all(truth.text in keep[key] for key in SETTINGS if key != "all_zero")
    carriers = menu.hosts.assign((truth.text,) * 3)
    witnesses.verify(truth, truth, carriers, keep, drop, signature, ("copy", "removed"))
    if len(remainder) == 1:
        effects.append(disagreement(truth, truth, remainder[0], ("removed",), refs, signature))
    partitions = catalog.possible(old)
    bucket = {}
    strict, matched_same = catalog.eligible(truth)
    for donor in (*strict.values(), *matched_same.values()):
        certified = menu.hosts.assign((truth.text, truth.text, donor.text))
        assert bool(certified) == catalog.mixed_legal(truth.text, donor.text)
        if certified is None:
            continue
        class_key = catalog.keys[donor.text][2]
        if donor.text in strict:
            arms = ["strict_overlap"]
            if class_key == catalog.keys[truth.text][2]:
                arms.append("full_strict")
        else:
            arms = ["full_same_core"]
        left, third = literal.codes[truth.text], literal.codes[donor.text]
        if class_key not in partitions:
            fixed = direct_mask(left, third)
            for arm in arms:
                coverage[arm].empty(fixed)
            continue
        if class_key not in bucket:
            bucket[class_key] = catalog.old_third(old, donor.text)
        choices = bucket[class_key]
        assert choices == sorted(partitions[class_key])
        assert binding(left[CONDITION], third[CONDITION]) is not None
        signature = profiles(left, third)
        if donor.text in strict:
            assert signature[2] != (1 << len(ALIGNED)) - 1
        for arm in arms:
            selected = coverage[arm].nonempty(choices, signature, refs, truth.text, arm)
        check_joint(literal, truth.text, donor.text, choices, selected["full_cross"])
        if donor.text in strict:
            assert not selected["aligned_18"] and not selected["full_cross"]
        if any(len(row) == 1 for row in selected.values()):
            witnesses.verify(truth, donor, certified, selected, {}, signature, tuple(arms))
        if len(choices) == 1:
            effects.append(disagreement(truth, donor, choices[0], tuple(arms), refs, signature))
    return coverage, effects


def disagreement(truth, donor, returned, arms, refs, signature):
    fixed, gap, aligned, cross = (a ^ b for a, b in zip(refs[returned], signature))
    return {"rune": truth.rune, "offset": truth.offset, "donor_rune": donor.rune,
            "donor_offset": donor.offset, "arms": arms, "fixed_disagreements": fixed,
            "gap_disagreements": gap, "aligned_disagreements": aligned, "cross_disagreements": cross,
            "returns_first_pair": returned == truth.text}


def summarize(whole, per_start):
    report = {}
    for arm, totals in whole.items():
        counted = per_start[arm]
        report[arm] = {
            "trials": totals.trials, "supported_starts": len(counted),
            "fixed_actual_signatures": totals.actual, "settings": totals.rows,
            "fixed_subsets": totals.masks,
            "mean_per_supported_start_singletons": ({
                name: fsum(calls[i] / total for total, calls in counted) / len(counted)
                for i, name in enumerate(SETTINGS)
            } if counted else None),
        }
    return report


def run(language):
    start, t0 = clock(), time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    literal = Literal(language, menu)
    primary = read(RESULTS / f"primary_{language}.json")
    new_texts = {row["truth"] for row in primary["cases"].values()}
    # Map the exact drawn text back to its actual physical start using the sealed answer receipt.
    manifest_path = OUT / f"answers_{language}.json"
    assert fingerprint(manifest_path) == primary["answers_digest"]
    drawn = tuple(row["truth"] for row in read(manifest_path)["answers"].values())
    reserved = tuple(Placement(**row) for row in drawn)
    assert new_texts <= {row.text for row in reserved}
    catalog = Catalog(menu, literal, prior)
    rng = random.Random(SEEDS[language] + 5)
    cohort = [row for row in menu.long if row.rune >= 26 and row.word == 0 and row.text in menu.legal
              and not overlaps_roster(row, (*prior, *reserved))]
    setup = time.process_time() - t0
    metrics = {arm: Coverage() for arm in COHORTS}
    per_start = defaultdict(list)
    effects, capped = [], []
    longest = 0.0
    evidence = OUT / f"census_witnesses_{language}.jsonl"
    with evidence.open("wb") as file:
        witnesses = Witnesses(catalog, rng, file)
        for n, truth in enumerate(cohort, 1):
            cpu = time.process_time()
            try:
                with budget(CPU_CAP):
                    totals, cases = truth_case(truth, catalog, witnesses)
            except Capped:
                capped.append((truth.rune, truth.offset))
                continue
            longest = max(longest, time.process_time() - cpu)
            effects.extend(cases)
            for arm, tally in totals.items():
                metrics[arm].merge(tally)
                if tally.trials:
                    per_start[arm].append((tally.trials, [tally.rows[key]["singletons"] for key in SETTINGS]))
            if n % 1000 == 0:
                print(language, n, "/", len(cohort), "truth starts", flush=True)
    assert witnesses.digest.hexdigest() == fingerprint(evidence)["sha256"]
    dest = OUT / f"baseline_disagreements_{language}.json"
    write(dest, effects)
    report = {
        "language": language, "start": start, "end": clock(), "inputs": inputs,
        "candidates": len(cohort), "capped": capped, "setup_cpu_seconds": setup,
        "total_cpu_seconds": time.process_time() - t0, "max_completed_start_cpu_seconds": longest,
        "seed": SEEDS[language] + 5,
        "protocol": fingerprint(OUT / "protocol_followups_1_2.md"),
        "census_code": fingerprint(Path(__file__)),
        "cohorts": summarize(metrics, per_start), "source_checks": catalog.stats,
        "witness_counts": witnesses.counts, "witness_stream": fingerprint(evidence),
        "disagreement_stream": fingerprint(dest), "example_keys": sorted(witnesses.examples),
    }
    write(RESULTS / f"census_{language}.json", report)
    write(OUT / f"census_examples_{language}.json", witnesses.examples)
    print(language, len(cohort), "eligible starts,", len(capped), "capped,", report["total_cpu_seconds"],
          "process CPU seconds", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)

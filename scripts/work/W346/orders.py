"""Endpoint-fixed histogram controls and exact trigram-preserving mobility."""

from collections import Counter, defaultdict
from itertools import product
from math import prod
from random import Random
from statistics import median
from time import monotonic

from controls import (PANELS, EulerSampler, ProtectionReplay, bigrams, free_intervals,
                      load_atlas, load_corpus, no_doubles, protected_positions, trail_support)
from mask_geometry import enumerate_trails
from plants import paired_packet
from run import EYE_DRAWS, OUT, PLANT_SEED, POWER_CASES, POWER_DRAWS, hash_packet, packet_scores, rank, store

CAP = 10_000
SEED = 3462026120900


def triples(word):
    return Counter(zip(word, word[1:], word[2:]))


def pairs_to_word(states):
    assert all(v == w for (_, v), (w, _) in zip(states, states[1:]))
    return (*states[0], *(right for _, right in states[1:]))


class OrderReference:
    def __init__(self, bodies, atlas, atlas_replay, law):
        self.bodies = bodies
        self.law = law
        masks = protected_positions(bodies, atlas)
        self.fixed = ProtectionReplay(bodies, atlas_replay)
        self.spans = []
        self.full_checks = []
        for panel, (body, mask) in enumerate(zip(bodies, masks)):
            intervals = free_intervals(len(body), mask)
            assert intervals == [(lo, hi) for lo, hi, _ in self.fixed.subpaths[panel]]
            self.spans.append([self.interval(body, lo, hi) for lo, hi in intervals])
            self.full_checks.append((Counter(body), bigrams(body), triples(body)))

    def interval(self, body, lo, hi):
        original = body[lo:hi]
        sampler = None
        support = None
        if self.law == "trigram":
            states = tuple(zip(original, original[1:]))
            support = trail_support(states) if states else 1
            if support > 1:
                sampler = EulerSampler(states)
        return {"start": lo, "end": hi, "original": original, "counts": Counter(original),
                "trigrams": triples(original), "support": support, "sampler": sampler}

    def draw(self, rng):
        result = []
        max_proposals = 0
        for body, spans in zip(self.bodies, self.spans):
            row = list(body)
            for info in spans:
                if self.law == "histogram" and len(info["original"]) >= 4:
                    candidate, proposals = histogram_shuffle(info["original"], rng)
                    max_proposals = max(max_proposals, proposals)
                elif info["sampler"] is not None:
                    candidate = pairs_to_word(info["sampler"].draw(rng, verify=False))
                else:
                    candidate = info["original"]
                row[info["start"]:info["end"]] = candidate
            result.append(tuple(row))
        return tuple(result), max_proposals

    def verify(self, packet):
        assert len(packet) == len(self.bodies)
        checked = 0
        for row, original, fixed, spans, (hist, pairs, order_three) in zip(
                packet, self.bodies, self.fixed.fixed, self.spans, self.full_checks):
            assert len(row) == len(original) and no_doubles(row) and Counter(row) == hist
            assert all(row[i] == label for i, label in fixed.items())
            checked += len(fixed)
            if self.law == "trigram":
                assert bigrams(row) == pairs and triples(row) == order_three
            for span in spans:
                segment = row[span["start"]:span["end"]]
                assert Counter(segment) == span["counts"]
                if self.law == "trigram":
                    expected = span["original"]
                    assert segment[:2] == expected[:2] and segment[-2:] == expected[-2:]
                    assert triples(segment) == span["trigrams"]
        return checked


def histogram_shuffle(word, rng):
    pool = list(word[1:-1])
    for proposals in range(1, CAP + 1):
        rng.shuffle(pool)
        candidate = (word[0], *pool, word[-1])
        if no_doubles(candidate):
            return candidate, proposals
    raise RuntimeError("endpoint-fixed histogram proposal cap")


def finite_trigram_trails():
    count = group_count = variable_groups = 0
    for length in range(1, 10):
        groups = defaultdict(list)
        for word in product(range(3), repeat=length):
            if no_doubles(word):
                groups[(word[:2], word[-2:], tuple(sorted(triples(word).items())))].append(word)
        for group in groups.values():
            states = tuple(zip(group[0], group[0][1:]))
            if states:
                assert trail_support(states) == len(group)
                reconstructed = [pairs_to_word(trail) for trail in enumerate_trails(states)]
                assert sorted(group) == sorted(reconstructed)
            else:
                assert len(group) == 1
            variable_groups += len(group) > 1
        group_count += len(groups)
        count += sum(map(len, groups.values()))
    return {"tapes": count, "groups": group_count, "variable_groups": variable_groups}


def histogram_power(bodies):
    then = monotonic()
    rng = Random(PLANT_SEED)
    rows = []
    max_proposals = 0
    for i in range(POWER_CASES):
        positive, negative, _ = paired_packet(bodies, rng)
        record = {}
        for group, (kind, packet) in enumerate((('copy', positive), ('no_copy', negative))):
            reference = OrderReference(packet, {}, {}, "histogram")
            stream = Random(SEED + 10 + 2 * i + group)
            observed = sum(packet_scores(packet))
            scores = []
            for ordinal in range(POWER_DRAWS):
                mutated, proposals = reference.draw(stream)
                max_proposals = max(proposals, max_proposals)
                reference.verify(mutated)
                scores.append(sum(packet_scores(mutated, replay=ordinal < 2)))
            record[kind] = {"observed": observed, "rank": rank(observed, scores), "scores": scores}
        rows.append(record)
        if (i + 1) % 6 == 0:
            print(f"Follow-up E power {i + 1}/{POWER_CASES}", flush=True)
    return {"seconds": monotonic() - then, "copy_calls": sum(r["copy"]["rank"]["lower_tail"] <= .05 for r in rows),
            "no_copy_calls": sum(r["no_copy"]["rank"]["lower_tail"] <= .05 for r in rows),
            "maximum_draw_proposals": max_proposals, "rows": rows}


def scan_eye(reference, seed):
    then = monotonic()
    observed = packet_scores(reference.bodies)
    panel_support = [[{k: row[k] for k in ("start", "end", "support")} for row in spans] for spans in reference.spans]
    total_support = (prod(row["support"] for spans in panel_support for row in spans)
                     if reference.law == "trigram" else None)
    result = {"observed": observed, "inventory": panel_support, "total_support": total_support}
    if total_support == 1:
        result.update(status="immobile", seconds=monotonic() - then)
        return result

    rng = Random(seed)
    draws = []
    identities = 0
    hamming = []
    unique = set()
    moved = [set() for _ in reference.bodies]
    max_proposals = 0
    fixed_checks = 0
    for _ in range(EYE_DRAWS):
        trial, proposals = reference.draw(rng)
        max_proposals = max(max_proposals, proposals)
        fixed_checks += reference.verify(trial)
        counts = []
        for panel, (old, new) in enumerate(zip(reference.bodies, trial)):
            changed = {i for i, (a, b) in enumerate(zip(old, new)) if a != b}
            moved[panel].update(changed)
            counts.append(len(changed))
        hamming.append(counts)
        identities += trial == reference.bodies
        unique.add(hash_packet(trial))
        draws.append(packet_scores(trial))
    total_scores = list(map(sum, draws))
    panel_ranks = [rank(score, [row[p] for row in draws]) for p, score in enumerate(observed)]
    result.update(seconds=monotonic() - then, draw_scores=draws, identities=identities,
                  unique=len(unique), hamming_median=median(map(sum, hamming)), hamming_max=max(map(sum, hamming)),
                  fixed_cell_checks=fixed_checks, ever_moved=list(map(sorted, moved)), max_proposals=max_proposals,
                  panels=PANELS, panel_ranks=panel_ranks,
                  below_panel_median=sum(x < r["median"] for x, r in zip(observed, panel_ranks)))
    result.update(status="varying" if len(set(total_scores)) > 1 else "constant_score",
                  pooled_rank=rank(sum(observed), total_scores) if len(set(total_scores)) > 1 else None)
    return result


def main():
    then = monotonic()
    finite = finite_trigram_trails()
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    results = {"pair_state_exact_replay": finite, "histogram_power": histogram_power(bodies), "eye": {}}
    for i, law in enumerate(("histogram", "trigram")):
        for j, mask in enumerate(("opening", "atlas")):
            reference = OrderReference(bodies, atlas if j else {}, independently_parsed if j else {}, law)
            eye = scan_eye(reference, SEED + 2 * i + j)
            results["eye"][f"{law}_{mask}"] = eye
            print(law, mask, eye["status"], eye.get("pooled_rank"), flush=True)
    results["seconds"] = monotonic() - then
    store(OUT / "orders.json", results, compact=True)


if __name__ == "__main__":
    main()

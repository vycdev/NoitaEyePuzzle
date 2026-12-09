"""Reconstruct omitted sites and independently verify the bounded menu with bitsets."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json
import random
import time

from exposure_replay import compact_source, verify_balanced
from replay import BULK, MARKS, RESULTS, SPECIAL, directed_counts, load, replay_sources, sha


SEED = "20261209:W445:omission"


def bitset_candidates(training):
    order = list(dict.fromkeys(label for tape in training for label in tape))
    triples = list(combinations(order, 3))
    margins = list(map(Counter, training))
    total = (1 << len(triples)) - 1
    support = [defaultdict(int) for _ in training]
    signature = []
    members = defaultdict(int)
    for index, role in enumerate(triples):
        occurrence = 1 << index
        by_body = tuple(sum(counts[label] for label in role) for counts in margins)
        signature.append(by_body)
        for label in role:
            members[label] |= occurrence
        for body, n in enumerate(by_body):
            support[body][n] |= occurrence

    for role, counts in zip(triples, signature):
        equal_some = [total, 0, 0, 0, 0]
        near = total
        for table, count in zip(support, counts):
            exact = table[count]
            near &= exact | table[count - 1] | table[count + 1]
            for degree in range(4, 0, -1):
                equal_some[degree] |= exact & equal_some[degree - 1]
        disjoint = total ^ (members[role[0]] | members[role[1]] | members[role[2]])
        pool = equal_some[4] & near & disjoint
        # Enumerating legal role partners also gives the menu cardinality.
        while pool:
            low = pool & -pool
            yield role, triples[low.bit_length() - 1]
            pool ^= low


@lru_cache(maxsize=600)
def bitset_fit(training):
    rank = {label: i for i, label in enumerate(dict.fromkeys(label for tape in training for label in tape))}
    directed = Counter()
    for tape in training:
        directed.update(directed_counts(tape, 0))

    best = None
    fit = ((), ())
    menu = 0
    score = 0
    for role, second in bitset_candidates(training):
        union = role + second
        skew = sum(directed[a, b] - directed[b, a] for a in role for b in union)
        criterion = -skew, tuple(rank[label] for label in union)
        if best is None or criterion < best:
            best = criterion
            fit = role, second
            score = skew
        menu += 1
    return fit, score, menu


def prior_sources():
    main = load(BULK / "main_truth.json")["editions"]
    prior = load(BULK / "exposure_truth.json")
    previous = prior["wide"]["editions"]
    reserved = {}
    for edition in main:
        spans = []
        for packet in main[edition] + previous[edition]:
            for coordinate, body in zip(packet["roots"], packet["bodies"]):
                rune, start, _ = coordinate
                spans.append([rune, start, start + body["used_words"]])
        for thin, wide in zip(prior["nominal"]["editions"][edition], previous[edition]):
            assert thin["roots"] == wide["roots"]
            assert all(a["used_words"] <= b["used_words"] for a, b in zip(thin["bodies"], wide["bodies"]))
        reserved[edition] = spans
    return reserved


def replacement_plan(audit, truth, edition, packet, arm):
    chart = truth["naming"]
    background = [chart[ch] for ch in sorted(chart) if ch not in SPECIAL]
    records = []
    for index, body in enumerate(audit):
        candidates = body["arms"][arm]["partner"]
        if not candidates:
            continue
        rng = random.Random(f"{SEED}:omission:{edition}:{packet}:{index}")
        which = rng.randrange(len(candidates))
        role = rng.randrange(2)
        replacement = rng.choice(background)
        plan = truth["bodies"][index]
        swapped = arm == "order" and plan["flips"][which]
        position = candidates[which][role ^ swapped]
        token = chart[plan["marks"][which][2 + role]]
        records.append([index, position, which, role, replacement, token])
    possible_training = [record[0] for record in records if record[0] < 6]
    random.Random(f"{SEED}:order_damage:{edition}:{packet}").shuffle(possible_training)
    return {record[0]: record for record in records}, possible_training


def verify_changes(tapes, clean, profile, damage, plan, shuffled):
    holdout = sorted(body for body in plan if body >= 6)
    if profile == "clean":
        selected = []
    elif profile == "train_one":
        selected = shuffled[:1]
    elif profile == "train_two":
        selected = shuffled[:2]
    elif profile == "test_all":
        selected = holdout
    elif profile == "both":
        selected = shuffled[:2] + holdout
    else:
        raise AssertionError(profile)
    assert [plan[body][:-1] for body in selected] == damage
    for body_index, (body, original) in enumerate(zip(tapes, clean)):
        if body_index not in selected:
            assert body == original
            continue
        _, position, _, _, replacement, expected = plan[body_index]
        assert original[position] == expected
        assert body[position] == replacement
        assert body[:position] == original[:position] and body[position + 1:] == original[position + 1:]
    return [sum(body < 6 for body in selected), sum(body >= 6 for body in selected)]


def tiny_bounded():
    from omission_fit import bounded

    rng = random.Random("20261209:W445:omission:tiny")
    for case in range(128):
        alphabet = 7 + case % 5
        if case % 2:
            trial = [tuple(rng.sample(range(alphabet), alphabet)) for _ in range(6)]
            for index in range(case % 6):
                trial[index] += (rng.randrange(alphabet),)
        else:
            trial = [tuple(rng.randrange(alphabet) for _ in range(8 + case % 10)) for _ in range(6)]
        assert bounded(trial) == bitset_fit(tuple(trial))
        if case < 32:
            labels = list(dict.fromkeys(label for tape in trial for label in tape))
            triples = list(combinations(labels, 3))
            counts = list(map(Counter, trial))
            valid = 0
            for role1 in triples:
                for role2 in triples:
                    if not set(role1).isdisjoint(role2):
                        continue
                    differences = [abs(sum(histogram[label] for label in role1) -
                                       sum(histogram[label] for label in role2)) for histogram in counts]
                    valid += max(differences) <= 1 and differences.count(0) >= 4
            assert bitset_fit(tuple(trial))[2] == valid
    return 128


def main():
    start = time.monotonic()
    tpath = BULK / "omission_tapes.json"
    score_path = BULK / "omission_balanced.json"
    seal = (BULK / "omission_balanced.sha256").read_text().strip()
    assert sha(score_path) == seal
    scored = load(score_path)
    assert sha(tpath) == scored["input_sha256"]
    tapes = load(tpath)
    truth = load(BULK / "omission_truth.json")
    clean = {base: tapes[ticket] for ticket, (base, profile) in truth["lookup"].items() if profile == "clean"}
    sources = replay_sources(clean, truth["base"], extra=prior_sources())
    rows = {}
    for ticket, (base, profile) in truth["lookup"].items():
        edition, packet_index, arm = truth["base"]["lookup"][base]
        truth_packet = truth["base"]["editions"][edition][packet_index]
        chart = truth_packet["naming"]
        roles = ([chart[tag] for tag in MARKS[:3]], [chart[tag] for tag in MARKS[3:]])
        expected, train_order = replacement_plan(sources[edition][packet_index], truth_packet,
                                                 edition, packet_index, arm)
        damage = verify_changes(tapes[ticket], clean[base], profile, truth["damage"][ticket],
                                expected, train_order)
        original = scored["records"][ticket]
        exact = verify_balanced(tapes[ticket], original["exact"], roles, profile)
        bounded = verify_balanced(tapes[ticket], original["bounded"], roles, profile,
                                  choose=lambda training: bitset_fit(tuple(map(tuple, training))))
        rows[ticket] = {
            "edition": edition, "packet": packet_index, "arm": arm, "profile": profile,
            "damage": damage, "exact": exact, "bounded": bounded,
        }
    tiny = tiny_bounded()
    with (RESULTS / "omission_replay.json").open("x", encoding="utf-8") as file:
        json.dump({"seal": seal, "tiny": tiny, "sources": compact_source(sources), "rows": rows}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(rows)} twin traces and {tiny} tiny fits in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()

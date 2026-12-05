"""Inventory discovery against distractors with exact per-body frequency matches."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
from time import perf_counter

from audit import actual_score, alternate_ranks, seeded, word_slices
from power import BULK, decide, hash_file, protocol_hash, read, save
from power_audit import checksums, tally_side


OUT = BULK.parents[1] / "results/work/W409"
HEADER = "### Follow-up 10 — Give every mark a frequency-identical distractor"
STAGE = "twins"
ARMS = ("edge", "leaky", "interior", "shuffled")
TAGS = tuple(f"{side}{i}" for side in "PS" for i in range(8))


def placement(tape, ends, labels, draw, leaky):
    roles = [[], []]
    inside = []
    special = {labels[tag] for tag in TAGS}
    for lo, hi in zip([0] + ends[:-1], ends):
        if hi - lo >= 3:
            if tape[lo] not in special:
                roles[0].append(lo)
            if tape[hi - 1] not in special:
                roles[1].append(hi - 1)
            inside.extend(i for i in range(lo + 1, hi - 1) if tape[i] not in special)
    census = Counter(tape)
    aliases = [tag for tag in TAGS for _ in range(census[labels[tag]])]
    draw.shuffle(aliases)
    leak_count = (len(aliases) + 2) // 5 if leaky else 0
    edits = []
    for tag in aliases[:leak_count]:
        locations = roles[tag.startswith("S")]
        edits.append((locations.pop(draw.randrange(len(locations))), tag))
    edits.extend(zip(draw.sample(inside, len(aliases) - leak_count), aliases[leak_count:]))
    return sorted(edits)


def permute_body(tape, ends, draw):
    words = word_slices([tape, ends])
    for word in words:
        draw.shuffle(word)
    return [[value for word in words for value in word], ends]


def build():
    frozen = protocol_hash(HEADER)
    previous, seen = read("power_answers"), read("power_views")
    old = {tuple(keys): name for name, keys in previous["lookup"].items()}
    entries, packets = [], {}
    for edition, packet in product(("EN", "FI"), range(16)):
        prior = previous["editions"][edition]["packets"][packet]["naming"]
        names = [*prior, *(f"D{tag}" for tag in TAGS)]
        labels = seeded(STAGE, "naming", edition, packet).sample(range(83), len(names))
        mapping = dict(zip(names, labels))
        redirect = {value: mapping[tag] for tag, value in prior.items()}
        known = {"labels": mapping, "edits": {}}
        packets[f"{edition}-{packet}"] = known
        results = {}
        for arm in ARMS[:-1]:
            source_arm = "interior" if arm == "interior" else "edge"
            bodies = seen[old[edition, packet, 50, source_arm]][:12]
            output, sites = [], []
            for i, (tape, ends) in enumerate(bodies):
                edits = placement(tape, ends, prior, seeded(STAGE, "placement", edition, packet, i, arm), arm == "leaky")
                fresh = [redirect[label] for label in tape]
                for where, tag in edits:
                    fresh[where] = mapping[f"D{tag}"]
                output.append([fresh, ends])
                sites.append([(where, tag, tape[where]) for where, tag in edits])
            results[arm] = output
            known["edits"][arm] = sites
        results["shuffled"] = [permute_body(tape, ends, seeded(STAGE, "shuffle", edition, packet, i))
                               for i, (tape, ends) in enumerate(results["edge"])]
        entries.extend(((edition, packet, arm), results[arm]) for arm in ARMS)
    seeded(STAGE, "tickets").shuffle(entries)
    views, names = {}, {}
    for i, (conditions, tape) in enumerate(entries):
        ticket = f"t{i:03d}"
        views[ticket] = tape
        names[ticket] = conditions
    save(f"{STAGE}_views", views)
    save(f"{STAGE}_answers", {"lookup": names, "packets": packets, "protocol_sha256": frozen})
    print(f"wrote {len(views)} frequency-matched tickets")


def score():
    before = perf_counter()
    views = read(f"{STAGE}_views")
    rows = {ticket: decide(tape, 6, 6) for ticket, tape in views.items()}
    digest = save(f"{STAGE}_scores", rows)
    save(f"{STAGE}_seal", {"views_sha256": hash_file(BULK / f"{STAGE}_views.json"), "scores_sha256": digest,
                           "score_sha256": hash_file(Path(__file__).with_name("score.py")),
                           f"{STAGE}_sha256": hash_file(Path(__file__)), "tickets": len(rows),
                           "seconds": perf_counter() - before})
    print(f"sealed {len(rows)} predicted rankings and calls")


def alternate_sites(tape, offsets, prior, draw, leaked):
    inverse = {label: tag for tag, label in prior.items()}
    word_coords = word_slices([list(range(len(tape))), offsets])
    eligible = [word for word in word_coords if len(word) > 2]
    mark = [inverse[value] for value in tape if inverse[value] in TAGS]
    marks_ordered = [value for tag in TAGS for value in mark if value == tag]
    draw.shuffle(marks_ordered)
    cutoff = (len(mark) * 20 + 50) // 100 if leaked else 0
    recorded = []
    for tag in marks_ordered[:cutoff]:
        side = 0 if tag[0] == "P" else -1
        allowed = [word[side] for word in eligible if inverse[tape[word[side]]] not in TAGS
                   and all(prior_site != word[side] for prior_site, _, _ in recorded)]
        where = allowed[draw.randrange(len(allowed))]
        recorded.append([where, tag, tape[where]])
    internal = [i for word in eligible for i in word[1:-1] if inverse[tape[i]] not in TAGS]
    for where, tag in zip(draw.sample(internal, len(mark) - cutoff), marks_ordered[cutoff:]):
        recorded.append([where, tag, tape[where]])
    return sorted(recorded), cutoff


def audit():
    start = perf_counter()
    seal = checksums(STAGE, Path(__file__).name)
    views, scores = read(f"{STAGE}_views"), read(f"{STAGE}_scores")
    answers = read(f"{STAGE}_answers")
    protocol = protocol_hash(HEADER)
    assert protocol == answers["protocol_sha256"]
    power, previous = read("power_answers"), read("power_views")
    orig = {tuple(keys): ticket for ticket, keys in power["lookup"].items()}
    lookup = {tuple(keys): ticket for ticket, keys in answers["lookup"].items()}
    order = list(product(("EN", "FI"), range(16), ARMS))
    seeded(STAGE, "tickets").shuffle(order)
    assert list(lookup) == order
    rows = []
    for edition, packet, arm in lookup:
        truth = answers["packets"][f"{edition}-{packet}"]
        prior = power["editions"][edition]["packets"][packet]["naming"]
        names = truth["labels"]
        expected = list(prior) + [f"D{tag}" for tag in TAGS]
        assert list(names) == expected and list(names.values()) == seeded(STAGE, "naming", edition, packet).sample(range(83), len(expected))
        translate = {value: prior[name] for name, value in names.items() if name in prior}
        swap = {names[a]: names[b] for tag in TAGS for a, b in ((tag, f"D{tag}"), (f"D{tag}", tag))}
        ticket = lookup[edition, packet, arm]
        old = previous[orig[edition, packet, 50, "interior" if arm == "interior" else "edge"]][:12]
        leaked = inserted = 0
        present = set()
        for i, ((prior_tape, ends), (tape, cuts)) in enumerate(zip(old, views[ticket])):
            assert cuts == ends and len(prior_tape) == len(tape)
            if arm == "shuffled":
                original_words = word_slices(views[lookup[edition, packet, "edge"]][i])
                expected_words = []
                draw = seeded(STAGE, "shuffle", edition, packet, i)
                for word in original_words:
                    positions = list(range(len(word)))
                    draw.shuffle(positions)
                    expected_words.append([word[index] for index in positions])
                assert word_slices([tape, cuts]) == expected_words
            else:
                edits, cutoff = alternate_sites(prior_tape, ends, prior, seeded(STAGE, "placement", edition, packet, i, arm), arm == "leaky")
                assert edits == truth["edits"][arm][i]
                written = {where: (tag, old_label) for where, tag, old_label in edits}
                recovered = []
                for where, value in enumerate(tape):
                    if where in written:
                        mark_tag, original = written[where]
                        assert value == names[f"D{mark_tag}"]
                        recovered.append(original)
                    else:
                        recovered.append(translate[value])
                assert recovered == prior_tape
                leaked += cutoff
                inserted += len(edits)
            hist = Counter(tape)
            assert hist == Counter(swap.get(label, label) for label in tape)
            for tag in TAGS:
                assert hist[names[tag]] == hist[names[f"D{tag}"]]
                if hist[names[tag]]:
                    present.add(tag)
        true = [{names[tag] for tag in TAGS if tag[0] == side} for side in "PS"]
        distractors = {names[f"D{tag}"] for tag in TAGS}
        frames = views[ticket]
        earlier = [word for body in frames[:6] for word in word_slices(body)]
        unseen = [word for body in frames[6:] for word in word_slices(body)]
        check = [actual_score(unseen, alternate_ranks(earlier, first), first) for first in (True, False)]
        assert scores[ticket] == check
        rows.append({"edition": edition, "packet": packet, "arm": arm, "active_twin_pairs": len(present),
                     "leaked": leaked, "inserted": inserted, "sides": [tally_side(side, gold) for side, gold in zip(check, true)],
                     "distractors_ranked": [len(distractors.intersection(side["rank"])) for side in check]})
    summary = []
    for edition, arm in product(("EN", "FI"), ARMS):
        group = [row for row in rows if (row["edition"], row["arm"]) == (edition, arm)]
        assert len(group) == 16
        record = {"edition": edition, "arm": arm,
                  "prefix_suffix_joint": [sum(row["sides"][i]["call"] for row in group) for i in range(2)]
                                        + [sum(all(side["call"] for side in row["sides"]) for row in group)],
                  "truth_supported_joint": sum(all(side["call"] and side["true_hits"] for side in row["sides"]) for row in group),
                  "distractors_ranked": [sum(row["distractors_ranked"][i] for row in group) for i in range(2)],
                  "active_twin_pairs": sum(row["active_twin_pairs"] for row in group),
                  "leaked": sum(row["leaked"] for row in group), "inserted": sum(row["inserted"] for row in group)}
        summary.append(record)
        print(record)
    result = {"protocol_sha256": protocol, "seal": seal, "answers_sha256": hash_file(BULK / f"{STAGE}_answers.json"),
              "audited_tickets": len(rows), "audited_bodies": 12 * len(rows), "summary": summary, "rows": rows,
              "audit_seconds": perf_counter() - start}
    (OUT / "twins.json").write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "score", "audit"))
    {"build": build, "score": score, "audit": audit}[parser.parse_args().stage]()

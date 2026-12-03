"""Reproduce the primary enrollment and packet generation by a second route."""

import argparse
import hashlib
import random
from collections import Counter, defaultdict
from itertools import accumulate

from common import CASES, GEN, RESULTS, TRAIN, answer_path, digest, input_path, native, oracle_path, read, utc, w150, write
from verify import source_index


def random_at(edition, case, role):
    digest_bytes = hashlib.sha256(f"W184|primary|{edition}|{case}|{role}".encode("utf-8")).hexdigest()
    return random.Random(int(digest_bytes, 16))


def source_draws(edition, early, indexed):
    cuts = {}
    formula = defaultdict(list)
    ordinary = defaultdict(list)
    runes = defaultdict(list)
    for rune, (stream, lines, ends) in indexed.items():
        for line, (anchor, offset, first) in lines.items():
            pieces = stream[anchor:anchor + 20]
            if len(first) < 12 or len(pieces) < 20 or any(a == b for a, b in zip(pieces, pieces[1:])):
                continue
            stop = offset + sum(map(len, pieces))
            label = len(cuts)
            cuts[label] = ([rune, offset, stop, line, ends[anchor + 19]], list(pieces), first)
            runes[rune].append(label)
            head = first[:12]
            if len(early.get(head, ())) >= 2:
                formula[head].append(label)
            elif head not in early:
                ordinary[len(first)].append(label)
    active = set(cuts)
    usage = Counter()

    def remove(label):
        rune, first, last, *_ = cuts[label][0]
        assert label in active
        nearby = [i for i in runes[rune]
                  if cuts[i][0][1] < last and first < cuts[i][0][2]]
        active.difference_update(nearby)

    selected = []
    for case in range(CASES):
        generator = random_at(edition, case, "source")
        targets = []
        heads = set()
        for _ in range(2):
            eligible = {}
            for h in sorted(formula.keys() - heads):
                settings = []
                for label in formula[h]:
                    if label not in active:
                        continue
                    coord, _, line = cuts[label]
                    options = []
                    for other in ordinary[len(line)]:
                        if other not in active or cuts[other][2][:12] in heads:
                            continue
                        a, b, c, *_ = cuts[other][0]
                        if a != coord[0] or c <= coord[1] or coord[2] <= b:
                            options.append(other)
                    if options:
                        settings.append((label, options))
                if settings:
                    eligible[h] = settings
            previous = min(usage[h] for h in eligible)
            head = generator.choice([h for h in eligible if usage[h] == previous])
            label, options = generator.choice(eligible[head])
            location = cuts[label][0][0]
            local = [i for i in options if cuts[i][0][0] == location]
            mate = generator.choice(local or options)
            heads.update((head, cuts[mate][2][:12]))
            usage[head] += 1
            targets.extend((label, mate))
            remove(label)
            remove(mate)
        training = []
        for _ in range(TRAIN):
            label = generator.choice(sorted(active))
            training.append(label)
            remove(label)
        selected.append([cuts[i] for i in training + targets])
    return selected, len(cuts), dict(usage)


def chart(random):
    labels = list(range(83))
    random.shuffle(labels)
    return labels


def pools(edition, gen):
    layout = chart(gen)
    alphabet = w150.ALPHABET[edition]
    original = w150.capacity(edition)
    end = list(accumulate(original, initial=0))
    planned = {letter: layout[left:right] for letter, left, right in zip(alphabet, end, end[1:])}
    for remaining in layout[end[-1]:]:
        accepts = [letter for letter, count in zip(alphabet, original) if len(planned[letter]) <= count]
        planned[gen.choice(accepts)].append(remaining)
    return planned


def omission(gen, blocks, aliases):
    plain = "".join(blocks)
    sizes = [len(piece) for piece in blocks]
    gen.shuffle(sizes)
    edges = list(accumulate(sizes, initial=0))
    fragments = [plain[left:right] for left, right in zip(edges, edges[1:])]
    steps = [gen.randrange(len(piece)) for piece in fragments]
    labels = []
    previous = -1
    for piece, pick in zip(fragments, steps):
        allowed = [label for label in aliases[piece[pick]] if label != previous]
        previous = allowed[gen.randrange(len(allowed))]
        labels.append(previous)
    return fragments, steps, labels


def margins(gen, glyphs):
    def other(blocked):
        return [label for label in range(83) if label != blocked][gen.randrange(82)]

    left = other(glyphs[0])
    right = other(glyphs[-1])
    outer_left, outer_right = other(left), other(right)
    return [outer_left, left] + glyphs + [right, outer_right]


def run(edition):
    began = native.cpu()
    units, early, indexed = source_index(edition)
    planned, candidates, usage = source_draws(edition, early, indexed)
    receipt = read(GEN / f"primary_{edition}_enrollment.json")
    assert receipt["later_eligible"] == candidates and receipt["enrolled_formula_uses"] == usage
    assert receipt["selected"] == [[label[0] for label in packet] for packet in planned]
    data = read(input_path(edition))
    draws = read(answer_path(edition))
    truth = read(oracle_path(edition))
    counts = Counter()
    end = 0
    for case, sources in enumerate(planned):
        unit_key = dict(zip(units, chart(random_at(edition, case, "unit-chart"))))
        homophones = pools(edition, random_at(edition, case, "omission-chart"))
        hints = random_at(edition, case, "shifts")
        crops = [hints.randrange(-1, 2) + 1 for _ in sources]
        routing = random_at(edition, case, "routing")
        order = ["variable", "stochastic"]
        routing.shuffle(order)
        for arm in order:
            path = data["packets"][end]
            secret = draws[end]
            oracle = truth[end]
            end += 1
            expected_id = f"{routing.getrandbits(80):020x}"
            assert path["id"] == secret["id"] == oracle["id"] == expected_id
            assert secret["case"] == case and secret["arm"] == arm
            assert secret["key"] == (unit_key if arm == "variable" else homophones)
            for i, ((location, blocks, _), crop, row, answer, start) in enumerate(
                    zip(sources, crops, path["windows"], secret["windows"], oracle["starts"])):
                if arm == "variable":
                    pieces, offsets, glyphs = blocks, None, [unit_key[piece] for piece in blocks]
                else:
                    pieces, offsets, glyphs = omission(random_at(edition, case, f"omission-{i}"),
                                                       blocks, homophones)
                field = margins(random_at(edition, case, f"margin-{arm}-{i}"), glyphs)
                expected = dict(view=field[crop:crop + 22])
                if i < TRAIN:
                    expected["source"] = "".join(blocks)
                assert row == expected
                assert answer["blocks"] == pieces and answer["offsets"] == offsets
                assert answer["glyphs"] == glyphs and answer["field"] == field
                assert answer["location"] == location and answer["crop"] == crop and start == 2 - crop
                counts["views"] += 1
                counts["physical_glyphs"] += len(field)
    assert end == 2 * CASES
    write(RESULTS / f"seed_replay_{edition}.json", dict(
        time=utc(), edition=edition, planned_spans=8 * CASES, eligible=candidates, replay=dict(counts),
        primary_input_sha=digest(input_path(edition)), cpu=native.cpu() - began,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=w150.ALPHABET)
    run(parser.parse_args().edition)

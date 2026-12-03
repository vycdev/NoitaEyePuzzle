"""Enumerate anchored subsequence alignments with shared cyclic chart constraints."""

import argparse
import time
from collections import Counter
from dataclasses import dataclass

from common import GENERATED, LABELS, RESERVES, WIDTHS, classify, digest, dump, load, utc

MUTE = None


class Capped(Exception):
    pass


class Budget:
    def __init__(self, maximum, stop=float("inf")):
        self.deadline = min(time.process_time() + maximum, stop)
        self.nodes = 0

    def visit(self):
        self.nodes += 1
        if self.nodes % 512 == 0:
            self.check()

    def check(self):
        if time.process_time() >= self.deadline:
            raise Capped


@dataclass
class Alignment:
    roles: dict
    next_label: dict
    dropped: tuple
    context: dict


def legal_edge(successors, predecessors, left, right, width):
    if left in successors and successors[left] != right:
        return False
    if right in predecessors and predecessors[right] != left:
        return False
    cursor = right
    length = 1
    while cursor != left:
        if cursor not in successors:
            return True
        cursor = successors[cursor]
        length += 1
        if length > width:
            return False
    return length == width


def context_masks(text, contexts):
    return [sum(1 << index for index, context in enumerate(contexts)
                if (context.endswith(char) if not position
                    else context == text[position - 1:position + 1]))
            for position, char in enumerate(text[:-1])]


def enumerate_window(crib, widths, reserve, contexts, budget):
    text = crib["text"]
    cipher = crib["glyphs"]
    if not text or len(cipher) < len(text):
        return []
    roles = {}
    counts = Counter()
    previous = {}
    successors = {}
    predecessors = {}
    drops = []
    output = []
    masks = context_masks(text, contexts)
    capacities = {**widths, MUTE: reserve}

    def assign(label, role):
        if label in roles:
            return 0 if roles[label] == role else -1
        if counts[role] == capacities[role]:
            return -1
        roles[label] = role
        counts[role] += 1
        return 1

    def undo(label, role, added):
        if added:
            del roles[label]
            counts[role] -= 1

    def search(clear_index, cipher_index):
        budget.visit()
        remaining_clear = len(text) - clear_index
        extra = len(cipher) - cipher_index - remaining_clear
        if not 0 <= extra < remaining_clear:
            return
        glyph = cipher[cipher_index]
        char = text[clear_index]
        added = assign(glyph, char)
        if added < 0:
            return
        before = previous.get(char)
        added_edge = before is not None and before not in successors
        if before is not None and not legal_edge(successors, predecessors, before, glyph, widths[char]):
            undo(glyph, char, added)
            return
        if added_edge:
            successors[before] = glyph
            predecessors[glyph] = before
        previous[char] = glyph

        if remaining_clear == 1:
            context = {}
            for position, gap in drops:
                tag = cipher[position]
                context[tag] = context.get(tag, (1 << len(contexts)) - 1) & masks[gap]
            output.append(Alignment(roles.copy(), successors.copy(), tuple(i for i, _ in drops), context))
        else:
            if extra < remaining_clear - 1:
                search(clear_index + 1, cipher_index + 1)
            if extra:
                skipped = cipher[cipher_index + 1]
                skip_added = assign(skipped, MUTE)
                if skip_added >= 0:
                    drops.append((cipher_index + 1, clear_index))
                    search(clear_index + 1, cipher_index + 2)
                    drops.pop()
                    undo(skipped, MUTE, skip_added)

        if before is None:
            del previous[char]
        else:
            previous[char] = before
        if added_edge:
            del successors[before]
            del predecessors[glyph]
        undo(glyph, char, added)

    search(0, 0)
    return output


def merge_chart(roles, successors, alignment, limits):
    for label, role in alignment.roles.items():
        if label in roles and roles[label] != role:
            return None
    joined_roles = roles | alignment.roles
    if any(count > limits[role] for role, count in Counter(joined_roles.values()).items()):
        return None
    joined_next = successors.copy()
    joined_previous = {right: left for left, right in successors.items()}
    for left, right in alignment.next_label.items():
        if not legal_edge(joined_next, joined_previous, left, right, limits[joined_roles[left]]):
            return None
        joined_next[left] = right
        joined_previous[right] = left
    return joined_roles, joined_next


def match_context(options):
    tag_by_site = {}

    def augment(tag, seen):
        remaining = options[tag]
        while remaining:
            bit = remaining & -remaining
            remaining ^= bit
            if bit in seen:
                continue
            seen.add(bit)
            if bit not in tag_by_site or augment(tag_by_site[bit], seen):
                tag_by_site[bit] = tag
                return True
        return False

    return all(augment(tag, set()) for tag in sorted(options, key=lambda tag: bin(options[tag]).count("1")))


def solve(cribs, contexts, budget, widths=WIDTHS, labels=LABELS, reserve=RESERVES, observe=None):
    limits = {**widths, MUTE: reserve}
    all_labels = set(labels)
    assert sum(limits.values()) == len(all_labels) and len(contexts) == reserve
    local = [enumerate_window(crib, widths, reserve, contexts, budget) for crib in cribs]
    order = sorted(range(len(local)), key=lambda index: (len(local[index]), index))
    unused = all_labels - {glyph for crib in cribs for glyph in crib["glyphs"]}
    intersection = all_labels.copy()
    union = set()
    solutions = contextual = 0
    insertion_witness = context_witness = None
    path = [None] * len(cribs)

    def visit(depth, roles, successors, options):
        nonlocal solutions, contextual, insertion_witness, context_witness
        budget.visit()
        if depth == len(order):
            solutions += 1
            if observe is not None:
                observe(path, roles, successors)
            muted = {glyph for glyph, role in roles.items() if role is MUTE}
            required = reserve - len(muted)
            if required == len(unused):
                intersection.intersection_update(muted | unused)
            else:
                intersection.intersection_update(muted)
            union.update(muted)
            if required:
                union.update(unused)
            if insertion_witness is None:
                insertion_witness = path.copy()
            if options is not None and match_context(options):
                contextual += 1
                if context_witness is None:
                    context_witness = path.copy()
            return
        index = order[depth]
        for alignment in local[index]:
            budget.visit()
            chart = merge_chart(roles, successors, alignment, limits)
            if chart is None:
                continue
            next_options = None
            if options is not None:
                proposed = options.copy()
                for label, bits in alignment.context.items():
                    proposed[label] = proposed.get(label, bits) & bits
                if all(proposed.values()):
                    next_options = proposed
            path[index] = list(alignment.dropped)
            visit(depth + 1, *chart, next_options)

    visit(0, {}, {}, {})
    return {
        "status": "complete",
        "forced": sorted(intersection) if solutions else [],
        "possible": sorted(union),
        "solutions": solutions,
        "context_solutions": contextual,
        "witness": insertion_witness,
        "context_witness": context_witness,
        "local_counts": list(map(len, local)),
        "nodes": budget.nodes,
    }


def train(prefix, packet_cap, total_cap):
    start = utc()
    input_path = GENERATED / f"{prefix}_training.json"
    data = load(input_path)
    started = time.process_time()
    stop = started + total_cap
    fits = {}
    cache = {}
    for packet in data["packets"]:
        cribs = packet["cribs"]
        signature = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if signature not in cache:
            budget = Budget(packet_cap, stop)
            began = time.process_time()
            try:
                budget.check()
                fit = solve(cribs, data["contexts"], budget)
                budget.check()
            except Capped:
                fit = {"status": "cap", "nodes": budget.nodes}
            fit["cpu_seconds"] = time.process_time() - began
            cache[signature] = fit
        fits[packet["id"]] = cache[signature]
    dump(GENERATED / f"{prefix}_fits.json", {
        "start": start, "end": utc(), "training": digest(input_path), "packet_cap": packet_cap,
        "total_cap": total_cap, "cpu_seconds": time.process_time() - started,
        "unique_inputs": len(cache), "fits": fits,
    })


def seal(prefix):
    start = utc()
    started = time.process_time()
    fit_path = GENERATED / f"{prefix}_fits.json"
    holdout_path = GENERATED / f"{prefix}_holdout.json"
    fits = load(fit_path)["fits"]
    holdouts = load(holdout_path)["packets"]
    decisions = {packet["id"]: classify(fits[packet["id"]], packet["bodies"]) for packet in holdouts}
    dump(GENERATED / f"{prefix}_sealed.json", {
        "start": start, "end": utc(), "fits": digest(fit_path), "holdout": digest(holdout_path),
        "decisions": decisions, "cpu_seconds": time.process_time() - started,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("train", "seal"))
    parser.add_argument("--prefix", default="primary")
    parser.add_argument("--packet-cap", type=float, default=8)
    parser.add_argument("--total-cap", type=float, default=400)
    args = parser.parse_args()
    if args.stage == "train":
        train(args.prefix, args.packet_cap, args.total_cap)
    else:
        seal(args.prefix)


if __name__ == "__main__":
    main()

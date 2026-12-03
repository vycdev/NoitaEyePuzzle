"""Independent exact replay using local occurrence tags and ordered chart slots."""

import argparse
import itertools
import random
import time
from collections import Counter, defaultdict

from common import GENERATED, LABELS, RESERVES, WIDTHS, digest, dump, load, utc
from infer import Budget, Capped, solve


def cycle_tags(text, widths):
    counts = Counter()
    tags = []
    for char in text:
        tags.append((char, counts[char] % widths[char]))
        counts[char] += 1
    return tags


def literal_context(cipher, text, dropped, menu):
    options = {}
    ordinary_seen = 0
    deletion_set = set(dropped)
    for position, glyph in enumerate(cipher):
        if position not in deletion_set:
            ordinary_seen += 1
            continue
        if ordinary_seen == 1:
            allowed = {pair for pair in menu if pair[1] == text[0]}
        else:
            allowed = {text[ordinary_seen - 2:ordinary_seen]} & set(menu)
        options[glyph] = options.get(glyph, set(menu)) & allowed
    return options


def distinct_contexts(options):
    shortlists = sorted(options.values(), key=len)
    if any(not choices for choices in shortlists):
        return False

    def assign(index, chosen):
        if index == len(shortlists):
            return True
        return any(assign(index + 1, chosen | {choice}) for choice in shortlists[index] - chosen)

    return assign(0, set())


def reverse_paths(crib, widths, reserve, menu, budget):
    cipher = crib["glyphs"]
    text = crib["text"]
    agenda = [(-1, -1, {}, {}, frozenset(), ())]
    tags = cycle_tags(text, widths)
    solutions = []
    while agenda:
        budget.visit()
        ci, ti, by_glyph, by_tag, reserved, dropped = agenda.pop()
        excess_left = (len(cipher) + ci) - (len(text) + ti)
        if not 0 <= excess_left < len(text) + ti + 1:
            continue
        label, tag = cipher[ci], tags[ti]
        if label in reserved or by_glyph.get(label, tag) != tag or by_tag.get(tag, label) != label:
            continue
        kept_glyphs = by_glyph | {label: tag}
        kept_tags = by_tag | {tag: label}
        if ti == -len(text):
            drops = tuple(sorted(dropped))
            literal = tuple(glyph for index, glyph in enumerate(cipher) if index not in drops)
            assert len(literal) == len(text)
            assert all(kept_glyphs[glyph] == clear_tag for glyph, clear_tag in zip(literal, tags))
            solutions.append((kept_glyphs, reserved, drops, literal_context(cipher, text, drops, menu)))
            continue
        if excess_left < len(text) + ti:
            agenda.append((ci - 1, ti - 1, kept_glyphs, kept_tags, reserved, dropped))
        if excess_left:
            discarded = cipher[ci - 1]
            new_reserved = reserved | {discarded}
            if discarded not in kept_glyphs and len(new_reserved) <= reserve:
                agenda.append((ci - 2, ti - 1, kept_glyphs, kept_tags, new_reserved,
                               dropped + (len(cipher) + ci - 1,)))
    return solutions


def fit_slots(char, clusters, capacity):
    glyphs = sorted({glyph for cluster in clusters for glyph in cluster})
    for slots in itertools.permutations(range(capacity), len(glyphs)):
        ring = dict(zip(glyphs, slots))
        if all(len({(ring[glyph] - phase) % capacity for glyph, phase in cluster.items()}) <= 1
               for cluster in clusters):
            return True
    return False


def join_literal(cribs, paths, widths, labels, reserve, contexts, budget, observe=None):
    unused = set(labels) - {glyph for crib in cribs for glyph in crib["glyphs"]}
    intersection = set(labels)
    union = set()
    solutions = contextual = 0
    first = first_context = None
    order = sorted(range(len(paths)), key=lambda index: (len(paths[index]), index))
    drops = [None] * len(paths)

    def visit(depth, ordinary, muted, history, options):
        nonlocal solutions, contextual, first, first_context
        budget.visit()
        if depth == len(order):
            solutions += 1
            if observe is not None:
                observe(drops, ordinary, muted, history)
            missing = reserve - len(muted)
            if missing == len(unused):
                intersection.intersection_update(muted | unused)
            else:
                intersection.intersection_update(muted)
            union.update(muted | unused if missing else muted)
            if first is None:
                first = drops.copy()
            if distinct_contexts(options):
                contextual += 1
                if first_context is None:
                    first_context = drops.copy()
            return
        index = order[depth]
        for chosen, local_mutes, removed, context in paths[index]:
            budget.visit()
            proposed = muted | local_mutes
            if len(proposed) > reserve or proposed.intersection(chosen) or proposed.intersection(ordinary):
                continue
            if any(ordinary.get(glyph, char) != char for glyph, (char, _) in chosen.items()):
                continue
            clusters = defaultdict(dict)
            for glyph, (char, phase) in chosen.items():
                clusters[char][glyph] = phase
            new_history = history.copy()
            for char, slots in clusters.items():
                new_history[char] = history.get(char, []) + [slots]
            if any(not fit_slots(char, new_history[char], widths[char]) for char in clusters):
                continue
            new_options = options.copy()
            for glyph, allowed in context.items():
                new_options[glyph] = new_options.get(glyph, allowed) & allowed
            drops[index] = list(removed)
            visit(depth + 1, ordinary | {glyph: char for glyph, (char, _) in chosen.items()},
                  proposed, new_history, new_options)

    visit(0, {}, frozenset(), {}, {})
    return {"forced": sorted(intersection) if solutions else [], "possible": sorted(union),
            "solutions": solutions, "context_solutions": contextual,
            "witness": first, "context_witness": first_context,
            "local_counts": list(map(len, paths))}


def replay_fit(cribs, contexts, budget, widths=WIDTHS, labels=LABELS, reserve=RESERVES, observe=None):
    paths = [reverse_paths(crib, widths, reserve, contexts, budget) for crib in cribs]
    return join_literal(cribs, paths, widths, labels, reserve, contexts, budget, observe)


def witness_replay(cribs, dropped_by_crib, menu, contextual, widths=WIDTHS, reserve=RESERVES):
    other_roles = {}
    clusters = defaultdict(list)
    contexts = {}
    muted = set()
    for crib, dropped in zip(cribs, dropped_by_crib):
        cipher = crib["glyphs"]
        text = crib["text"]
        assert dropped == sorted(set(dropped))
        assert not dropped or (0 < dropped[0] <= dropped[-1] < len(cipher) - 1)
        assert all(right - left > 1 for left, right in zip(dropped, dropped[1:]))
        kept = [glyph for index, glyph in enumerate(cipher) if index not in dropped]
        assert len(kept) == len(text)
        muted.update(cipher[index] for index in dropped)
        local = defaultdict(dict)
        for label, (letter, phase) in zip(kept, cycle_tags(text, widths)):
            assert other_roles.setdefault(label, letter) == letter
            assert local[letter].setdefault(label, phase) == phase
        for char, mapping in local.items():
            clusters[char].append(mapping)
        for label, options in literal_context(cipher, text, dropped, menu).items():
            contexts[label] = contexts.get(label, options) & options
    assert len(muted) <= reserve and muted.isdisjoint(other_roles)
    assert all(fit_slots(char, groups, widths[char]) for char, groups in clusters.items())
    if contextual:
        assert distinct_contexts(contexts)


def chart_oracle(cribs, contexts, widths, labels, reserve):
    all_paths = set()
    contextual_paths = set()
    sets = set()
    for chart in itertools.permutations(labels):
        offset = 0
        reverse = {}
        for char, width in widths.items():
            for slot, glyph in enumerate(chart[offset:offset + width]):
                reverse[glyph] = (char, slot)
            offset += width
        omitted = frozenset(chart[offset:])
        solution = []
        allowed = {}
        for crib in cribs:
            text, cipher = crib["text"], crib["glyphs"]
            removed = tuple(i for i, glyph in enumerate(cipher) if glyph in omitted)
            if removed and (removed[0] == 0 or removed[-1] == len(cipher) - 1
                            or any(right == left + 1 for left, right in zip(removed, removed[1:]))):
                break
            kept = [reverse[glyph] for glyph in cipher if glyph not in omitted]
            if "".join(char for char, _ in kept) != text:
                break
            phase_matches = [
                all(slot == (local + phase) % widths[char]
                    for (decoded, slot), (_, local) in zip(kept, cycle_tags(text, widths)) if decoded == char)
                for char in widths for phase in range(widths[char])
            ]
            if any(not any(phase_matches[sum(widths[c] for c in list(widths)[:i]):
                                         sum(widths[c] for c in list(widths)[:i + 1])])
                   for i in range(len(widths))):
                break
            solution.append(removed)
            for glyph, pairs in literal_context(cipher, text, removed, contexts).items():
                allowed[glyph] = allowed.get(glyph, pairs) & pairs
        else:
            signature = tuple(solution)
            all_paths.add(signature)
            sets.add(omitted)
            if any(all(assign[glyph] in pairs for glyph, pairs in allowed.items())
                   for order in itertools.permutations(contexts)
                   for assign in [dict(zip(sorted(omitted), order))]):
                contextual_paths.add(signature)
    return {
        "solutions": len(all_paths), "context_solutions": len(contextual_paths),
        "forced": sorted(set.intersection(*(set(choices) for choices in sets))) if sets else [],
        "possible": sorted(set().union(*sets)),
    }


def tiny_checks():
    rng = random.Random(168008)
    total = retained = 0
    for widths in ({"A": 1, "B": 2}, {"A": 3, "B": 2}):
        reserve = 2
        labels = tuple(range(sum(widths.values()) + reserve))
        for test in range(72):
            contexts = rng.sample(["AA", "AB", "BA", "BB"], reserve)
            rings = {}
            chart = list(labels)
            rng.shuffle(chart)
            offset = 0
            for char, width in widths.items():
                rings[char] = chart[offset:offset + width]
                offset += width
            crib_set = []
            for _ in range(rng.randrange(1, 4)):
                text = "".join(rng.choices(list(widths), k=rng.randrange(2, 9)))
                phases = {char: rng.randrange(width) for char, width in widths.items()}
                kept = [rings[char][(slot + phases[char]) % widths[char]]
                        for char, slot in cycle_tags(text, widths)]
                cipher = []
                for i, glyph in enumerate(kept):
                    cipher.append(glyph)
                    if i < len(kept) - 1 and rng.random() < 0.3:
                        cipher.append(rng.choice(chart[offset:]))
                if test % 3 == 0:
                    cipher[rng.randrange(len(cipher))] = rng.choice(labels)
                crib_set.append({"text": text, "glyphs": cipher})
            oracle = chart_oracle(crib_set, contexts, widths, labels, reserve)
            a = solve(crib_set, contexts, Budget(5), widths, labels, reserve)
            b = replay_fit(crib_set, contexts, Budget(5), widths, labels, reserve)
            assert {key: a[key] for key in oracle} == oracle, (crib_set, contexts, a, oracle)
            assert {key: b[key] for key in oracle} == oracle, (crib_set, contexts, b, oracle)
            assert a["local_counts"] == b["local_counts"]
            retained += bool(oracle["solutions"])
            total += 1
    return {"exact_chart_oracles": total, "feasible": retained}


def audit(prefix, packet_cap, total_cap):
    start = utc()
    started = time.process_time()
    path = GENERATED / f"{prefix}_training.json"
    data = load(path)
    fits = load(GENERATED / f"{prefix}_fits.json")["fits"]
    results = {}
    cache = {}
    for packet in data["packets"]:
        ident, cribs = packet["id"], packet["cribs"]
        fit = fits[ident]
        signature = tuple((crib["text"], tuple(crib["glyphs"])) for crib in cribs)
        if signature not in cache:
            budget = Budget(packet_cap, started + total_cap)
            began = time.process_time()
            try:
                budget.check()
                independent = replay_fit(cribs, data["contexts"], budget)
                budget.check()
                if fit["status"] == "complete":
                    for key in ("solutions", "context_solutions", "forced", "possible", "local_counts"):
                        assert independent[key] == fit[key], (ident, key, independent[key], fit[key])
                status = "match" if fit["status"] == "complete" else "solver UNKNOWN"
            except Capped:
                independent = None
                status = "replay UNKNOWN"
            if fit["status"] == "complete" and fit["witness"] is not None:
                witness_replay(cribs, fit["witness"], data["contexts"], False)
            if fit["status"] == "complete" and fit["context_witness"] is not None:
                witness_replay(cribs, fit["context_witness"], data["contexts"], True)
            cache[signature] = {"status": status, "nodes": budget.nodes, "fit": independent,
                                "cpu_seconds": time.process_time() - began}
        results[ident] = cache[signature]
    dump(GENERATED / f"{prefix}_replay.json", {
        "start": start, "end": utc(), "training": digest(path), "packets": results,
        "unique_inputs": len(cache), "cpu_seconds": time.process_time() - started,
        "packet_cap": packet_cap, "total_cap": total_cap,
    })


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("tiny", "audit"))
    parser.add_argument("--prefix", default="primary")
    parser.add_argument("--packet-cap", type=float, default=8)
    parser.add_argument("--total-cap", type=float, default=400)
    args = parser.parse_args()
    if args.stage == "tiny":
        start = utc()
        started = time.process_time()
        receipt = tiny_checks()
        dump(GENERATED / "tiny.json", {**receipt, "start": start, "end": utc(),
                                       "cpu_seconds": time.process_time() - started})
        print(receipt)
    else:
        audit(args.prefix, args.packet_cap, args.total_cap)


if __name__ == "__main__":
    main()

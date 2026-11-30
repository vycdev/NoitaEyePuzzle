"""Matched shared and branch-local decks for the Noita Eye Messages pilot."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from random import Random

from cd1917_intake import encode as coordinate_check
from el1774_model import universal_no_double
from fd2083_practice import ALPHABET, N, SPACE, Sources
from nj1775_model import bank
from ra1941_model import derangement
from sc2082k_counts import audit_basics
from wm2068_sheets import random_move


def rng_seed(label):
    return int.from_bytes(sha256(f"sp2119-v1/{label}".encode()).digest()[:16], "big")


def fork_rows(tree, lengths):
    """Expand each node across distinct children, once per pair of leaves."""
    forks = {}
    groups = {tuple(range(len(lengths)))}
    for depth, children in tree:
        group = tuple(sorted(body for child in children for body in child))
        assert len(set(group)) == len(group)
        groups.remove(group)
        groups.update(map(tuple, children))
        for left, right in combinations(children, 2):
            for i in left:
                for j in right:
                    pair = tuple(sorted((i, j)))
                    assert pair not in forks
                    forks[pair] = depth
    assert groups == {(i,) for i in range(len(lengths))}
    return [[i, j, d, min(lengths[i], lengths[j])] for (i, j), d in sorted(forks.items())]


def source_factory(layout, kind):
    windows = layout["windows"] if kind == "template" else []
    return Sources(dict(layout, windows=windows,
                        opening_pairs=[row[:3] for row in layout["opening_pairs"]]))


def draw_key(plain, family, label, tick):
    counts = Counter(token for row in plain for token in row)
    sizes_rng = Random(rng_seed(f"{label}/sizes"))
    sizes = [sizes_rng.randint(8, 16) if family == "two-mover" else int(family[3:])]
    movers = [SPACE]
    if family == "two-mover":
        eligible = [a for a in range(len(ALPHABET)) if a != SPACE and counts[a] >= 20]
        movers.append(Random(rng_seed(f"{label}/mover")).choice(eligible))
        sizes.append(sizes_rng.randint(4, 12))
    q = Random(rng_seed(f"{label}/deck")).sample(range(N), N)
    sites = list(bank("no-adjacent", rng_seed(f"{label}/readers"), k=len(ALPHABET)))
    moves = [list(range(N)) for _ in ALPHABET]
    trials = []
    for a, size in zip(movers, sizes, strict=True):
        rng = Random(rng_seed(f"{label}/move/{a}"))
        for attempt in range(1, 1001):
            tick()
            row = random_move(rng, size, sites[a]) if family == "two-mover" else (
                derangement(rng, rng.sample(range(N), size))
            )
            if universal_no_double(row, a, sites):
                break
        else:
            raise RuntimeError(f"Move draw cap for {label}, token {a}")
        moves[a] = row
        trials.append(attempt)
        assert sum(i != x for i, x in enumerate(row)) == size
    assert all(sorted(row) == list(range(N)) and universal_no_double(row, a, sites)
               for a, row in enumerate(moves))
    return dict(q=q, sites=sites, moves=moves, movers=movers, sizes=sizes, trials=trials)


def branch_maps(shared, tree, rng, tick, n=N):
    """At each split, draw independent completions conditional on the literal tree.

    The incoming exposed labels stay fixed. For a child with a later split, also
    fix the shared literal run up to that split. This conditions the draw on
    the same visible prefixes as H1. Reject collisions at the split clock.
    """
    next_fork = {tuple(sorted(i for child in children for i in child)): d
                 for d, children in tree}
    histories = [[] for _ in shared]
    attempts = []
    for d, children in tree:
        choices = []
        for child in children:
            representative = child[0]
            end = next_fork.get(tuple(child), d)
            fixed = set(shared[representative][:end])
            assert all(shared[body][:end] == shared[representative][:end] for body in child)
            choices.append((fixed, sorted(set(range(n)) - fixed), shared[representative][d]))
        for attempt in range(1, 2049):
            tick()
            maps = []
            for fixed, free, _ in choices:
                mapping = list(range(n))
                for card, name in zip(free, rng.sample(free, len(free)), strict=True):
                    mapping[card] = name
                assert all(mapping[card] == card for card in fixed)
                maps.append(mapping)
            fork_glyphs = [mapping[read] for mapping, (_, _, read) in zip(maps, choices, strict=True)]
            if len(set(fork_glyphs)) == len(children):
                break
        else:
            raise RuntimeError(f"Prefix-preserving null cap at fork {d}")
        attempts.append(attempt)
        for child, mapping in zip(children, maps, strict=True):
            for body in child:
                histories[body].append([d, mapping])
    return histories, attempts


def replay(key, bodies, histories, decode=False):
    """Run the physical cards, including branch-local relabels before the fork read."""
    names = {site: a for a, site in enumerate(key["sites"])}
    result = []
    for row, history in zip(bodies, histories, strict=True):
        deck = key["q"][:]
        inverse_names = list(range(len(deck)))
        switches = dict(history)
        out = []
        for t, value in enumerate(row):
            if t in switches:
                mapping = switches[t]
                deck = [mapping[inverse_names[g]] for g in deck]
                inverse_names = [0] * len(deck)
                for card, g in enumerate(mapping):
                    inverse_names[g] = card
            if decode:
                letter = names[deck.index(value)]
                out.append(letter)
            else:
                letter = value
                out.append(deck[key["sites"][letter]])
            advanced = deck[1:] + deck[:1]
            deck = [advanced[pos] for pos in key["moves"][letter]]
        result.append(out)
    return result


def paired_sheet(layout, plain, family, label, tick):
    key = draw_key(plain, family, label, tick)
    no_switches = [[] for _ in plain]
    shared = coordinate_check(key["sites"], key["q"], key["moves"], plain)
    assert replay(key, plain, no_switches) == shared
    histories, attempts = branch_maps(shared, layout["opening_tree"],
                                     Random(rng_seed(f"{label}/null")), tick)
    # Because a branch never changes labels already emitted on its path, the
    # terminal map can independently reproduce its entire ciphertext.
    separate = [[history[-1][1][g] for g in row]
                for row, history in zip(shared, histories, strict=True)]
    assert replay(key, plain, histories) == separate
    forks = [row[:3] for row in layout["opening_pairs"]]
    for rows, switches in ((shared, no_switches), (separate, histories)):
        audit_basics(rows, layout["lengths"], forks)
        assert replay(key, rows, switches, decode=True) == plain
    for i, j, d, _ in layout["opening_pairs"]:
        assert separate[i][:d] == separate[j][:d] == shared[i][:d] == shared[j][:d]
    for h1, h0 in zip(shared, separate, strict=True):
        assert sorted(Counter(h1).values()) == sorted(Counter(h0).values())
    return dict(plaintext=plain, shared=shared, separate=separate, key=key,
                branch_maps=histories, branch_attempts=attempts)

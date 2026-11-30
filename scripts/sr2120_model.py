"""Shared and branch-local deck sheets for the Noita return-statistic pilot."""

from collections import Counter
from hashlib import sha256
from random import Random

from sc2082k_counts import audit_basics
from sp2119_model import coordinate_check, draw_key, replay


MODEL = "sr2120-v1"


def seed(label):
    return int.from_bytes(sha256(f"{MODEL}/{label}".encode()).digest()[:16], "big")


def branch_maps(shared, tree, rng, tick, cards=83):
    """Complete each child deck given only the prefix emitted by its parent."""
    histories = [[] for _ in shared]
    attempts = []
    identity = list(range(cards))
    for fork, children in tree:
        leaves = [body for child in children for body in child]
        representative = leaves[0]
        prefix_cards = set(shared[representative][:fork])
        parent_history = histories[representative]
        parent = parent_history[-1][1] if parent_history else identity
        assert all(histories[body] == parent_history and
                   shared[body][:fork] == shared[representative][:fork] for body in leaves)
        free_cards = sorted(set(identity) - prefix_cards)
        free_names = sorted(set(identity) - {parent[card] for card in prefix_cards})
        for attempt in range(1, 2049):
            tick()
            maps = []
            for _ in children:
                mapping = parent[:]
                for card, name in zip(free_cards, rng.sample(free_names, len(free_names)), strict=True):
                    mapping[card] = name
                maps.append(mapping)
            fork_glyphs = [mapping[shared[child[0]][fork]]
                           for child, mapping in zip(children, maps, strict=True)]
            if len(set(fork_glyphs)) == len(children):
                break
        else:
            raise RuntimeError(f"Branch-local draw cap at fork {fork}")
        attempts.append(attempt)
        for child, mapping in zip(children, maps, strict=True):
            for body in child:
                histories[body].append([fork, mapping])
    return histories, attempts


def paired_sheet(layout, plain, family, label, tick):
    key = draw_key(plain, family, f"{MODEL}/{label}", tick)
    shared = coordinate_check(key["sites"], key["q"], key["moves"], plain)
    histories, attempts = branch_maps(shared, layout["opening_tree"], Random(seed(f"{label}/null")), tick)
    separate = [[history[-1][1][g] for g in row]
                for row, history in zip(shared, histories, strict=True)]
    forks = [row[:3] for row in layout["opening_pairs"]]
    for rows, switches in ((shared, [[] for _ in plain]), (separate, histories)):
        audit_basics(rows, layout["lengths"], forks)
        decoded = replay(key, rows, switches, decode=True)
        assert decoded == plain
        assert replay(key, decoded, switches) == rows
    for h1, h0 in zip(shared, separate, strict=True):
        assert sorted(Counter(h1).values()) == sorted(Counter(h0).values())
    return dict(plaintext=plain, shared=shared, separate=separate, key=key,
                branch_maps=histories, branch_attempts=attempts)

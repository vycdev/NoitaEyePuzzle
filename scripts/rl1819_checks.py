"""Independently check release ordering and the soundness of seeded conflicts."""

from itertools import combinations
from random import Random
from types import SimpleNamespace

from ft1578_runtime import awake
from rl1819_rank import MAX_CHANGES, initial_evidence, minimum_release, rank_rows
from wr1784_rule import bans, row_legal


def exhaustive(order, cores, tried, limit, path_masks):
    for size in range(min(limit, len(order)) + 1):
        best = None
        for trial in combinations(order, size):
            group = frozenset(trial)
            if group in tried or any(not group & core for core in cores):
                continue
            paths = set()
            for row in group:
                bits = bin(path_masks[row])[2:][::-1]
                paths.update(i for i, bit in enumerate(bits) if bit == "1")
            if best is None or len(paths) > best[0]:
                best = len(paths), group
        if best is not None:
            return best[1]
    return None

def deck(n, a, lengths, cuts, rng):
    from ds1484_packets import encrypt
    from el1774_model import proposal
    from nj1775_model import bank

    sites = list(bank("no-adjacent", rng.getrandbits(128), n=n, k=a))
    rows = [list(range(n))]
    for x in range(1, a):
        if n == 83:
            rows.append(proposal("W4", x, rng))
        else:
            row = list(range(n))
            positions = rng.sample(range(n), 4)
            for first, second in zip(positions, positions[1:] + positions[:1], strict=True):
                row[first] = second
            rows.append(row)
    text = [rng.choices(range(a), k=size) for size in lengths]
    q = rng.sample(range(n), n)
    packet = dict(n=n, a=a, sites=sites, moves=[[0, rows[0]]], names=[],
                  crib=[line[:end] + [None] * (len(line) - end)
                        for line, end in zip(text, cuts, strict=True)],
                  ciphertext=encrypt(text, q, rows, sites))
    return packet, dict(q=q, T=rows, plaintext=text)


def test_puzzle(packet, key):
    """Use unrestricted root domains so path conflicts stand on their own."""
    from ds1484_packets import graph

    case = SimpleNamespace(n=packet["n"], a=packet["a"], readers=packet["sites"],
                           moves=dict(packet["moves"]), names=dict(packet["names"]), crib=packet["crib"],
                           ciphertext=packet["ciphertext"],
                           packet=lambda: packet | {"readers": packet["sites"]})
    count, _, _ = graph(case.packet())
    root = {"root_domains": [(1 << case.n) - 1] * ((case.a + count) * case.n)}
    pulled = [[(old + 1) % case.n for old in row] for row in key["T"]]
    return SimpleNamespace(case=case, root=root, guess=key, pulled=pulled)


def trial(packet, truth, rng, change_count):
    from rr1702_solver import anchored_segments

    common = frozenset(range(1, packet["a"]))
    clean = test_puzzle(packet, truth)
    clean_scores, clean_conflicts = initial_evidence(clean, common)
    assert not clean_conflicts and not any(clean_scores.values())
    banned = bans(packet["crib"], packet["ciphertext"], packet["a"])
    n, sites = packet["n"], packet["sites"]
    wrong = {}
    order = list(common)
    rng.shuffle(order)
    for row in order:
        for _ in range(40):
            candidate = list(range(n))
            left, right = rng.sample(range(n), 2)
            candidate[left], candidate[right] = right, left
            if (candidate == truth["T"][row] or not row_legal(candidate, row, sites, n, banned[row])):
                continue
            pulled = clean.pulled.copy()
            pulled[row] = [(src + 1) % n for src in candidate]
            if anchored_segments(clean.case, pulled, ()) is None:
                wrong[row] = candidate
                break
        if len(wrong) == change_count:
            break
    assert len(wrong) == change_count
    guess = truth | {"T": [wrong.get(x, row) for x, row in enumerate(truth["T"])]}
    puzzle = test_puzzle(packet, guess)
    scores, conflicts = initial_evidence(puzzle, common)
    assert all(core & wrong.keys() for core in conflicts)
    priority, ranks = rank_rows(common, conflicts, scores)
    released = minimum_release(conflicts, [], priority, MAX_CHANGES, scores)
    assert released is not None and len(released) <= len(wrong)
    return priority, ranks, conflicts, wrong, released, scores


def checks(end):
    from nj1606_common import LENGTHS
    from lw1780_layout import physical

    rng = Random(18190210)
    toy_comparisons = 0
    for index in range(40):
        a = 4 + index % 3
        packet, truth = deck(2 * a + 5, a, [22, 24, 25], [14, 16, 17], rng)
        priority, _, cores, _, release, scores = trial(packet, truth, rng, 1 + index % 2)
        assert release == exhaustive(priority, cores, [], MAX_CHANGES, scores)
        for limit in range(a):
            for tried in ([], [release]):
                assert minimum_release(cores, tried, priority, limit, scores) == exhaustive(
                    priority, cores, tried, limit, scores)
                toy_comparisons += 1

    control_rows = []
    cuts = (67, 70, 82, 69, 98, 87, 83, 84, 80)
    for index in range(10):
        if awake() >= end - 2:
            raise TimeoutError("Ranked-release checks reached the awake cap")
        packet, truth = deck(83, 27, LENGTHS, cuts, rng)
        replay = physical(packet, truth, frozen_law=False)
        _, ranks, cores, wrong, release, _ = trial(packet, truth, rng, 1 + index % 3)
        control_rows.append(dict(deck=index, injected=sorted(wrong), release=sorted(release),
                                 covers_all_injected=wrong.keys() <= release,
                                 wrong_ranks=[r for r in ranks if r["row"] in wrong],
                                 conflicts=len(cores), all_conflicts_hit_by_injected=True, replay=replay))
    return dict(toy_decks=40, exhaustive_comparisons=toy_comparisons, injected_decks=control_rows,
                full_first_release_hits=sum(row["covers_all_injected"] for row in control_rows),
                seed=18190210)

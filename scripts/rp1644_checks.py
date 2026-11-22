"""Independent physical replay and finite controls for the Noita phase test."""

from collections import Counter
from copy import deepcopy
from itertools import permutations, product
import random

from ct1616_proof import digest, require
from rp1644_positions import complete, solve, verify, verify_positions
from rp1644_windows import Positions, PrefixReplay, returns, select
from tr1611_packets import encrypt


def physical(cipher, text, reset, pulls, readers, check):
    n = len(reset)
    require(sorted(reset) == list(range(n)) and len(set(readers)) == len(readers) == len(pulls)
            and all(sorted(row) == list(range(n)) for row in pulls), "Malformed physical plant")
    require(all(row[r] != reader for row, reader in zip(pulls, readers, strict=True) for r in readers),
            "Plant can repeat an adjacent glyph")
    initial = [reset.index(g) for g in range(n)]
    pushes = [[row.index(site) for site in range(n)] for row in pulls]
    read_at = {site: a for a, site in enumerate(readers)}
    states, widths = {(): tuple(reset)}, {}
    degree = Counter()
    for plaintext, ciphertext in zip(text, cipher, strict=True):
        check()
        deck, inverse, prefix = list(reset), initial[:], ()
        for letter, glyph in zip(plaintext, ciphertext, strict=True):
            require(deck[readers[letter]] == glyph and read_at.get(inverse[glyph]) == letter,
                    "Physical deck and ciphertext-driven inverse replay disagree")
            child = (*prefix, glyph)
            next_deck = [deck[src] for src in pulls[letter]]
            next_inverse = [pushes[letter][s] for s in inverse]
            require(all(next_deck[site] == g for g, site in enumerate(next_inverse)),
                    "Physical post-update states disagree")
            require(states.setdefault(child, tuple(next_deck)) == tuple(next_deck),
                    "Shared prefix has different decks")
            pure = deck[1:] + deck[:1]
            width = sum(a != b for a, b in zip(pure, next_deck, strict=True))
            require(width == sum(q != (p - 1) % n for p, q in zip(inverse, next_inverse, strict=True)),
                    "Physical support counts disagree")
            if child not in widths:
                widths[child] = width
                degree[prefix] += 1
            else:
                require(widths[child] == width, "Shared edge has different widths")
            deck, inverse, prefix = next_deck, next_inverse, child
    return states, dict(emissions=sum(map(len, cipher)), edges=len(widths),
                        peak_width=max(widths.values(), default=0),
                        max_outdegree=max(degree.values(), default=0),
                        replay_sha256=digest(list(states.items())))


def project(problem, replay, states, cap, check):
    certificate = [
        [(states[replay.prefixes[node]].index(g) + len(replay.prefixes[node])) % problem.n
         for g in problem.glyphs]
        for node in problem.nodes
    ]
    return certificate, verify_positions(problem, certificate, cap, check)


def edge_oracle(check):
    counts = Counter()
    for n in range(2, 7):
        deck_permutations = list(permutations(range(n)))
        for k in range(1, n + 1):
            # Relabeling phases covers all possible before injections with this representative.
            before = tuple(range(k))
            physical_minimum = {}
            for permutation in deck_permutations:
                after = tuple(permutation.index(g) for g in before)
                width = sum(g != p for p, g in enumerate(permutation))
                physical_minimum[after] = min(width, physical_minimum.get(after, n))
            for after in permutations(range(n), k):
                check()
                changed = [(p, q) for p, q in zip(before, after, strict=True) if p != q]
                support = {p for arc in changed for p in arc}
                move = complete(n, before, after)
                require(len(support) == physical_minimum[after]
                        and sorted(move) == list(range(n))
                        and tuple(move[p] for p in before) == after
                        and {p for p in range(n) if move[p] != p} == support,
                        "One-edge completion differs from exhaustive physical permutations")
                counts["partial_bijections"] += 1
                if changed and set(p for p, _ in changed) & set(q for _, q in changed):
                    counts["overlapping"] += 1
                if changed and len(changed) < k:
                    counts["with_stationary_tracked"] += 1
                if len(support) == 4:
                    disjoint_swaps = all(move[move[p]] == p for p in support)
                    counts["two_swaps" if disjoint_swaps else "four_cycle"] += 1
                if changed and len(support) > len(changed):
                    counts["untracked_completion_needed"] += 1
    require(all(counts[k] > 0 for k in ("overlapping", "with_stationary_tracked", "two_swaps",
                                       "four_cycle", "untracked_completion_needed")),
            "Missing one-edge completion coverage")
    return dict(counts)


def fork_oracle(check):
    counts = Counter()
    parents = ((0, 1), (0, 2), (1, 3))
    rng = random.Random(1644999001)
    for n, readers in ((3, (0, 2)), (4, (0, 2)), (5, (0, 2))):
        decks = list(permutations(range(n)))
        read_masks = [{d[r] for r in readers} for d in decks]
        pure = [d[1:] + d[:1] for d in decks]
        supports = [[sum(a != b for a, b in zip(before, after, strict=True)) for after in decks]
                    for before in pure]
        # All singleton observations on the smallest fork. Larger decks include
        # two reads at a node and unnamed cards among the tracked complement.
        if n == 3:
            cases = product(*([(g,) for g in range(n)],) * 4)
        else:
            cases = [tuple(tuple(sorted(rng.sample(range(n), rng.choice((1, 2)))))
                           for _ in range(4)) for _ in range(32)]
        for observed in cases:
            check()
            glyphs = tuple(sorted({g for row in observed for g in row}))
            observations = {(v, g): frozenset((r + (0, 1, 1, 2)[v]) % n for r in readers)
                            for v, row in enumerate(observed) for g in row}
            problem = Positions(n, (0, 1, 2, 3), parents, glyphs, observations)
            for cap in (0, 2, 4, None):
                # Exhaustive physical-deck DP: every state is a literal deck,
                # and each branch tests literal mismatch after advance.
                feasible = [[i for i, bank in enumerate(read_masks) if bank.issuperset(row)]
                            for row in observed]
                for parent, child in reversed(parents):
                    if cap is None:
                        if not feasible[child]:
                            feasible[parent] = []
                    else:
                        feasible[parent] = [i for i in feasible[parent]
                                            if any(supports[i][j] <= cap for j in feasible[child])]
                result = solve(problem, cap, check, constructive=False)
                expected = "SAT" if feasible[0] else "UNSAT"
                require(result["status"] == expected, "Tiny physical fork and encoding disagree")
                verified = verify(problem, cap, result, check)
                counts[expected] += 1
                counts["proof_rows"] += verified.get("rup_rows", 0)
            counts["forks"] += 1
    require(counts["UNSAT"] and counts["SAT"], "Tiny fork oracle lacks both verdicts")
    return dict(counts)


def strict_fork(check):
    # Three returning cards are on one wide edge. The fourth reader at
    # its parent emits the edge glyph, so no adjacent repeat is needed.
    n, readers = 8, (0, 2, 4, 6)
    reset = list(range(n))
    pure = list(range(1, n)) + [0]
    wide = pure[:]
    for p, q in ((1, 2), (3, 4), (5, 6)):
        wide[p], wide[q] = wide[q], wide[p]
    pulls = [wide, pure, pure, pure]
    text = [[0, 1, 0], [0, 2, 0], [0, 3, 0], [1], [2], [3]]
    cipher = encrypt(text, reset, pulls, readers)
    _, paths = returns(cipher, n, readers, 8)
    replay = PrefixReplay(cipher, n, readers, 8)
    window = dict(edges=[1, 2], glyphs=[2, 4, 6])
    problem = replay.problem(window)
    states, physical_result = physical(cipher, text, reset, pulls, readers, check)
    truth, projection = project(problem, replay, states, None, check)
    baseline = replay.baseline(window, paths)
    uncapped = solve(problem, None, check, constructive=False)
    capped = solve(problem, 4, check, constructive=False)
    require(uncapped["status"] == "SAT" and capped["status"] == "UNSAT"
            and projection["peak_support"] == 6 and baseline["peak"] == 3,
            "Missing strict improvement over the 1643 path model")
    ucheck = verify(problem, None, uncapped, check)
    ccheck = verify(problem, 4, capped, check)

    bad_positions = deepcopy(uncapped)
    bad_positions["positions"][0][1] = bad_positions["positions"][0][0]
    bad_phase = deepcopy(uncapped)
    bad_phase["positions"][0][0] = 1
    bad_proof = deepcopy(capped)
    bad_proof["proof"] = [[]]
    bad_pin = deepcopy(capped)
    bad_pin["cnf_sha256"] = "0" * 64
    tamper = []
    for name, cap, result in (
            ("colliding phases", None, bad_positions), ("wrong reader bank", None, bad_phase),
            ("uncapped witness under the cap", 4, uncapped), ("missing proof derivation", 4, bad_proof),
            ("wrong formula pin", 4, bad_pin)):
        try:
            verify(problem, cap, result, check)
        except ValueError:
            tamper.append(name)
        else:
            raise ValueError(f"Corruption accepted: {name}")
    return dict(n=n, readers=readers, reset=reset, pulls=pulls, synthetic_letters=text,
                ciphertext=cipher, window=window, truth=truth, physical=physical_result,
                projection=projection, baseline=baseline, uncapped=dict(**uncapped, checked=ucheck),
                capped=dict(**capped, checked=ccheck), rejected_corruptions=tamper)


def three_way(check):
    n, readers = 9, (0, 3, 6)
    reset = list(range(n))
    pure = tuple(range(1, n)) + (0,)
    text = [[0, a, b, 0, b, a, 0, 2, 1] for a, b in product(range(3), repeat=2)]
    rng = random.Random(1644999002)
    rows = [pure]
    for letter in (1, 2):
        for _ in range(100):
            a, b, c, d = rng.sample(range(n), 4)
            row = list(pure)
            order = (b, a, d, c) if letter == 1 else (b, c, d, a)
            for p, q in zip((a, b, c, d), order, strict=True):
                row[p] = pure[q]
            if all(row[r] != readers[letter] for r in readers):
                rows.append(row)
                break
        else:
            raise ValueError("Missing tiny legal width-four row")
    outcomes = {}
    for label, key, cap in (("W4", rows, 4), ("PURE", [pure] * 3, 0)):
        cipher = encrypt(text, reset, key, readers)
        states, physical_result = physical(cipher, text, reset, key, readers, check)
        incoming, paths = returns(cipher, n, readers, 8)
        windows, coverage = select(incoming, paths)
        replay = PrefixReplay(cipher, n, readers, 8)
        require(physical_result["max_outdegree"] == 3 and windows
                and physical_result["peak_width"] == cap, "Missing three-way physical control")
        proofs = []
        for window in windows:
            problem = replay.problem(window)
            witness, info = project(problem, replay, states, cap, check)
            proofs.append(dict(window=window, positions=witness, **info))
        outcomes[label] = dict(ciphertext=cipher, pulls=key, **physical_result, coverage=coverage,
                               projections=proofs)
    require(outcomes["PURE"]["coverage"]["covered_incompatible"] == 0, "Pure returns conflicted")
    return dict(n=n, readers=readers, reset=reset, synthetic_letters=text, **outcomes)


def precheck(check):
    return dict(single_edges=edge_oracle(check), exhaustive_forks=fork_oracle(check),
                strict=strict_fork(check), three_way=three_way(check))

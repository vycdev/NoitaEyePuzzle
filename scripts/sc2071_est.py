"""Estimate nine space schedules from glyphs, a near deck, and the space site."""

import argparse
from collections import defaultdict
from hashlib import sha256
from math import exp, isfinite
from time import process_time
from functools import lru_cache

from sc2071_common import BUILD, FLAGS, ROOT, WORK, check, environment, pin, read, run, write
from sc2071_force import force

N = 83
IDENTITY = list(range(N))
BEAM = 144
BOOTSTRAPS = ((.007, .72), (.016, .82), (.026, .88))
REFIT_ROUNDS = 2
FORCER_CAP = 12
PORTFOLIO_LIMIT = 4


def build():
    source = ROOT / "scripts/sc2071_est.cpp"
    binary = BUILD / "sc2071-est"
    run([*FLAGS, str(source), "-o", str(binary)])
    return dict(binary=pin(binary), source=pin(source))


@lru_cache
def word_hazard():
    """Marginalize the frozen trigram-context models over ordinary letters."""
    import numpy as np

    shape = (28, 28, 28, 27)
    hazards = []
    for language in ("en", "fi"):
        size = 28 ** 3 * 27
        values = np.fromfile(BUILD / f"{language}.lm", dtype="<f4", count=size)
        probability = np.exp2(values.astype(np.float64)).reshape(shape)
        state = np.full(shape[:3], 1.0 / 28 ** 3)
        for _ in range(90):
            next_state = (state[..., None] * probability).sum(axis=0)
            state = np.pad(next_state / next_state.sum(), ((0, 0), (0, 0), (0, 1)))
        state *= probability[..., 26]
        next_state = np.zeros(shape[:3])
        next_state[:, :, 26] = state.sum(axis=0)
        state = next_state / next_state.sum()
        profile = [0.]
        for _ in range(1, 18):
            next_state = (state[..., None] * probability[..., :26]).sum(axis=0)
            state = np.pad(next_state / next_state.sum(), ((0, 0), (0, 0), (0, 2)))
            profile.append(float((state * probability[..., 26]).sum()))
        hazards.append(profile)
    # A blended prior avoids taking the experiment's language labels as input.
    return [sum(pair) / len(pair) for pair in zip(*hazards, strict=True)]


def openings(glyphs):
    """Coalesce only cells sharing an identical glyph prefix."""
    groups = []
    row_groups = [[] for _ in glyphs]
    parents = [-1] * len(glyphs)
    for t in range(max(map(len, glyphs))):
        buckets = {}
        for b, row in enumerate(glyphs):
            if t < len(row):
                key = (parents[b], row[t])
                if key not in buckets:
                    buckets[key] = len(groups)
                    groups.append([])
                index = buckets[key]
                parents[b] = index
                groups[index].append((b, t))
                row_groups[b].append(index)
    return groups, row_groups


def conflict_free_bank(counts, site, forbidden=None):
    """Find up to 26 separated ordinary sites by weighted path selection."""
    is_forbidden = {(site - 1) % N, (site + 1) % N, forbidden}
    picks = [((site + offset) % N) for offset in range(2, N - 1)]
    scores = [[(-float("inf"), ()) for _ in range(27)] for _ in range(len(picks) + 2)]
    scores[0][0] = scores[1][0] = (0.0, ())
    for i, p in enumerate(picks, 2):
        scores[i] = scores[i - 1][:]
        if p in is_forbidden:
            continue
        for k in range(1, 27):
            value, positions = scores[i - 2][k - 1]
            scores[i][k] = max(scores[i][k], (value + counts[p], (*positions, p)))
    best = set(scores[-1][-1][1])
    assert len(best) == 26
    assert all((p + 1) % N not in best | {site} for p in best | {site})
    return best


def raw_sites(packet, move, claims):
    reset = {g: p for p, g in enumerate(packet["deck"])}
    current = []
    for row, spaces in zip(packet["glyphs"], claims, strict=True):
        place = IDENTITY[:]
        selected = set(spaces)
        positions = []
        active = [p for p, q in enumerate(move) if p != q]
        for t, g in enumerate(row):
            positions.append((place[reset[g]] - t) % N)
            if t in selected:
                transport = {(move[p] + t + 1) % N: (p + t + 1) % N for p in active}
                place = [transport.get(p, p) for p in place]
        current.append(positions)
    return current


def bank_mass(packet, groups, move, claims=None):
    glyphs, site = packet["glyphs"], packet["space"]
    forbidden = move.index((site - 1) % N)
    counts = [0.4] * N
    guesses = claims if claims is not None else [[] for _ in glyphs]
    sites = raw_sites(packet, move, guesses)
    masks = [set(row) for row in guesses]
    for group in groups:
        b, t = group[0]
        if t not in masks[b]:
            counts[sites[b][t]] += exp(-t / (25 if claims is None else 45))
    selected = conflict_free_bank(counts, site, forbidden)
    # Soften site guesses so an obscure ordinary letter can still be read.
    total = sum(counts[p] for p in selected)
    return [(.70 / 26 + .24 * counts[p] / total) if p in selected
            else (0.0 if p == site else .06 / 56) for p in range(N)]


def native(packet, move, mass, weights, forced=None, decay=0.0, reliability=.76, prior=False, width=BEAM):
    glyphs, deck, site = (packet[name] for name in ("glyphs", "deck", "space"))
    if not forced:
        forced = [[-1] * len(row) for row in glyphs]
    lines = [[site, width, decay, reliability, int(prior), len(glyphs)], deck, move, mass, word_hazard()]
    for row, flags, w in zip(glyphs, forced, weights, strict=True):
        lines.extend(([len(row)], row, flags, w))
    value = "\n".join(" ".join(map(str, line)) for line in lines) + "\n"
    result = run([str(BUILD / "sc2071-est")], input=value, text=True, capture_output=True, timeout=30)
    clocks, scores = [], []
    for line in result.stdout.splitlines():
        if line == "EMPTY":
            return None
        score, *cells = line.split()
        clocks.append([int(x) for x in cells])
        scores.append(float(score))
    assert len(clocks) == len(glyphs) and all(isfinite(value) for value in scores)
    return dict(claims=clocks, score=sum(scores), body_scores=scores, move=move)


def pool(packet, candidate, groups, weights, mass, **options):
    # Refit with a shared decision where separately decoded opening branches disagree.
    glyphs = packet["glyphs"]
    masks = [set(row) for row in candidate["claims"]]
    force_flags = [[-1] * len(row) for row in glyphs]
    conflicts = 0
    for group in groups:
        if len(group) < 2:
            continue
        count = sum(t in masks[b] for b, t in group)
        if count and count != len(group):
            conflicts += 1
        decision = int(count * 2 > len(group))
        for b, t in group:
            force_flags[b][t] = decision
    if not conflicts:
        return candidate
    fixed = native(packet, candidate["move"], mass, weights, forced=force_flags, **options)
    if fixed:
        return fixed
    # A jointly constrained beam can empty after a mistaken earlier decision.
    # Keep a consistent shared schedule for scoring and clearly record the fallback.
    return candidate | dict(claims=[[t for t, flag in enumerate(forces)
                                     if flag == 1 or (flag == -1 and t in mask)]
                                    for forces, mask in zip(force_flags, masks, strict=True)],
                            pooled_fallback=True)


def estimate(packet, prior_only=False, oracle_move=None):
    check()
    started = process_time()
    glyphs = packet["glyphs"]
    groups, indices = openings(glyphs)
    weights = [[1 / len(groups[i]) for i in row] for row in indices]
    seed_bytes = sha256(bytes([packet["space"], *packet["deck"], *(g for b in glyphs for g in b)])).digest()
    seed = int.from_bytes(seed_bytes[:8], "little")
    unadjusted = bank_mass(packet, groups, IDENTITY)
    if prior_only:
        baseline = native(packet, IDENTITY, [1 / N] * N, weights, prior=True)
        return baseline | dict(cpu_s=process_time() - started, prior_only=True)

    def moving(move, width=BEAM):
        options = dict(width=width)
        first = native(packet, move, unadjusted, weights, **options)
        if first is None:
            return None
        mass = bank_mass(packet, groups, move, first["claims"])
        follow = native(packet, move, mass, weights, **options)
        return pool(packet, follow, groups, weights, mass, **options) if follow else None

    if oracle_move is not None:
        result = moving(oracle_move, width=512)
        return None if result is None else result | dict(cpu_s=process_time() - started, oracle=True)

    static = []
    for decay, reliability in BOOTSTRAPS:
        options = dict(decay=decay, reliability=reliability)
        candidate = native(packet, IDENTITY, unadjusted, weights, **options)
        static.append(pool(packet, candidate, groups, weights, unadjusted, **options))
    moving_results = {}
    calls = []

    def propose(seeds):
        for candidate in seeds:
            check()
            found = force(packet, candidate["claims"], (seed + len(calls)) % (1 << 64), cap=FORCER_CAP)
            calls.append(dict(cpu_s=found["cpu_s"], rank_count=len(found["ranks"])))
            for rank in found["ranks"]:
                move = rank["move"]
                name = tuple(move)
                if name not in moving_results:
                    moving_results[name] = moving(move)

    def ranked():
        return sorted((r for r in moving_results.values() if r),
                      key=lambda x: (-x["score"], x["move"]))

    propose(static)
    for _ in range(REFIT_ROUNDS):
        propose(ranked()[:PORTFOLIO_LIMIT // 2])
    moving_rank = ranked()
    # Score the static fallback under the same bank and contamination assumptions.
    static_options = dict(decay=0., reliability=.76)
    fallback = native(packet, IDENTITY, unadjusted, weights, **static_options)
    fallback = pool(packet, fallback, groups, weights, unadjusted, **static_options)
    selected = max([fallback, *moving_rank], key=lambda x: x["score"])
    return selected | dict(force_calls=calls, solving_cpu_s=process_time() - started,
                           force_cpu_s=sum(c["cpu_s"] for c in calls), unique_proposals=len(moving_results),
                           fallback_score=fallback["score"], shared_prefix_nodes=len(groups),
                           portfolio=[{k: v for k, v in item.items() if k in ("move", "score")}
                                      for item in moving_rank[:PORTFOLIO_LIMIT]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet")
    parser.add_argument("output")
    parser.add_argument("--prior-only", action="store_true")
    args = parser.parse_args()
    environment(WORK / "tmp")
    packet = read(args.packet)
    write(args.output, estimate(packet, prior_only=args.prior_only))


if __name__ == "__main__":
    main()

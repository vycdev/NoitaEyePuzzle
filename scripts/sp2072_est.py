"""Estimate synthetic Separator space clocks from glyphs, a near deck and moved slots."""

import argparse
from math import isfinite

from sc2071_est import N, bank_mass, conflict_free_bank, openings
from sc2071_common import FLAGS
from sp2072_common import BUILD, ROOT, WORK, environment, historical_programs, pin, read, run, write

SOURCE = ROOT / "scripts/sp2072_est.cpp"
BINARY = BUILD / "sp2072-est"
BEAM = 144
RELIABILITY = .97
CONFIGURATIONS = (1.0, 0.0)


def build():
    run([*FLAGS, str(SOURCE), "-o", str(BINARY)])
    test = run([str(BINARY), "--self-test"], capture_output=True, text=True).stdout.strip()
    return dict(source=pin(SOURCE), binary=pin(BINARY), control=test)


def native(packet, mass, hazard, weights, conditioning, prior_only, forced=None):
    glyphs, deck, site, support, errors = (
        packet[name] for name in ("glyphs", "deck", "space", "support", "errors"))
    if forced is None:
        forced = [[-1] * len(row) for row in glyphs]
    lines = [[site, BEAM, errors, RELIABILITY, conditioning, int(prior_only),
              len(glyphs), len(support)], deck, support, mass, hazard]
    for body, flags, row_weights in zip(glyphs, forced, weights, strict=True):
        lines.extend(([len(body)], body, flags, row_weights))
    wire = "\n".join(" ".join(map(str, row)) for row in lines) + "\n"
    result = run([str(BINARY)], input=wire, capture_output=True, timeout=90, text=True)
    *bodies, read_counts = result.stdout.splitlines()
    claims, scores = [], []
    for line in bodies:
        score, *cells = line.split()
        claims.append(list(map(int, cells)))
        scores.append(float(score))
    counts = list(map(float, read_counts.split()))
    assert len(claims) == len(glyphs) and len(counts) == N
    assert all(isfinite(x) for x in (*scores, *counts))
    return dict(claims=claims, score=sum(scores), body_scores=scores, read_counts=counts)


def shared_flags(glyphs, groups, claims):
    """Force majority decisions only where separate body proposals disagree."""
    flags = [[-1] * len(row) for row in glyphs]
    mask = list(map(set, claims))
    changed = False
    for group in groups:
        if len(group) == 1:
            continue
        positives = sum(t in mask[b] for b, t in group)
        changed |= 0 < positives < len(group)
        b, t = group[0]
        value = int(2 * positives > len(group) and (t == 0 or flags[b][t - 1] != 1))
        for b, t in group:
            flags[b][t] = value
    return flags if changed else None


def refit_mass(counts, site):
    counts = [value + .4 for value in counts]
    selected = conflict_free_bank(counts, site)
    total = sum(counts[p] for p in selected)
    return [(.70 / 26 + .24 * counts[p] / total) if p in selected
            else (0.0 if p == site else .06 / 56) for p in range(N)]


def estimate(packet, conditioning, prior_only=False):
    from sc2071_est import IDENTITY, word_hazard

    glyphs, support = packet["glyphs"], packet["support"]
    if sorted(set(support)) != sorted(support) or any(not 0 <= p < N for p in support):
        raise ValueError("Expected distinct moved slots in the 83-card deck")
    if len(support) == 1:
        raise ValueError("A permutation cannot move exactly one slot")
    groups, indices = openings(glyphs)
    weights = [[1 / len(groups[i]) for i in row] for row in indices]
    with historical_programs():
        hazard = word_hazard()

    def fit(mass, flags=None):
        return native(packet, mass, hazard, weights, conditioning, prior_only, flags)

    mass = [1 / N] * N if prior_only else bank_mass(packet, groups, IDENTITY)
    result = fit(mass)
    if not prior_only:
        mass = refit_mass(result["read_counts"], packet["space"])
        result = fit(mass)
    flags = shared_flags(glyphs, groups, result["claims"])
    if flags is not None:
        result = fit(mass, flags)
    return result | dict(shared_prefix_nodes=len(groups), pooled=flags is not None,
                         supplied_slots=support, conditioning=conditioning, prior_only=prior_only)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet")
    parser.add_argument("output")
    parser.add_argument("--prior-only", action="store_true")
    args = parser.parse_args()
    environment(WORK / "tmp")
    cfg = read(WORK.parent / "STAGE1_PLAN.json")["conditioning"]
    write(args.output, estimate(read(args.packet), cfg, args.prior_only))

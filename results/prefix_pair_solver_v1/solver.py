"""Exact synchronous two-card position reachability for prefix-reverse/right-one.

This is a relaxation across event-local rank domains. It does not enforce equal
rank variables across different events or reconcile different pairs globally.
"""
from __future__ import annotations

from typing import Iterable


def _step(z: int, q: int, n: int) -> int:
    return ((q - z if z <= q else z) + 1) % n


def solve_pair(
    n: int,
    ciphertext: list[int],
    pair: tuple[int, int],
    domains: list[list[int]],
    initial_pairs: Iterable[tuple[int, int]] | None = None,
    transition_cap: int = 2_000_000,
) -> dict:
    """Compute exact forward/backward supports for one tracked label pair.

    At event i, q is in domains[i]. If ciphertext[i] is one tracked label,
    q must equal that card's pre-update position; otherwise q must differ from
    both tracked positions. Both positions receive the same permutation T_q.
    Unknown initial decks allow every ordered distinct initial position pair.

    The cap counts forward candidate state/rank transitions plus reverse edge
    visits. A cap result contains no partial supports and is never exclusion.
    """
    if n < 2:
        raise ValueError("n must be at least 2")
    if transition_cap < 0:
        raise ValueError("transition_cap must be nonnegative")
    if len(pair) != 2 or pair[0] == pair[1] or any(x < 0 or x >= n for x in pair):
        raise ValueError("pair must be two distinct labels in range(n)")
    if len(ciphertext) != len(domains):
        raise ValueError("one event domain is required per ciphertext symbol")
    if any(c < 0 or c >= n for c in ciphertext):
        raise ValueError("ciphertext labels must be in range(n)")
    normalized_domains = []
    for d in domains:
        vals = sorted(set(d))
        if any(q < 0 or q >= n for q in vals):
            raise ValueError("rank domains must be subsets of range(n)")
        normalized_domains.append(vals)

    if initial_pairs is None:
        starts = [(a, b) for a in range(n) for b in range(n) if a != b]
    else:
        starts = sorted(set(tuple(p) for p in initial_pairs))
        if any(len(p) != 2 or p[0] == p[1] or any(x < 0 or x >= n for x in p) for p in starts):
            raise ValueError("initial_pairs must contain ordered distinct positions")
    layers: list[set[tuple[int, int]]] = [set(starts)]
    # Edges store (source pair state, event rank, destination pair state).
    edges: list[list[tuple[tuple[int, int], int, tuple[int, int]]]] = []
    tested = 0

    def cap_result() -> dict:
        return {
            "status": "UNKNOWN_CAP",
            "initial_pairs_supported": [],
            "rank_supports": [],
            "transition_count": tested,
            "transition_cap": transition_cap,
            "partial_support_discarded": True,
        }

    for i, (c, rank_domain) in enumerate(zip(ciphertext, normalized_domains)):
        following: set[tuple[int, int]] = set()
        event_edges = []
        for state in sorted(layers[-1]):
            za, zb = state
            # At tracked-label events, only q=the tracked card's position is possible.
            if c == pair[0]:
                candidates = [za] if za in rank_domain else []
            elif c == pair[1]:
                candidates = [zb] if zb in rank_domain else []
            else:
                candidates = [q for q in rank_domain if q != za and q != zb]
            for q in candidates:
                if tested >= transition_cap:
                    return cap_result()
                tested += 1
                dest = (_step(za, q, n), _step(zb, q, n))
                if dest[0] == dest[1]:
                    raise RuntimeError("shared update failed to preserve distinct positions")
                following.add(dest)
                event_edges.append((state, q, dest))
        layers.append(following)
        edges.append(event_edges)

    # All reachable terminal states are admissible: there is no terminal predicate.
    backward: set[tuple[int, int]] = set(layers[-1])
    rank_supports: list[list[int]] = [[] for _ in ciphertext]
    for i in range(len(ciphertext) - 1, -1, -1):
        prior: set[tuple[int, int]] = set()
        supported_ranks: set[int] = set()
        for source, q, dest in edges[i]:
            if tested >= transition_cap:
                return cap_result()
            tested += 1
            if dest in backward:
                prior.add(source)
                supported_ranks.add(q)
        backward = prior
        rank_supports[i] = sorted(supported_ranks)

    initial_supported = sorted(backward)
    status = "FEASIBLE_PAIR" if initial_supported else "INFEASIBLE_PAIR"
    return {
        "status": status,
        "initial_pairs_supported": [list(p) for p in initial_supported],
        "rank_supports": rank_supports,
        "transition_count": tested,
        "transition_cap": transition_cap,
        "partial_support_discarded": False,
    }

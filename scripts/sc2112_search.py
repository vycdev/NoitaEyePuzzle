"""Keep the 2109 pattern order for an initial search, then exhaust symbolically."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from time import process_time

from sc2112_model import Budget, BudgetReached, SharedOpening, new_solver

MAX_WORD, MIN_SPACES, DEPTH = 12, 3, 30
SIZES, N, READERS = (8, 16), 83, 27
WORD_CLASS = (MAX_WORD, MIN_SPACES)
GRID = (1, 5, 15, 30, 60, 120, 180, 300)
HEARTBEAT = 64
LEGACY_SECONDS = 2.0


class InitialSearchDone(Exception):
    pass


def replay_pattern(tree, glyphs, witness, sizes=SIZES, word_class=WORD_CLASS):
    """Re-encrypt nine independent paths and check opening rules."""
    q, pull, sites = (witness[field] for field in ("reset", "pull", "sites"))
    n = len(q)
    assert sorted(q) == sorted(pull) == list(range(n))
    assert sizes[0] <= sum(p != dst for dst, p in enumerate(pull)) <= sizes[1]
    space = len(sites) - 1
    assert sites[-1] == 0 and len(set(sites)) == len(sites)
    assert all((p + 1) % n not in sites and pull[p] != n - 1 for p in sites)
    for path in tree.paths:
        deck, run, spaces = list(q), 0, 0
        for i in path:
            a = witness["pattern"][i]
            assert deck[sites[a]] == glyphs[i]
            shifted = deck[1:] + deck[:1]
            if a == space:
                if word_class:
                    assert run
                run = 0
                spaces += 1
                deck = [shifted[p] for p in pull]
            else:
                run += 1
                if word_class:
                    assert run <= word_class[0]
                deck = shifted
        if word_class:
            assert spaces >= word_class[1]


def initial_dfs(model, prior, bf, lexicon, tree, bodies, budget, telemetry):
    """Check word-boundary prefixes under shared SAT assumptions in 2109 order."""
    stop = min(budget.stop, process_time() + LEGACY_SECONDS)
    refute = bf.Refuter(tree, bodies)
    runs = [0] * len(tree.parents)
    spaces = runs.copy()
    counts = Counter()
    telemetry["dfs"] = counts
    phase_hint = b""

    def guard():
        budget.check()
        if process_time() >= stop:
            raise InitialSearchDone

    def walk(prefix, used):
        nonlocal phase_hint
        i = len(prefix)
        if i > len(phase_hint):
            phase_hint = prefix
        if i == len(tree.parents):
            counts["complete_candidates"] += 1
            status, witness = model.solve(model.pattern_assumptions(prefix),
                                          min(stop, process_time() + 0.10), telemetry)
            if status is False:
                counts["full_shared_refutations"] += 1
            return witness
        parent = tree.parents[i]
        run = runs[parent] if parent >= 0 else 0
        nspaces = spaces[parent] if parent >= 0 else 0
        remaining = DEPTH - tree.depths[i]
        for label in lexicon.order(tree, prefix, used):
            counts["candidates"] += 1
            if counts["candidates"] % HEARTBEAT == 0:
                guard()
            if label == bf.SPACE:
                if not run:
                    continue
                new_run, new_spaces = 0, min(MIN_SPACES, nspaces + 1)
            else:
                new_run, new_spaces = run + 1, nspaces
                if new_run > MAX_WORD:
                    continue
            if not prior.can_finish(remaining, new_run, new_spaces):
                continue
            child = prefix + bytes([label])
            rejection = refute(child)
            if rejection:
                counts["bf_refutations"] += 1
                continue
            if label == bf.SPACE:
                guard()
                counts["boundary_checks"] += 1
                legal, _ = model.sat.propagate(assumptions=model.pattern_assumptions(child))
                if not legal:
                    counts["shared_propagation_refutations"] += 1
                    continue
            runs[i], spaces[i] = new_run, new_spaces
            result = walk(child, used + (label == used and label != bf.SPACE))
            if result is not None:
                return result
        return None

    try:
        result = walk(b"", 0)
    except InitialSearchDone:
        result = None
    counts["deepest_cells"] = len(phase_hint)
    counts["deepest_clock"] = (tree.depths[len(phase_hint)] - 1
                               if len(phase_hint) < len(tree.parents) else DEPTH)
    if phase_hint:
        model.sat.set_phases([v if a == bf.SPACE else -v
                              for a, v in zip(phase_hint, model.is_space)])
    return result


def screen(prior, bf, lexicon, tree, bodies, seconds, awake_end, awake):
    budget = Budget(seconds, awake_end, awake)
    trace = dict(replays=0, deepest_replayed_cells=0)
    glyphs = tree.gather(bodies)
    model = None
    status, reason, witness = "CAPPED", None, None
    try:
        if any(glyphs[i] == glyphs[j] for i, j in enumerate(tree.parents) if j >= 0):
            status, reason = "REFUTED", "ADJACENT_DOUBLE"
        else:
            with new_solver() as sat:
                model = SharedOpening(tree, glyphs, N, READERS, SIZES, WORD_CLASS, sat, budget.check)
                trace["build_cpu_s"] = round(budget.used(), 6)
                try:
                    witness = initial_dfs(model, prior, bf, lexicon, tree, bodies, budget, trace)
                    if witness is not None:
                        status, reason = "CONSISTENT", "ORDERED_WITNESS"
                    else:
                        legal, witness = model.solve(telemetry=trace)
                        status, reason = (("CONSISTENT", "SYMBOLIC_WITNESS") if legal
                                          else ("REFUTED", "SYMBOLIC_EXHAUSTION"))
                except BudgetReached as error:
                    reason = str(error)
                trace["shape"] = model.shape()
    except BudgetReached as error:
        reason = str(error)
    row = dict(status=status, reason=reason, cpu_s=round(budget.used(), 6), trace=trace,
               openings_sha256=sha256(b"".join(bytes(line[:DEPTH]) for line in bodies)).hexdigest())
    if witness is not None:
        replay_pattern(tree, glyphs, witness)
        pattern = bf.canonical(witness["pattern"], bf.SPACE)
        row["witness"] = tree.bodies(pattern)
    depth = trace["deepest_replayed_cells"]
    row["replayed_clock"] = tree.depths[depth] - 1 if depth < len(tree.parents) else DEPTH
    if status == "CONSISTENT":
        row["replayed_clock"] = DEPTH
    return row

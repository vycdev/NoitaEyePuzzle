"""Count reset-name evidence from supplied glyph paths with fixed move rows."""
import numpy as np

from ss1686_moves import adapter


def evidence(packet, root, rows):
    n, a = packet["n"], packet["a"]
    counts = np.zeros((n, n), dtype=np.int64)
    pulls = (np.asarray(rows) + 1) % n
    supplied = adapter(packet)
    for text, cipher in zip(supplied["crib"], supplied["ciphertext"], strict=True):
        slots = np.arange(n)
        for letter, glyph in zip(text, cipher, strict=True):
            counts[slots[packet["sites"][letter]], glyph] += 1
            slots = slots[pulls[letter]]
    allowed = np.array([[(mask >> glyph) & 1 for glyph in range(n)]
                        for mask in root["root_domains"][a*n:(a+1)*n]], dtype=bool)
    return counts, allowed


def count_tables(supplied, readers, rows, letter=None, choices=None):
    """Count exact read votes for each candidate replacement of a single row."""
    n = supplied["n"]
    pulls = (np.asarray(rows) + 1) % n
    if choices is None:
        choices = np.empty((1, n), dtype=np.intp)
    variants = len(choices)
    trials = (np.asarray(choices) + 1) % n
    votes = []
    for plain, cipher in zip(supplied["crib"], supplied["ciphertext"], strict=True):
        decks = np.broadcast_to(np.arange(n), (variants, n))
        for action, glyph in zip(plain, cipher, strict=True):
            votes.append(decks[:, readers[action]] * n + glyph)
            if action == letter:
                decks = np.take_along_axis(decks, trials, axis=1)
            else:
                decks = decks[:, pulls[action]]
    cells = np.asarray(votes).T + (n*n*np.arange(variants))[:, None]
    return np.bincount(cells.ravel(), minlength=variants*n*n).reshape(variants, n, n)


def match(counts, allowed, prefer):
    from scipy.optimize import linear_sum_assignment

    n = len(prefer)
    preference = np.eye(n, dtype=np.int64)[prefer]
    weights = counts * (n+1) + preference
    slots, names = linear_sum_assignment(np.where(allowed, -weights, np.inf))
    assert np.array_equal(slots, np.arange(n))
    return names.tolist(), int(counts[slots, names].sum())


STARTS = 3
SWEEPS = 4
VOTE_TRIALS = 64
ARCHIVE_TRIALS = 16
NAME_CAP = 180


def settings():
    return dict(method="Exact root-constrained reset matching inside v2 glyph-path row reranking",
                starts=STARTS, sweeps=SWEEPS, visit="Descending v2 supplied path frequency",
                v2_ranked_trials=VOTE_TRIALS, archived_trials=ARCHIVE_TRIALS,
                name_tie="Keep more incumbent name assignments, then SciPy solver order",
                step_tie="Keep incumbent move row, then v2 ranking order",
                final_tie="Keep v2 proposal at equal supplied score",
                finish="Stop an arm on no gain or 960 supplied hits; stop all starts on 960",
                cap_awake_seconds=NAME_CAP, cap_action="Keep v2 proposal")


def try_start(packet, root, guess, soft, rank, target):
    import ctypes

    from hf1715_rerank import MENU, Routes, promote
    from ss1686_moves import prefix_hits

    n, a = packet["n"], packet["a"]
    slots = np.arange(n)
    supplied = adapter(packet)
    reader_list = packet["sites"]
    readers = np.asarray(reader_list, dtype=np.intc)
    counts, allowed = evidence(packet, root, guess["T"])
    names, hits = match(counts, allowed, guess["q"])
    assert hits == prefix_hits(packet, dict(q=names, T=guess["T"]))
    matching_hits = hits
    if hits == target:
        return dict(guess, q=names, prefix_hits=hits), dict(initial=guess["prefix_hits"],
                                                           matching=matching_hits, sweeps=[])
    routes = Routes(packet, names)
    use = sorted(set(routes.actions.ravel()) - {a} - dict(packet["moves"]).keys(),
                 key=lambda x: (-np.count_nonzero(routes.actions == x), x))
    domains = np.asarray([[(mask >> ((old+1) % n)) & 1 for old in range(n)]
                          for mask in root["root_domains"][:a*n]], dtype=bool).reshape(a, n, n)
    chosen = np.asarray(guess["T"]).copy()
    pulls = np.vstack(((chosen+1) % n, slots))
    pushes = np.argsort(pulls, axis=1)
    menus = guess["rankings"].copy()
    sweep_scores = []
    for sweep in range(SWEEPS):
        gains = []
        for x in use:
            votes = routes.evidence(x, pushes, pulls, n)[0]
            scale = 1 + votes.sum()
            weights = votes / scale
            weights += np.tanh(np.log(np.maximum(soft[x], 1e-250)) / 10) / (32*n*scale)
            weights[slots, chosen[x]] += 1 / (16*n*scale)
            weights[~domains[x]] = -16
            ranked = np.empty((MENU, n), dtype=np.intc)
            count = ctypes.c_int()
            size = rank(n, int(x), readers, a, np.exp(weights), MENU, 0, 0,
                        np.empty(0, dtype=np.intc), ranked, ctypes.byref(count))
            assert count.value == guess["menu_counts"][x] and size == min(MENU, count.value)
            ranked = ranked[:size]
            admissible = ranked[domains[x, slots, ranked].all(axis=1)]
            incumbent = tuple(chosen[x])
            ranked_options = dict.fromkeys(map(tuple, (
                *admissible[:VOTE_TRIALS].tolist(), *menus[x][:ARCHIVE_TRIALS]
            )))
            options = [list(incumbent)] + [list(row) for row in ranked_options
                                           if row != incumbent and domains[x, slots, row].all()]
            counts = count_tables(supplied, reader_list, chosen, x, options)
            results = [match(table, allowed, names) for table in counts]
            assert results[0][1] == hits
            winner = max(range(len(results)), key=lambda i: results[i][1])
            if winner:
                old_hits, old_names = hits, names
                names, hits = results[winner]
                chosen[x] = options[winner]
                pulls[x] = (chosen[x]+1) % n
                pushes[x] = np.argsort(pulls[x])
                if names != old_names:
                    routes = Routes(packet, names)
                gains.append(dict(row=int(x), gain=hits-old_hits,
                                  reset_edits=sum(i != j for i, j in zip(old_names, names, strict=True))))
            menus[x] = promote(admissible.tolist(), chosen[x].tolist(), menus[x], count.value)
            if hits == target:
                break
        sweep_scores.append(dict(sweep=sweep+1, supplied_hits=hits, gains=gains))
        if not gains or hits == target:
            break
    result = dict(guess, q=names, T=chosen.tolist(), rankings=menus, prefix_hits=hits)
    assert prefix_hits(packet, result) == hits
    assert all(len(menu) == min(MENU, count) and menu[0] == row
               for menu, count, row in zip(menus, guess["menu_counts"], chosen.tolist(), strict=True))
    return result, dict(initial=guess["prefix_hits"], matching=matching_hits, sweeps=sweep_scores)


def run(packet_path, root_path, native, output, receipt, *proposal_paths):
    from ft1578_runtime import read, write
    from ms1705_worker import restrict
    from ss1686_moves import prefix_hits
    import wt1694_solver as original

    soft_paths = [path.with_suffix(".npz") for path in proposal_paths[1::2]]
    guesses = list(proposal_paths[::2])
    restrict(packet_path, root_path, native, output, output.with_suffix(".json.tmp"),
             receipt, receipt.with_suffix(".json.tmp"), *guesses, *soft_paths)
    packet, root = read(packet_path), read(root_path)
    target = sum(x is not None for row in packet["crib"] for x in row)
    original.BINARY = native
    rank = original.NativeRanking().rank
    best, best_arm = read(guesses[0]), 0
    before = best["prefix_hits"]
    assert prefix_hits(packet, best) == before
    arms = []
    for i, (path, soft_path) in enumerate(zip(guesses, soft_paths, strict=True)):
        if best["prefix_hits"] == target:
            break
        guess = read(path)
        with np.load(soft_path, allow_pickle=False) as bank:
            candidate, trace = try_start(packet, root, guess, bank["moves"], rank, target)
        arms.append(trace | dict(arm=i, final=candidate["prefix_hits"]))
        if candidate["prefix_hits"] > best["prefix_hits"]:
            best, best_arm = candidate, i
    write(output, best)
    after = best["prefix_hits"]
    write(receipt, dict(status="IMPROVED" if after > before else "UNCHANGED",
                        before=before, after=after, best_arm=best_arm, arms=arms))

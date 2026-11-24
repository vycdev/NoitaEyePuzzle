"""Repair the earliest hidden replay failure without using practice answers."""
from collections import Counter
import ctypes
from itertools import chain, combinations, permutations
from random import Random
from time import process_time

import numpy as np

from c57_1732_menu import top
from fm1577_common import encrypt, legal
import jr43_1744_runtime as rt
from rs43_1742_synth import Exhaustive, SCORE_BASE, coordinates, legal_count, row_of

ROUNDS = 3
LOOKAHEAD = 2
SUSPECTS = 10
FOCI = 3
WIDTH = 64
PREFIX_SLACK = 2
SEPARATION = 3


def replay(data, key):
    """Independent physical deck, with both supplied and hidden failure coordinates."""
    readers = data["sites"]
    lookup = {site: letter for letter, site in enumerate(readers)}
    n = data["n"]
    pull = [[(i+1) % n for i in row] for row in key["T"]]
    bodies = []
    for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        deck, trace, misses = key["q"][:], [], []
        cut = next((i for i, x in enumerate(crib) if x is None), len(crib))
        blocked = None
        for i, (letter, glyph) in enumerate(zip(crib, cipher, strict=True)):
            if letter is None:
                site = deck.index(glyph)
                if site not in lookup:
                    blocked = dict(at=i, glyph=glyph, site=site, reset_slot=key["q"].index(glyph))
                    break
                letter = lookup[site]
            elif deck[readers[letter]] != glyph:
                misses.append(dict(at=i, letter=letter, want=glyph, got=deck[readers[letter]],
                                   reader=readers[letter]))
            trace.append(letter)
            deck = [deck[site] for site in pull[letter]]
        bodies.append(dict(trace=trace, cut=cut, length=len(crib), blocked=blocked, misses=misses,
                           hidden=len(trace)-cut, supplied=cut-len(misses)))
    return bodies


def total(bodies):
    return tuple(sum(body[name] for body in bodies) for name in ("hidden", "supplied"))


def backtrace(key, sequence, site, domains, fixed):
    n = len(key["q"])
    changes = []
    for at in range(len(sequence)-1, -1, -1):
        x = sequence[at]
        if x not in fixed and domains[x*n+site].bit_count() > 1:
            changes.append((x, at, site))
        site = (key["T"][x][site]+1) % n
    return site, changes


def windows(data, root, key, bodies):
    domains = root["root_domains"]
    fixed = set(dict(data["moves"]))
    result = []
    for j, body in enumerate(bodies):
        block, trace, misses = body["blocked"], body["trace"], body["misses"]
        entry = dict(message=j+1, cut=body["cut"], hidden_passed=body["hidden"],
                     length=body["length"], first_supplied_mismatch=misses[0] if misses else None,
                     blocked=block, supplied=body["supplied"])
        if block:
            _, steps = backtrace(key, trace, block["site"], domains, fixed)
            slot_routes = [backtrace(key, trace, s, domains, fixed)[0] for s in data["sites"]]
            alternatives = {tuple(sorted((block["reset_slot"], t))) for t in slot_routes}
            if misses:
                bad = misses[0]
                alternatives.add(tuple(sorted(key["q"].index(bad[k]) for k in ("want", "got"))))
            influence = Counter()
            # Recent uncertain pulls on the blocked glyph receive the largest weight.
            for x, at, _ in steps:
                influence[x] += 1 + max(0, 12-(len(trace)-1-at))
            for x in trace[-12:]:
                if x not in fixed:
                    influence[x] += 2
            if misses:
                bad = misses[0]
                _, upstream = backtrace(key, trace[:bad["at"]], bad["reader"], domains, fixed)
                for x, at, _ in upstream:
                    influence[x] += 1 + max(0, 8-(bad["at"]-1-at))
            entry.update(influence={str(x): count for x, count in influence.items()},
                         reset_pairs=sorted(alternatives),
                         goal=min(body["length"], block["at"]+1+LOOKAHEAD))
        result.append(entry)
    return result


def focus_queue(records):
    blocked = [row for row in records if row["blocked"] is not None]
    return sorted(blocked, key=lambda row: (row["hidden_passed"], row["message"]))[:FOCI]


def select_letters(data, focus, bodies):
    fixed = set(dict(data["moves"]))
    trace = bodies[focus["message"]-1]["trace"]
    supplied = Counter(chain.from_iterable(body["trace"][:body["cut"]] for body in bodies))
    reached_anywhere = set(chain.from_iterable(body["trace"] for body in bodies)) - fixed
    influence = {int(x): count for x, count in focus["influence"].items()}
    reached = set(trace) - fixed
    early_hidden = sorted(reached_anywhere-supplied.keys(),
                          key=lambda x: (x not in reached, -influence.get(x, 0), x))
    rare = sorted(reached, key=lambda x: (supplied[x], -influence.get(x, 0), x))
    ordered = sorted(reached, key=lambda x: (-influence.get(x, 0), -trace.count(x), x))
    return sorted(list(dict.fromkeys(early_hidden[:3]+rare[:3]+ordered))[:SUSPECTS])


class Native:
    def __init__(self, data, key):
        self.n, self.a = data["n"], data["a"]
        self.function = ctypes.CDLL(str(rt.JOINT)).jr43_join
        integer = ctypes.c_int
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        bytes_ = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        self.function.argtypes = (integer, integer, integer, ints, ints, ints, ints, ints,
                                  bytes_, integer, integer, integer, integer,
                                  bytes_, integer, bytes_, integer, integer, ints)
        self.function.restype = None
        arguments = (data["sites"],
                     [-1 if x is None else x for x in chain.from_iterable(data["crib"])],
                     list(chain.from_iterable(data["ciphertext"])), list(map(len, data["crib"])),
                     key["q"])
        self.args = (self.n, self.a, len(data["crib"]),
                     *[np.asarray(value, dtype=np.intc) for value in arguments],
                     np.stack([coordinates(row) for row in key["T"]]))

    def matrix(self, focus, x, y, lhs, rhs, prefix_only=False):
        shape = (len(lhs), len(rhs))
        values = np.empty(shape, dtype=np.intc)
        self.function(*self.args, focus["message"]-1, focus["goal"], x, y,
                      lhs, len(lhs), rhs, len(rhs), prefix_only, values)
        return values

    def swaps(self, pairs):
        values = np.full((len(pairs), 8), self.n, dtype=np.uint8)
        if pairs:
            values[:, :2] = pairs
        return values


def incoming(data, root, key, focus, letters, baseline, archive):
    all_replay = Exhaustive(data, root, key)
    j = focus["message"]-1
    focus_data = data | {k: [data[k][j]] for k in ("crib", "ciphertext")}
    focused = Exhaustive(focus_data, root, key)
    options, counts = {}, {}
    for x in letters:
        archived = archive.get(str(x))
        if archived is not None:
            with np.load(rt.at(archived["scores"]), allow_pickle=False) as bank:
                coords, scores = bank["coords"], bank["scores"]
        else:
            coords, scores = all_replay.score(x)
        local_coords, local = focused.score(x)
        assert np.array_equal(coords, local_coords)
        supplied, hidden = np.divmod(scores, SCORE_BASE)
        changes = np.flatnonzero(np.any(coords != coordinates(key["T"][x]), axis=1))
        incumbent_floor = baseline[1]-PREFIX_SLACK
        best_alternative = int(supplied[changes].max()) if len(changes) else None
        band = min(incumbent_floor, best_alternative-PREFIX_SLACK) if len(changes) else incumbent_floor
        take = changes[supplied[changes] >= band]
        # Stable sparse move hashes spread tied choices across the deck.
        hash_order = coords[take].copy().view(np.uint64).ravel()
        hash_order = (hash_order ^ (hash_order >> 30)) * np.uint64(0xbf58476d1ce4e5b9)
        hash_order = (hash_order ^ (hash_order >> 27)) * np.uint64(0x94d049bb133111eb)
        hash_order ^= hash_order >> 31
        streams = (top(scores[take], WIDTH),
                   top(hidden[take]*SCORE_BASE+supplied[take], WIDTH),
                   top((local[take] % SCORE_BASE)*SCORE_BASE+supplied[take], WIDTH),
                   np.argsort(hash_order, kind="stable")[:WIDTH])
        chosen = list(dict.fromkeys(int(take[i]) for ranks in streams for i in ranks))
        options[x] = coords[chosen]
        counts[str(x)] = dict(legal=legal_count(data["n"], data["sites"], x), root=len(coords),
                              incumbent_band=int(np.count_nonzero(supplied[changes] >= incumbent_floor)),
                              prefix=len(take), prefix_floor=band, shortlist=len(chosen))
    return options, counts


def families(choices, swaps):
    for x, y in combinations(choices, 2):
        yield x, y, choices[x], choices[y]
    for x, lhs in choices.items():
        yield x, -1, lhs, swaps


def edit(key, n, x, y, left, right):
    updated = key | dict(q=key["q"][:], T=key["T"][:])
    updated["T"][x] = row_of(n, left)
    if y >= 0:
        updated["T"][y] = row_of(n, right)
    else:
        i, j = map(int, right[:2])
        updated["q"][i], updated["q"][j] = updated["q"][j], updated["q"][i]
    return updated


def expansions(matrix, count=2):
    values = matrix.reshape(-1)
    for i in top(values, count):
        a, b = divmod(int(i), matrix.shape[1])
        yield int(values[i]), a, b


def prefix_counterfactual(native, focus, groups, winning_id):
    leaders, winner_hits = [], None
    for x, y, lhs, rhs in groups:
        if not len(lhs) or not len(rhs):
            continue
        matrix = native.matrix(focus, x, y, lhs, rhs, prefix_only=True)
        leaders.extend((score, (x, y, i, j)) for score, i, j in expansions(matrix))
        if winning_id[:2] == (x, y):
            winner_hits = int(matrix[winning_id[2:]])
    leaders.sort(key=lambda row: -row[0])
    best, next_best = leaders[:2]
    return dict(winner_hits=winner_hits, top=best, runner_up=next_best,
                explained=(winner_hits == best[0] and best[1] == winning_id
                           and best[0]-next_best[0] >= SEPARATION))


def round_search(data, root, key, bodies, focus, archive, control):
    baseline = total(bodies)
    native = Native(data, key)
    suspects = select_letters(data, focus, bodies)
    choices, row_counts = incoming(data, root, key, focus, suspects, baseline, archive)
    swaps = native.swaps(focus["reset_pairs"])
    groups = list(families(choices, swaps))
    family_counts, supported, leaders = [], {x: set() for x in suspects}, []
    total_supplied = sum(body["cut"] for body in bodies)
    prefix_floor = baseline[1] - (0 if baseline[1] == total_supplied else PREFIX_SLACK)
    for x, y, lhs, rhs in groups:
        if not len(lhs) or not len(rhs):
            continue
        matrix = native.matrix(focus, x, y, lhs, rhs)
        passed = matrix >= 0
        live_left = np.flatnonzero(passed.any(axis=1))
        live_right = np.flatnonzero(passed.any(axis=0))
        supported[x].update(map(int, live_left))
        if y >= 0:
            supported[y].update(map(int, live_right))
        admissible = passed & (matrix % SCORE_BASE >= prefix_floor)
        family_counts.append(dict(rows=[x,y], pairs=matrix.size, window=int(passed.sum()),
                                  prefix_floor_kept=int(admissible.sum()), supported_left=len(live_left),
                                  supported_right=len(live_right)))
        matrix[~admissible] = -1
        for score, i, j in expansions(matrix):
            if score >= 0:
                leaders.append((score, (x, y, i, j),
                                edit(key, data["n"], x, y, lhs[i], rhs[j])))
    leaders.sort(key=lambda row: -row[0])
    for x in suspects:
        row_counts[str(x)]["window_supported"] = len(supported[x])
    metrics = dict(focus=focus["message"], blocked_at=focus["blocked"]["at"], goal=focus["goal"],
                   suspects=suspects, reset_swaps=len(swaps), row_counts=row_counts,
                   families=family_counts, before=baseline,
                   joint_prefix_floor=prefix_floor)
    if not leaders:
        return key, metrics | dict(status="NO_COMPATIBLE_PAIR")
    score, winner_id, winner = leaders[0]
    after = divmod(score, SCORE_BASE)
    runner = divmod(leaders[1][0], SCORE_BASE) if len(leaders) > 1 else None
    separated = runner is None or after[0]-runner[0] >= SEPARATION
    metrics.update(best=after, runner_up=runner, separated_hidden=separated)
    if after[0] <= baseline[0]:
        return key, metrics | dict(status="NO_HIDDEN_GAIN")
    checked = replay(data, winner)
    assert total(checked) == after and len(checked[focus["message"]-1]["trace"]) >= focus["goal"]
    metrics.update(status="REPAIRED", chosen_rows=[winner_id[0]]+(
        [winner_id[1]] if winner_id[1] >= 0 else []),
        renamed_slots=[i for i, (a, b) in enumerate(zip(key["q"], winner["q"], strict=True)) if a != b],
        after=after, after_bodies=[(body["hidden"], body["supplied"]) for body in checked])
    if control and separated:
        metrics["null_prefix_counterfactual"] = prefix_counterfactual(native, focus, groups, winner_id)
    return winner, metrics


def run(packet, root_path, proposal, destination, archive_path, mode):
    started = process_time()
    data, root, key = map(rt.read, (packet, root_path, proposal))
    archive = rt.read(archive_path)["rows"] if archive_path.name != "none" else {}
    assert all(not any(x is not None for x in body[body.index(None):]) for body in data["crib"]
               if None in body)
    base = replay(data, key)
    assert total(base)[1] == key["prefix_hits"]
    history = []
    for step in range(ROUNDS):
        bodies = replay(data, key)
        records = windows(data, root, key, bodies)
        queue = focus_queue(records)
        if not queue:
            history.append(dict(round=step+1, status="NO_BLOCK", windows=records))
            break
        for focus in queue:
            candidate, row = round_search(data, root, key, bodies, focus,
                                          archive if step == 0 else {}, mode.name == "control")
            history.append(row | dict(round=step+1, windows=records))
            if row["status"] == "REPAIRED":
                key = candidate
                break
        else:
            break
    after = replay(data, key)
    incumbent_path = destination.with_suffix(".incumbent.json")
    rt.write(incumbent_path, key | dict(prefix_hits=total(after)[1]))
    rt.write(destination, dict(rounds=history, before=total(base), after=total(after),
                               proposal=rt.pin(incumbent_path), cpu_s=process_time()-started))


def check(destination):
    """Enumerate every legal two-edit key independently on complete small banks."""
    n = 7
    readers = [0, 2, 4]
    all_rows = list(permutations(range(n)))
    banks = {x: [list(row) for row in all_rows if legal(row, x, readers, "L1249", n)]
             for x in range(len(readers))}
    report = []
    for seed in range(174401, 174405):
        rng = Random(seed)
        reset = rng.sample(range(n), n)
        text = [[rng.randrange(len(readers)) for _ in range(15)] for _ in range(3)]
        plant = [rng.choice(banks[x]) for x in banks]
        cipher = encrypt(text, reset, plant, readers)
        crib = [body[:6]+[None]*9 for body in text]
        data = dict(n=n, a=len(readers), sites=readers, crib=crib, ciphertext=cipher, moves=[])
        key = dict(T=[rng.choice(banks[x]) for x in banks], q=reset)
        baseline = replay(data, key)
        j = next(i for i, row in enumerate(baseline) if row["blocked"])
        focus = dict(message=j+1, goal=min(15, baseline[j]["blocked"]["at"]+1+LOOKAHEAD))
        native = Native(data, key)
        options = {x: np.stack([coordinates(row) for row in banks[x] if row != key["T"][x]])
                   for x in (1, 2)}
        name_pairs = list(combinations(range(n), 2))
        for x, y, lhs, rhs in families(options, native.swaps(name_pairs)):
            matrix = native.matrix(focus, x, y, lhs, rhs)
            known = native.matrix(focus, x, y, lhs, rhs, prefix_only=True)
            independent = np.full(matrix.shape, -1, dtype=np.intc)
            for i, left in enumerate(lhs):
                for k, right in enumerate(rhs):
                    physical = replay(data, edit(key, n, x, y, left, right))
                    hidden, supplied = total(physical)
                    assert known[i, k] == supplied
                    if len(physical[j]["trace"]) >= focus["goal"]:
                        independent[i, k] = hidden*SCORE_BASE+supplied
            assert np.array_equal(independent, matrix)
            passed, matched = independent >= 0, matrix >= 0
            assert np.array_equal(passed.any(axis=0), matched.any(axis=0))
            assert np.array_equal(passed.any(axis=1), matched.any(axis=1))
            assert list(expansions(independent)) == list(expansions(matrix))
            report.append(dict(seed=seed, rows=[x,y], full_pairs=matrix.size,
                               compatible=int(matched.sum()), best=int(matrix.max()),
                               row_support=[int(matched.any(axis=1).sum()),
                                            int(matched.any(axis=0).sum())]))
    assert all(any(row["compatible"] for row in report if (row["rows"][1] == -1) == swap)
               for swap in (False, True))
    rt.write(destination, dict(status="PASS", laws="L1249", cards=n, checks=report))

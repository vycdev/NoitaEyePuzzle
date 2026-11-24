"""Conflict-guided two-row proposal changes with fixed reset names."""
from collections import Counter
from itertools import combinations
import ctypes
import numpy as np

from ft1578_runtime import read, write
from hf1715_rerank import MENU, Routes, promote
from ss1686_moves import adapter, prefix_hits, used_rows

PAIR_CAP = 65
CONFLICT_ROWS = 14
PATH_ALTERNATIVES = 24
STORED_ALTERNATIVES = 24
SWEEPS = 2


def settings():
    return dict(cap_awake_seconds=PAIR_CAP, max_rows=CONFLICT_ROWS,
                live_glyph_path_alternatives=PATH_ALTERNATIVES,
                stored_alternatives=STORED_ALTERNATIVES, max_sweeps=SWEEPS,
                visit="Rank by broken glyph intervals and reset replay conflicts; prefer shorter intervals.",
                choices="Rank legal root-admissible rows by anchored glyph votes, "
                        "then include stored alternatives.",
                adoption="Keep reset names fixed. Test every pair of selected rows and all row combinations "
                         "within each pair. Adopt only the largest strict supplied replay gain, "
                         "with deterministic first-encounter ties.",
                fallthrough="Keep v3 on caps or absent gains, then use the inherited engine and exact repair. "
                            "Full supplied matches bypass the pair step.")


def replay_conflicts(packet, guess):
    n = packet["n"]
    adapted = adapter(packet)
    misses = []
    for m, (text, cipher) in enumerate(zip(adapted["crib"], adapted["ciphertext"], strict=True)):
        deck = guess["q"]
        last = {}
        for i, (letter, glyph) in enumerate(zip(text, cipher, strict=True)):
            got = deck[packet["sites"][letter]]
            if got != glyph:
                start = last.get(glyph, 0)
                misses.append(dict(message=m, at=i, reset_rows=sorted(set(text[:i])),
                                   interval_rows=sorted(set(text[start:i]))))
            last[glyph] = i
            deck = [deck[(old+1) % n] for old in guess["T"][letter]]
    return misses


def broken_intervals(routes, pushes):
    observed = routes.origins.copy()
    for actions in routes.actions.T:
        observed = pushes[actions, observed]
    return observed != routes.targets


def row_details(packet, truth, guess):
    rows = [x for x, (old, planted) in enumerate(zip(guess["T"], truth["T"], strict=True))
            if old != planted]
    used = set(used_rows(packet))
    full = {x for body in truth["plaintext"] for x in body[:-1]}
    conflicts = replay_conflicts(packet, guess)
    return dict(supplied_hits=prefix_hits(packet, guess),
                reset_names_wrong=sum(a != b for a, b in zip(guess["q"], truth["q"], strict=True)),
                wrong_rows=rows, wrong_whole_rows=sorted(full.intersection(rows)),
                wrong_supplied_rows=sorted(used.intersection(rows)),
                wrong_rows_absent_from_menu=[x for x in rows if truth["T"][x] not in guess["rankings"][x]],
                wrong_whole_rows_absent_from_menu=[
                    x for x in rows if x in full and truth["T"][x] not in guess["rankings"][x]],
                conflicts=conflicts,
                wrong_row_conflicts={x: dict(reset=sum(x in row["reset_rows"] for row in conflicts),
                                             interval=sum(x in row["interval_rows"] for row in conflicts))
                                     for x in rows})


def oracle(packet_path, root_path, guess_path, truth_path, receipt, folder):
    packet, root, guess, truth = map(read, (packet_path, root_path, guess_path, truth_path))
    info = row_details(packet, truth, guess)
    information = []
    n = packet["n"]
    for x, y in combinations(info["wrong_rows"], 2):
        rows = guess["T"].copy()
        rows[x], rows[y] = truth["T"][x], truth["T"][y]
        hits = prefix_hits(packet, dict(q=guess["q"], T=rows))
        information.append(dict(rows=[x, y], supplied_hits=hits,
                                in_supplied=x in info["wrong_supplied_rows"] and
                                            y in info["wrong_supplied_rows"]))
    information.sort(key=lambda item: (-item["supplied_hits"], not item["in_supplied"], item["rows"]))
    trials = [item for item in information if item["in_supplied"]][:6]
    for item in trials:
        x, y = item["rows"]
        masks = root["root_domains"].copy()
        rows = guess["T"].copy()
        menus = guess["rankings"].copy()
        for letter in (x, y):
            row = rows[letter] = truth["T"][letter]
            menus[letter] = promote([], row, menus[letter], guess["menu_counts"][letter])
            for i, old in enumerate(row, letter*n):
                bit = 1 << ((old+1) % n)
                assert masks[i] & bit
                masks[i] = bit
        name = f"{x}-{y}"
        write(folder / f"{name}.root.json", root | dict(root_domains=masks))
        write(folder / f"{name}.proposal.json", guess | dict(T=rows, rankings=menus,
                                                               prefix_hits=item["supplied_hits"]))
    write(receipt, info | dict(all_pairs_direct=information, oracle_trials=trials))


def int_array(value):
    return np.ascontiguousarray(value, dtype=np.intc)


class PairScores:
    def __init__(self, packet, names, binary):
        supplied = adapter(packet)
        self.n, self.a = packet["n"], packet["a"]
        self.crib = int_array([x for row in supplied["crib"] for x in row])
        self.cipher = int_array([x for row in supplied["ciphertext"] for x in row])
        self.cuts = int_array(list(map(len, supplied["crib"])))
        self.names, self.readers = int_array(names), int_array(packet["sites"])
        self.library = ctypes.CDLL(str(binary))
        self.score = self.library.lp1722_scores
        pointer = np.ctypeslib.ndpointer(dtype=np.intc, flags="C_CONTIGUOUS")
        self.score.argtypes = [ctypes.c_int]*3 + [pointer]*6 + [ctypes.c_int]*2 + [pointer]*2 + [
            ctypes.c_int]*3 + [pointer]
        self.score.restype = None

    def matches(self, rows, x, y, left, right, floor):
        out = np.empty((len(left), len(right)), dtype=np.intc)
        self.score(self.n, self.a, len(self.cuts), self.crib, self.cipher, self.cuts, self.names,
                   self.readers, rows, x, y, left, right, len(left), len(right), floor, out)
        return out


def active_rows(packet, guess, routes, pushes):
    counts = Counter()
    broken = broken_intervals(routes, pushes)
    for actions in routes.actions[broken]:
        letters = set(actions) - {packet["a"]}
        for letter in letters:
            counts[int(letter)] += 1 / len(letters)
    for conflict in replay_conflicts(packet, guess):
        for letter in conflict["interval_rows"]:
            counts[letter] += 1 / max(1, len(conflict["interval_rows"]))
        for letter in conflict["reset_rows"]:
            counts[letter] += 1 / max(1, len(conflict["reset_rows"])) / 8
    for letter in dict(packet["moves"]):
        counts.pop(letter, None)
    return sorted(counts, key=lambda x: (-counts[x], x))[:CONFLICT_ROWS], int(broken.sum())


def live_options(row, routes, pushes, pulls, rows, domains, soft, readers, rank, n, a):
    # The complete native menu is sorted with legal root domains and glyph votes.
    votes = routes.evidence(row, pushes, pulls, n)[0]
    scale = 1 + votes.sum()
    weights = votes / scale
    weights += np.tanh(np.log(np.maximum(soft[row], 1e-250)) / 10) / (32*n*scale)
    weights[np.arange(n), rows[row]] += 1 / (16*n*scale)
    weights[~domains[row]] = -16
    ranked = np.empty((MENU, n), dtype=np.intc)
    count = ctypes.c_int()
    size = rank(n, int(row), readers, a, np.exp(weights), MENU, 0, 0,
                np.empty(0, dtype=np.intc), ranked, ctypes.byref(count))
    assert size == min(MENU, count.value)
    ranked = ranked[:size]
    return ranked[domains[row, np.arange(n), ranked].all(axis=1)].tolist(), count.value


def pair(packet_path, root_path, guess_path, soft_path, rank_path, native_path, output, receipt):
    from ms1705_worker import restrict
    import wt1694_solver as original

    restrict(packet_path, root_path, guess_path, soft_path, rank_path, native_path,
             output, receipt, output.with_suffix(".json.tmp"), receipt.with_suffix(".json.tmp"))
    packet, root, guess = map(read, (packet_path, root_path, guess_path))
    n, a = packet["n"], packet["a"]
    width = sum(x is not None for body in packet["crib"] for x in body)
    before = guess["prefix_hits"]
    assert before == prefix_hits(packet, guess)
    if before == width:
        write(output, guess)
        write(receipt, dict(status="FULL_PREFIX", before=before, after=before, sweeps=[]))
        return
    original.BINARY = rank_path
    rank = original.NativeRanking().rank
    with np.load(soft_path, allow_pickle=False) as data:
        soft = data["moves"]
    scorer = PairScores(packet, guess["q"], native_path)
    routes = Routes(packet, guess["q"])
    hits, history = before, []
    domains = np.asarray([[(mask >> ((old+1) % n)) & 1 for old in range(n)]
                          for mask in root["root_domains"][:a*n]], dtype=bool).reshape(a, n, n)
    readers = int_array(packet["sites"])
    for _ in range(SWEEPS):
        rows = int_array(guess["T"])
        pulls = np.vstack(((rows+1) % n, np.arange(n)))
        pushes = np.argsort(pulls, axis=1)
        candidates, broken = active_rows(packet, guess, routes, pushes)
        menus = guess["rankings"].copy()
        options = {}
        for row in candidates:
            # The broken intervals prioritize rows. All anchored glyph votes rank alternatives.
            ranked, count = live_options(row, routes, pushes, pulls, rows, domains, soft,
                                         readers, rank, n, a)
            assert count == guess["menu_counts"][row]
            menus[row] = promote(ranked, rows[row].tolist(), menus[row], count)
            current = tuple(rows[row])
            archived = guess["rankings"][row][:STORED_ALTERNATIVES+1]
            pool = dict.fromkeys(map(tuple, (*ranked[:PATH_ALTERNATIVES], *archived)))
            options[row] = int_array([choice for choice in pool if choice != current and
                                      domains[row, np.arange(n), choice].all()])
        best, winner, tested = hits, None, 0
        for x, y in combinations(candidates, 2):
            left, right = options[x], options[y]
            if not len(left) or not len(right):
                continue
            result = scorer.matches(rows, x, y, left, right, best+1)
            tested += result.size
            i, j = np.unravel_index(result.argmax(), result.shape)
            if result[i, j] > best:
                best = int(result[i, j])
                winner = (x, y, left[i].tolist(), right[j].tolist())
            if best == width:
                break
        history.append(dict(rows=candidates, broken_intervals=broken, pair_variants=tested,
                            best=best, changed=list(winner[:2]) if winner else []))
        if winner is None:
            break
        x, y, left, right = winner
        rows[x], rows[y] = left, right
        for row in (x, y):
            menus[row] = promote(menus[row], rows[row].tolist(), guess["rankings"][row],
                                 guess["menu_counts"][row])
        guess = guess | dict(T=rows.tolist(), rankings=menus, prefix_hits=best)
        assert prefix_hits(packet, guess) == best
        hits = best
        if hits == width:
            break
    write(output, guess)
    write(receipt, dict(status="IMPROVED" if hits > before else "UNCHANGED", before=before,
                        after=hits, sweeps=history))

"""Exact Separator replay, alternating neighborhoods and answer-independent naming."""
import ctypes as ct
from resource import RUSAGE_CHILDREN, getrusage
import subprocess

from dr2012_model import CELLS, LENGTHS, N, SPACE, make_key, replay, trace
from ft1578_runtime import awake, pin
from md2062_model import cpu, left, literal, support, swap
from pr2058_frames import word_legal
from sd2065_build import MODELS, READER
from sd2065_probe import wire


def alternate(native, deck, move, cpu_end, awake_end):
    """Take the best strict improvement in each full sweep, move edits first."""
    value = initial = native.score(deck, move)
    assert value >= 0 or move == list(range(len(move)))
    flags = (("move", 1), ("deck", 2))
    path, terminal = [], {}
    evaluations = 0
    turn = 0
    while value:
        kind, flag = flags[turn]
        scores = (ct.c_int * len(native.pairs))()
        count = native.dll.em_sweep(native.handle, native.deck_array(*deck), native.move_array(*move),
                                    flag, cpu_end, awake_end, scores)
        evaluations += count
        if count != len(scores):
            stop = "time-cap"
            break
        best = min(s for s in scores if s >= 0)
        if value < 0 or best < value:
            index = list(scores).index(best)
            a, b = native.pairs[index]
            if kind == "move":
                move = left(move, a, b)
            else:
                deck = swap(deck, a, b)
            assert native.score(deck, move) == best
            value = best
            path.append(dict(edit=kind, pair=[a, b], score=value, support=len(support(move))))
            terminal.clear()
        else:
            terminal[kind] = dict(lowest_neighbor=best, equal_neighbors=list(scores).count(value))
            if len(terminal) == 2:
                stop = "local-minimum"
                break
        turn = 1 - turn
    else:
        stop = "score-zero"
    return dict(initial_score=initial, final_score=value, stop=stop,
                evaluations=evaluations, path=path, terminal=terminal, deck=deck, move=move)


def child_cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def name_result(stem, packet, result, cpu_budget, awake_end):
    glyphs, space = packet["glyphs"], packet["space"]
    deck, move = result["deck"], result["move"]
    cpu_start = cpu()
    exact, bank, paths = literal(glyphs, deck, move, space)
    assert exact == result["final_score"]
    lookup = {site: name for name, site in enumerate(bank)}
    covered = sum(site in lookup for row in paths for site in row)
    key = selected = naming = None
    if exact == 0:
        key = make_key(deck, 1, bank, move)
        unnamed = [[lookup[p] for p in row] for row in paths]
        assert word_legal(unnamed) and replay(key, unnamed, glyphs) == LENGTHS
        remaining = cpu_budget - (cpu() - cpu_start)
        if remaining > 0:
            selected, naming = name_move(stem, packet, deck, move, remaining, awake_end)
    return dict(legal_key=key, selected=selected, naming=naming, coverage=covered,
                cpu_s=round(cpu() - cpu_start + (naming["cpu_s"] if naming else 0), 6))


def name_move(stem, packet, deck, move, budget, awake_end):
    glyphs, space = packet["glyphs"], packet["space"]
    inp, out, err = [stem.with_suffix(suffix) for suffix in (".in", ".out", ".log")]
    inp.write_text(wire([
        [2, 1, packet["naming_seed"], budget, awake_end],
        deck, *([len(row), *row] for row in glyphs), [space, 0], move, ["N", 0],
    ]))
    before = child_cpu()
    with inp.open() as stdin, out.open("w") as stdout, err.open("w") as stderr:
        subprocess.run([str(READER), *map(str, MODELS)], stdin=stdin, stdout=stdout, stderr=stderr,
                       check=True, timeout=awake_end - awake())
    used = child_cpu() - before
    lines = out.read_text().splitlines()
    candidate, best = None, -float("inf")
    for i, line in enumerate(lines):
        if not line.startswith("exact "):
            continue
        witness, cells, rank = lines[i + 1].split()
        assert witness == "witness" and int(cells) == CELLS and float(rank) > best
        reset, sites, pull = [list(map(int, row.split())) for row in lines[i + 2:i + 5]]
        assert reset == deck and pull == move and sites[SPACE] == space
        key = make_key(deck, 1, sites, move)
        plain = trace(key, glyphs)
        assert word_legal(plain) and replay(key, plain, glyphs) == LENGTHS
        best = float(rank)
        candidate = dict(key=key, plain=plain)
    return candidate, dict(cpu_s=round(used, 6), input=pin(inp), output=pin(out), log=pin(err))


def load_scorer(path):
    from md2062_model import load_native
    dll = load_native(path)
    dll.em_sweep.argtypes = dll.md_sweep.argtypes
    dll.em_sweep.restype = ct.c_int
    return dll


def audit_alternation(dll, awake_end):
    """Compare the alternating wrapper with literal finite neighborhoods."""
    from itertools import combinations
    from random import Random

    from md2062_model import Native

    rng = Random(2065)
    cards, readers, space, word = 9, 3, 4, 5
    pairs = list(combinations(range(cards), 2))
    count = accepted = 0
    for _ in range(20):
        glyphs = [[rng.randrange(cards) for _ in range(12)] for _ in range(3)]
        deck = rng.sample(range(cards), cards)
        move = swap(list(range(cards)), 0, 1)

        def score(d, m):
            return literal(glyphs, d, m, space, readers=readers, word=word, brute=True)[0]

        value = score(deck, move)
        with Native(dll, glyphs, cards, space, readers=readers, word=word) as native:
            found = alternate(native, deck, move, float("inf"), awake_end)
        path = iter(found["path"])
        step = next(path, None)
        empty = set()
        turn = 0
        while value:
            kind = ("move", "deck")[turn]
            neighbors = [(deck, left(move, *p)) if kind == "move" else (swap(deck, *p), move)
                         for p in pairs]
            scores = [score(*neighbor) for neighbor in neighbors]
            count += len(scores)
            best = min(v for v in scores if v >= 0)
            if best < value:
                choice = scores.index(best)
                assert step is not None and (step["edit"], step["pair"], step["score"]) == (
                    kind, list(pairs[choice]), best)
                step = next(path, None)
                value = best
                deck, move = neighbors[choice]
                accepted += 1
                empty.clear()
            else:
                empty.add(kind)
                if len(empty) == 2:
                    break
            turn = 1 - turn
        assert (step, deck, move, value) == (None, found["deck"], found["move"], found["final_score"])
    return dict(trajectories=20, neighbor_comparisons=count, accepted_edits=accepted)

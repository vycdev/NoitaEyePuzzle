"""Physical verification for the projected window puzzle, without letter names."""
from collections import defaultdict
from itertools import pairwise

from wd2007_model import charts_for, inverse

def physical_states(packet, deck, move, schedule):
    """Replay a push of each card, independent of the solver's pull updates."""
    n = packet["n"]
    push = inverse(move)
    reset = inverse(deck)
    states = []
    for flags in schedule:
        body = [reset]
        for space in flags:
            old = [(site - 1) % n for site in body[-1]]
            body.append([push[site] for site in old] if space else old)
        states.append(body)
    return states

def visible_cells(packet, windows):
    per_body = [set() for _ in packet["lengths"]]
    for i, j, depth in packet["opening_pairs"]:
        for body in (i, j):
            per_body[body].update(range(depth + 1))
    for i, s, j, t, width in windows:
        per_body[i].update(range(s, s + width))
        per_body[j].update(range(t, t + width))
    return per_body

def verify(packet, windows, witness, lower, upper, max_word):
    n, lengths = packet["n"], packet["lengths"]
    deck, move, schedule = (witness[k] for k in ("deck", "move", "schedule"))
    if any(sorted(row) != list(range(n)) for row in (deck, move)):
        return False
    if not lower <= sum(a != b for a, b in enumerate(move)) <= upper:
        return False
    if list(map(len, schedule)) != lengths:
        return False
    for flags in schedule:
        age = 0
        for flag in flags:
            if flag == 1 and age >= 1:
                age = 0
            elif flag == 0 and age < max_word:
                age += 1
            else:
                return False
    glyphs = packet["glyphs"]
    for i, j, depth in packet["opening_pairs"]:
        if (schedule[i][:depth] != schedule[j][:depth] or
                schedule[i][depth] + schedule[j][depth] > 1):
            return False
    states = physical_states(packet, deck, move, schedule)
    for i, visible in enumerate(visible_cells(packet, windows)):
        for t in visible:
            if glyphs[i][t] is None or (states[i][t][glyphs[i][t]] == 0) != bool(schedule[i][t]):
                return False
            if t + 1 in visible and glyphs[i][t] == glyphs[i][t + 1]:
                return False
    for i, s, j, t, width in windows:
        for d in range(width):
            if (schedule[i][s + d] != schedule[j][t + d] or
                    states[i][s + d][glyphs[i][s + d]] != states[j][t + d][glyphs[j][t + d]]):
                return False
    return True

def audit_word(packet, witness):
    """Compare every entry-map value against a separate push replay."""
    windows = packet["windows"]
    deck, move, schedule = (witness[k] for k in ("deck", "move", "schedule"))
    states = physical_states(packet, deck, move, schedule)
    charts = charts_for(move, schedule, windows)
    reset_position = inverse(deck)
    forks = {(i, j): depth for i, j, depth in packet["opening_pairs"]}
    mapped, cells, distinct = 0, 0, 0
    for (i, s, j, t, width), chart in zip(windows, charts, strict=True):
        left, right = states[i][s], states[j][t]
        complete = [inverse(right)[p] for p in left]
        assert complete == [deck[chart[reset_position[g]]] for g in range(len(deck))]
        # Explicitly strip the common fork prefix from both words.
        f = forks[i, j]
        assert states[i][f] == states[j][f]
        legs = []
        for flags in (schedule[i][f:s], schedule[j][f:t]):
            state = list(range(len(deck)))
            for flag in flags:
                advanced = state[1:] + state[:1]
                state = [advanced[src] for src in move] if flag else advanced
            legs.append(state)
        lword, rword = legs
        qf = inverse(states[i][f])
        across = [qf[rword[p]] for p in inverse(lword)]
        assert complete == [across[states[i][f][g]] for g in range(len(deck))]
        a, b = packet["glyphs"][i][s:s + width], packet["glyphs"][j][t:t + width]
        assert all(complete[g] == h for g, h in zip(a, b, strict=True))
        mapped += len(deck)
        cells += width
        distinct += len(set(zip(a, b, strict=True)))
    return mapped, cells, distinct

def ladder(packet):
    forks = {(i, j): depth for i, j, depth in packet["opening_pairs"]}
    numbered = list(enumerate(packet["windows"], 1))
    return [index for index, _ in sorted(numbered,
        key=lambda item: (item[1][1] + item[1][3] - 2 * forks[item[1][0], item[1][2]], item[0]))]

def windows_at(packet, indices):
    return [packet["windows"][index - 1] for index in indices]

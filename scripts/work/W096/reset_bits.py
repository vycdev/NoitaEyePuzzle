"""Allow one initial bit per body while keeping a shared checksum reset residue."""

from collections import Counter, defaultdict
from itertools import combinations, product
import json
import time

import audit
from global_frontier import block_minimum, histogram_minimum, project
from joint import (CPU_BUDGET, OUT, all_solutions, complete, csv_bodies, eliminate, expand_low_pivots,
                   load_bodies, save)
from null_cost import groups_of_ties


def system(words, bias, modulus, symbols):
    states, masks = [], []
    incoming, leaving = [], []
    groups = defaultdict(list)
    independently = []
    for i, word in enumerate(words):
        checksum = 0
        reset = (1 << (symbols + i - 1)) if i else 0
        mask = reset
        for depth in range(len(word) + 1):
            position = len(states)
            groups[checksum].append(position)
            states.append(checksum)
            masks.append(mask)
            incoming.append(word[depth - 1] if depth else None)
            leaving.append(word[depth] if depth < len(word) else None)
            prefix = word[:depth]
            assert checksum == (sum(prefix) - depth * bias) % modulus
            names = {c for c, count in Counter(prefix).items() if count & 1}
            if i:
                names.add(symbols + i - 1)
            assert mask == sum(1 << c for c in names)
            independently.append(names)
            if depth < len(word):
                checksum = (checksum + word[depth] - bias) % modulus
                mask ^= 1 << word[depth]
    pairs = sorted((u, v) for group in groups.values() for u, v in combinations(group, 2)
                   if (incoming[u] is not None and incoming[u] == leaving[v])
                   or (incoming[v] is not None and incoming[v] == leaving[u]))
    arrivals, departures = defaultdict(list), defaultdict(list)
    for i, r in enumerate(states):
        if incoming[i] is not None:
            arrivals[r, incoming[i]].append(i)
        if leaving[i] is not None:
            departures[r, leaving[i]].append(i)
    checked = {(min(u, v), max(u, v)) for key, listed in arrivals.items()
               for u in listed for v in departures.get(key, ())}
    assert set(pairs) == checked
    split = {states[u] for u, _ in pairs}
    equalities = [(u, v, 1) for u, v in pairs]
    merged = equalities + [(ids[0], v, 0) for r, ids in groups.items() if r not in split for v in ids[1:]]
    rows = [(masks[u] ^ masks[v], rhs) for u, v, rhs in merged]
    direct = [(independently[u] ^ independently[v], rhs, (u, v)) for u, v, rhs in merged]
    assert rows == [(sum(1 << k for k in terms), rhs) for terms, rhs, _ in direct]
    return states, masks, pairs, rows, direct


def literal(words, flips, initial, bias, modulus):
    table, inverse = {}, {}
    states = {(0, b) for b in initial}
    for word, bit in zip(words, initial):
        state = (0, bit)
        for glyph in word:
            target = ((state[0] + glyph - bias) % modulus, (state[1] + flips[glyph]) % 2)
            if table.setdefault((state, glyph), target) != target:
                return None, None
            if inverse.setdefault((target, glyph), state) != state:
                return None, None
            states.add(target)
            state = target
    if table.keys() & inverse.keys():
        return None, None
    return sorted(states), table


def controls():
    counts = Counter()
    options = [(a, b) for a, b in product(range(3), repeat=2) if a != b]
    for words in product(options, repeat=3):
        for bias in range(3):
            residues, masks, pairs, rows, independent = system(words, bias, 3, 3)
            minimum = len(set(residues)) + len({residues[u] for u, _ in pairs})
            fit = set(all_solutions(rows, 5))
            seen = set()
            least = None
            for values in product((0, 1), repeat=5):
                states, _ = literal(words, values[:3], (0, *values[3:]), bias, 3)
                counts['flip_reset_schedules'] += 1
                if states is not None:
                    least = min(least, len(states)) if least is not None else len(states)
                    if len(states) == minimum:
                        seen.add(values)
            assert fit == seen
            if not fit:
                audit.xor_contradiction(independent, eliminate(rows, 5))
            untied = project(groups_of_ties(residues, pairs, masks), rows[:len(pairs)], 5)
            if untied is not None:
                _, free, groups = untied
                cost, _ = block_minimum(groups, len(free), float('inf'))
                assert cost == histogram_minimum(groups, len(free), float('inf')) == least - minimum
            else:
                assert least is None
            counts['three_body_cases'] += 1
    return dict(counts)


def main():
    start = time.process_time()
    tiny = controls()
    names = ('screen', 'frontier', 'local', 'grouped', 'classes', 'occupancy', 'boundary', 'compact',
             'null_cost', 'global_frontier')
    earlier = {name: json.loads((OUT / (name + '.json')).read_text()) for name in names}
    deadline = start + min(150, CPU_BUDGET - sum(r['cpu_seconds'] for r in earlier.values()))
    words = csv_bodies()
    assert words == load_bodies()
    residues, masks, pairs, rows, independent = system(words, 83, 101, 83)
    minimum = len(set(residues)) + len({residues[u] for u, _ in pairs})
    assert minimum == earlier['screen']['outcomes'][0]['state_cap'] == 141
    size = 83 + len(words) - 1
    cap = eliminate(rows, size)
    result = {'checks': tiny, 'prefix_positions': len(residues), 'conflicts': len(pairs),
              'ties': len(rows) - len(pairs), 'state_cap': cap}
    if cap['status'] == 'UNSAT':
        audit.xor_contradiction(independent, cap)
    unrestricted = project(groups_of_ties(residues, pairs, masks), rows[:len(pairs)], size)
    if unrestricted is not None:
        pivots, free, groups = unrestricted
        result['unrestricted_free_bits'] = len(free)
        try:
            extra, choices = block_minimum(groups, len(free), deadline)
            assert extra == histogram_minimum(groups, len(free), deadline)
        except TimeoutError:
            result['frontier'] = 'UNKNOWN'
        else:
            result['frontier'] = minimum + extra
            result['completion_tests'] = []
            for k, packed in enumerate(choices):
                initial = sum(column for i, column in enumerate(free) if packed & (1 << i))
                answer = expand_low_pivots(pivots, initial)
                values = [(answer >> i) & 1 for i in range(size)]
                flips, resets = values[:83], [0, *values[83:]]
                states, observed = literal(words, flips, resets, 83, 101)
                assert len(states) == result['frontier']
                found = complete(states, observed, flips, 83, 101, 30, min(deadline, time.process_time() + 4), 50000)
                result['completion_tests'].append(dict(found, representative=k))
                if found['status'] != 'SAT':
                    continue
                table = result['completion_tests'][-1].pop('rows')
                starts = [(0, bit) for bit in resets]
                replay = audit.replay(states, table, words, 101, 83, 30, observed, flips, starts)
                assert replay['reached'] == len(states)
                result['witness'] = {'rows': table, 'states': states, 'reset_bits': resets,
                                     'flips': flips, 'replay': replay}
                break
    save('reset_bits', dict(result, cpu_seconds=time.process_time() - start))
    print({k: v for k, v in result.items() if k != 'witness'})


if __name__ == '__main__':
    main()

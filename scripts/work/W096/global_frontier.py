"""Count the shared-flip state frontier at each common bias by two methods."""

from collections import Counter
import json
import random
import time

import audit
from classes import reduced
from joint import (CPU_BUDGET, OUT, W071_RECEIPT, build_constraints, comparisons, complete,
                   csv_bodies, eliminate, expand_low_pivots, graph_from_prefixes, literal_machine,
                   load_bodies, low_pivots, quotient, save, shallow_words, trie)
from null_cost import groups_of_ties, prefix_terms


def block_minimum(groups, width, deadline, limit=8):
    low_width = min(width, 16)
    span = 1 << low_width
    low_mask = span - 1
    full = (1 << span) - 1
    truth = {0: 0}
    columns = []
    for i in range(low_width):
        run = 1 << i
        if span < 8:
            pattern = (1 << run) - 1
            column = sum(pattern << offset for offset in range(run, span, 2 * run))
        elif i < 3:
            column = int.from_bytes(bytes([(0xAA, 0xCC, 0xF0)[i]]) * (span // 8), 'little')
        else:
            size = run // 8
            column = int.from_bytes((bytes(size) + b'\xff' * size) * (span // (2 * run)), 'little')
        columns.append(column)
    split_terms = []
    for terms in groups:
        split_terms.append([])
        for mask, sign in terms:
            inside = mask & low_mask
            if inside not in truth:
                characteristic = 0
                submask = inside
                while submask:
                    bit = submask & -submask
                    characteristic ^= columns[bit.bit_length() - 1]
                    submask ^= bit
                truth[inside] = characteristic
            split_terms[-1].append((truth[inside], mask >> low_width, sign))
    best = len(groups) + 1
    selected = []
    for outer in range(1 << (width - low_width)):
        if time.process_time() >= deadline:
            raise TimeoutError
        planes = []
        for terms in split_terms:
            carry = 0
            for yes, weight, sign in terms:
                toggle = (bin(outer & weight).count('1') + sign) % 2
                carry |= full ^ yes if toggle else yes
            for i, current in enumerate(planes):
                planes[i] ^= carry
                carry &= current
                if not carry:
                    break
            if carry:
                planes.append(carry)
        eligible = full
        score = 0
        for i in range(len(planes) - 1, -1, -1):
            low = eligible & ~planes[i]
            if low:
                eligible = low
            else:
                score |= 1 << i
        if score < best:
            best, selected = score, []
        if score == best:
            while eligible and len(selected) < limit:
                bit = eligible & -eligible
                selected.append((outer << low_width) | (bit.bit_length() - 1))
                eligible ^= bit
    return best, selected


def histogram_minimum(groups, width, deadline):
    """Count assignments that leave a residue unsplit via its affine kernel."""
    numerals = [1 << i for i in range(width)]
    count = bytearray(1 << width)
    constant = 0
    for rows in groups:
        if time.process_time() >= deadline:
            raise TimeoutError
        pivots = low_pivots(sorted(rows))
        if pivots is None:
            continue
        if not pivots:
            constant += 1
            continue
        current = expand_low_pivots(pivots, 0)
        deltas = [current ^ expand_low_pivots(pivots, coord) for coord in numerals if coord not in pivots]
        count[current] += 1
        for i in range(1, 1 << len(deltas)):
            if i % 16384 == 0 and time.process_time() >= deadline:
                raise TimeoutError
            current ^= deltas[(i & -i).bit_length() - 1]
            count[current] += 1
    return len(groups) - constant - max(count)


def project(groups, equations, width):
    pivots = low_pivots(equations)
    if pivots is None:
        return None
    free = [1 << i for i in range(width) if (1 << i) not in pivots]
    packed = {coord: 1 << i for i, coord in enumerate(free)}
    compressed = []
    for group in groups:
        terms = set()
        for original in group:
            mask, sign = reduced(original, 0, pivots, preserve_free=True)
            compact = 0
            while mask:
                coord = mask & -mask
                compact |= packed[coord]
                mask ^= coord
            terms.add((compact, sign))
        compressed.append(terms)
    return pivots, free, compressed


def oracle(groups, width):
    return min(sum(any((bin(value & mask).count('1') + sign) % 2 for mask, sign in group)
                   for group in groups) for value in range(1 << width))


def controls():
    checked = Counter()
    rng = random.Random(98701)
    cases = []
    for words in shallow_words():
        nodes = trie(words)
        _, _, masks = prefix_terms(nodes)
        for bias in range(3):
            residues, pairs, _, _ = build_constraints(nodes, bias, 3)
            equations = [(masks[u] ^ masks[v], 1) for u, v in pairs]
            prepared = project(groups_of_ties(residues, pairs, masks), equations, 3)
            checked['f3_tries'] += 1
            if prepared is not None:
                _, free, groups = prepared
                cases.append((len(free), groups))
    for _ in range(64):
        groups = [{(rng.randrange(256), rng.randrange(2)) for _ in range(rng.randrange(6))}
                  for _ in range(rng.randrange(2, 15))]
        cases.append((8, groups))
        checked['random_systems'] += 1
    for width, groups in cases:
        exact, choices = block_minimum(groups, width, float('inf'))
        assert exact == histogram_minimum(groups, width, float('inf')) == oracle(groups, width)
        for value in choices:
            assert sum(any((bin(value & mask).count('1') + sign) % 2 for mask, sign in group)
                       for group in groups) == exact
        checked['counted_cases'] += 1
    return dict(checked)


def main():
    start = time.process_time()
    checked = controls()
    print(checked, flush=True)
    names = ('screen', 'frontier', 'local', 'grouped', 'classes', 'occupancy', 'boundary', 'compact', 'null_cost')
    earlier = {name: json.loads((OUT / (name + '.json')).read_text()) for name in names}
    deadline = start + min(450, CPU_BUDGET - sum(r['cpu_seconds'] for r in earlier.values()))
    words = csv_bodies()
    assert words == load_bodies()
    nodes = trie(words)
    _, _, masks = prefix_terms(nodes)
    reversible = json.loads(W071_RECEIPT.with_name('reversible.json').read_text())['arms']['glyph_only']['biases']
    outcomes = []
    assignments = {}
    for bias in range(101):
        if time.process_time() >= deadline:
            break
        graph = graph_from_prefixes(words, bias, 101)
        prefixes, residues, _ = graph
        pairs, _ = comparisons(graph)
        expected = earlier['screen']['lower_bounds'][bias]
        assert expected == len(set(residues)) + len({residues[u] for u, _ in pairs})
        equations = [(masks[u] ^ masks[v], 1) for u, v in sorted(pairs)]
        cert = eliminate(equations, 83)
        assert cert == {k: v for k, v in reversible[bias].items() if k != 'bias'}
        prepared = project(groups_of_ties(residues, pairs, masks), equations, 83)
        assert (prepared is None) == (cert['status'] == 'UNSAT')
        if prepared is None:
            audit.xor_contradiction(audit.equations(graph, pairs, ties=False), cert)
            outcomes.append({'bias': bias, 'status': 'UNSAT'})
            continue
        pivots, free, groups = prepared
        assert len(free) == cert['free_bits']
        row = {'bias': bias, 'free_bits': len(free), 'status': 'UNKNOWN', 'pair_floor': expected}
        try:
            extra, choices = block_minimum(groups, len(free), deadline)
            row['calculated_minimum'] = expected + extra
            check = histogram_minimum(groups, len(free), min(deadline, time.process_time() + 90))
            assert extra == check
        except TimeoutError:
            outcomes.append(row)
            continue
        found = []
        for choice in choices:
            assignment = expand_low_pivots(pivots, sum(column for i, column in enumerate(free) if choice & (1 << i)))
            flips = tuple((assignment >> c) & 1 for c in range(83))
            states, observed = quotient(nodes, residues, masks, flips)
            assert len(states) == expected + extra
            oracle_bits = [sum(flips[c] for c in word) % 2 for word in prefixes]
            legal, literal = literal_machine(graph, oracle_bits)
            assert legal and observed == literal and states == sorted(set(zip(residues, oracle_bits)))
            found.append((states, observed, flips))
        assignments[bias] = found
        outcomes.append(dict(row, status='EXACT', possible_states=expected + extra, tied_samples=len(choices)))
        print('bias', bias, 'free bits', len(free), 'minimum', expected + extra, flush=True)
    minimum = min(row['possible_states'] for row in outcomes if row['status'] == 'EXACT')
    candidate_biases = [row['bias'] for row in outcomes if row.get('possible_states') == minimum]
    witness = None
    completion = []
    for bias in candidate_biases:
        for i, (states, observed, flips) in enumerate(assignments[bias]):
            if time.process_time() >= deadline:
                break
            found = complete(states, observed, flips, bias, 101, 30, min(deadline, time.process_time() + 4), 50000)
            if found['status'] == 'SAT':
                rows = found.pop('rows')
                checked_table = audit.replay(states, rows, words, 101, bias, 30, observed, flips)
                assert checked_table['reached'] == minimum
                found['replay'] = checked_table
                if witness is None:
                    witness = {'bias': bias, 'states': states, 'flips': flips, 'rows': rows}
            completion.append(dict(found, bias=bias, sample=i))
            if found['status'] == 'SAT':
                break
    result = {'outcomes': outcomes, 'minimum_verified': minimum, 'tested_completion': completion,
              'witness': witness, 'controls': checked, 'cpu_seconds': time.process_time() - start}
    save('global_frontier', result)
    print('minimum', minimum, 'biases', candidate_biases, 'complete', witness is not None, flush=True)


if __name__ == '__main__':
    main()

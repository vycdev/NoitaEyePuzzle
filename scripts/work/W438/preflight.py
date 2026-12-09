"""Audit the published template bank and the full synthetic frame before a fresh draw."""
from collections import Counter
from itertools import combinations
from time import process_time

import mp2130_engine as engine
from audit import check_toys
from factored import FactoredFormula
from ft1578_runtime import awake, environment, pin, read, write
from run import WIDTHS, utc
from solve import CONFLICTS, verified_move
from source import (NAMESPACE, RESULTS, WORK, assert_disjoint, codes, make_packet, menu,
                    replay_key)
from wrong_root_audit import prove


def independent_mask(heads):
    tokens = {}
    return [[26 if letter == ' ' else tokens.setdefault(letter, len(tokens))
             for letter in head] for head in heads]


def menu_checks(entries):
    assert [row['index'] for row in entries] == [1, 2, 3, 4]
    assert len({str(row['mask']) for row in entries}) == 4
    assert_disjoint([w for entry in entries for w in entry['source']['windows']])
    distances = []
    for row in entries:
        assert independent_mask(row['heads']) == row['mask']
        assert all(len(head) == 30 for head in row['heads'])
    for a, b in combinations(entries, 2):
        pairs = [(x, y) for left, right in zip(a['mask'], b['mask'], strict=True)
                 for x, y in zip(left, right, strict=True)]
        distances.append(dict(pair=[a['index'], b['index']],
                              canonical_disagreements=sum(x != y for x, y in pairs),
                              space_disagreements=sum((x == 26) != (y == 26) for x, y in pairs)))
    return distances


def exercise_wrong(wire, key, plain, entries, proper):
    wrong = []
    for entry in entries:
        actually_matches = independent_mask([''.join(chr(letter + 97) if letter != 26 else ' '
                                                     for letter in body[:30])
                                              for body in plain]) == entry['mask']
        assert actually_matches == (entry['index'] == proper)
        if actually_matches:
            assert codes(entry['heads']) == [row[:30] for row in plain]
            assert replay_key(key, plain, wire) == 1027
            continue
        packet = dict(ticket=f'dev-{proper}', glyphs=wire, crib=entry['mask'])
        case = engine.project(packet)
        independent = prove(packet)
        form = FactoredFormula(case, WIDTHS)
        try:
            status, witness = form.query(None, CONFLICTS)
            checked = verified_move(case, witness, packet['ticket'], None) if status is True else None
            if independent['kind'] != 'UNKNOWN':
                assert status is False or (status is None and checked is None)
            wrong.append(dict(template=entry['index'], status='SAT' if status is True else
                              'UNSAT' if status is False else 'UNKNOWN',
                              rejections=form.rejected, calls=form.calls, certificate=independent,
                              witness=checked, shape=form.shape()))
        finally:
            form.close()
    return wrong


def main():
    environment(WORK / 'tmp')
    started = process_time()
    published = read(RESULTS / 'menu.json')
    entries, development = menu(awake()+300.)
    assert published['entries'] == entries
    distances = menu_checks(entries)
    toys = check_toys()
    assert len(toys['cases']) == 24
    write(RESULTS / 'toys.json', toys)
    end = awake() + 300.
    rows = []
    for index, plain in enumerate(development, 1):
        wire, twin, key, framing = make_packet(plain, f'{NAMESPACE}/development/preflight/{index}', end)
        wrong = exercise_wrong(wire, key, plain, entries, index)
        rows.append(dict(template=index, independently_replayed=1027, wrong=wrong, **framing))
        print('preflight', index, Counter(row['status'] for row in wrong), flush=True)
    write(RESULTS / 'preflight.json',
          dict(utc=utc(), menu=pin(RESULTS / 'menu.json'), toys=pin(RESULTS / 'toys.json'),
               distances=distances, development=rows, cpu_s=process_time() - started))


if __name__ == '__main__':
    main()

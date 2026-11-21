"""Check rebuilt practice-puzzle clauses, known keys and the sealed EN1 witness."""
from hashlib import sha256
from array import array
from pathlib import Path
import json
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

import ct1544_worker as frozen
from cs1464_engine import legal_rows
from ds1484_packets import legal_row, replay
from kn25_1493_checks import check_key
import kn25_1493_eager as eager
from nm1399_run import physical
from sc1409_replay_io import read, text_hash, write

CAPTURE = Path('../inputs')
PREFIXES = [34, 36, 42, 35, 48, 43, 41, 41, 40]


def formula_signature(model, sink):
    return dict(ordered_clauses_sha256=sink.digest(), counts=model.formula.counts(),
                phases_sha256=sha256(array('i', model.formula.phases)).hexdigest(),
                families=model.formula.family_counts(), topology=dict(model.topology))


def case_for(label, directory):
    return frozen.load_case(directory / f'{label}.txt')


def open_formula(label, arm, output):
    assert sys.byteorder == 'little' and array('i').itemsize == 4 and frozen.SEED == 1409
    case = case_for(label, Path('inputs'))
    root = read(Path('inputs') / f'{label}.root.json')
    key = read(CAPTURE / 'answers' / f'{label}.json')
    ties = 'TIES.json' if arm == 'full' else 'CORE_TIES.json'
    groups = read(ties)['nonsingleton_classes']
    assert len(case.ciphertext) == 9 and sum(map(len, case.ciphertext)) == 1027
    assert case.n == 29 and case.a == 27 and case.readers == [29 * i // 27 for i in range(27)]
    assert not case.names and set(case.moves) == {0}
    assert [row.index(None) for row in case.crib] == PREFIXES
    assert frozen.matches(key['plaintext'], groups)
    physical(case.packet(), key, key['plaintext'], case.names, case.moves)

    class MeteredSolver(Cadical300):
        def add_clause(self, clause, no_return=True):
            sink.add_clause(clause)
            return super().add_clause(clause, no_return=no_return)

    sink = frozen.ClauseDigest()
    with MeteredSolver() as solver:
        solver.configure({'seed': frozen.SEED})
        model = frozen.tied_builder(eager.build, groups)(solver, case, root, frozen.ARM)
        actual = formula_signature(model, sink)
        solver.set_phases(model.formula.phases)
        check_key(model, solver, key, 'eager')
        del model
    answer = dict(label=label, ties=arm, key_status='SAT', exact_messages=9,
                  planted_text_satisfies_ties=True, formula=actual)

    if arm == 'full':
        # Exercise the archived worker entry path on the original packet and root bytes.
        # Intercept before native solve so this reference only emits the ordered initial CNF.
        reference = {}

        def capture(original_case, original_root, _output, _stop, limit, _started, _invoked, name):
            assert limit == 400 and name == 'E+P' and original_root == root
            assert original_case.packet() == case.packet()
            assert original_case.moves == case.moves and original_case.names == case.names
            original_sink = frozen.ClauseDigest()
            model = eager.build(original_sink, original_case, original_root, name)
            reference.update(formula_signature(model, original_sink))

        original = CAPTURE / 'solver'
        with patch.object(eager, 'solve', capture):
            frozen.solve(original / 'inputs' / f'{label}.txt',
                         original / 'inputs' / f'{label}.root.json',
                         output, 0, 0, original / 'TIES.json')
        sealed = read(CAPTURE / 'sealed' / f'{label}.json')
        for field, key_name in [('counts', 'initial_cnf'), ('families', 'initial_families')]:
            assert reference[field] == sealed[key_name], (label, field)
        post_search_fields = {'text_blocking_clauses', 'deferred_match_literals'}
        assert reference['topology'] == {key: value for key, value in sealed['topology'].items()
                                         if key not in post_search_fields}
        assert actual == reference
        answer.update(rebuilt_1547_reference_sha256=reference['ordered_clauses_sha256'],
                      archived_formula_inventory_match=True, rebuilt_reference_match=True,
                      archived_ordered_clauses_sha256=None)
    write(output, answer)


def roundtrip(output):
    label = 'en1'
    case = case_for(label, Path('inputs'))
    group_map = read('TIES.json')['nonsingleton_classes']
    with (CAPTURE / 'sealed/en1.jsonl').open() as stream:
        record = json.loads(stream.readline())
    key = record['witness']
    expected = read(CAPTURE / 'records/STAGE1_SEAL.json')['runs'][label]['C1_pick_sha256']
    assert text_hash(key['plaintext']) == record['text_sha256'] == expected
    assert frozen.matches(key['plaintext'], group_map)
    physical(case.packet(), key, key['plaintext'], case.names, case.moves)
    assert len(replay(case.packet(), key)) == 1027
    used = sorted({x for row in key['plaintext'] for x in row[:-1]} - set(case.moves))
    for letter in used:
        for row in legal_rows(case.n):
            if row == key['T'][letter] or not legal_row(row, letter, case.readers, case.n):
                continue
            moves = key['T'].copy()
            moves[letter] = row
            mutated = dict(key, T=moves)
            try:
                physical(case.packet(), mutated, mutated['plaintext'], case.names, case.moves)
            except AssertionError:
                try:
                    replay(case.packet(), mutated)
                except AssertionError:
                    write(output, dict(label=label, text_sha256=expected, exact_messages=9,
                                       characters=1027, legal_changed_row=letter,
                                       both_replays_reject_altered_key=True))
                    return
    raise AssertionError('No legal one-row alteration broke both replays')


if __name__ == '__main__':
    mode, destination, *args = sys.argv[1:]
    if mode == 'formula':
        open_formula(*args, Path(destination))
    else:
        assert mode == 'roundtrip' and not args
        roundtrip(Path(destination))

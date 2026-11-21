"""Check and run E+P with the step 1310 copy ties on practice puzzles."""
from pathlib import Path
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from ct1544_worker import ARM, ClauseDigest, matches, tied_builder
import ct1544_worker as frozen
from ds1484_packets import decrypt, legal_row
from kn25_1493_checks import assumptions, check_key
import kn25_1493_eager as eager
from sc1409_replay_io import read, write
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues, SEED

WORK = Path('generated/tc1549')
OUT = Path('results/tiecore360_1549_20261121')
ARCHIVE = Path('results/copytie29_1544_20261121')


def local_case(path):
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / 'assets' / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def empty_digest():
    archive = read(ARCHIVE / 'STAGE0.json')['controls']['digest']
    assert sys.byteorder == 'little'
    packet = WORK / 'inputs/archive.txt'
    root = read(WORK / 'inputs/archive.root.json')
    model_sink = ClauseDigest()
    model = tied_builder(eager.build, [])(model_sink, local_case(packet), root, ARM)
    digest = model_sink.digest()
    assert archive['native_sha256'] == archive['empty_ties_sha256'] == digest
    assert model.formula.counts() == archive['counts']
    return dict(sha256=digest, counts=archive['counts'], matches_archived_untied=True)


def check_plant(label, arm):
    case = local_case(WORK / 'inputs' / f'{label}-360.txt')
    root = read(WORK / 'inputs' / f'{label}-360.root.json')
    tie_file = {'core': OUT / 'CORE_TIES.json', 'full': ARCHIVE / 'TIES.json', 'none': None}[arm]
    groups = read(tie_file)['nonsingleton_classes'] if tie_file else []
    with Cadical300() as solver:
        solver.configure({'seed': SEED})
        model = tied_builder(eager.build, groups)(solver, case, root, ARM)
        solver.set_phases(model.formula.phases)
        consistent, implied = solver.propagate()
        assert consistent and not implied and not solver.accum_stats()['conflicts']
        fixed = model.fixed(FixedValues(solver))
        nominal = sum(x is not None for body in case.crib for x in body)
        result = dict(label=label, arm=arm, counts=model.formula.counts(),
                      tie_clauses=model.formula.family_counts().get('copy_ties', {}).get('clauses', 0),
                      nominal=nominal, positions_fixed=nominal + fixed['unknown_letters'],
                      root_fixed=fixed)
        if arm == 'core':
            key = read(WORK / 'answers' / f'{label}.json')
            assert matches(key['plaintext'], groups)
            check_key(model, solver, key, 'eager')
            result.update(key_status='SAT', exact_messages=9)
            if label == 'en1':
                result['wrong_row'] = check_wrong_row(case, model, solver, key)
        return result


def check_wrong_row(case, model, solver, key):
    archived = read(ARCHIVE / 'STAGE0.json')['controls']['wrong']
    assert archived['label'] == 'en1'
    letter, row = archived['letter'], archived['alternative_row']
    assert row != key['T'][letter] and legal_row(row, letter, case.readers, case.n)
    moved = key['T'].copy()
    moved[letter] = row
    crib = [body[:body.index(None)] for body in case.crib]
    prefix = [body[:len(known)] for body, known in zip(case.ciphertext, crib, strict=True)]
    assert sum(map(len, crib)) == 360 and decrypt(prefix, key['q'], moved, case.readers, crib) == crib
    assert decrypt(case.ciphertext, key['q'], moved, case.readers, case.crib) is None
    given = assumptions(model, dict(q=key['q'], T=moved))
    # Reject with the actual full formula and original prefix domains.
    assert FALSE not in given and not solver.solve(assumptions=given)
    return dict(status='UNSAT', label='en1', letter=letter, legal_row=True, supplied_reads=360,
                assignments=len(given), same_full_search_formula=True, full_untied_replay=False)


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    if action == 'solve':
        packet, root, output, stop, launched, ties = args
        with patch.object(frozen, 'load_case', local_case):
            frozen.solve(packet, root, output, float(stop), float(launched), ties)
    else:
        output, *inputs = args
        result = empty_digest() if action == 'digest' else check_plant(*inputs)
        write(output, result)

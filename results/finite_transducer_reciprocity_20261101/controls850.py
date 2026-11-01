print('ENTRY850_CONTROLS', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from copy import deepcopy
from schema850 import entry, Meter, read, write, dump, ROOT
from worker850 import build
from consumer850 import parse_entire, consume
entry(); z = Meter(); tables = read(ROOT/'TABLES.json', z)
literal = [[], [0], [1], [2], [1, 0, 0], [0, 1, 2, 2, 1, 0]]
selected = []
for name in ('GOOD_A3', 'BAD_A3', 'REDUNDANT_A3', 'FORK_A3', 'U3_3', 'B000'):
    m = deepcopy(next(m for m in tables if m['id'] == name))
    m['words'] = literal if m['A'] == 3 else [[], [0], [1], [1, 0, 0]]
    selected.append(m)
redundant = deepcopy(selected[2]); redundant['id'] = 'REDUNDANT_SWAP'
redundant['pi'] = [[1, 0, 2], [1, 0, 2]]
selected.append(redundant)
receipts = []; streams = []


def route(name, report, expected, status):
    raw = (dump(report)+'\n').encode(); z.add('bytes', len(raw)); z.add('rows')
    parsed = parse_entire(raw, z)
    result = consume(parsed, expected, z)
    # Full raw report retained, not just the selected rejection condition.
    streams.append(dict(name=name, report=report, consumer=result))
    receipts.append(dict(name=name, expected=status, actual=result['status'], errors=result['errors']))
    if result['status'] != status:
        raise AssertionError((name, status, result))
    return result


base, unused = build(selected, 'A', 'none', z)
base_result = route('lawful_full_control_pipeline', base, selected, 'PASS')
assert [i['certificate']['verdict'] for i in base['models']] == ['YES', 'NO', 'YES', 'YES', 'NO', 'YES', 'YES']
assert base['models'][5]['certificate']['unreachable']  # genuine unreachable-state case
assert redundant['delta'][0][0] != redundant['delta'][0][redundant['pi'][0][0]]

fault = deepcopy(base); fault['models'][1]['certificate']['verdict'] = 'YES'
fault['models'][1]['certificate']['witness'] = None
route('false_local_involution_sufficiency', fault, selected, 'REJECT')
fault = deepcopy(base); fault['models'][6]['certificate']['verdict'] = 'NO'
fault['models'][6]['certificate']['witness'] = [0]
route('false_raw_state_equality_necessity', fault, selected, 'REJECT')
fault = deepcopy(base); fault['models'][1]['certificate']['witness'] = None
route('omitted_NO_witness', fault, selected, 'REJECT')
fault = deepcopy(base); fault['models'][0]['certificate']['edges'].pop()
route('omitted_YES_closure_edge', fault, selected, 'REJECT')
wrong_models = deepcopy(selected); wrong_models[0]['reset'] = 1
fault, unused = build(wrong_models, 'A', 'none', z)
result = route('wrong_physical_reset', fault, selected, 'REJECT')
assert result['errors'].get('physical_reset', 0)
fault = deepcopy(base)
row = next(r for r in fault['traces'] if r['model'] == 'GOOD_A3' and r['word'] == [0])
row['first']['out'][0] = 1
result = route('free_source_naming_without_transport', fault, selected, 'REJECT')
assert result['errors'].get('physical_output', 0)
fault = deepcopy(base); fault['traces'][-1]['reciprocal'] = not fault['traces'][-1]['reciprocal']
route('altered_last_report_row', fault, selected, 'REJECT')
fault = deepcopy(base); fault['models'][3]['certificate']['verdict'] = 'NO'
route('altered_final_verdict', fault, selected, 'REJECT')

cap_models = [selected[0]]
capped, unused = build(cap_models, 'A', 'none', z, capped=True)
route('capped_honest_INCOMPLETE', capped, cap_models, 'INCOMPLETE')
fault = deepcopy(capped); fault['complete'] = True
route('false_completion', fault, cap_models, 'REJECT')
empty, unused = build([], 'A', 'none', z)
route('empty_selection', empty, [], 'PASS')

# State/source naming covariance: actual transformed tables, words and wires.
renamed = []; origins = []
for m in selected[:4]:
    for kind in ('state', 'source'):
        n = deepcopy(m); n['id'] += '_'+kind
        state_map = list(reversed(range(m['Q']))) if kind == 'state' else list(range(m['Q']))
        letter_map = [1, 2, 0] if kind == 'source' else [0, 1, 2]
        n['reset'] = state_map[m['reset']]
        n['pi'] = [[0]*3 for q in range(m['Q'])]; n['delta'] = [[0]*3 for q in range(m['Q'])]
        for q in range(m['Q']):
            for a in range(3):
                n['pi'][state_map[q]][letter_map[a]] = letter_map[m['pi'][q][a]]
                n['delta'][state_map[q]][letter_map[a]] = state_map[m['delta'][q][a]]
        n['words'] = [[letter_map[a] for a in w] for w in m['words']]
        renamed.append(n); origins.append((m['id'], n['id'], letter_map))
named_report, unused = build(renamed, 'B', 'none', z)
route('complete_state_source_naming_covariance', named_report, renamed, 'PASS')
for original, new, sigma in origins:
    old_rows = [r for r in base['traces'] if r['model'] == original]
    new_rows = [r for r in named_report['traces'] if r['model'] == new]
    for r in old_rows:
        renamed_word = [sigma[a] for a in r['word']]
        matches = [s for s in new_rows if s['word'] == renamed_word]
        assert matches and matches[0]['first']['out'] == [sigma[a] for a in r['first']['out']]

# Legal later-disagreement fixture, not a malformed interface or physical mutant.
bad = base['models'][1]['certificate']
diagonal_accepts = all(edge[2] == edge[4] for edge in bad['edges'] if edge[0] == edge[1])
assert diagonal_accepts and bad['verdict'] == 'NO' and len(bad['witness']) > 1
receipts.append(dict(name='diagonal_only_consumer_fault', expected='FALSE_YES', actual='FALSE_YES',
                     full_verdict='NO', witness=bad['witness'], credit='algorithmic_only'))
assert z.n['constructions'] <= 2500
write(ROOT/'generated/control_streams.json', streams, z)
write(ROOT/'generated/controls.json', dict(pass_all=True, routes=receipts,
                                         naming='covariance_not_null', oracle='full_consumer',
                                         physical_credit=False), z)
write(ROOT/'generated/control_meter.json', z.n, Meter())

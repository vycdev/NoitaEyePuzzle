"""Compare frozen independent certificates and source pins, without Eye access."""
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
CAP = ROOT/'results/dictionary_capacity_root_v1'
CAP_PEER = ROOT/'results/dictionary_capacity_actual_peer_v3'
PAIR = ROOT/'results/lzw_pair_root_v1'
PAIR_PEER = ROOT/'results/lzw_pair_actual_peer_v2'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')

def main():
    selected = [OUT/'NATURAL_REVIEW_RESULT.json']
    for folder in [CAP, PAIR]:
        selected += [folder/n for n in ['screen.py','ACTUAL_STARTED.json','ACTUAL_EXECUTION.json','ACTUAL_RESULT.json','CONTROLS_STARTED.json','CONTROLS_RESULT.json']]
    selected += [CAP_PEER/n for n in ['capacity_screen.py','STARTED.txt','EXECUTION.txt','ACTUAL_RESULT.json','COMPARISON.json']]
    selected += [PAIR_PEER/n for n in ['screen.py','STARTED.json','EXECUTION.json','MENU.json','ACTUAL_RESULT.json','COMPLETION.json','PEER_COMPARISON.json']]
    save('REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'driver_sha256': sha(Path(__file__)),
        'pins': {p.relative_to(ROOT).as_posix():sha(p) for p in selected},
        'menu': 'Saved records only: compare all four capacity curves/minima/earliest depths/index witnesses; all16 pair-position lists and reversal certificates; verify pinned controls, input digest agreement and natural-review receipt. No actual input read/hash and no new hypothesis search.'})
    save('REVIEW_EXECUTION.json', {'utc':datetime.now(timezone.utc).isoformat()})
    start = read(CAP/'ACTUAL_STARTED.json'); expected = start['expected_input_sha256']
    for folder in [CAP, PAIR]:
        for name in ['ACTUAL_STARTED.json', 'CONTROLS_STARTED.json', 'CONTROLS_RESULT.json']:
            assert read(folder/name)['source_sha256'] == sha(folder/'screen.py')
        actual_start = read(folder/'ACTUAL_STARTED.json')
        assert actual_start['expected_input_sha256'] == expected
        assert actual_start['controls_sha256'] == sha(folder/'CONTROLS_RESULT.json')
        assert read(folder/'ACTUAL_RESULT.json')['input_sha256'] == expected
    assert read(CAP/'CONTROLS_RESULT.json')['exhaustive_cases'] == 4374
    assert read(PAIR/'CONTROLS_RESULT.json')['exhaustive_roundtrips'] == 62291
    cap = read(CAP/'ACTUAL_RESULT.json'); peer = read(CAP_PEER/'ACTUAL_RESULT.json')
    marker = (CAP_PEER/'STARTED.txt').read_text(encoding='utf-8-sig')
    assert expected in marker and sha(CAP_PEER/'capacity_screen.py') in marker
    assert peer['status'] == 'PASS' and peer['direction_control']['status'] == 'PASS'
    validation = peer['input_validation']
    assert validation['expected_sha256'] == validation['observed_sha256'] == expected
    assert validation['names_order'] == NAMES and validation['lengths'] == LENGTHS
    assert len(cap['cases']) == len(peer['results']) == 4
    rows = []; points = 0
    for a,b in zip(cap['cases'], peer['results']):
        direction = 'reverse_each_body' if a['direction']=='reverse' else 'forward'
        assert (direction,a['prior_codes']) == (b['direction'],b['h'])
        m = a['minimum_initial_entries_for_index_legality']; h = a['prior_codes']
        assert m == b['minimum_m'] and a['maximizing_depths'] == b['minimizers_t']
        assert len(a['curve']) == len(b['curve']) == 136
        depths = {int(k):v for k,v in a['earliest_depths'].items()}
        key = {int(k):v for k,v in a['legal_index_assignment_at_bound'].items()}
        assert set(depths) == set(key) == set(range(83)) and len(set(key.values())) == 83
        assert all(0<=key[c]<=m+h+d-2 for c,d in depths.items())
        assert {x['label']:x['first_depth'] for x in b['matching_witness']} == depths
        assert {x['label']:x['index'] for x in b['matching_witness']} == key
        assert all(x['deadline']==m+h+x['first_depth']-2 and 0<=x['index']<=x['deadline'] for x in b['matching_witness'])
        for x,y in zip(a['curve'],b['curve']):
            assert (x['depth'],x['union_labels'],x['initial_entries_required']) == (y['t'],y['U'],y['required_m'])
            assert x['union_labels'] == sum(d<=x['depth'] for d in depths.values())
            assert x['initial_entries_required'] == max(1,x['union_labels']-h-x['depth']+1)
            points += 1
        assert m == max(x['initial_entries_required'] for x in a['curve'])
        rows.append({'direction':a['direction'],'prior_codes':h,'minimum_initial_entries':m,'maximizing_depths':a['maximizing_depths']})
    assert [r['minimum_initial_entries'] for r in rows] == [43,42,57,56]
    pair = read(PAIR/'ACTUAL_RESULT.json'); pp = read(PAIR_PEER/'ACTUAL_RESULT.json')
    ps = read(PAIR_PEER/'STARTED.json'); pc = read(PAIR_PEER/'COMPLETION.json')
    assert sha(PAIR_PEER/'screen.py') == ps['source_sha256']
    assert sha(PAIR_PEER/'MENU.json') == ps['menu_sha256']
    assert sha(PAIR_PEER/'ACTUAL_RESULT.json') == pc['result_sha256']
    assert ps['expected_input_sha256'] == pp['input_sha256'] == expected
    assert pp['body_names'] == NAMES
    witnesses = []; comparisons = 0
    for body,name,length in zip(pair['bodies'], NAMES,LENGTHS):
        assert body['body'] == name and body['length'] == length
        for direction in ['forward','reverse']:
            actual = body[direction]
            independent = [{'pair':x['pair'],'positions':x['start_positions']} for x in pp['directions'][direction][name]]
            assert actual == independent
            assert len(actual) == body['repeated_pair_types']
            for x in actual:
                assert len(x['positions'])>=2 and len(set(x['positions']))==len(x['positions'])
                assert all(0<=i<length-1 for i in x['positions'])
            comparisons += 1
        mirrored = sorted([{'pair':x['pair'][::-1],'positions':sorted(length-2-i for i in x['positions'])} for x in body['forward']], key=lambda x:x['pair'])
        assert mirrored == body['reverse']
        assert body['contradicts_declared_encoder'] == bool(body['forward'])
        for x in body['forward']: witnesses.append({'body':name,**x})
    contradicted = [b['body'] for b in pair['bodies'] if b['contradicts_declared_encoder']]
    assert contradicted == ['west2','east3','east4','west4'] and len(witnesses)==7 and comparisons==16
    natural = read(OUT/'NATURAL_REVIEW_RESULT.json')
    assert natural['status']=='PASS_SCOPED_REVIEW' and natural['literal_messages_checked']==24
    save('REVIEW_RESULT.json', {'status':'PASS_SCOPED_REVIEW','previous_goal_turn':'PROGRESS','goal':'ACTIVE_UNSOLVED',
        'input_sha256_agrees':expected,'capacity':{'cases':rows,'all_curve_points_agree':points,'all_index_witnesses_agree':True,
            'scope':'Index availability only; shared injective mapping, independently reset m-entry dictionaries, one append per code after first, h0/1 preceding codes. Smaller initial inventories fail. No canonical encoder or meaningful text follows at the bound.'},
        'canonical_lzw':{'scoped_exclusion':True,'independent_body_direction_comparisons':comparisons,
            'contradicted_bodies':contradicted,'forward_certificates':witnesses,
            'root_roundtrip_controls':62291,'independent_roundtrip_controls':2047,
            'proof':'First adjacent code pair A,B inserts phrase(A)+first(phrase(B)); if that pair recurs, the extension is still available and greedy parsing cannot stop at A.',
            'mandatory_premises':['A visible label maps injectively to one code, fixed within each body.',
                'Each body is a contiguous portion of a canonical greedy LZW stream.',
                'Every nonterminal phrase output appends its extension; no freeze/full-table suppression.',
                'No internal reset, clear, deletion, code reuse or relabeling.'],
            'limits':'Arbitrary initial dictionary size/ordering and body starting offset do not fix the contradiction. Internal resets, frozen tables, noncanonical decoder streams, grouped/packed code units and compression generally remain outside this exclusion.'},
        'natural_review':'NATURAL_REVIEW_RESULT.json','eye_solution':False,
        'new_variable_unit_eye_search':False,
        'preserved_attempts':['Capacity peer v1 schema failure; v2 reversed body names, a union-invariant operation; v3 fixes traversal after a synthetic asymmetry control.',
            'LZW pair peer v1 STARTED creation failed before input access. Fresh v2 succeeded; its result retains an inherited v1 protocol string, while source pins, directory and STARTED identify v2. No numerical effect.',
            'Original peer LZW proof calls the table append-only without explicitly excluding a full-table freeze. Root and fresh peer actual protocols mandate every nonterminal append and explicitly forbid freeze.',
            'Anchored peer attempts1-5 are preserved; attempt6 directly checks the root predicate. Raw half helper has a valid-boundary precondition.'],
        'source_note':'The mathematical no-control/no-freeze model is explicit. Official Go LZW reader source was inspected for decoder synchronization; it implements controls and a size limit, so the present exclusion does not reject that whole format. The linked Welch PDF returned403 to root and is not claimed as inspected.',
        'data_limits':'Only the repeatedly reused isolated first-eight snapshot was authorized for the two new screens. This is not blind validation; older public research includes nine-derived observations.',
        'next':'Do not repeat the capped source search. Further dictionary work needs an independently specified reset/freeze/grouping mechanism with a falsifiable prediction; wider language and coordinate branches remain open.'})
    print(json.dumps({'status':'PASS_SCOPED_REVIEW','capacity_curve_points':points,'pair_comparisons':comparisons,'duplicate_pair_types':len(witnesses),'eye_solution':False}))

if __name__=='__main__':
    if sys.flags.optimize: raise ValueError('Optimized Python')
    main()

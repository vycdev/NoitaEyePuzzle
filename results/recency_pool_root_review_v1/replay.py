"""Compare both saved censuses and replay all 419 returns against the frozen input."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
P = 'results/recency_pool_actual_v1/'
I = 'results/recency_pool_independent_v1/'
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = 'scratch/luna_breadth_brief_v3.md'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS = [98,102,117,101,136,123,118,119]


def sha(raw): return hashlib.sha256(raw).hexdigest()


def read(path):
    path = (ROOT/path).resolve()
    assert path.is_relative_to(ROOT)
    assert 'scratch' not in path.relative_to(ROOT).parts or path == ROOT/BRIEF
    return path.read_bytes()


def obj(path): return json.loads(read(path))


def record(path): return {'path': path, 'sha256': sha(read(path))}


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    assert sys.flags.optimize == 0
    matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})\s*$', read(BRIEF).decode('utf-8-sig'), re.M)
    assert len(matches) == 1
    paths = [P+'STARTED.json', P+'CONTROL_RECEIPT.json', P+'EXECUTION.json',
        P+'COMPLETION.json', P+'recency_pool_census.py', I+'STARTED.json',
        I+'CONTROL_RECEIPT.json', I+'result.json', I+'COMPLETION.json', I+'run.py']
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source': record(Path(__file__).relative_to(ROOT).as_posix()),
        'records': [record(p) for p in paths], 'input_path': INPUT,
        'input_sha256_from_brief': matches[0], 'names': NAMES, 'lengths': LENGTHS,
        'scope': 'Post-result independent replay; source/witness conclusions already known. Not blind, no new search or tuning.',
        'menu': 'Recompute every within-body consecutive-label return with a last-seen table; all minimum-gap, adjacent and ABA witnesses; edge sets and BFS closure over all83labels. Compare every coordinate with both implementations.',
        'decision': 'Verify exact census and recorded source pins; no language or plaintext inference.'})
    producer_start = obj(P+'STARTED.json')
    independent_start = obj(I+'STARTED.json')
    for source in producer_start['sources']+independent_start['frozen_sources']:
        assert sha(read(source['path'])) == source['sha256'], source['path']
    assert sha(read(independent_start['synthetic_control_receipt_path'])) == independent_start['synthetic_control_receipt_sha256']
    p = obj(P+'EXECUTION.json'); i = obj(I+'result.json')
    assert p['status'] == i['status'] == 'COMPLETE'
    assert obj(P+'CONTROL_RECEIPT.json')['status'] == 'PASS_BEFORE_INPUT_ACCESS'
    assert obj(I+'CONTROL_RECEIPT.json')['status'] == 'PASS_SYNTHETIC_CONTROLS'
    assert obj(I+'COMPLETION.json')['result_sha256'] == sha(read(I+'result.json'))
    assert i['started_sha256'] == sha(read(I+'STARTED.json'))
    assert p['input']['observed_sha256'] == i['input_sha256'] == matches[0]
    save('EXECUTION_STARTED.json', {'protocol_sha256': sha((OUT/'STARTED.json').read_bytes()),
        'source_and_saved_receipt_pins': 'PASS'})
    raw = (ROOT/INPUT).read_bytes()
    assert sha(raw) == matches[0]
    rows = json.loads(raw)['body_rows']
    assert [name for name,_ in rows] == NAMES and [len(body) for _,body in rows] == LENGTHS
    assert all(type(v) is int and 0 <= v < 83 for _,body in rows for v in body)
    assert {v for _,body in rows for v in body} == set(range(83))
    returns = []; abas = []; adjacent = []
    for name, body in rows:
        last = {}
        for right, label in enumerate(body):
            if label in last:
                left = last[label]
                row = (name,left,right,label,right-left-1)
                returns.append(row)
                if right-left == 1: adjacent.append(row)
                if right-left == 2:
                    assert body[left+1] != label
                    abas.append((name,left,left+1,right,label,body[left+1]))
            last[label] = right
    min_gap = min(row[-1] for row in returns)
    min_witnesses = sorted(row for row in returns if row[-1] == min_gap)
    p_returns = sorted((body['name'], *r) for body in p['per_body'] for r in body['consecutive_returns'])
    i_returns = sorted((body['body'], r['left'], r['right'], r['label'], r['d'])
        for body in i['bodies'] for r in body['same_label_consecutive_returns'])
    assert sorted(returns) == p_returns == i_returns
    assert sorted(abas) == sorted(tuple(r) for r in p['global_census']['all_aba_witnesses'])
    assert sorted(abas) == sorted((b['body'], r['left'], r['middle'], r['right'], r['A'], r['B'])
        for b in i['bodies'] for r in b['ABA_witnesses'])
    assert min_witnesses == sorted(tuple(r) for r in p['global_census']['all_minimum_witnesses'])
    assert min_witnesses == sorted((r['body'],r['left'],r['right'],r['label'],r['d'])
        for r in i['all_global_minimum_gap_witnesses'])
    assert len(adjacent) == p['global_census']['adjacent_repeat_count_d0'] == i['global_adjacent_duplicate_count']
    edges = sorted({tuple(sorted((r[-2],r[-1]))) for r in abas})
    assert edges == [tuple(r) for r in p['global_census']['forced_same_pool_edges']]
    assert edges == [tuple(r) for r in i['global_forced_same_pool_edges']]
    neighbors = {v:set() for v in range(83)}
    for a,b in edges: neighbors[a].add(b); neighbors[b].add(a)
    unseen = set(range(83)); components = []
    while unseen:
        todo = [min(unseen)]; group = set()
        while todo:
            v = todo.pop()
            if v in group: continue
            group.add(v); todo.extend(neighbors[v]-group)
        unseen -= group; components.append(sorted(group))
    assert components == p['global_census']['forced_union_components'] == i['forced_equality_components']
    assert min_gap == p['global_census']['minimum_consecutive_same_label_gap_d'] == i['global_minimum_return_gap_d']
    result = {'status': 'PASS_ALL_RETURNS_AND_WITNESSES', 'returns_compared': len(returns),
        'minimum_gap': min_gap, 'minimum_witnesses': min_witnesses,
        'adjacent_repeat_count': len(adjacent), 'ABA_witnesses': sorted(abas),
        'forced_edges': edges, 'necessary_pool_count_upper_bound': len(components),
        'ordinary_character_consequence': 'At each ABA witness, r=1 forces A and B into one plaintext class: these three adjacent events encode the same character under a one-character-per-class interpretation.',
        'interpretation': 'Uniform r>=2 excluded without opcodes/internal resets. r=1 remains feasible with one arbitrary pool; no key, natural text or general language exclusion.',
        'provenance_limits': ['Producer writes a pre-input STARTED and then controls, but has no separate pre-input execution marker, fresh-control digest or runtime cap. Its linear complete census is independently reproduced here.',
            'Independent STARTED pins executed source and its fresh control receipt, but actual has no separate execution marker. Root replay has both markers before input.'],
        'input_sha256': matches[0], 'key_or_plaintext': False}
    save('result.json', result)
    save('COMPLETION.json', {'status': result['status'], 'result': record((OUT/'result.json').relative_to(ROOT).as_posix())})
    print(json.dumps(result))


if __name__ == '__main__': main()

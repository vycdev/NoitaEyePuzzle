"""Run from repository root with python3 -B. All indices include the primer."""
import csv
import hashlib
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

OUT = Path('results/work/W458')
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
RUNS = [(NAMES[:3],23),(NAMES[-3:],19)]
ORDERS = ('123456','125346','152346')
digest = lambda data: hashlib.sha256(data).hexdigest()


def read_inputs():
    manifest = json.loads(Path('data/raw/manifest.json').read_text())
    inputs = {}
    for name in ['ngraham_trigrams.csv','lymm_alignments.txt']:
        f = Path('data/raw')/name
        inputs[str(f)] = digest(f.read_bytes())
        assert inputs[str(f)] == next(x['sha256'] for x in manifest['sources'] if x['file']==name)
    for name in ('data/derived/messages.json','data/derived/trigrams.csv','results/work/W423/audit.json'):
        inputs[name] = digest(Path(name).read_bytes())
    with open('data/raw/ngraham_trigrams.csv',encoding='utf-8-sig',newline='') as f:
        header,*rows = csv.reader(f)
    assert list(map(int,header[2:])) == list(range(1,len(header)-1))
    ng = {}
    for i,name in enumerate(NAMES):
        idx,label,*vals = rows[i]
        assert int(idx)==i and label.lower().replace(' ','')==name
        while vals[-1]=='': vals.pop()
        ng[name] = list(map(int,vals))
    txt = Path('data/raw/lymm_alignments.txt').read_text(encoding='utf-8-sig').splitlines()
    start = txt.index('Alignments')+1
    ly = {n:[ord(c)-32 for c in txt[start+i]] for i,n in enumerate(NAMES)}
    assert ng==ly
    audit = json.loads(Path('results/work/W423/audit.json').read_text())['panels']
    messages = json.loads(Path('data/derived/messages.json').read_text())['messages']
    bands = defaultdict(lambda:defaultdict(list))
    with open('data/derived/trigrams.csv',newline='') as f:
        for r in csv.DictReader(f):
            n,j,b = r['message'],int(r['index']),int(r['row_pair'])+1
            assert ng[n][j] == int(r['value']) == int(r['digits_base5'],5)
            bands[n][str(b)].append(j)
    for n,v in ng.items():
        assert [j for band in bands[n].values() for j in band]==list(range(len(v)))
        assert v==messages[n]['values'] and digest(bytes(v))==audit[n]['trigram_sha256']
        assert digest(b'\n'.join(map(bytes,messages[n]['rows'])))==audit[n]['row_sha256']
        assert all(not audit[n][k] for k in ('korean_vs_csv','chinese_vs_korean','chinese_vs_csv','cell_differences'))
    return ng,bands,inputs


def equalities(w):
    return [[i,j] for i,j in combinations(range(len(w)),2) if w[i]==w[j]]


def shape_starts(v):
    return [i for i in range(len(v)-7) if equalities(v[i:i+8])==[[0,7],[2,5]]]


def route(bands,order):
    ids = [j for b in order for j in bands[b]]
    i = ids.index(bands['5'][-1])
    return ids,i


def seam(v,bands,order):
    ids,i = route(bands,order)
    w = [v[j] for j in ids]
    cut = ids.index(bands['5'][0])
    entry = ids[cut-3:cut+5]
    exit_ids = ids[i-2:i+4]
    diff = [k for k in range(len(v)) if v[k]!=w[k]]
    return dict(order=order,anchor_position=i,exit_raw=exit_ids,exit_values=[v[j] for j in exit_ids],
                entry_raw=entry,entry_values=[v[j] for j in entry],entry_pairs=equalities([v[j] for j in entry]),
                at_101=w[101:109],exact_shape=shape_starts(w),
                required_pairs_only=[j for j in range(len(w)-7) if w[j]==w[j+7] and w[j+2]==w[j+5]],
                mismatches=len(diff),first=diff[:1],last=diff[-1:],
                whole_sequence_sha256=digest(bytes(w)))


def reverse_pairs(edges,signs):
    pairs=[]
    for a,b in combinations(edges,2):
        if edges[a] == edges[b][::-1]:
            x,y = signs.get(a),signs.get(b)
            state = 'unknown' if None in (x,y) else ('opposite' if x==-y else 'same')
            pairs.append([a,b,state])
    return pairs


def controls():
    strip = {str(b):[(b,i) for i in range(1 if b==6 else 3)] for b in range(1,7)}
    for o,s in zip((*ORDERS,'123546'),[6,3,2,4]):
        ids,i = route(strip,o)
        assert ids[i]==(5,2) and ids[i+1]==(s,0) and len(set(ids))==16
    toy = {'p:0':(3,5),'q:1':(5,3),'q:2':(5,3),'r:0':(5,3)}
    assert [r[-1] for r in reverse_pairs(toy,{'p:0':1,'q:1':-1,'q:2':1})]==['opposite','same','unknown']
    assert shape_starts([0,1,2,3,4,2,5,0])==[0] and not shape_starts([0,1,2,3,3,2,5,0])


def census(ng):
    edges = {f'{n}:{j}':e for n,w in ng.items() for j,e in enumerate(zip(w,w[1:]))}
    copies = {}
    flanks = {}
    for family,(names,k) in enumerate(RUNS,1):
        for j in range(1,k+1):
            assert len({edges[f'{n}:{j}'] for n in names})==1
            copies.update({f'{n}:{j}':family for n in names})
        flanks[family] = [[edges[f'{n}:{j}'] for n in names] for j in (0,k+1)]
        assert all(len(set(side))>1 for side in flanks[family])
    pairs = reverse_pairs(edges,{})
    by_scope=defaultdict(list)
    for a,b,status in pairs:
        x,y = copies.get(a),copies.get(b)
        scope = ('outside' if not x and not y else f'external_{x or y}' if not x or not y
                 else 'cross' if x!=y else f'within_{x}')
        by_scope[scope].append([a,b,edges[a],status])
    return dict(edges=len(edges),distinct_directed=len(set(edges.values())),flanks=flanks,
                reciprocal_types=len({tuple(sorted(edges[a])) for a,b,_ in pairs}),
                same_index=[(a,b,edges[a]) for a,b,_ in pairs if a.split(':')[1]==b.split(':')[1]],
                pairs=by_scope,registered={a: [f,*edges[a]] for a,f in copies.items()})


def main():
    controls()
    ng,bands,inputs = read_inputs()
    v = ng['east3']
    assert bands['east3']['5']==list(range(104,130))
    result=dict(inputs=inputs,shape={n:shape_starts(w) for n,w in ng.items()},
                bands={n:list(map(len,d.values())) for n,d in bands.items()},
                routes=[seam(v,bands['east3'],o) for o in ORDERS],moves=census(ng))
    (OUT/'screen.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result['shape'],result['bands'])
    for r in result['routes']: print(r)
    m=result['moves']
    print({k:v for k,v in m.items() if k not in ('registered','pairs')})
    print({k:len(v) for k,v in m['pairs'].items()})


if __name__=='__main__':
    main()

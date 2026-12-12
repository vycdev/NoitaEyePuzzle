"""Fresh full-string FI3 replay. Score-bearing tables are source-oracle only."""
from collections import Counter
import json
import sys
import time

from replay import rebuild
from audit_dependence import Independent
from design import rng,G,R,save,pin
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oracle import Trigram

COUNT = 8192
METHODS = ('lookup','rank','budget')


def generate(law):
    start = time.monotonic()
    rows = rebuild('FI')[30:]
    slots = [(h,j) for h,row in enumerate(rows)
             for j in range(len(row)-1026) if j==0 or row[j-1]==' ']
    info = json.loads((R/'oracle.json').read_text())[law]['oracle']
    tables = {}
    for h in ([None] if law=='Pool' else range(20)):
        source = rows if h is None else [rows[h]]
        windows = Counter(rows[i][j:j+1027] for i,j in slots if h is None or i==h)
        size = sum(windows.values())
        model = Trigram(source)
        ratios = {x:(c/size)/(100*model.prob(x)) for x,c in windows.items()}
        tables[h] = (Independent(source,3),ratios)
    path = G/(law+'.jsonl')
    with path.open('w') as f:
        for i in range(COUNT):
            h,j = rng('verify',law,i,'natural').choice(slots)
            walk,table = tables[h if law=='Rune' else None]
            xs = walk.make(rng('verify',law,i,'decoys'),False)
            p = rows[h][j:j+1027]
            # Swap into a uniformly chosen slot. All other slots are iid.
            slot = rng('verify',law,i,'slot').randrange(100)
            null = choose(xs,table,info,rng('verify',law,i,'null'))
            ac = sum(x in table for x in xs)
            xs[slot] = p
            select = choose(xs,table,info,rng('verify',law,i,'mixed'))
            print(json.dumps([null,select,ac,[k for k,x in enumerate(xs) if xs.count(x)>1]]),
                  file=f)
            if (i+1)%2048==0:
                print(law,i+1,time.monotonic()-start,flush=True)
    save(R/(law+'_seal.json'),pin(path))


def choose(xs,table,info,r):
    hits = [(table[x],r.random(),i) for i,x in enumerate(xs) if x in table]
    if not hits:
        return [-1]*3
    best,_,index = max(hits)
    accept = best>info['cut'] or (best==info['cut'] and r.random()<info['boundary'])
    return [max(hits,key=lambda item:item[1])[2],index,index if accept else -1]


def grade(law):
    path = G/(law+'.jsonl')
    assert pin(path)==json.loads((R/(law+'_seal.json')).read_text())
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    assert len(rows)==COUNT
    result = {}
    for k,m in enumerate(METHODS):
        calls = correct = wrong = abstain = same = collisions = 0
        for i,(null,mixed,hits,duplicates) in enumerate(rows):
            assert (null[0]>=0)==(hits>0)
            slot = rng('verify',law,i,'slot').randrange(100)
            calls += int(null[k]>=0)
            correct += int(mixed[k]==slot)
            abstain += int(mixed[k]<0)
            wrong += int(mixed[k]>=0 and mixed[k]!=slot)
            collisions += slot in duplicates
            if mixed[k]==slot:
                same += 1
            elif mixed[k]>=0 and slot in duplicates:
                # Replay any ambiguous slot tags for exact equality.
                same += int(matches(law,i,mixed[k]))
        assert correct+wrong+abstain==COUNT
        result[m] = dict(calls=calls,correct=correct,wrong=wrong,abstain=abstain,
                         text=same,collisions=collisions)
    reference = json.loads((R/'oracle.json').read_text())[law]['oracle']
    predictions = [reference['lookup'],reference['best'],reference['capped'],
                   min(1/32,reference['lookup'])]
    actual = [result['lookup']['calls'],result['rank']['correct'],result['budget']['correct'],
              result['budget']['calls']]
    result['maxError'] = max(abs(a/COUNT-b) for a,b in zip(actual,predictions))
    result['copies'] = sum(x[2] for x in rows)
    save(R/(law+'_verify.json'),result)
    print(law,result)
    assert result['maxError']<.02


def matches(law,i,other):
    rows = rebuild('FI')[30:]
    slots = [(h,j) for h,row in enumerate(rows)
             for j in range(len(row)-1026) if j==0 or row[j-1]==' ']
    h,j = rng('verify',law,i,'natural').choice(slots)
    walk = Independent(rows if law=='Pool' else [rows[h]],3)
    xs = walk.make(rng('verify',law,i,'decoys'),False)
    return xs[other]==rows[h][j:j+1027]


if __name__=='__main__':
    if sys.argv[1]=='generate':
        generate(sys.argv[2])
    else:
        grade(sys.argv[2])

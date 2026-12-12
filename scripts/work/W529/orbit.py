"""Condition on each five-cell multiset. See Follow-up 12."""
import hashlib
import json
import random
import subprocess
import time
from collections import Counter
from bounds import ALLOWED
from five import backward,blocks,legal
from test import OUT,B,ABC
from windows import training
from replay import inputs

def sample(row,i):
    rng = random.Random(int(hashlib.sha256(f'W529|orbit|{i}'.encode()).hexdigest(),16))
    while True:
        copy = row.copy()
        for r in range(20):
            j = r+20 if r>=3 else r+40
            tail = row[j::20]
            rng.shuffle(tail)
            copy[j::20] = tail
        if all(a!=b for a,b in zip(copy,copy[1:])):
            assert copy[:23]==row[:23]
            assert all(sorted(copy[r::20])==sorted(row[r::20]) for r in range(20))
            return copy

def main():
    start = time.perf_counter()
    grams = training()
    lines = [str(len(grams))]
    lines.extend(' '.join(str(ABC.index(c)) for c in g) for g in sorted(grams))
    lines.append(' '.join(str(ABC.index(c.upper()) if c.isalpha() else
                        29 if c in ALLOWED[54] else 30) for c in ABC))
    lines.append(' '.join(str(ABC.index(c)) for c in B))
    rows,marker = inputs()
    row = rows[3]
    assert row[0]!=marker
    def run(cases):
        s = lines+[' '.join(map(str,x)) for x in cases]
        output = subprocess.check_output(['generated/work_W529/orbit'],input='\n'.join(s)+'\n',text=True)
        ans = [list(map(int,x.split())) for x in output.splitlines()]
        assert len(ans)==len(cases)
        for pinned,possible,calls,*hist in ans:
            assert len(hist)==39 and sum(hist)==880 and 0<=pinned<=possible<=sum(hist[31:])
        return ans
    eye = run([row])[0]
    assert eye[1]==237
    oracle = 0
    for step in (20,-20):
        for index in range(61):
            k = [ABC.index(c) for c in (B*5)[index:index+40]]
            options = blocks(row,step,k,index%5,40)
            oracle += int(legal(31,20,backward(options,grams)))
    assert eye[0]==oracle
    print(eye,flush=True)
    scores = []
    draws = [sample(row,i) for i in range(999)]
    for i in range(0,999,25):
        scores.extend(tuple(x[:2]) for x in run(draws[i:i+25]))
        if len(scores)%100==0:
            print(len(scores),time.perf_counter()-start,flush=True)
    out = dict(eye=eye,distinct=len(set(map(tuple,draws))))
    for j,key in enumerate(['pinned','full']):
        vals = sorted(s[j] for s in scores)
        assert len(vals)==999
        hits = sum(x>=eye[j] for x in vals)
        out[key] = dict(hist=dict(sorted(Counter(vals).items())),hits=hits,
                        p=(hits+1)/1000,any=sum(x>0 for x in vals))
        print(key,eye[j],hits,vals[0],vals[499],vals[-1],out[key]['any'])
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (OUT/'orbit.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()

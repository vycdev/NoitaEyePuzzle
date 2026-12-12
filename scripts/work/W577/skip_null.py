"""Minimum total insertion cost with exact collision constraints."""
from subprocess import Popen,PIPE
from itertools import combinations
from collections import Counter
import json
import sys
from time import perf_counter
from scan import WORDS,MODES,code,rng,shuffled,text,OUT,ROOT
from replay import raw,spelling,pairset


def run():
    start = perf_counter()
    hall = '--hall' in sys.argv
    verify = '--verify' in sys.argv
    binary = 'subseq_hall' if hall else 'subseq'
    proc = Popen([str(ROOT/'generated/work_W577'/binary)],stdin=PIPE,stdout=PIPE,text=True)
    def ask(count,gap,lines):
        print(count,gap,*[v for line in lines for v in (len(line),*line)],file=proc.stdin,flush=True)
        return tuple(map(int,proc.stdout.readline().split()))
    gen = rng('subseq-tiny',0)
    for r in range(1000):
        m = gen.randrange(3,14)
        n = gen.randrange(2,min(m,9)+1)
        x = [gen.randrange(7) for _ in range(m)]
        gap = gen.randrange(m)
        if hall:
            gap = 200
        t = [gen.randrange(5) for _ in range(n)] if r%2 else [x[i] for i in sorted(gen.sample(range(m),n))]
        a = ask(0,gap,[t,x])
        expected = {}
        suffix = 10000
        p = pairset(t)
        for pos in combinations(range(m),n):
            if max(j-i-1 for i,j in zip(pos,pos[1:]))<=gap and pairset([x[i] for i in pos])==p:
                expected[pos[0]] = min(pos[-1],expected.get(pos[0],m))
                if pos[-1]==m-1:
                    suffix = min(suffix,m-pos[0]-n)
        assert a[0]==suffix and dict(zip(a[1::2],a[2::2]))==expected,(t,x,gap,a,expected,suffix)
    y = raw()
    def solve(packet,words,g=200):
        return ask(len(packet),g,[code(spelling(words,*key)) for key in MODES]+[v[1:] for v in packet])
    actual = solve(y,WORDS)
    records = {g:solve(y,WORDS,g) for g in range(136)}
    assert actual==records[135]
    assert all(all(i>=j for i,j in zip(records[g],records[g+1])) for g in range(135))
    threshold = min(g for g in records if min(records[g])<10000)
    print(actual,threshold,records[threshold],flush=True)
    assert actual[:2]==(10000,128)
    result = dict(eye=actual,threshold=threshold,frontier={g:v for g,v in records.items() if not g or records[g-1]!=v})
    for label in ('N1','text'):
        freq = Counter()
        sample = []
        for r in range(24 if label=='text' and verify else 999):
            gen = rng(label,r)
            v = solve(shuffled(y,gen),WORDS) if label=='N1' else solve(y,text(gen))
            freq[v]+=1
            if r<24:
                sample.append(v)
            if hall and (r<10 or r%50==0):
                print(label,r,perf_counter()-start,flush=True)
        stats = [sum(n for v,n in freq.items() if test(v)) for test in
                 (lambda v:min(v)<10000,lambda v:min(v)<=min(actual),lambda v:v[2]<10000)]
        print(label,stats,perf_counter()-start,flush=True)
        result[label] = dict(sample=sample,tails=stats,histogram=sorted([*k,n] for k,n in freq.items()))
    proc.stdin.close()
    assert proc.wait()==0
    result['seconds'] = perf_counter()-start
    name = 'hall.json' if hall else 'skip_null.json'
    if verify:
        verified = json.loads((OUT/'hall.json').read_text())
        for key in ('eye','threshold','frontier','N1'):
            assert verified[key]==json.loads(json.dumps(result[key]))
        assert verified['text']['sample']==list(map(list,result['text']['sample']))
        name = 'subset.json'
    (OUT/name).write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    run()

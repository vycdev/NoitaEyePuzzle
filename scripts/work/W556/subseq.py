"""Supply only the known text and observed ranks to two pair-constraint recurrences."""
import time,subprocess,json
from math import comb
from itertools import combinations
from guide import OUT,rng,load,S
EXE='generated/work_W556/subseq'
CORE=S.replace(' ','').replace('SS','S')[:-4]
assert len(CORE)==102 and CORE.endswith('DISC')
def run(cases,exe=EXE):
    lines=[' '.join([s,str(len(v)),*map(str,v)]) for s,v in cases]
    proc=subprocess.run([exe],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in proc.stdout.splitlines()]
    assert len(rows)==len(lines)
    return rows

def brute(t,v):
    return int(any(all(t[i]==t[j] or v[p[i]]!=v[p[j]] for i in range(len(t)) for j in range(i)) for p in combinations(range(len(v)),len(t))))

def controls():
    start=time.monotonic()
    cases=[]
    expected=[]
    for i in range(1600):
        r=rng('sub-tiny',i)
        s=''.join(r.choices('ABCD',k=r.randrange(1,11)))
        v=r.choices(range(r.randrange(1,9)),k=r.randrange(1,15))
        cases.append((s,v))
        expected.append(brute(s,v))
    d=load()
    for i in range(24):
        r=rng('sub-plant',i)
        v=[]
        a=[x for x in range(83) if x!=d['E3'][0]]
        r.shuffle(a)
        for c in CORE:
            x=a[ord(c)-65]
            v.append(x if v[-1:]!=[x] else a[ord(c)-65+26])
        clean=v.copy()
        for j in range(i%6):
            pos=r.randrange(len(v)+1)
            v.insert(pos,a[60+j])
        assert all(x!=y for x,y in zip(v,v[1:]))
        cases.append((CORE,v))
        expected.append(1)
        # One repeated rank on T/I, no slack in this second packet.
        v=clean
        v[2]=v[0]
        assert all(x!=y for x,y in zip(v,v[1:]))
        cases.append((CORE,v))
        expected.append(0)
    return cases,expected

def main():
    start=time.monotonic()
    d=load()
    cases,expected=controls()
    for row,e in zip(run(cases),expected):
        assert row[0]==e==row[3],(row,e)
    print('passed',len(cases),sum(expected),flush=True)
    out={}
    for s in [CORE,S.replace(' ','')]:
        reports={}
        for name,b in d.items():
            tic=time.monotonic()
            row=run([(s,b[1:])])[0]
            print(name,len(s),row,time.monotonic()-tic,flush=True)
            assert -1 in row or row[0]==row[3]
            reports[name]=[comb(len(b)-1,len(s)),row]
        out[len(s)]=reports
        if all(r[0]==r[3]==0 for _,r in reports.values()): break
    seconds=time.monotonic()-start
    print(seconds)
    (OUT/'subseq.json').write_text(json.dumps(dict(cases=len(cases),positive=sum(expected),rows=out,seconds=seconds))+'\n')
if __name__=='__main__': main()

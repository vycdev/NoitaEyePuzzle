"""Small clock certificates and replay without the E3 panel or opening runs."""
import json
from pathlib import Path
from itertools import combinations
from clock_check import A,B,shortest,inconsistent
from replay import OUT


def main():
    lines=Path('data/raw/lymm_alignments.txt').read_text(encoding='utf-8-sig').splitlines()
    start=lines.index('Alignments')+1
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    text=dict(zip(names,lines[start:start+9]))
    rows=json.loads(Path('data/derived/messages.json').read_text())['messages']
    events=[]
    for n,m in rows.items():
        if n=='east3': continue
        v=m['values']
        for j in range(len(v)-1):
            if (n in A and 1<=j<=23) or (n in B and 1<=j<=19): continue
            if j==109 and n in ('east2','east5'): continue
            events.append((n,j,v[j],v[j+1]))
    assert len(events)==763
    rel=[(a[1],b[1],int(a[2]!=b[2]),a,b) for a,b in combinations(events,2) if set(a[2:])==set(b[2:])]
    report={}
    for mode in ('reverse_only','either'):
        selected=[c for c in rel if mode=='either' or c[2]]
        cert=shortest(selected)
        parity=0
        for k,(i,j,d,a,b) in enumerate(cert):
            assert not inconsistent(cert[:k]+cert[k+1:])
            for n,p,x,y in (a,b):
                assert tuple(ord(c)-32 for c in text[n][p:p+2])==(x,y)
            assert bool(d)==(a[2:]==b[2:][::-1])
            parity^=(2<<i)^(2<<j)^d
        assert parity==int(bool(cert))
        report[mode]=dict(comparisons=len(selected),certificate=cert)
    print(report)
    (OUT/'certificate.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__': main()

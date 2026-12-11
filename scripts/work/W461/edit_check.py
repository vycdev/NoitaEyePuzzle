"""Audit the stress test using distance detection, sweep and packed integer polynomials."""
from math import prod
from random import Random
from fractions import Fraction
import json,time,sys
import source as s
import audit,diagnose,sweep
from run import write
from interior import MENU

def half(index):
    start=time.monotonic()
    rows=json.loads((s.OUT/f'edit{index}.json').read_text())['rows']
    dist=audit.distance_detector()
    s.law_free=diagnose.fast_audit
    books=[audit.read_book(x) for x in ('EN','FI')]
    seen=set()
    tested=[]
    for meta,records in rows:
        if time.monotonic()-start>=900: break
        m,retry,keyretry,offsets,degrees=meta
        h=m-47000001
        idx=h//36
        i,x,j,y,n=s.FULL[idx]
        assert retry==0
        for v,r in enumerate(records[1:]):
            observed,(law,)=r[0],r[2]
            count,pair=law
            if count<2: continue
            if pair[0]==0:
                if (idx,v) in seen: continue
                seen.add((idx,v))
            book=books[h%2]
            _,off=s.tree_source(book,s.derive(m,'source'),'P')
            text=audit.restore(book,dict(master=m,offsets=off),s.FULL)
            delta=offsets[v//2]
            t=x+delta
            assert text[i][t]==text[j][y+delta]<26
            choices=sorted(set(range(26))-{text[i][t]})
            text[i][t]=26 if v%2 else Random(f'W461/edit/{m}/{delta}').choice(choices)
            assert text[i][t]!=text[j][y+delta]
            c=audit.circular(text,s.key(m+keyretry*10000000))
            assert s.legal(c)
            raw=dist(c)
            assert len(raw)==observed
            w=a=b=[[u,l+4,z,q+4,k-8] for u,l,z,q,k in raw]
            while True:
                w,step=s.choose_trim(dict(lengths=s.L,glyphs=c,opening_pairs=s.PAIRS,n=83),w)
                if not step: break
                if 'conflict' in step: b=w
            e=(i,t,j,y+delta)
            assert sum(e in s.ties(g) for g in [raw,a,b,w])==count
            group=[k for k,(u,l,z,q,_) in enumerate(a) if (u,z,q-l)==(i,j,y-x)]
            mask=[[0]*length for length in s.L]
            mask[i][t]=1
            distribution,_=sweep.distribution([a[k] for k in group],[w[k] for k in group],mask)
            assert [distribution.get(0,0),sum(distribution.values())]==pair
            tested.append([m,v])
    data=dict(tested=tested,zeros=len(seen),seconds=time.monotonic()-start)
    write(f'check{index}.json',data)
    print(index,len(tested),len(seen),data['seconds'])

def verify():
    rows=sum([json.loads((s.OUT/f'edit{i}.json').read_text())['rows'] for i in [0,1]],[])
    checked=sum([json.loads((s.OUT/f'check{i}.json').read_text())['tested'] for i in [0,1]],[])
    main=json.loads((s.OUT/'edit_summary.json').read_text())
    out={}
    needed=set()
    for v,name in enumerate(MENU):
        laws=[]
        seen=set()
        losses=0
        for meta,records in rows:
            count,pair=records[v+1][2][0]
            if count<2: continue
            m=meta[0]
            idx=(m-47000001)//36
            if pair[0] or idx not in seen:
                needed.add((m,v))
                if not pair[0]: seen.add(idx)
            laws.append(pair)
            losses+=int(count<4)
        denom=prod(b for a,b in laws)
        bits=denom.bit_length()
        # Each coefficient is at most the sum, so adjacent digits cannot carry.
        packed=prod((a<<bits)+(b-a) for a,b in laws)
        coeff=[(packed>>(bits*k))% (1<<bits) for k in range(len(laws)+1)]
        assert sum(coeff)==denom
        p=float(Fraction(sum(coeff[losses:]),denom))
        assert p==main[name]['all']['null']['p']
        out[name]=dict(losses=losses,p=p,variable=sum(0<a<b for a,b in laws),
                       forced=sum(a==b for a,b in laws),zeros=len(seen))
    assert set(map(tuple,checked))==needed
    print(out)
    write('edit_check.json',out)

if __name__=='__main__':
    if sys.argv[1]=='summary': verify()
    else: half(int(sys.argv[1]))

"""Input checks, invariance controls and W799 decision."""
from bisect import bisect_left,bisect_right
from collections import Counter
import csv
import json
import sys
import time
from base import (CELLS,D,EYE,L,ROLES,ROOT,OUT,TMP,W,model,stream,practice,save,
                  geometry,physical)
from detector import detect,summary,PAIRS,TRIPLES,NIL


def inputs():
    L.ATLAS=L.ATLAS_OLD
    h=model.header()
    L.ATLAS=[]
    messages=json.loads(model.INPUT['messages.json'].read_text())['messages']
    tri={}
    with model.INPUT['trigrams.csv'].open() as f:
        for x in csv.DictReader(f):
            tri[x['message'],int(x['index'])]=(int(x['row_pair']),x['type'],x['digits_base5'])
    total=0
    for name,row in zip(L.KEYS,L.EYES):
        raw=messages[name]['rows']
        c=0
        for t in range(0,len(raw),2):
            top,bot=raw[t:t+2]
            for i in range(0,len(top),3):
                up=top[i:i+2]+[bot[i]]
                down=bot[i+1:i+3][::-1]+top[i+2:i+3]
                for kind,digits in [('up',up),('down',down)]:
                    if not digits:
                        continue
                    assert len(digits)==3
                    assert (t//2,kind,''.join(map(str,digits)))==tri[name,c]
                    assert row[c]==sum(d*5**(2-j) for j,d in enumerate(digits))
                    c+=1
        assert c==len(row) and 3*c==sum(map(len,raw))
        total+=c
    assert total==1036
    files=list(model.INPUT.values())+[W/'W780'/n for n in
                                     ('model.py','geometry.py','moving.py','overlap.hpp')]
    return dict(header=h,python=sys.version,inputs={str(p.relative_to(ROOT)):model.receipt(p) for p in files})


def menu():
    # One possible triple shift is a placement with common length >=24.
    # Enumerate pairwise-valid candidates and check the intersection too.
    h=[v-21 for v in L.LENS]
    all_d=sum(h[p]+h[q]-2 for p,q in PAIRS)
    def ds(p,q):
        return [d for d in range(24-h[p],h[q]-23) if d]
    eligible=sum(len(ds(p,q)) for p,q in PAIRS)
    count=0
    for p,q,r in TRIPLES:
        qr=set(ds(q,r))
        for a in ds(p,q):
            for b in ds(p,r):
                if b-a in qr:
                    assert min(h[p],h[q]-a,h[r]-b)-max(0,-a,-b)>=24
                    count+=1
    return dict(nonempty_offsets=all_d,eligible_offsets=eligible,possible_triples=count)


def load(lang,act,role):
    f=TMP/f'{lang}{act}_{role}.jsonl'
    meta=json.loads((OUT/'practice.json').read_text())['files'][f.name]
    assert model.receipt(f)['sha256']==meta['sha256']
    rows=[json.loads(line) for line in f.read_text().splitlines()]
    assert len(rows)==meta['n']
    return rows


def tails(sorted_scores,s):
    n=len(sorted_scores)
    low=bisect_right(sorted_scores,s)
    high=n-bisect_left(sorted_scores,s)
    return dict(le=low,ge=high,p=min(1.,2*(1+min(low,high))/(n+1)))


def rec(rows,scores,target,role):
    vals=[r['score'] for r in rows]
    n=len(vals)
    tt=[tails(scores,v) for v in vals]
    rejects=sum(t['p']<=.01 for t in tt)
    out=dict(n=n,empty=vals.count(list(NIL)),multiple=sum(r['alignments']>1 for r in rows),
             tied=sum(r['ties']>1 for r in rows),ge_eye=sum(v>=target for v in vals),
             rejected=rejects,high_rejections=sum(t['p']<=.01 and t['ge']<t['le'] for t in tt),
             median=sorted(vals)[(n-1)//2],intervals=sum(r['intervals'] for r in rows),
             groups=sum(r['groups'] for r in rows),joins=sum(r['joins'] for r in rows),
             size_counts={' '.join(map(str,k)):v for k,v in sorted(Counter(tuple(v[:3]) for v in vals).items())})
    if role!='absent':
        out.update({k:sum(r[k] for r in rows) for k in ('selected','among','found')})
    return out


def evaluate(cell,target,checks):
    data={role:load(*cell,role) for role in ROLES}
    scores=sorted(r['score'] for r in data['ref'])
    t=tails(scores,target)
    arms={role:rec(v,scores,target,role) for role,v in data.items()}
    for x in checks:
        assert tails(scores,list(x))==t
    powered=arms['interrupted']['rejected']<=6 and arms['absent']['rejected']>=240
    return dict(eye=t,arms=arms,powered=powered,passes=powered and t['p']<=.01)


def invariance():
    checks=[]
    # Renaming the deck induces the same pointwise relabelling on every
    # practice output. Check physical movement on a different case per control.
    for mode in ('labels','heads'):
        for i in range(8):
            rng=stream('control',mode,i)
            if mode=='labels':
                mapping=rng.sample(range(83),83)
                rows=[[row[0]]+[mapping[x] for x in row[1:]] for row in L.EYES]
                deck=[mapping[x] for x in D]
            else:
                deck=rng.sample(D[:74],74)+D[74:]
                rows=L.EYES
                mapping=[deck[D.index(x)] for x in range(83)]
            case=CELLS[i%4]
            tx,org,key,_=practice(*case,'ref',i)
            ct=model.encode(tx,key)
            changed=physical(tx,key,deck)
            assert changed==[[-1]+[mapping[x] for x in row[1:]] for row in ct]
            assert detect(changed)==detect(ct)
            checks.append(detect(rows))
    return checks


if __name__=='__main__':
    begin=time.monotonic()
    info=inputs()
    info['menu']=menu()
    checks=invariance()
    h,g,j=detect(L.EYES,True)
    assert all(v==(h,g,j) for v in checks)
    observed=summary(j,EYE)
    named=geometry(L.EYES)
    assert (*named[4:7],named[1],named[3])==observed['planted_score']
    controls=[summary(v[-1],EYE)['score'] for v in checks]
    cells={l+str(a):evaluate((l,a),list(observed['score']),controls) for l,a in CELLS}
    verdict='NOTHING' if all(c['passes'] for c in cells.values()) else 'UNCLEAR'
    save('main',dict(**info,observed=observed,geometry=named,controls=controls,
                     intervals=h,joins=sorted(j.items()),cells=cells,verdict=verdict,
                     seconds=round(time.monotonic()-begin,3)))
    print(info['menu'],observed,named,verdict)
    for k,c in cells.items():
        print(k,c['eye'],c['powered'])
        for role,arm in c['arms'].items():
            print(role,{k:v for k,v in arm.items() if k!='size_counts'})

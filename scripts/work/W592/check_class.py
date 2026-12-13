"""Directly restrict physical-support strings. Compare with the decision diagrams."""
from collections import Counter
from time import process_time as cpu
from random import Random
import numpy as np
from transport import load,save,flat,support,sha256

def decision(models,d):
    part=sum(((d>>c)&1)<<i for i,c in enumerate((44,45,50)))
    obj=models[part]
    def walk(v):
        while v>1:
            c,lo,hi=obj['nodes'][v-2]
            v=hi if d&(1<<c) else lo
        return bool(v)
    return list(map(walk,obj['roots']))

def project(rows,labels,fixed,d):
    # Replace each fresh glyph with 83 plus its LAST retained position.
    keep=[c for c in range(54) if not d>>c&1]
    if not keep: return 1,0
    x=rows[:,keep].copy(order='C')
    last=np.empty((len(x),14),dtype=np.uint8)
    free=np.full(83,-1,dtype=np.int16)
    free[sorted(set(range(83))-fixed)]=np.arange(14)
    places=[]
    for j in range(len(keep)):
        y=free[x[:,j]]
        ids=np.flatnonzero(y>=0)
        if len(ids):
            idx=(ids,y[ids])
            last[idx]=83+j
            places.append((j,idx))
    for j,idx in places: x[idx[0],j]=last[idx]
    keys=x.view('V'+str(len(keep))).ravel()
    # Group equal bytes, OR all move flags, one shared flag for off-list.
    _,idx=np.unique(keys,return_inverse=True)
    mask=np.zeros(len(x),dtype=np.uint16)
    np.bitwise_or.at(mask,idx.ravel(),labels)
    hits=mask[mask>256]&255
    return len(hits),int(np.sum((hits&(hits-1))==0))

def main():
    start=cpu()
    obj=load('classification.json')
    assert obj['status']=='EXHAUSTED'
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    fixed=set(flat(wire))
    records=[]
    labels=[]
    for i,(m,r) in enumerate(zip(moves,load('census9.json')['rows'],strict=True)):
        a,n=support(text,wire,m)
        assert n==r['fits'] and sha256(b''.join(sorted(a))).hexdigest()==r['digest']
        records.extend(a)
        labels.extend([1<<min(8,i)]*len(a))
    labels=np.array(labels,dtype=np.uint16)
    rows=np.frombuffer(b''.join(records),dtype=np.uint8).reshape(-1,54)
    expected={}
    for r in load('census9.json')['history']:
        d=sum(1<<c for c in range(54) if 30+c%6>=r['h'])
        expected[d]=(r['cross'],r.get('false_possible',0))
    ties=load('ties.json')
    for r in ties['roots']+load('loss.json')['tests']+[ties['best']]:
        expected[sum(1<<c for c in r['erase'])]=(r['cross'],r['false'])
    rng=Random(592)
    new=[44,45,50]
    old=sorted(set(range(54))-set(new))
    tests=set(expected)
    for part in range(8):
        for size in (1,3,7,12,23,36,46,50):
            tests.add(sum(1<<c for c in rng.sample(old,size)+[c for i,c in enumerate(new) if part>>i&1]))
    checks=[]
    for d in sorted(tests):
        values=project(rows,labels,fixed,d)
        if d in expected: assert expected[d]==values,(d,expected[d],values)
        assert decision(obj['models'],d)==list(map(bool,values)),(d,values)
        checks.append((d,*values))
    print(len(checks),cpu()-start)
    save('direct.json',dict(tests=checks,cpu=cpu()-start))
if __name__=='__main__': main()

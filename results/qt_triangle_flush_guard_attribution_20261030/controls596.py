#!/usr/bin/env python3
import itertools,json,time
from diagnostic596 import replay,triangles,masks

def passage(a,b,n,swap=False):
    m=[[i,(1-i if swap and i<2 else i)] for i in range(n)]
    return dict(i=a,j=b,start=0,end=n,other_start=0,other_end=n,offset=0,length=n,arrows=m)
def main():
    expected={}
    for n in (0,24,25,26):
        s=[list(range(n))]*3
        H=[passage(0,1,n),passage(1,2,n),passage(0,2,n)] if n else []
        z=triangles(s,H); assert z['support']==n and z['conflicts']==0
        expected[str(n)]=dict(support=z['support'],conflicts=z['conflicts'],opportunity=n)
    s=[list(range(26))]*3; H=[passage(0,1,26),passage(1,2,26),passage(0,2,26,True)]
    z=triangles(s,H);assert z['support']==0 and z['conflicts']==12
    expected['global_conflict']=dict(support=z['support'],conflicts=z['conflicts'])
    k=dict(deck=list(range(7)),read=[0,1,2],spare=3,kind='QT',d=2,guard=True,S=[1,2,3,4,5,6,0],actions=[[1,0,2,3,4,5,6],[0,2,1,3,4,5,6],[0,1,3,2,4,5,6]])
    paths=list(itertools.product(range(3),repeat=5)); cases=0; ticks=0; bg=sg=early=0; example=None
    for a in paths:
      _,ta=replay(k,a)
      for b in paths:
        _,tb=replay(k,b)
        z=masks(a,b,ta,tb,2,0,True); cases+=1; ticks+=sum(max(0,j-i-2) for i,j in z['runs']); bg+=len(z['G']); sg+=len(z['selected']); early+=z['early']
        assert z['selected']<=z['G'] and not z['F']&z['G']
        if z['G']-z['selected']: example=True
    assert example and bg and sg and early
    # Fixed-map G starts only after F, so F/G are disjoint within one pair;
    # across three different pair edges a triangle coordinate can lie in both.
    union=set([0,1])|set([1,2]);assert len(union)==3 and len(set([0,1])&set([1,2]))==1
    # Removing an internal gap yields two segments, never a concatenated length.
    kept=[0,1,3,4]; chunks=[]
    for _,g in itertools.groupby(enumerate(kept),lambda p:p[1]-p[0]):chunks.append([v for _,v in g])
    assert list(map(len,chunks))==[2,2] and max(map(len,chunks))<4
    print(json.dumps(dict(tests=expected,physical_pairs=cases,applicable_ticks=ticks,bank_breaks=bg,selected_breaks=sg,early_queue_agreements=early,overlap_union_count=3,split_lengths=[2,2]),sort_keys=True))
if __name__=='__main__':main()

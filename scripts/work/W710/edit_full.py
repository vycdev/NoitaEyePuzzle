"""Check the admitted boundaries by counting gaps and minimizing substitutions."""
from functools import lru_cache
from collections import Counter
import json
from common import C,H,OUT,book,panels,time,write,decks
from masks import patterns
from edit import cheap,opposite,half

def distance(v):
    @lru_cache(None)
    def loss(mask):
        if not mask or not (mask&(mask-1)): return 0
        return min(bin(mask&~x).count('1') for x in v)
    return loss

def surviving(source,bank,cost,back):
    # All placements of g gaps, keeping the proposed diagonal letters.
    # Updating only the changed occurrence mask gives the exact partial bound.
    by=[0]*30
    loss=distance(bank)
    def rec(t,i,g,h):
        if t==32:
            if i+g<=len(source): yield tuple(by)
            return
        if i<len(source):
            a=source[i]
            q=by[a]
            v=q|(1<<t)
            drop=loss(v)-loss(q)
            if drop<=h:
                by[a]=v
                yield from rec(t+1,i+1,g,h-drop)
                by[a]=q
        if g:
            yield from rec(t+1,i,g-1,h)
            if i<len(source): yield from rec(t,i+1,g-1,h)
    ans=set()
    for g in range(cost+1):
        for row in rec(0,0,g,cost-g):
            if back: row=tuple(int(format(x,'032b')[::-1],2) for x in row)
            ans.add((g,row))
    assert ans
    return ans

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'edit.json').read_text())
    rows={}
    for tag,rec in prior['eye'].items():
        if not rec['admitted']: continue
        lang,name,frame,side=tag.split('-')
        d=decks()[name]
        f=int(frame[1:])
        wire=panels()[0][f][0 if side=='E1' else 1]
        text=book(lang)[0]
        n=len(text)
        init=5 if f==3 else -1
        left,right=half(d,wire[:32],init,True),half(d,wire[32:],wire[31],False)
        full=distance(patterns(d,wire,init))
        a,b=((C.c_ubyte*(n+1))() for _ in range(2))
        cheap(left,len(left),text[::-1],n,2,a)
        cheap(right,len(right),text,n,2,b)
        tally=(H*3)()
        opposite(left,len(left),text[::-1],n,2,5,a,b,tally)
        opposite(right,len(right),text,n,2,5,b,a,tally)
        data=[]
        tried=0
        for mid,(i,j) in enumerate(zip(bytes(a)[::-1],bytes(b))):
            if i+j>5: continue
            assert i+j==5
            l=surviving(text[max(0,mid-32-i):mid][::-1],left,i,True)
            r=surviving(text[mid:mid+32+j],right,j,False)
            tried+=len(l)*len(r)
            assert tried<=2000000
            hist=Counter(g+h+sum(full(x|(y<<32)) for x,y in zip(s,t)) for g,s in l for h,t in r)
            data.append(dict(costs=[i,j],left=len(l),right=len(r),losses=hist))
        assert len(data)==sum(rec['admitted'].values())
        print(tag,data,flush=True)
        rows[tag]=data
    write('edit_full.json',dict(eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()

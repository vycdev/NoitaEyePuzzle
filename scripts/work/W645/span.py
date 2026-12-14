"""Independent letter-span constraint proof for free and repeatable cuts."""
from margins import *
from itertools import accumulate
import anywhere

class Limit:
    def __init__(self):
        self.nodes=0
    def visit(self):
        self.nodes+=1
        if self.nodes>50000000:
            raise OverflowError('cap')


def options(layout,start,widths):
    # Enumerate admissible intervals of letters around the fixed vowels.
    # An interior word fragment on either side must contain another vowel.
    text=layout.text
    rows=[]
    for k in widths:
        i=layout.word[start]
        first=layout.v[start][0]
        last=layout.v[start+k-1][0]
        assert last-first+1==k
        a,b=layout.bounds[i:i+2]
        low=first
        while low>a and text[low-1] not in V:
            low-=1
        high=last+1
        while high<b and text[high] not in V:
            high+=1
        pairs=[(l,r,text[l:r]) for l in range(low,first+1) if low!=a or l==a
               for r in range(last+1,high+1) if high!=b or r==b]
        rows.append(pairs)
        start+=k
    return rows


def trim(dom,y,positions,labels):
    def link(p,q):
        return p[1]==q[0] and q[3]==int(p[2]==q[2] and not p[3])
    while True:
        old=sum(map(len,dom))
        for i in range(1,len(dom)):
            dom[i]=[q for q in dom[i] if any(link(p,q) for p in dom[i-1])]
            if not dom[i]:
                return False
        for i in range(len(dom)-1,0,-1):
            dom[i-1]=[p for p in dom[i-1] if any(link(p,q) for q in dom[i])]
            if not dom[i-1]:
                return False
        used={}
        for u,indices in positions.items():
            overlap=set.intersection(*({p[2:4] for p in dom[i]} for i in indices))
            if not overlap:
                return False
            if len(overlap)==1:
                key=next(iter(overlap))
                if key in used:
                    return False
                used[key]=u
            if len(indices)>1:
                for i in indices:
                    dom[i]=[p for p in dom[i] if p[2:4] in overlap]
        for i,row in enumerate(dom):
            dom[i]=[p for p in row if used.get(p[2:4],y[i])==y[i]]
            if not dom[i]:
                return False
        if labels:
            forced={}
            for row in dom:
                if len(row)==1:
                    for key,v in row[0][4]:
                        if forced.setdefault(key,v)!=v:
                            return False
            for i,row in enumerate(dom):
                dom[i]=[p for p in row if all(forced.get(key,v)==v for key,v in p[4])]
                if not dom[i]:
                    return False
        if sum(map(len,dom))==old:
            return True


def search(layout,y,s,widths,counter,labels=None):
    rows=options(layout,s,widths)
    positions=defaultdict(list)
    for i,c in enumerate(y):
        positions[c].append(i)
    for indexes in positions.values():
        if len(indexes)>1:
            raw=set.intersection(*({v[2] for v in rows[i]} for i in indexes))
            if not raw:
                return
            for i in indexes:
                rows[i]=[v for v in rows[i] if v[2] in raw]
    dom=[]
    for i,row in enumerate(rows):
        opts=[]
        for l,r,w in row:
            rules=labels(layout,l,r) if labels else ()
            if rules is None:
                continue
            opts.append((l,r,w,0,rules))
            if not i or any(q[2]==w and q[1]==l for q in rows[i-1]):
                opts.append((l,r,w,1,rules))
        if not opts:
            return
        dom.append(opts)

    def visit(d):
        counter.visit()
        if not trim(d,y,positions,labels):
            return
        choices=[(len(v),i) for i,v in enumerate(d) if len(v)>1]
        if not choices:
            sol=[v[0] for v in d]
            assert code([p[2:4] for p in sol])==code(y)
            return sol
        _,i=min(choices)
        for option in d[i]:
            sub=d[:]
            sub[i]=[option]
            hit=visit(sub)
            if hit:
                return hit
    return visit(dom)


if __name__=='__main__':
    anywhere.other=search
    anywhere.Count=Limit
    anywhere.main()

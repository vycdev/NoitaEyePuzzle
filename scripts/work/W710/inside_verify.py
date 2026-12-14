"""Verify joint depths with independent forward deques and set operations."""
from collections import Counter,defaultdict,deque
from functools import lru_cache
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,time,write,indep,decks,json
audit=bind(C.CDLL(str(GEN/'inside_verify.dylib')),'audit_inside',[S,S,I,S,I,I,P],I)

class Window(dict):
    """An in-memory stride domain with its two input indices."""

def physical(d,w,prev,text,bound):
    codes=(H*100000)()
    n=audit(d,w,prev,text,len(text),len(codes),codes)
    assert n>=0
    @lru_cache(None)
    def after_first(g):
        return [deque(d[(d.index(g)+step*i)%83] for i in range(1,84)) for step in range(1,83)]
    @lru_cache(None)
    def legal(times):
        permitted=set()
        for step,tape in enumerate(after_first(w[times[0]]),1):
            q=tape.copy()
            if all(indep.emit(q,w[t-1])[0]==w[t] for t in times[1:]): permitted.add(step)
        return frozenset(permitted)
    marginal=Counter()
    domains={bound:[],bound+1:[]}
    for number in codes[:n]:
        i,s=divmod(number,64)
        visits=defaultdict(tuple)
        choices={}
        depth=0
        for t in range(s,min(64,s+len(text)-i)):
            a=text[i+t-s]
            visits[a]+=(t,)
            if len(visits[a])>1:
                choices[a]=legal(visits[a])
                if not choices[a]: break
            depth+=1
            if depth in domains:
                row=Window(choices)
                row.start=(i,s)
                domains[depth].append(row)
        assert depth>=24
        marginal[depth]+=1
    return domains,[marginal[k] for k in range(24,65)]

def join(left,right,on_pair=None):
    # Split the right list on its first few repeated letters. Remove a
    # whole group as soon as its common demands contradict the left.
    common=[x for x,c in Counter(a for q in right for a in q).most_common(5)]
    groups=defaultdict(list)
    for q in right:
        groups[tuple(q.get(c) for c in common)].append(q)
    ok=trials=0
    for p in left:
        for key,rows in groups.items():
            if any(x and c in p and not p[c]&x for c,x in zip(common,key)): continue
            trials+=len(rows)
            for q in rows:
                if all(p[c]&q[c] for c in p.keys()&q.keys()):
                    ok+=1
                    if on_pair: on_pair(p.start,q.start)
    return ok,trials

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'inside.json').read_text())
    records={}
    ws,_=panels()
    for lang in BOOKS:
        text,_=book(lang)
        for f,both in ws.items():
            for name,d in decks().items():
                tag=f'{lang}-{name}-c{f}'
                obs=prior['eye'][tag]
                k=obs['max_joint']
                tic=time.monotonic()
                a,x=physical(d,both[0],-1 if f==1 else 5,text,k)
                b,y=physical(d,both[1],-1 if f==1 else 5,text,k)
                assert [x,y]==obs['exact_local']
                n,m=join(a[k],b[k])
                n1,m1=join(a[k+1],b[k+1])
                assert m+m1<=2000000 and n==obs['pairs'] and not n1
                records[tag]=dict(depth=k,counts=[n,n1],trials=m+m1,seconds=time.monotonic()-tic)
                print(tag,records[tag],flush=True)
    write('inside_verify.json',dict(eye=records,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()

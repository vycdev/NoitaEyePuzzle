"""Find contiguous pools with a common clock order. All order results are positive certificates."""
from common import *

def greedy(cons,n=82):
    # Grow a contiguous group until adding its last entry would form a cycle.
    edges=set()
    a=0
    bounds=[0]
    for b in range(1,n):
        new=set()
        for c in range(a,b):
            for i,j in ((b,c),(c,b)):
                k=(i-j)%n
                new.update((r,t) for y,r in cons[i] if y<k for z,t in cons[i] if z>=k)
        if not new: continue
        adj=defaultdict(list)
        for i,j in edges|new: adj[i].append(j)
        # Warshall using bit masks
        reach={i:sum(1<<j for j in v) for i,v in adj.items()}
        for i in adj:
            for j in adj:
                if reach[j]>>i&1: reach[j]|=reach[i]
        if any(m>>i&1 for i,m in reach.items()):
            bounds.append(b); a=b
        else: edges.update(new)
    return bounds

def main():
    start=time.process_time()
    rows=[]
    for name,w,d in packets():
        for key,B in d.items():
            for f in (1,3):
                ev=trace(w,B,f)
                cons=events(ev,slot(B))
                if not name.startswith('labels'):
                    arc=L.cell_events(B,f,w)
                    assert L.by_entry(arc)==cons
                    assert arc==[L.arcs_physical(B,f,m[f:]) for m in w]
                cuts=greedy(cons)
                assert len(cuts)<=27
                for a in A_LIST:
                    split=sorted(cuts+[i for i in range(1,82) if i not in cuts][:a-len(cuts)])
                    book=[sum(c<=i for c in split) for i in range(82)]
                    ok,ne=order_check(cons,book)
                    assert ok and len(set(book))==a
                    rows.append([name,key,f,a,len(cuts),ne,validate(ev,slot(B),book,'R'),validate(ev,slot(B),book,'F')])
    print(len(rows),max(r[4] for r in rows),sum(any(r[6:]) for r in rows),rows[:12])
    save('order',dict(fields='packet deck frame A initial_groups edges R_valid F_valid',rows=rows,cpu=time.process_time()-start))
if __name__=='__main__': main()

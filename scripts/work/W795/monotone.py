"""Follow-up 4. Decision over order only, no fitted text or stored solutions."""
from model import *
from batch import traces
from collections import defaultdict
from itertools import permutations, product
from bisect import bisect_right
from graphlib import TopologicalSorter
import time

def requests(ev,b,turn):
    for g,y,t in ev:
        a=turn[g]
        seq=b[a:]+b[:a]
        x=seq[y]
        yield t,seq.count(x),seq[:y].count(x)

def tiny_truth(ev,b,half):
    # Directly try every table and all orders of the four draws (including the median when required).
    for a in product(range(len(b)),repeat=3):
        at=defaultdict(list)
        for t,m,o in requests(ev,b,a):
            at[t].append((m,o))
            if half and 2*o+1!=m:at[t].append((2,int(2*o+1>m)))
        if any(len(dict(v))!=len(set(v)) for v in at.values()):continue
        for perm in permutations(range(4)):
            seq=defaultdict(list)
            for t in perm:
                for m,o in at[t]:seq[m].append(o)
            if all(w==sorted(w) for w in seq.values()):return True
    return False

def verify(ev,b,a,half):
    # Insert cut nodes between required draws. Give all nodes distinct positive coordinates.
    sorter=TopologicalSorter()
    def key(m,j):return 'mid' if half and 2*j==m else (m,j)
    if half:sorter.add('mid')
    for m in set(Counter(b).values()):
        for j in range(1,m):
            if j>1:sorter.add(key(m,j),key(m,j-1))
            if half and 2*j<m:sorter.add('mid',key(m,j))
            if half and 2*j>m:sorter.add(key(m,j),'mid')
    for t,m,o in requests(ev,b,a):
        sorter.add(t)
        if o:sorter.add(t,key(m,o))
        if o<m-1:sorter.add(key(m,o+1),t)
    rank={x:j+1 for j,x in enumerate(sorter.static_order())}
    pools=L.make_pools(b)
    for g,y,t in ev:
        start=a[g]
        pool=pools[b[(start+y)%len(b)]]
        m=len(pool)
        bounds=[rank[key(m,j)] for j in range(1,m)]
        assert bounds==sorted(bounds)
        pick=bisect_right(bounds,rank[t])
        if half and 2*pick+1!=m:assert (2*pick+1>m)==(rank[t]>rank['mid'])
        assert sorted((h-start)%len(b) for h in pool)[pick]==y

class Search:
    def __init__(self):
        self.ps=[subprocess.Popen([GEN/file],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) for file in ('cuts','order')]
        self.cpu=[0.,0.]
    def close(self):
        for p in self.ps:
            p.stdin.close()
            assert p.wait()==0
    def trial(self,events,book,half,k=83,sec=.15,truth=None,indices=(0,1)):
        T=1+max(t for g,y,t in events)
        for i in indices:
            p=self.ps[i]
            p.stdin.write(f'{len(book)} {k} {T} {len(events)} {half+2*int(truth is not None)} {sec}\n')
            p.stdin.write(' '.join(map(str,form(book)))+'\n')
            p.stdin.write(''.join('%d %d %d\n'%e for e in (events if not i else reversed(events))))
            if truth is not None:p.stdin.write(' '.join(map(str,truth))+'\n')
            p.stdin.flush()
        out=[]
        for i in indices:
            fields=self.ps[i].stdout.readline().split()
            assert fields and fields[0] in ('yes','no','cap')
            cpu=float(fields[4])
            self.cpu[i]+=cpu
            if fields[0]=='yes':
                a=list(map(int,fields[5:]))
                assert len(a)==k and all(0<=x<len(book) for x in a)
                verify(events,book,a,half)
            out.append([fields[0],*map(int,fields[1:4]),cpu])
        assert len({v[0] for v in out if v[0]!='cap'})<2
        return out

def controls(S):
    r=rng('order')
    stats=Counter()
    for half,n in product((0,1),range(2,6)):
        for b in old.partitions(n):
            ev=[(r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(r.randrange(4,17))]
            expected=tiny_truth(ev,b,half)
            rows=S.trial(ev,b,half,3)
            assert all(v[0]==('yes' if expected else 'no') for v in rows)
            stats[f'tiny_{half}_{expected}']+=1
    # Three clocks requiring a cycle via different counts. Removing any one comparison works.
    b='AABBBCCCC'
    impossible=[(0,0,0),(0,1,1),(0,2,1),(0,3,2),(0,5,2),(0,6,0)]
    assert all(v[0]=='no' for v in S.trial(impossible,b,0,k=1,truth=[0]))
    for j in range(6):
        assert all(v[0]=='yes' for v in S.trial(impossible[:j]+impossible[j+1:],b,0,k=1,truth=[0]))
    stats['cycle_checks']=7
    from practice import material
    for lang in range(2):
        for j in range(24):
            idx,B,f,s,b,a,dr=material('free',lang,j,r)
            half=j//12
            ds=[r.random() for _ in range(150)]
            cuts={}
            for m in sorted(set(Counter(b).values())):
                if half:
                    v=sorted(r.random()/2 for _ in range((m-1)//2))
                    cuts[m]=v+([.5] if m%2==0 else [])+[1-u for u in v[::-1]]
                else:
                    cuts[m]=sorted(r.random() for _ in range(m-1))
            ws=[]
            for h,n in enumerate(old.P.LENS):
                z=r.randrange(len(old.P.kal(lang))-200)
                g=L.prev0(B,f)
                w=[W.C0[h],66,5][:f]
                for t,c in enumerate(old.P.kal(lang)[z:z+n-f]):
                    seq=b[a[g]:]+b[:a[g]]
                    ys=[y for y,x in enumerate(seq) if c==x]
                    y=ys[bisect_right(cuts[len(ys)],ds[t])]
                    g=[x for x in B if x!=g][y]
                    w.append(g)
                ws.append(w)
            ev,full=ranks(ws,B,f)
            assert all(v[0]=='yes' for v in S.trial(ev,b,half,truth=a))
            stats['supplied_'+str(half)]+=1
            rows=S.trial(ev,b,half)
            for i,v in enumerate(rows):
                assert v[0]!='no'
                stats[f'free_{half}_{i}_{v[0]}']+=1
    return stats

def menu():
    seen={}
    for label,b in books().items():
        if form(b) not in seen:seen[form(b)]=label
    return list(seen.values())

def main():
    before=time.monotonic()
    S=Search()
    stats=controls(S)
    print(stats,S.cpu,flush=True)
    pack,names=traces()
    data=[]
    for label in menu():
        b=books()[label]
        hist=Counter()
        for j,ev in enumerate(pack):
            row=[label,j]
            for half in (0,1):
                q=S.trial(ev,b,half)
                row.append(q)
                status=''.join(v[0][0] for v in q)
                hist[(half,status)]+=1
                if status=='nn':break
            data.append(row)
        print(label,hist,S.cpu,flush=True)
        save('monotone.json',dict(controls=stats,fields='book packet general [half]',routes='cuts order',entry='status nodes probes depth cpu',
             packets=names,rows=data,cpu=S.cpu,elapsed=time.monotonic()-before))
    S.close()
if __name__=='__main__':main()

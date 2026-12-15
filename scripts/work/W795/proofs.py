"""Small c3 visit subsets that suffice to reject the supplied books. No branch cutoff."""
from model import *
from collections import defaultdict,deque
from itertools import combinations
import time

ALL=(1<<82)-1

class Proof:
    def __init__(self,b,s):
        self.bounds=[]
        self.edges={}
        for y in range(82):
            lo=[];hi=[]
            for a in range(82):
                r=b[a:]+b[:a]
                m=r.count(r[y])
                o=r[:y].count(r[y])
                l,h=C.bins(m,o,s)
                lo.append(l);hi.append(h)
            self.bounds.append((lo,hi))
        self.diagonal={}

    def valid(self,y,z):
        key=(y,z)
        if key not in self.diagonal:
            l,r=self.bounds[y];p,q=self.bounds[z]
            self.diagonal[key]=sum(1<<j for j in range(82) if l[j]<q[j] and p[j]<r[j])
        return self.diagonal[key]

    def edge(self,y,z):
        key=(y,z)
        if key not in self.edges:
            l,r=self.bounds[y];p,q=self.bounds[z]
            overlap={}
            for a,b in set(zip(l,r)):
                overlap[a,b]=sum(1<<j for j in range(82) if a<q[j] and p[j]<b)
            self.edges[key]=[overlap[a,b] for a,b in zip(l,r)]
        return self.edges[key]

    def domains(self,ev):
        groups=defaultdict(list)
        for g,y,t in ev:groups[g,t].append(y)
        d={g:ALL for g,y,t in ev}
        for (g,t),ys in groups.items():
            for y,z in combinations(ys,2):d[g]&=self.valid(y,z)
        return d

    def rejects(self,ev):
        d=self.domains(ev)
        if not all(d.values()):return True
        times=defaultdict(list)
        for g,y,t in ev:times[t].append((g,y))
        adj={g:defaultdict(list) for g in d}
        for pairs in times.values():
            for (g,y),(h,z) in combinations(pairs,2):
                if g==h:continue
                adj[g][h].append(self.edge(y,z))
                adj[h][g].append(self.edge(z,y))
        queue=deque(sorted(d,key=lambda g:d[g].bit_count()))
        while queue:
            g=queue.popleft()
            for h,edges in adj[g].items():
                reachable=0
                bits=d[g]
                while bits:
                    a=(bits&-bits).bit_length()-1
                    bits&=bits-1
                    v=d[h]
                    for edge in edges:v&=edge[a]
                    reachable|=v
                    if reachable==d[h]:break
                if not reachable:return True
                if reachable!=d[h]:
                    d[h]=reachable
                    queue.append(h)
        return False

    def core(self,ev,stage,g,h):
        if stage=='prop':
            d=self.domains(ev)
            counts=Counter(a for a,y,t in ev)
            order=sorted(d,key=lambda j:(d[j].bit_count(),-counts[j],j))
            for n in range(3,len(order)+1):
                keys=set(order[:n])
                q=[e for e in ev if e[0] in keys]
                if self.rejects(q):break
            assert self.rejects(q)
            for j in reversed(order[:n]):
                r=[e for e in q if e[0]!=j]
                if self.rejects(r):q=r
        else:
            q=[e for e in ev if e[0]==g or e[0]==h]
        freq=Counter(t for j,y,t in q)
        q=[e for e in q if freq[e[2]]>1]
        assert self.rejects(q)
        for t in sorted(set(e[2] for e in q),reverse=True):
            r=[e for e in q if e[2]!=t]
            if self.rejects(r):q=r
        for e in q[::-1]:
            r=[item for item in q if item!=e]
            if self.rejects(r):q=r
        assert self.rejects(q)
        return q

def check(raw,book,s,B,ws):
    # Independent verifier. Only the cited physical visits are permitted.
    allowed=defaultdict(lambda:defaultdict(list))
    for g,c,x in raw:
        assert c>=3 and any(len(w)>c and w[c-1:c+1]==[g,x] for w in ws)
        y=[u for u in B if u!=g].index(x)
        allowed[g][c].append(y)
    d={}
    for g,clocks in allowed.items():
        d[g]=[]
        for a in range(82):
            limits={}
            for t,ys in clocks.items():
                lo,hi=0,1
                for y in ys:
                    site=(a+y)%82
                    copies=[j for j in range(82) if book[j]==book[site]]
                    ranks=sorted((j-a)%82 for j in copies)
                    l,r=C.bins(len(copies),ranks.index(y),s)
                    lo,hi=max(lo,l),min(hi,r)
                if lo>=hi:break
                limits[t]=(lo,hi)
            else:d[g].append(limits)
        if not d[g]:return True
    def agree(a,b):
        for t in a.keys()&b.keys():
            if a[t][0]>=b[t][1] or b[t][0]>=a[t][1]:return False
        return True
    while True:
        old=sum(map(len,d.values()))
        for g in d:
            for h in d:
                if h==g:continue
                d[g]=[a for a in d[g] if any(agree(a,b) for b in d[h])]
                if not d[g]:return True
        if sum(map(len,d.values()))==old:return False

def run():
    before=time.monotonic()
    ws,D=inputs()
    dec=json.loads((OUT/'decisions.json').read_text())
    rows=[];hist=Counter()
    for name,d,f,n,values in dec['rows'][:4]:
        if f!=3:continue
        B=D[d]
        ev,full=ranks(ws,B,f)
        cache={}
        for j,(label,(x,z)) in enumerate(zip(dec['menu']*2,values)):
            s='RF'[j//54]
            b=books()[label]
            key=(x[0],x[1],x[2],form(b),s)
            if key not in cache:
                solver=Proof(b,s)
                q=solver.core(ev,*x[:3])
                cache[key]=[[g,t+3,[u for u in B if u!=g][y]] for g,y,t in q]
            raw=cache[key]
            assert check(raw,b,s,B,ws)
            rows.append([d,s,label,x[0],raw])
            hist[x[0],len(set(g for g,t,y in raw)),len(raw)]+=1
    print(hist)
    save('proofs.json',dict(fields='deck sampler book stage [[previous raw_c current]...]',rows=rows,elapsed=time.monotonic()-before))

def verify_fixed(ws,decks,menu):
    # Recreate the next shuffle via an inverse slot array and multiply raw
    # state numerators by two to round ties upwards. No literal runner needed.
    lit=json.loads((OUT/'literal.json').read_text())
    assert lit['books']==menu and lit['rows'][0]['packet']=='eye'
    todo={(i,f,s,b) for i in range(3) for f in (1,3) for s in 'RF' for b in menu}
    lengths=Counter()
    for i,f,s,b,failures in lit['rows'][0]['first']:
        todo.remove((i,f,s,b))
        B=decks[('D9','D','D')[i]]
        state=(1465118639,278659395,1914101305)[i]
        p=2147483647
        positions=list(range(83))
        for j in range(82,0,-1):
            state=16807*state%p
            h=(2*j*state+p)//(2*p)
            positions=[h if z==j else j if z==h else z for z in positions]
        turns=[a%82 for a in positions]
        assert turns==lit['turns'][i]
        assert len(failures)==len(ws)
        for w,record in zip(ws,failures):
            g=B[0] if f==1 else w[2]
            u=state
            for t,x in enumerate(w[f:]):
                u=16807*u%p
                deck=[h for h in B if h!=g]
                y=deck.index(x)
                letters=menu[b][turns[g]:]+menu[b][:turns[g]]
                choices=[j for j,c in enumerate(letters) if c==letters[y]]
                m=len(choices)
                pick=m*u//p if s=='F' else (2*(m-1)*u+p)//(2*p)
                if deck[choices[pick]]!=x:
                    assert [t,g,x,y,m,choices.index(y),pick]==record
                    lengths[t]+=1
                    break
                g=x
            else:
                raise AssertionError('complete literal panel')
    assert not todo and {str(t):n for t,n in lengths.items()}==lit['rows'][0]['hist']
    print(sum(lengths.values()),'literal prefixes checked, maximum',max(lengths))

def verify_saved():
    """Only public inputs, literal receipts and the small proofs. No executable, search log or original traversal."""
    ws,decks=inputs()
    menu=books()
    verify_fixed(ws,decks,menu)
    expected={(d,s,b) for d in decks for s in 'RF' for b in menu}
    rows=json.loads((OUT/'proofs.json').read_text())['rows']
    assert len(rows)==len(expected)
    # From c3 onward a c1 walk deletes exactly the same card with a two-clock translation.
    for d,B in decks.items():
        tail,_=ranks(ws,B,3)
        earlier,_=ranks(ws,B,1)
        assert tail==[(g,y,t-2) for g,y,t in earlier if t>=2]
    for d,s,label,stage,raw in rows:
        expected.remove((d,s,label))
        assert check(raw,menu[label],s,decks[d],ws),(d,s,label)
    assert not expected
    print(len(rows),'verified subsets cover',len(menu)*len(C.SETTINGS),'named decisions')

if __name__=='__main__':
    if '--verify' in sys.argv:verify_saved()
    else:run()

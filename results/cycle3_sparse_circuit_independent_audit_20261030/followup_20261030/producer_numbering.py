#!/Users/vycdev/eyeloop/venv/bin/python
import itertools, json, hashlib, time, pathlib, random, sys
from pysat.solvers import Cadical195
P=pathlib.Path(__file__).parent
G=P/'generated'
G.mkdir(exist_ok=True)
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(data): return hashlib.sha256(data).hexdigest()
def actions(n,a,A):
    out=[]
    for cyc in [()] + [z for c in itertools.combinations(range(n),3) for z in (c,(c[0],c[2],c[1]))]:
        t=list(range(n))
        for i,x in enumerate(cyc): t[x]=cyc[(i+1)%3]
        if all((t[2*b]+1)%n != 2*a for b in range(A)): out.append(tuple(t))
    return out
def direct(n,words,deck,acts):
    result=[]
    for body in words:
        d=list(deck); row=[]
        for a in body:
            row.append(d[2*a]); t=acts[a]; d=[d[(t[p]+1)%n] for p in range(n)]
        result.append(row)
    return result
def inverse(n,words,deck,acts):
    out=[]
    for body in words:
        pos=[deck.index(c) for c in range(n)]; row=[]
        for a in body:
            row.append(pos.index(2*a)); t=acts[a]; inv=[t.index(i) for i in range(n)]
            pos=[inv[(x-1)%n] for x in pos]
        out.append(row)
    return out
class Builder:
    def __init__(self,n,A,words,cipher,sparse):
        self.n=n; self.A=A; self.words=words; self.cipher=cipher; self.sparse=sparse; self.names={}; self.rev=[None]; self.cl=[]; self.eos=[]; self.lists=[actions(n,a,A) for a in range(A)]
        self.choice=[]; self.maps=[]; self.deck=[]; self.select=[]; self.trans=[]
        for a,ls in enumerate(self.lists):
            ch=[self.var(('a',a,j)) for j in range(len(ls))];self.choice.append(ch);self.exact(ch)
            rows=[]
            for x in range(n):
                row=[self.var(('m',a,x,y)) for y in range(n)];self.exact(row);rows.append(row)
                for j,t in enumerate(ls): self.add(-ch[j],row[t.index((x-1)%n)])
            self.maps.append(rows)
        if sparse:
            for a,ls in enumerate(self.lists):
                roles=[]
                for r in range(3):
                    row=[self.var(('s',a,r,q)) for q in range(n+1)];roles.append(row);self.exact(row)
                self.select.append(roles)
                for j,t in enumerate(ls):
                    moved=[q for q in range(n) if t[q]!=q]
                    u=min(moved) if moved else n
                    vals=(u,t[u],t[t[u]]) if moved else (n,n,n)
                    for r,q in enumerate(vals):self.add(-self.choice[a][j],roles[r][q])
        self.deck=[[self.var(('d',c,x)) for x in range(n)] for c in range(n)]
        for row in self.deck:self.exact(row)
        for x in range(n):self.exact([self.deck[c][x] for c in range(n)])
        for b,(word,ct) in enumerate(zip(words,cipher)):
            for c in sorted(set(ct)):
                last=max(i for i,v in enumerate(ct) if v==c); prev=self.deck[c]
                for tick in range(last+1):
                    a=word[tick]
                    if ct[tick]==c:self.add(prev[2*a])
                    if tick==last:break
                    nxt=[self.var(('p',b,c,tick+1,x)) for x in range(n)];self.exact(nxt)
                    hits=[]
                    if sparse:
                        roles=self.select[a]; hits=[self.var(('h',b,c,tick,r)) for r in range(3)]
                        for q in range(n):self.add(-prev[(q+1)%n],*(roles[r][q] for r in range(3)),nxt[q])
                        for r in range(3):
                            for q in range(n):
                                self.add(-roles[r][q],-prev[(q+1)%n],hits[r]);self.add(-roles[r][q],prev[(q+1)%n],-hits[r])
                            self.add(-roles[r][n],-hits[r])
                        for r,z in ((0,2),(1,0),(2,1)):
                            for q in range(n):self.add(-hits[r],-roles[z][q],nxt[q])
                    else:
                        for x in range(n):
                            for y in range(n):self.add(-prev[x],-self.maps[a][x][y],nxt[y])
                    self.trans.append((b,c,tick,a,prev,nxt,hits));prev=nxt
    def var(self,name):
        if name not in self.names:self.names[name]=len(self.rev);self.rev.append(name)
        return self.names[name]
    def add(self,*xs):self.cl.append(tuple(xs))
    def exact(self,x):
        self.add(*x)
        if len(x)<2:return
        s=[self.var(('counter',len(self.eos),i)) for i in range(len(x)-1)];self.eos.append((x,s))
        self.add(-x[0],s[0])
        for i in range(1,len(x)-1):self.add(-s[i-1],s[i]);self.add(-x[i],-s[i-1]);self.add(-x[i],s[i])
        self.add(-x[-1],-s[-1])
    def modelkey(self,m):
        pos=[next(i for i,v in enumerate(row) if v in m) for row in self.deck]
        deck=tuple(pos.index(x) for x in range(self.n))
        act=tuple(self.lists[a][next(j for j,v in enumerate(ch) if v in m)] for a,ch in enumerate(self.choice))
        return deck,act
    def block(self,k):
        deck,act=k
        return tuple([-self.deck[c][deck.index(c)] for c in range(self.n)]+[-self.choice[a][self.lists[a].index(act[a])] for a in range(self.A)])
    def enumerate(self):
        out=set()
        with Cadical195(bootstrap_with=self.cl) as solver:
            while solver.solve():
                m={v for v in solver.get_model() if v>0};k=self.modelkey(m)
                assert k not in out;out.add(k);solver.add_clause(self.block(k))
        return out
    def extend(self,deck,acts):
        true=set()
        for c,row in enumerate(self.deck):true.add(row[deck.index(c)])
        for a,t in enumerate(acts):
            true.add(self.choice[a][self.lists[a].index(tuple(t))])
            for x in range(self.n):true.add(self.maps[a][x][t.index((x-1)%self.n)])
            if self.sparse:
                moved=[q for q in range(self.n) if t[q]!=q];u=min(moved) if moved else self.n
                vals=(u,t[u],t[t[u]]) if moved else (u,u,u)
                for r,q in enumerate(vals):true.add(self.select[a][r][q])
        for b,c,tick,a,prev,nxt,hits in self.trans:
            x=deck.index(c)
            for aa in self.words[b][:tick]:x=acts[aa].index((x-1)%self.n)
            q=acts[a].index((x-1)%self.n);true.add(nxt[q])
            if hits:
                t=acts[a];m=[i for i in range(self.n) if t[i]!=i];u=min(m) if m else self.n
                vals=(u,t[u],t[t[u]]) if m else (u,u,u)
                for r,v in enumerate(vals):
                    if v != self.n and (x-1)%self.n==v:true.add(hits[r])
        for x,s in self.eos:
            seen=False
            for i,v in enumerate(s):seen|=x[i] in true; true.add(v) if seen else None
        return true
    def verify(self,true):return all(any((v>0)==(abs(v) in true) for v in row) for row in self.cl)
def allkeys(n,A):
    return [(d,a) for d in itertools.permutations(range(n)) for a in itertools.product(*(actions(n,i,A) for i in range(A)))]
def run():
    start=time.monotonic();n=4;A=2;words=[[0,1],[1,0]];keys=allkeys(n,A); fibres={p:set() for p in itertools.product(range(n),repeat=4)}
    for d,a in keys:
        x=direct(n,words,d,a);assert x==inverse(n,words,d,a);fibres[tuple(sum(x,[]))].add((d,a))
    pilot=[]
    for packet in list(fibres)[:16]:
        c=[list(packet[:2]),list(packet[2:])];out=[]
        for sparse in (False,True):
            b=Builder(n,A,words,c,sparse);got=b.enumerate();assert got==fibres[packet];out.append(len(got))
        pilot.append(out)
    pilot_s=time.monotonic()-start;forecast=2*pilot_s*256/16+1200
    dump(P/'PILOT.json',{'packets':16,'seconds':pilot_s,'forecast_twice_census_and_reserve_seconds':forecast,'certificate_allowance_seconds':600,'pass':forecast+600<10800})
    assert forecast+600<10800
    seal={}; counts=[]
    for packet in fibres:
        c=[list(packet[:2]),list(packet[2:])];sets=[]
        for sparse in (False,True):
            b=Builder(n,A,words,c,sparse);got=b.enumerate();assert got==fibres[packet],(packet,sparse,got^fibres[packet]);sets.append(got)
        rows=sorted([[list(d),[list(t) for t in a]] for d,a in sets[0]])
        seal[','.join(map(str,packet))]={'count':len(rows),'sha256':digest(json.dumps(rows,separators=(',',':')).encode())};counts.append(len(rows))
    dump(P/'CENSUS_SEAL.json',{'fibres':seal,'legal_keys':len(keys),'nonempty':sum(x>0 for x in counts),'empty':sum(x==0 for x in counts),'sum':sum(counts),'seconds':time.monotonic()-start})
    # Separately constructed one-observation fixture, action 1 entirely unused.
    packet=[[0]];candidates={(d,a) for d,a in keys if direct(n,[[0]],d,a)==packet}
    for sparse in (False,True):assert Builder(n,A,[[0]],packet,sparse).enumerate()==candidates
    dump(P/'UNUSED.json',{'count':len(candidates)})
if __name__=='__main__':run()

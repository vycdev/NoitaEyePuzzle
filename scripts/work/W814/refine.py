"""Refine only the open multi-offset decisions. Two searches with different partitions."""
from setup814 import K,A,deals,rng,eyes,packets,save,load
import itertools as it
from time import process_time as cpu
from multiple import lib,I

class Cap(Exception): pass
class Limit:
    def __init__(self,n=500000):
        self.n=n
        self.splits=0
    def split(self,k=1):
        if self.splits+k>self.n: raise Cap()
        self.splits+=k

def tables(s,q,dist):
    n=len(s)
    rows=[]
    for r in range(n):
        pos=[]
        for d in (0,*dist):
            u=list(s)
            i,j=q[r],q[(r+d)%n]
            u[i],u[j]=u[j],u[i]
            pos.append(bytes(u.index(x) for x in range(n)))
        rows.append(pos)
    return rows

def confirm(b,s,q,ds,obs,witness):
    bank={r for path in witness for r,d in path}
    for path,row in zip(witness,obs):
        deck=b
        assert len(row)==len(path)
        for g,(r,d) in zip(row,path):
            assert deck[r]==g and (not d or d in ds)
            deck=[deck[j] for j in s]
            i,j=q[r],q[(r+d)%len(b)]
            deck[i],deck[j]=deck[j],deck[i]
            assert deck.index(g) not in bank

def exact(b,s,q,ds,obs,lim):
    # Domains per visit. Enumerate legal histories per panel by dividing
    # only when some as-yet unbound move changes a requested card's path.
    obs=sorted(set(obs))
    dset=(0,*ds)
    allbits=tuple(range(len(dset)))
    pos=tables(s,q,ds)
    def paths(w,bind):
        readers=[]
        domains=[]
        bank=set()
        for t,g in enumerate(w):
            r=b.index(g)
            for i,z in enumerate(readers):
                groups={}
                for v in domains[i]:
                    groups.setdefault(pos[z][v][r],[]).append(v)
                if len(groups)>1:
                    lim.split(len(groups)-1)
                    for sub in groups.values():
                        yield from paths(w,{**bind,i:sub})
                    return
                r=next(iter(groups))
            bank.add(r)
            readers.append(r)
            domains.append(bind.get(t,allbits))
            for j,u in enumerate(readers):
                domains[j]=[v for v in domains[j] if pos[u][v][u] not in bank]
                if not domains[j]: return
        yield frozenset(bank),[(r,{pos[r][v][r]:dset[v] for v in dom}) for r,dom in zip(readers,domains)]
    choices=[]
    for w in obs:
        kept={}
        for bank,path in paths(w,{}):
            sig=bank,frozenset(frozenset(z) for r,z in path)
            kept[sig]=bank,path
        if not kept: return False
        choices.append(list(kept.values()))
    order=sorted(range(len(obs)),key=lambda i:len(choices[i]))
    def join(j,bank,history):
        if j==len(order):
            cert=[[(r,next(d for y,d in dest.items() if y not in bank)) for r,dest in path]
                  for path in history]
            confirm(b,s,q,ds,[obs[i] for i in order],cert)
            return True
        first=True
        for need,path in choices[order[j]]:
            union=bank|need
            now=history+[path]
            if any(union.issuperset(dest) for p in now for _,dest in p): continue
            if not first: lim.split()
            first=False
            if join(j+1,union,now): return True
        return False
    return join(0,set(),[])

def divide(b,s,q,ds,obs,lim):
    # Different method. Propagate possible occupants of each physical
    # slot. Whenever a demanded reader is uncertain, split its slot
    # domain, not the earlier visits which gave it that uncertainty.
    n=len(s)
    obs=sorted(set(obs))
    L=len(obs[0])
    def search(restrict):
        must=set()
        forbidden=set()
        allsites=set(range(n))
        while True:
            old=len(must)+len(forbidden)
            state=[[{g} for g in b] for _ in obs]
            choice=None
            permitted=[[] for _ in obs]
            cert=[[] for _ in obs]
            for t in range(L):
                for h,w in enumerate(obs):
                    g=w[t]
                    at=state[h]
                    out=[set() for _ in b]
                    possible=set()
                    land=set()
                    usable=set()
                    for r in restrict.get((h,t),allsites)-forbidden:
                        if g not in at[r]: continue
                        for d in restrict.get((h,t,1),(0,*ds)):
                            i,j=q[r],q[(r+d)%n]
                            # Find the post-exchange position of the emitted card.
                            z=s.index(r)
                            if z==i: z=j
                            elif z==j: z=i
                            if z in must or z==r: continue
                            possible.add(r)
                            land.add(z)
                            usable.add(d)
                            last=r,d
                            for k,src in enumerate(s):
                                col=j if k==i else i if k==j else k
                                if src==r: out[col].add(g)
                                else: out[col].update(at[src]-{g})
                    if not possible: return False
                    if len(possible)==1: must.update(possible)
                    elif choice is None: choice=(h,t),possible
                    permitted[h].append(sorted(usable))
                    if len(land)==1: forbidden.update(land)
                    if must&forbidden: return False
                    state[h]=out
                    cert[h].append(last)
            if len(must)+len(forbidden)==old: break
        if choice is None:
            # At a fixed reader path every retained move is already safe.
            # Trace from each requested slot to the reset. A difference
            # separates the remaining possibilities for that visit only.
            for h,w in enumerate(obs):
                def reverse(opts):
                    for t,g in enumerate(w):
                        z=cert[h][t][0]
                        for i in range(t-1,-1,-1):
                            v=cert[h][i][0]
                            loc={}
                            for d in opts[i]:
                                x,y=q[v],q[(v+d)%n]
                                u=s[y if z==x else x if z==y else z]
                                loc.setdefault(u,[]).append(d)
                            if len(loc)>1:
                                lim.split(len(loc)-1)
                                for sub in loc.values():
                                    alt=reverse(opts[:i]+[sub]+opts[i+1:])
                                    if alt: return alt
                                return None
                            z=next(iter(loc))
                        if b[z]!=g: return None
                    return [(v,opts[i][0]) for i,(v,_) in enumerate(cert[h])]
                answer=reverse(permitted[h])
                if not answer: return False
                cert[h]=answer
            confirm(b,s,q,ds,obs,cert)
            return True
        key,values=choice
        lim.split(len(values)-1)
        return any(search({**restrict,key:{v}}) for v in sorted(values))
    return search({})

def tiny():
    b=bytes(range(3))
    total=0
    for s,q in it.product(map(bytes,it.permutations(b)),repeat=2):
        valid=set()
        for x,y,u,v in it.product(b,repeat=4):
            deck=[b[j] for j in s]
            i,j=q[x],q[(x+u)%3]
            deck[i],deck[j]=deck[j],deck[i]
            if b[x] in (deck[x],deck[y]): continue
            label=deck[y]
            after=[deck[j] for j in s]
            i,j=q[y],q[(y+v)%3]
            after[i],after[j]=after[j],after[i]
            if label not in (after[x],after[y]): valid.add(bytes([b[x],label]))
        for w in map(bytes,it.product(b,repeat=2)):
            for fun in [exact,divide]:
                assert fun(b,s,q,[1,2],[w],Limit())==(w in valid)
            total+=1
    return total

def plants():
    for i in range(12):
        rand=rng('extra/'+str(i))
        b,s,q=deals()[i%6]
        slots=A.banks(s,27+i%2*3).draw(rand)
        ds=rand.sample(range(1,83),3)
        rows=[]
        for _ in range(3):
            deck=b
            row=bytearray()
            for t in range(10):
                r=rand.choice(slots)
                row.append(deck[r])
                deck=[deck[j] for j in s]
                d=rand.choice(ds)
                x,y=q[r],q[(r+d)%83]
                deck[x],deck[y]=deck[y],deck[x]
                if deck.index(row[-1]) in slots: deck[x],deck[y]=deck[y],deck[x]
            rows.append(bytes(row))
        for fun in [exact,divide]: assert fun(b,s,q,ds,rows,Limit())
    return 12

def rerun(models,obs,meta):
    for m,f,count,old in meta['cells']:
        if not count: continue
        b,s,q=models[m]
        buf=(I*14)()
        left=(I*(count*3))()
        w=b''.join(r[f:f+16] for r in obs)
        assert count==lib.multi(83,9,16,b,s,q,w,3,buf,left,count,None,None)
        assert old==list(buf)
        for j in range(count):
            yield m,f,left[j*3:j*3+3]

def go(b,s,q,dist,rows):
    budgets=[Limit(),Limit()]
    info=[]
    for L in (16,24,32):
        obs=[r[:L] for r in rows]
        result=[]
        for fun,lim in zip([exact,divide],budgets):
            if fun==divide and result==[1]:
                # A physically replayed existence proof is sufficient.
                result.append(1)
                continue
            try: result.append(int(fun(b,s,q,dist,obs,lim)))
            except Cap: result.append(-1)
            print(fun.__name__,L,result,lim.splits,flush=True)
        info.append([L,result,[z.splits for z in budgets]])
        if min(result)<0: break
        assert result[0]==result[1]
        if not result[0]: break
    return info

if __name__=='__main__':
    start=cpu()
    summary=dict(tiny=tiny(),supplied=plants(),cpu=cpu()-start)
    print(summary,flush=True)
    names=summary['packets']={}
    stat=load('multi')['3']
    rows,_=eyes()
    for name,models,obs in packets(rows):
        st=cpu()
        results=[]
        for m,f,ds in rerun(models,obs,stat[name]):
            ans=go(*models[m],ds,[r[f:] for r in obs])
            print(name,m,f,ds,ans,flush=True)
            results.append([m,f,ds,ans])
        names[name]=dict(cpu=cpu()-st,results=results)
        save('refine',summary)

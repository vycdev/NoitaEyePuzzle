"""Two exact feasibility traversals. Only counts and failures leave solve()."""
from common import inverse, swapped
from time import process_time

class Cap(Exception):
    pass

def trie(rows,deck,switch):
    """For each distinct prefix give parent path, start slot, and clock."""
    p=inverse(deck)
    paths=[[] for row in rows]
    seen={}
    out=[]
    for t in range(max(map(len,rows))):
        for h,row in enumerate(rows):
            if t>=len(row):
                continue
            path=paths[h]
            g=row[t]
            key=(path[-1] if path else -1,g)
            if switch or key not in seen:
                seen[key]=len(out)
                out.append((tuple(path),p[g],t))
            path.append(seen[key])
    return out,paths

def positions(nodes,paths,pos,off,limit,switch,split):
    """Track only the requested card. Domains 1=full, 2=omit, 3=either."""
    def search(bind):
        readers=[]
        variables=[]
        used=set()
        domains={}
        origin={}
        for idx,(path,x,t) in enumerate(nodes):
            for e in path:
                key=variables[e]
                y,z=pos[0][x],pos[off[readers[e]]][x]
                if y==z or domains[key]==1:
                    x=y
                elif domains[key]==2:
                    x=z
                else:
                    split()
                    left=search({**bind,key:1})
                    if left[0]=='pass':
                        return left
                    right=search({**bind,key:2})
                    return right if right[0]=='pass' or right[1]>left[1] else left
            key=idx if switch else x
            readers.append(x)
            variables.append(key)
            if x not in used:
                if len(used)==limit:
                    return 'size',t,None
                used.add(x)
                for k,r in origin.items():
                    if pos[0][r]==x: domains[k] &= 2
                    if pos[off[r]][r]==x: domains[k] &= 1
                    if not domains[k]:
                        return 'earlier',t,None
            if key not in origin:
                origin[key]=x
                allowed=(pos[0][x] not in used) + 2*(pos[off[x]][x] not in used)
                domains[key]=allowed & bind.get(key,3)
                if not domains[key]:
                    return 'current',t,None
        return 'pass',-1,[[(readers[e],int(domains[variables[e]]==2)) for e in path] for path in paths]
    return search({})

def gather(rows,deck,trans,ends,off,limit,switch,split):
    """Erase both ambiguous occupants. If a requested card is missing,
    branch on the first unbound bit that erased it, recomputing from reset.
    This route processes every panel separately, even on equal prefixes."""
    events=[(t,h,g) for h,row in enumerate(rows) for t,g in enumerate(row)]
    events.sort()
    blank=-1
    def search(bits):
        states=[deck[:] for row in rows]
        lost=[{} for row in rows]
        history=[[] for row in rows]
        choices={}
        bank=set()
        for t,h,g in events:
            d=states[h]
            if g not in d:
                key=lost[h][g]
                assert key not in bits
                split()
                a=search(bits | {key:0})
                if a[0]=='pass':
                    return a
                b=search(bits | {key:1})
                return b if b[0]=='pass' or a[1]<b[1] else a
            r=d.index(g)
            k=(h,t) if switch else r
            history[h].append((r,k))
            check=r not in bank or k not in choices
            bank.add(r)
            if len(bank)>limit:
                return 'size',t,None
            choices[k]=r
            for v,s in (choices.items() if check else ()):
                if not any(all(trans[off[s] if bit else 0][j]!=s for j in bank)
                           for bit in ([bits[v]] if v in bits else (1,0))):
                    return 'pair',t,None
            move=off[r] if bits.get(k,0) else 0
            d=[d[j] for j in trans[move]]
            if k not in bits:
                for a in ends[off[r]]:
                    if d[a]!=blank:
                        lost[h][d[a]]=k
                    d[a]=blank
            states[h]=d
        for k,r in choices.items():
            if k not in bits:
                bits[k]=int(any(trans[0][j]==r for j in bank))
        return 'pass',-1,[[(r,bits[k]) for r,k in panel] for panel in history]
    return search({})

def physical(rows,deck,log,off,limit,switch,paths):
    bank={r for path in paths for r,_ in path}
    assert len(bank)<=limit and len(rows)==len(paths)
    bits={}
    for row,path in zip(rows,paths):
        d=deck[:]
        assert len(row)==len(path)
        for g,(r,bit) in zip(row,path):
            assert bit in (0,1) and d[r]==g
            if not switch:
                assert bits.setdefault(r,bit)==bit
            d=swapped(d,log,off[r] if bit else 0)
            assert all(d[j]!=g for j in bank)

def solve(rows,deck,log,model,off,limit=37,switch=False,route=0,cap=200000,budget=None,prepared=None):
    splits=0
    start=process_time()
    def split():
        nonlocal splits
        if splits>=cap or (budget is not None and process_time()-start>budget):
            raise Cap()
        splits+=1
    pos,trans,ends=model
    try:
        if budget is not None and budget<=0: raise Cap()
        if route==0:
            nodes,paths=prepared if prepared else trie(rows,deck,switch)
            tag,t,w=positions(nodes,paths,pos,off,limit,switch,split)
        else:
            tag,t,w=gather(rows,deck,trans,ends,off,limit,switch,split)
        if tag=='pass':
            physical(rows,deck,log,off,limit,switch,w)
    except Cap:
        tag,t='cap',-2
    return tag,t,splits

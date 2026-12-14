"""Full preimages of the fixed wires. New names quotiented by first use."""
from itertools import permutations
import transport
from common654 import data, cpu, solve
from forward654 import fixed, advance

# At fewer than 27 readers at most 3*26+1 < 83 slots are forbidden.
# Thus completion is automatic on every legal partial bank here.
def canonical(s,paths):
    names={x:t for t,x in s.items()}
    free=iter(sorted(set(range(27))-s.keys()))
    word=bytearray()
    for r in paths:
        for x in r:
            if x not in names: names[x]=next(free)
            word.append(names[x])
    return bytes(word),{t:x for x,t in names.items()}

def admit(bank,x,ban):
    return (len(bank)<27 and x!=ban and (x-1)%83 not in bank and (x+1)%83 not in bank)

def forward(p,m):
    text=[r[:30] for r in p['crib']]
    wire=[r[30:] for r in p['glyphs']]
    ban=m.index(82)
    # A physical board after each possible space history, and its inverse.
    starts=[]
    for r in text:
        d=tuple(range(83))
        for t in r: d=advance(d,m,t==26)
        starts.append(d)
    out=set()
    cache={}
    def table(i,mask,j):
        a=i,mask,j
        if a not in cache:
            if j:
                d=advance(table(i,mask>>1,j-1)[0],m,mask&1)
            else: d=starts[i]
            b=[0]*83
            for x,y in enumerate(d): b[y]=x
            cache[a]=d,b
        return cache[a]
    def walk(paths,masks,bank,d):
        # Consume all forced reads before selecting a fresh card.
        ready={}
        for i,row in enumerate(wire):
            while (j:=len(paths[i]))<6:
                g=row[j]
                inv=table(i,masks[i],j)[1]
                if g not in d:
                    ready.setdefault(g,[]).append(inv)
                    break
                x=inv[d[g]]
                if x not in bank:
                    if not admit(bank,x,ban): return
                    bank.add(x)
                paths[i]+=(x,)
                masks[i]=masks[i]*2+int(x==0)
        if not ready:
            out.add(canonical(s,paths)[0])
            return
        free=set(range(83))-set(d.values())
        def options(g):
            return [a for a in sorted(free) if all(inv[a] in bank or admit(bank,inv[a],ban) for inv in ready[g])]
        g,opts=min(((g,options(g)) for g in ready),key=lambda q:len(q[1]))
        for y in opts: walk(paths[:],masks[:],bank.copy(),d|{g:y})
    for s,orig in fixed(text,p['glyphs'],m,27):
        walk([()]*9,[0]*9,set(s.values()),orig)
    return out

def reverse(p,m):
    text=[r[:30] for r in p['crib']]
    wire=[r[:30] for r in p['glyphs']]
    ban=m.index(82)
    tab=transport.tables(text,m)
    out=set()
    # Precompute the reader site occupied by each origin after the prefix,
    # then update the position of that card through the chosen space mask.
    inverse=[m.index(x) for x in range(83)]
    starts=[]
    for r,a in zip(text,tab):
        starts.append([inverse[(a[-1].index(x)-1)%83] if r[-1]==26
                       else (a[-1].index(x)-1)%83 for x in range(83)])
    for s,deck in transport.fits(text,wire,m,tab):
        roots={g:x for x,g in deck.items()}
        free=sorted(set(range(83))-deck.keys())
        occupied=frozenset(s.values())
        def panels(i):
            row=p['glyphs'][i][30:]
            for values in permutations(free,len(unknown:=sorted(set(row)-roots.keys()))):
                local=dict(zip(unknown,values))
                sites=[]
                for g in row:
                    x=starts[i][roots[g] if g in roots else local[g]]
                    for y in sites:
                        x=(x-1)%83
                        if y==0: x=inverse[x]
                    if x==ban or (x-1)%83 in occupied or (x+1)%83 in occupied: break
                    sites.append(x)
                else:
                    new=frozenset(sites)-occupied
                    if any((x+1)%83 in new for x in new): continue
                    if len(occupied)+len(new)<=27:
                        yield tuple(sites),local,new
        parts=[]
        for i in sorted(range(9),key=lambda i:len(set(p['glyphs'][i][30:])-roots.keys())):
            vals=list(panels(i))
            if not vals: break
            parts.append((i,vals))
        else:
            parts.sort(key=lambda pair:len(pair[1]))
            paths=[None]*9
            def join(z,orig,bank):
                if z==9:
                    # Independent restricted growth naming.
                    used=sorted(set(range(27))-s.keys(),reverse=True)
                    names={x:t for t,x in s.items()}
                    a=[]
                    for row in paths:
                        for x in row:
                            if x not in names: names[x]=used.pop()
                            a.append(names[x])
                    w=bytes(a)
                    out.add(w)
                    return
                i,choices=parts[z]
                for vals,local,extra in choices:
                    if any(x in orig and orig[x]!=y for x,y in local.items()): continue
                    if any((x+1)%83 in bank or (x-1)%83 in bank for x in extra): continue
                    if len(bank|extra)>27: continue
                    d=orig|local
                    if len(set(d.values()))!=len(d): continue
                    paths[i]=vals
                    join(z+1,d,bank|extra)
            join(0,roots,occupied)
    return out

def grid(p,word):
    return p|dict(crib=[r[:30]+list(word[6*i:6*i+6]) for i,r in enumerate(p['crib'])])

def solve_one(p,m):
    a,t=solve.timed(forward,p,m,limit=30)
    b,u=solve.timed(reverse,p,m,limit=30)
    assert a==b
    return a,b,[t,u]

def profile():
    start=cpu()
    for i,(p,r) in enumerate(data(),1):
        for j,m in enumerate(r['offers'],1):
            a,b,t=solve_one(p,m)
            print(i,j,len(a),t,cpu()-start,flush=True)
if __name__=='__main__': profile()

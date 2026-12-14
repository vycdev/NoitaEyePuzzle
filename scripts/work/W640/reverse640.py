"""Cross-check arbitrary substitutions by fitting positions of glyphs first."""
from time import process_time as cpu
from collections import Counter,defaultdict
from itertools import product
import trial,transport
from screen640 import data
from inputs import out,save
from solve import complete,replay,timed
from multiple import digest,applied,cells

def support(p,m,verify=True):
    text,wire=p['crib'],p['glyphs']
    short=[r[:30] for r in text]
    tab=transport.tables(text,m)
    avail=set(sum(text,[]))-{26}
    cs=cells(p)
    indexes={c:i for i,c in enumerate(cs)}
    held=defaultdict(list)
    for i,r in enumerate(text):
        for j in range(30,36):
            held[wire[i][j]].append((indexes.get((i,j)),[tab[i][j].index(x) for x in range(83)]))
    word=bytearray(len(cs))
    ban=m.index(82)
    results={}
    for s,deck in transport.fits(short,[r[:30] for r in wire],m,tab):
        roots={g:x for x,g in deck.items()}
        order=sorted(held,key=lambda g:(g not in roots,-len(held[g])))
        def dfs(idx,sites,orig):
            if idx==len(order):
                b=bytes(word)
                if b not in results:
                    w=complete(83,27,m,sites.copy(),orig)
                    assert w
                    if verify: replay(applied(p,cs,b),m,w)
                    results[b]=w if verify else None
                return
            g=order[idx]
            for x in ([orig[g]] if g in orig else sorted(set(range(83))-set(orig.values()))):
                def match(j,assigned):
                    if j==len(held[g]):
                        dfs(idx+1,assigned,orig|{g:x})
                        return
                    z,inv=held[g][j]
                    y=inv[x]
                    if z is None:
                        if y==0: match(j+1,assigned)
                        return
                    names={a:t for t,a in assigned.items()}
                    if y in names:
                        if names[y]!=26:
                            word[z]=names[y]
                            match(j+1,assigned)
                        return
                    if y==ban or (y-1)%83 in names or (y+1)%83 in names: return
                    if transport.capacity(set(names)|{y},ban)<27: return
                    for u in sorted(avail-assigned.keys()):
                        word[z]=u
                        match(j+1,assigned|{u:y})
                match(0,sites)
        dfs(0,s,roots)
    return results

def dist(a,b): return sum(x!=y for x,y in zip(a,b,strict=True))

def analysis(p,sets):
    cs=cells(p)
    def edits(a,b):
        return [(*c,x,y) for c,x,y in zip(cs,a,b) if x!=y]
    base=bytes(p['crib'][i][j] for i,j in cs)
    original,rival=sets
    d=min(dist(base,b) for b in rival)
    closest=[b for b in sorted(rival) if dist(base,b)==d]
    forced=set.intersection(*[{c for c,x,y in zip(cs,base,b) if x!=y} for b in closest])
    cross=Counter()
    best=len(cs)+1
    for a,b in product(sorted(original),sorted(rival)):
        x=dist(a,b)
        cross[x]+=1
        if x<best:
            best=x
            example=[edits(base,a),edits(base,b),original[a],rival[b]]
    return dict(closest=[[edits(base,b),rival[b]] for b in closest],forced=sorted(forced),
                inter=dict(sorted(cross.items())),example=example)

def main():
    start=cpu()
    multi=trial.read(out/'multiple.json')
    checks=[]
    for i,(p,r) in enumerate(data(),1):
        sets=[]
        for j,m in enumerate(r['offers'],1):
            w,t=timed(support,p,m)
            ref=multi['rows'][i-1]['runs'][j-1]
            assert digest(w)==ref['digest'] and len(w)==ref['count']
            checks.append([i,j,len(w),t])
            if w: sets.append(w)
        if i==5:
            report=analysis(p,sets)
            print(report['inter'],report['forced'],flush=True)
        else: assert len(sets)==1
        print(i,checks[-1],cpu()-start,flush=True)
    save('reverse.json',dict(cpu=cpu()-start,checks=checks,pair5=report))

if __name__=='__main__': main()

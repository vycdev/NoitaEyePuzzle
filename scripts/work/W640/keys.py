"""Re-emit a single alternate clean read under every compatible visible original key."""
from time import process_time as cpu
from collections import Counter
from unittest.mock import patch
import trial,transport,maps,rivals
from inputs import out,save
from solve import change,complete,timed,replay
from multiple import facts
from screen640 import data
from continuations import observed

def forward(p,m):
    active=sorted(set(sum(p['crib'],[])))
    reads=list(facts(p,m))
    out={}
    for s in maps.maps(p,dict(move=m,witness_sites=list(range(27)))):
        slots={g:d[s[t]] for _,t,d,g in reads}
        out[tuple(s[t] for t in active)]=slots
    return out

def reverse(p,m):
    t,w=p['crib'],p['glyphs']
    tab=transport.tables(t,m)
    return {tuple(s[x] for x in sorted(s)):{g:x for x,g in deck.items()}
            for s,deck in transport.fits(t,w,m,tab)}

def maps_checked(p,m):
    f,_=timed(forward,p,m)
    b,_=timed(reverse,p,m)
    assert f==b
    return f

def compatible(a,b):
    if any(b[g]!=a[g] for g in a.keys()&b.keys()): return False
    return len(set((a|b).values()))==len(a|b)

def main():
    start=cpu()
    p,r=data()[6]
    m,n=r['offers']
    active=sorted(set(sum(p['crib'],[])))
    cover=maps_checked(p,m)
    board=next(d for c,t,d,g in facts(p,m) if c==(5,33))
    rows=[]
    cache={}
    counter=Counter()
    for sites,orig in sorted(cover.items()):
        s=dict(zip(active,sites))
        spare=sorted(set(range(83))-orig.keys())
        for u in sorted(set(active)-{26,13}):
            pos=board[s[u]]
            labels=[g for g,x in orig.items() if x==pos] or spare
            for y in labels:
                roots=orig|{y:pos}
                wk=complete(83,27,m,s.copy(),roots)
                replay(p,m,wk)
                q=change(p,(5,33,u))
                q['glyphs']=[row[:] for row in p['glyphs']]
                q['glyphs'][5][33]=y
                replay(q,m,wk)
                edited=change(q,(0,33,16))
                assert set(sum(edited['crib'],[]))==set(active)
                if (u,y) not in cache:
                    cache[u,y]=[[maps_checked(grid,mv) for mv in [m,n]] for grid in [q,edited]]
                good,bad=cache[u,y]
                assert good[0]
                switched=not good[1] and not bad[0] and bool(bad[1])
                bank=sites in bad[1]
                deck=any(compatible(roots,slots) for slots in bad[1].values())
                both=bank and compatible(roots,bad[1][sites])
                if switched:
                    counter[u]+=1
                    if bank:
                        w=complete(83,27,n,s.copy(),bad[1][sites])
                        replay(edited,n,w)
                rows.append(dict(bank=list(sites),prepare=u,wire=y,slot=pos,sig=list(observed(q)),
                                 clean=list(map(len,good)),after=list(map(len,bad)),switch=switched,
                                 same_bank=bank,same_deck=deck,both=both))
    sigs={(a['prepare'],tuple(a['sig'])) for a in rows if a['switch']}
    assert len(sigs)==trial.read(out/'nearest.json')['same_key']
    assert cpu()-start<300
    stats=Counter((x['switch'],x['same_bank'],x['same_deck'],x['both']) for x in rows)
    print(len(cover),len(rows),len(cache),counter,stats,cpu()-start)
    save('keys.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()

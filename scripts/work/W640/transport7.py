"""Partial deck conjugacy for the prepared pair-7 switch."""
from time import process_time as cpu
from collections import Counter,defaultdict
from unittest.mock import patch
import trial,transport,maps,rivals
from inputs import out,save
from screen640 import data
from solve import timed,change,replay
from multiple import facts
from continuations import canonical,observed
from near import change_at
from holes import test

PERM={27:68,68:27,28:69,69:73,73:28}
def project(p,m,rev):
    old=set(t for r in p['crib'] for t in r[:30])
    active=set(sum(p['crib'],[]))
    short={k:[r[:30] for r in v] for k,v in p.items()}
    tab=transport.tables(p['crib'],m) if rev else None
    if rev:
        assignments=(s for s,d in transport.fits(p['crib'],short['glyphs'],m,tab))
    else:
        event=dict(move=m,witness_sites=list(range(27)))
        assignments=(s for b in maps.maps(short,event) for s in rivals.extensions(m,b,old,active))
    boards=list(facts(p,m))
    allrows={}
    for s in assignments:
        key=bytes(s[t] for t in sorted(active))
        def at(i,j,t,d):
            return tab[i][j][s[t]] if rev else d[s[t]]
        roots={at(i,j,t,d):g for (i,j),t,d,g in boards if j<30}
        held=[at(i,j,t,d) for (i,j),t,d,g in boards if j>=30]
        d=boards[5*36+33][2]
        row={}
        for u in sorted(active-{26,13}):
            held[33]=at(5,33,u,d)
            sig=canonical([roots.get(x,x+83) for x in held])
            row[u]=sig,bytes(held)
        allrows[key]=(roots,row)
    return allrows

def main():
    start=cpu()
    p,r=data()[6]
    q=change(p,(0,33,16))
    arms=[]
    for grid,m in zip((p,q),r['offers']):
        a,t=timed(project,grid,m,False)
        b,u=timed(project,grid,m,True)
        assert a==b
        arms.append(a)
    a,b=arms
    same=a.keys()&b.keys()
    active=sorted(set(sum(p['crib'],[])))
    (_,records),_=timed(test,p,r['offers'],[1,2],[3,33],0)
    expected={(u,sig) for z,u,w,v,l,h,sig in records}
    assert len(expected)==len(records)==1682
    flags=defaultdict(set)
    counts=Counter()
    for key in same:
        d,r1=a[key]
        e,r2=b[key]
        prefix={PERM.get(x,x):g for x,g in d.items()}==e
        for u,(sig,slots) in r1.items():
            sig2,other=r2[u]
            if sig!=sig2: continue
            assert (u,sig) in expected
            flags[u,sig].add('bank')
            if prefix and all(PERM.get(x,x)==y for x,y in zip(slots,other)):
                flags[u,sig].add('fixed')
    for u,sig in expected:
        counts[u,'fixed' if 'fixed' in flags[u,sig] else 'bank' if flags[u,sig] else 'different']+=1
    close=trial.read(out/'keys.json')['rows']
    detail=[]
    for row in close:
        k=bytes(row['bank'])
        u=row['prepare']
        d,r1=a[k]
        e,r2=b[k]
        assert {PERM.get(x,x):g for x,g in d.items()}==e
        sig,slots=r1[u]
        sig2,other=r2[u]
        bad=[j for j,(x,y) in enumerate(zip(slots,other)) if PERM.get(x,x)!=y]
        assert row['switch']==(not bad)==(sig==sig2)
        assert not bad or bad==[33]
        detail.append([u,slots[33],other[33],row['switch']])
    example=trial.read(out/'nearest.json')
    l=example['shared']
    clean=change(p,(5,33,1))
    clean['glyphs']=[row[:] for row in p['glyphs']]
    clean['glyphs'][5][33]=27
    edited=change(clean,(0,33,16))
    other=[None]*83
    for x,g in enumerate(l['deck']): other[PERM.get(x,x)]=g
    replay(p,r['offers'][0],l)
    replay(clean,r['offers'][0],l)
    replay(edited,r['offers'][1],dict(deck=other,sites=l['sites']))
    traces=[]
    for grid,m in zip((p,q),r['offers']):
        s=l['sites']
        traces.append([[*c,[d[s[t]] for t in sorted(active)]] for c,t,d,g in facts(grid,m) if c in ((0,33),(5,33))])
    assert cpu()-start<300
    print(len(a),len(b),len(same),counts,cpu()-start)
    save('transport7.json',dict(cpu=cpu()-start,sizes=[len(a),len(b),len(same)],
          counts=[[*k,v] for k,v in sorted(counts.items())],detail=detail,permutation=PERM,traces=traces))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()

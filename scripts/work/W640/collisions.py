"""Reconstruct every cross-fit on pair 2. Compare the projected wire at every rank."""
from time import process_time as cpu
from collections import Counter
import trial,transport
from inputs import out,save
from solve import change,reverse,timed,replay
from large import tests
from continuations import packet,canonical
from verify_wire import identity

def one(p,m):
    tab=transport.tables(p['crib'],m)
    short=[r[:30] for r in p['crib']]
    wire=[r[:30] for r in p['glyphs']]
    (s,d),=transport.fits(short,wire,m,tab)
    assert set(s)==set(sum(p['crib'],[]))
    def val(i,j,t):
        x=tab[i][j][s[t]]
        return d.get(x,x+83)
    raw=[val(i,j,r[j]) for i,r in enumerate(p['crib']) for j in range(30,36)]
    def test(e):
        i,j,t=e
        q=raw[:]
        q[6*i+j-30]=val(i,j,t)
        return identity(q)[0]
    return raw,test

def main():
    start=cpu()
    _,p,moves=next(tests())
    obj=trial.read(out/'resolution.json')['pair2']
    project={}
    for j,m in enumerate(moves,1):
        (raw,test),_=timed(one,p,m)
        project[j]=(raw,test)
    examples=[]
    counts=Counter()
    for a,b,i,j,t,n in obj['cross']:
        assert n==1
        e=(i,j,t)
        raw=project[a][0]
        sig=canonical(raw)
        x=identity(raw)[0]
        assert [r for r,(v,_) in project.items() if identity(v)[0]==x]==[a]
        ranks=[r for r,(_,fn) in project.items() if fn(e)==x]
        assert b in ranks and set(ranks)<={a,b}
        selected=[]
        q=packet(p,sig)
        assert q['crib'][i][j]!=t
        for grid,ids in [(q,[a]),(change(q,e),ranks)]:
            keys={}
            for r in ids:
                w=timed(reverse,grid,moves[r-1],27,None)[0][None]
                replay(grid,moves[r-1],w)
                keys[r]=w
            selected.append(keys)
        kind='tie' if a in ranks else 'wrong'
        assert a>8
        counts[kind]+=1
        if b<=8: counts[kind+'_into_list']+=1
        examples.append(dict(src=a,target=b,sig=list(sig),edit=e,keys=selected))
    for k in ['wrong','tie']: assert counts[k]==obj['counts'][k]
    assert cpu()-start<900
    save('collisions.json',dict(cpu=cpu()-start,counts=counts,examples=examples))
    print(counts,cpu()-start)
if __name__=='__main__': main()

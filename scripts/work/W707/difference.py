"""A necessary condition independent of the two states' absolute positions."""
from random import Random
from common import decks, L, P, G, DM, FB, run, save, wires, zpair


def bound(p,d):
    return (p-1)//81 if d=='R' else (p-2)//82


def tiny():
    rng=Random(707)
    jobs=[]
    ref=[]
    pairs=0
    for p in (89,127,251,503,1009):
        for d in DM:
            b=bound(p,d)
            quant=lambda x: (81*x+p//2)//p if d=='R' else x%82
            scale=1 if d=='R' else pow(82,-1,p)
            for x in range(1,p):
                for y in range(x+1,p):
                    if quant(x)==quant(y):
                        delta=scale*(y-x)%p
                        assert min(delta,p-delta)<=b
                        pairs+=1
            for i in range(18):
                slopes=[rng.randint(1,p-1) for _ in range(11)] if i else [1]*11
                jobs.append([p,b,12]+slopes)
                ok=[0]*12
                for delta in range(1,p):
                    for j,k in enumerate([1]+slopes):
                        delta=k*delta%p
                        z=delta*scale%p
                        if b<z<p-b: break
                        ok[j]+=1
                ref.append(ok)
    got,_=run('difference',jobs)
    assert got==ref
    return dict(cases=len(jobs),equal_bin_pairs=pairs)


def compare(pair,fb):
    # W - E for additive updates, W/E for multiplicative. Compute both by
    # a closed polynomial or product and by literal trajectories.
    a,b=pair
    if fb=='mul':
        val=1
        for x,y in zip(a,b):
            val=val*y*pow(x,-1,P)%P
        kind='ratio'
    else:
        val=sum((y-x)*pow(G,len(a)-i,P) for i,(x,y) in enumerate(zip(a,b)))
        val=val*(G if fb=='addG' else 1)%P
        kind='shift'
    for s in (1,L.S,L.H,P-1):
        x=y=s
        for u,v in zip(a,b):
            x=L.nxt(G*x%P,u,fb)
            y=L.nxt(G*y%P,v,fb)
            assert x and y
        assert (y*pow(x,-1,P)%P if fb=='mul' else G*(y-x)%P)==val
    return {kind:val,'merged':val==int(fb=='mul')}


def main():
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    names=['additive','label','D9','D']
    comparison={}
    tests={}
    for code in names:
        if code=='additive': slopes=[G]*11
        else:
            B=bank[code][0] if code!='label' else None
            before=zpair(data,B,code,25,38)
            for fb in FB:
                comparison[code+'/'+fb]=compare(before,fb)
            e,w=zpair(data,B,code,38,49)
            assert e==w
            slopes=[G*z%P for z in e]
        for d in DM:
            tests[code+'/'+d]=[P,bound(P,d),12]+slopes
    output,t=run('difference',list(tests.values()))
    out=dict(controls=ctrl,transition=comparison,seconds=t,
             counts=dict(zip(tests,output)),both_routes_equal=True)
    save('difference',out)
    print(out)


if __name__=='__main__': main()

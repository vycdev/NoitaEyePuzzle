"""Fresh placement-matched tests of the post-hoc cost contrast."""
from collections import Counter
from ctypes import c_int
from data815 import L,CORE,CELLS,base,select,source,model,physical,stream
from search import positions,extract,native,verify,cap
from limits import lib
from cost import decision
from joint import joint
from run import save, Timer

WINDOW=((4,52),(6,61),(7,64),(8,62))
TRIPLE={6:57,7:60,8:58}
ARMS=('long','random','short','staggered')


def draws(cell,i,choices):
    lang,act=cell
    args=('W815_fixed',lang,act,i)
    tx,_,_=source(lang,*args)
    alphabet=len(L.TEXT[lang][1])
    key=model.nc_key(alphabet,stream(*args,'key'),act/100)
    rng=stream(*args,'marks')
    cuts={'long':rng.choice(choices),'random':tuple(rng.sample(range(39),4))}
    for arm in ARMS:
        texts=[r[:] for r in tx]
        rng=stream(*args,'change',arm)
        if arm in cuts:
            for (p,c),t in zip(WINDOW,cuts[arm]):
                texts[p][c-1:c+38]=tx[6][60:99]
                base.change(texts,p,c+t,alphabet,rng)
                assert [j for j in range(39) if texts[p][c+j-1]!=tx[6][60+j]]==[t]
        elif arm=='short':
            for p,c in CORE:
                texts[p][c-1:c+27]=tx[6][71:99]
        else:
            base.insert(texts,TRIPLE,alphabet,rng,'interrupted')
            texts[4][62:90]=tx[6][71:99]
        if arm not in cuts:
            assert all(texts[p][c-1:c+27]==tx[6][71:99] for p,c in CORE)
        yield arm,texts,cuts.get(arm),key


def run():
    t=Timer()
    choices=[]
    for loc in positions(L.EYES,CORE,39):
        obs=extract(L.EYES,loc,39)
        _,_,a,count=native(obs,0,2,limit=1000)
        _,_,b,_=native(obs,1,2,limit=1000)
        assert set(a)==set(b) and len(a)<1000
        if a:
            assert loc==WINDOW
            choices.extend(a)
    assert len(choices)==len(set(choices))==78
    results={}
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        out={x:Counter() for x in ARMS}
        freq=Counter()
        for i in range(1999):
            for arm,tx,cuts,key in draws(cell,i,choices):
                ct=model.encode(tx,key)
                a=select(ct)[0]
                z=decision(ct,a,WINDOW,1)
                audit=i<12 or (cuts is not None and z['hard'])
                if audit:
                    assert physical(tx,key)==ct and decision(ct,a,WINDOW,0)==z
                if cuts is not None:
                    rows=extract(ct,WINDOW,39)
                    assert lib.marked(b''.join(rows),39,2,(c_int*4)(*cuts))==5
                    if audit:
                        verify(rows,cuts)
                    if arm=='long':
                        freq[cuts]+=1
                if arm=='staggered':
                    assert joint(ct,tuple(TRIPLE.items()),base.CUTS)=='pass'
                z.update(recovered=CORE in a,hard_exact=z['hard'] and CORE in a,
                         longer_exact=z['longer'] and CORE in a,audit=audit)
                out[arm].update(z)
            if (i+1)%500==0:
                print(label,i+1,t.end()['cpu'],flush=True)
        assert len(freq)==78
        results[label]=dict(arms=out,frequencies=sorted(freq.items()))
        print(label,out,t.end()['cpu'],flush=True)
        save('fixed',dict(cells=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()

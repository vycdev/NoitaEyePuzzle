"""Price the retrospective choice of three windows on label permutations."""
from subsets import *

SELECTED=32904
ORDER=sorted(RULES,key=lambda r:-r[-1])

@lru_cache(None)
def kernel():
    k=C.CDLL(str(TMP/'null.dylib'))
    k.init.argtypes=[C.c_char_p,C.c_int,C.c_int]
    assert k.init(w.flat(w.SPANS),15,48)>0
    i=C.c_int
    p=C.c_char_p
    k.choose_local.argtypes=[i,p,p,i,i,p,i,p,C.c_void_p]
    a=C.CDLL(str(TMP/'slots.dylib')).audit
    a.argtypes=[i,C.c_void_p,p,p]
    return k,a

@lru_cache(None)
def family():
    mu={}
    for (a,x,ms),(b,y,ns) in it.product(*signatures()):
        us=[i|j for i in ms for j in ns if bin(i|j).count('1')==3]
        if us:mu[a|b]=us
    assert len(mu)==122 and sum(map(len,mu.values()))==816
    maximal=[k for k in mu if not any(k<z for z in mu)]
    assert len(maximal)==26
    data=[(mu[k][0],k) for k in maximal]
    assert SELECTED in dict(data)
    return sorted(data,key=lambda x:(x[0]!=SELECTED,-len(x[1])))

@lru_cache(None)
def shape(mask,frame):
    pairs=frozenset((i-frame+1,k-frame+1) for i,k in dict(family())[mask])
    assert pairs==frozenset((i,k) for i,k in d.transitive(retained(frame,mask)) if not (i-k)%2 and i%160+frame>=33)
    labels=d.j.components(pairs)
    coords=sorted(set(labels)|{i+1 for i in labels})
    ix={v:i for i,v in enumerate(coords)}
    mapping=(C.c_int*len(coords))(*(ix[labels[v]] if v in labels else -1 for v in coords))
    assert all(v not in labels or coords[i+1]==v+1 for i,v in enumerate(coords))
    tr=spans(pairs)
    low=min(i%160 for i in labels)
    high=max(i%160 for i in labels)
    return tr,coords,mapping,low,high

@lru_cache(None)
def streams(stop):
    return b''.join(bins(stop,160,rule) for rule in ORDER)

def decision(wire,mask,rev):
    k,a=kernel()
    out=C.create_string_buffer(160)
    for stop,frame,inv in d.CELLS:
        g=c.body(wire,frame)
        ranges,coords,mapping,lo,hi=shape(mask,frame)
        j=k.choose_local(rev,bytes(map(len,g)),w.flat(g),stop,inv,streams(stop),len(ranges),w.flat(ranges),out)
        if j<0:continue
        # Independently extend the terminal duration and reprint all relevant
        # positions. The branch off the opening has no link to this region.
        starts=list(out.raw[lo:hi+1])
        cuts=sorted(set(starts))
        assert lo-15<=cuts[0]<=lo and all(u>lo for u in cuts[1:])
        b=bins2(stop,160,ORDER[j])
        tab={}
        for u,v in zip(cuts,cuts[1:]):
            assert 2<=v-u<=16 and tab.setdefault(b[u],v-u)==v-u
        end=cuts[-1]
        assert hi-end<tab.setdefault(b[end],16)
        assert [x for x in cuts for _ in range(tab[b[x]])][lo-cuts[0]:hi+1-cuts[0]]==starts
        Q=c.masks(stop,inv,hi+1)
        V=c.masks(stop,1-inv,hi+1)
        physical=[]
        for i,v in enumerate(coords):
            p,t=divmod(v,d.N)
            if mapping[i]<0:
                physical.append(83)
                continue
            u=starts[t-lo]
            x=V[u][g[p][t]]
            assert Q[u][x]==g[p][t]
            physical.append(x)
        assert a(len(coords),mapping,bytes([83])*len(coords),bytes(physical))>0
        return True
    return False

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=preflight()
    menu=family()
    test=[]
    ref=read('free')['packets']
    for (tag,wire,_),old in zip(list(controls(rows))[:8]+[('eyes',rows,w.DECKS)],ref):
        bad=[]
        for m,_ in menu:
            r=decision(wire,m,1)
            assert r==decision(wire,m,0)
            if not r:bad.append(m)
        assert tag==old['tag'] and (SELECTED not in bad)==any(sum(x['totals']) for x in old['cases'])
        print(tag,bad,round(time.process_time()-t,3),flush=True)
        test.append(dict(tag=tag,no_local=bad))
    tc=time.process_time()
    fresh=[]
    n=255
    for i in range(255):
        f=rng('local-null',i).sample(range(83),83)
        wire=[[row[0]]+[f[x] for x in row[1:]] for row in rows]
        fail=next((m for m,_ in menu if not decision(wire,m,1)),0)
        if fail:assert not decision(wire,fail,0)
        fresh.append(fail)
        if i==7:
            pilot=time.process_time()-tc
            n=next(n for n in [255,127,63,31] if pilot*1.25*n/8<110)
            print('pilot',pilot,n,flush=True)
        if i+1==n:break
        assert time.process_time()-tc<126
    print(len(fresh),fresh.count(SELECTED),sum(map(bool,fresh)),time.process_time()-t,flush=True)
    save('local_null',dict(maximal=[m for m,k in menu],test=test,first_failed=fresh,
                          pilot=pilot,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run()

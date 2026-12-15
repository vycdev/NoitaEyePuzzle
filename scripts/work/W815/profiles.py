"""Where can the uninterrupted columns fit? Exact counts and clean controls."""
from ctypes import CDLL,c_char_p,c_int,POINTER
from collections import Counter,defaultdict
from itertools import combinations
import json
import sys
from data815 import TMP,OUT,base,L,ARMS,model,select,packet,CELLS,physical
from run import save, Timer
from search import positions,extract,verify,cap
from everywhere import supplied
from census import focus_cases

lib=CDLL(str(TMP/'profiles.so'))
ptr=POINTER(c_int)
lib.profile.argtypes=[c_char_p,c_int,c_int,c_int,ptr,ptr,ptr]
lib.profile.restype=None


def profile(rows,left,alt):
    n=len(rows[0])
    counts=(c_int*10)()
    gaps=(c_int*(n+1))()
    witnesses=(c_int*(4*(n+1)))()
    lib.profile(b''.join(rows),n,left,alt,counts,gaps,witnesses)
    assert sum(counts[5:])==sum(gaps)
    return list(counts),{j:v for j,v in enumerate(gaps) if v},list(witnesses)


def clean_blocks(ct,n=28,alt=False):
    signatures=defaultdict(list)
    for p,r in enumerate(ct):
        for c in range(50,len(r)-n+1):
            d={}
            if alt:
                sig=tuple(d.setdefault(x,j) for j,x in enumerate(r[c:c+n]))
            else:
                sig=[]
                for j,x in enumerate(r[c:c+n]):
                    sig.append(j-d.get(x,j))
                    d[x]=j
                sig=tuple(sig)
            signatures[sig].append((p,c))
    return {v for group in signatures.values() for v in combinations(group,4)
            if len({p for p,c in v})==len({c for p,c in v})==4}


def windows(ct,n):
    valid={}
    for core in clean_blocks(ct):
        for loc in positions(ct,core,n):
            left=core[0][1]-loc[0][1]
            rows=extract(ct,loc,n)
            if supplied(rows,left,1)==3:
                valid[loc,left]=core
    return valid


def focus():
    t=Timer()
    data={}
    global_data=json.loads((OUT/'global.json').read_text())['cases']
    for name,ct,tx,info in focus_cases():
        core=next(iter(select(ct)[0]))
        blocks=clean_blocks(ct)
        assert blocks==clean_blocks(ct,alt=True)
        record=dict(blocks=sorted(blocks),anchor={},anywhere={})
        for n in range(35,27,-1):
            if any(supplied(extract(ct,v,n),core[0][1]-v[0][1],1,True)==3
                   for v in positions(ct,core,n)):
                record['clean_max']=n
                break
        for n in (35,info['maxima'][2]):
            places=global_data[name]['cases'].get(str(n))
            if not places:
                from everywhere import scan
                good=[loc for loc,v in scan(ct,n)[0].items() if v[0]==3]
            else:
                good=[tuple(map(tuple,loc)) for loc,(grade,_) in places['placements'] if grade==3]
            hist=Counter()
            witness=None
            good_clean=set()
            for loc in good:
                rows=extract(ct,loc,n)
                x,g,ws=profile(rows,0,1)
                if name=='eyes':
                    assert (x,g,ws)==profile(rows,0,0)
                assert g
                if max(g)>max(hist,default=-1):
                    h=max(g)
                    cuts=tuple(ws[4*h:4*h+4])
                    verify(rows,cuts)
                    witness=loc,cuts
                hist.update(g)
                if max(g)>=28:
                    good_clean.add(loc)
            assert good_clean=={v for v,j in windows(ct,n)}
            record['anywhere'][n]=dict(gaps=hist,example=witness)
            print(name,n,'gap',max(hist),witness,flush=True)
        if name=='eyes':
            for n in range(28,40):
                raw=[0]*10
                starts=[]
                for v in positions(ct,core,n):
                    left=core[0][1]-v[0][1]
                    rows=extract(ct,v,n)
                    counts,g,_=profile(rows,left,1)
                    if n>=35:
                        ref=json.loads((OUT/'census.json').read_text())['cases']['eyes'][str(n)]
                        z=next(u for u in ref['by_start'] if u['left']==left)
                        assert z['full']==sum(g.values()) and z['clean_full']==counts[5]
                    starts.append([left,counts])
                    raw=list(map(sum,zip(raw,counts)))
                record['anchor'][n]=dict(pair=raw[:5],full=raw[5:],by_start=starts)
                print(n,raw,t.end()['cpu'],flush=True)
        data[name]=record
        save('profiles',dict(cases=data,timing=t.end()))


def flank(texts,loc,lang,act,i):
    tx=[r[:] for r in texts['absent']]
    rng=base.stream('W815',lang,act,i,'flank')
    cuts=tuple(rng.sample([0,1,2,31,32,33,34],4))
    p,c=loc[0]
    tpl=tx[p][c-1:c+34]
    for (q,a),t in zip(loc,cuts):
        tx[q][a-1:a+34]=tpl
        base.change(tx,q,a+t,len(L.TEXT[lang][1]),rng)
        assert [j for j in range(35) if tx[q][a-1+j]!=tpl[j]]==[t]
    return tx,cuts


def controls():
    t=Timer()
    data={}
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        out={}
        for i in range(300):
            texts,loc,cuts,k,_=packet(*cell,i)
            texts['flank'],changes=flank(texts,loc,*cell,i)
            for x in (*ARMS,'flank'):
                ct=model.encode(texts[x],k)
                if x=='flank':
                    assert ct==physical(texts[x],k)
                    verify(extract(ct,loc,35),changes)
                anchors=select(ct)[0]
                intact=windows(ct,35)
                if x=='flank':
                    assert (tuple(sorted(loc)),3) in intact
                if i<20:
                    assert clean_blocks(ct)==clean_blocks(ct,alt=True)
                selected={(w,v[0][1]-w[0][1]) for v in anchors for w in positions(ct,v,35)}
                eligible={w for w,j in selected}
                full=any(supplied(extract(ct,w,35))==3 for w in eligible)
                same=bool(selected & intact.keys())
                any_clean=any(v in eligible for v,j in intact)
                assert not same or any_clean
                assert not any_clean or full
                z=out.setdefault(x,Counter())
                z.update(dict(n=1,selected=bool(anchors),full=full,clean_selected=same,
                              free_clean_selected=any_clean,free_clean=bool(intact)))
        data[label]=out
        print(label,out,t.end()['cpu'],flush=True)
        save('flanks',dict(cells=data,timing=t.end()))


if __name__=='__main__':
    cap()
    {'focus':focus,'controls':controls}[sys.argv[1]]()

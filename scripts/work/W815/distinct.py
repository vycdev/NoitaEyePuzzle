"""Count all-distinct common emissions with two independent cut tests."""
from ctypes import CDLL,c_int,c_char_p,POINTER,c_uint64
from itertools import product,combinations
import json
from data815 import TMP, OUT, ARMS, packet, CELLS, model
from run import save, Timer, offset
from search import extract, cap, verify
from census import focus_cases
from charts import permutation_pair,minimum

lib=CDLL(str(TMP/'distinct.so'))
ptr=POINTER(c_int)
lib.distinct.argtypes=[c_char_p,ptr,c_int,ptr,ptr,POINTER(c_uint64)]
lib.distinct.restype=c_int


def opts(row):
    n=len(row)
    if len(set(row))==n:
        return {-1}
    out=set()
    # Only a single repeat can disappear by omitting one column.
    if len(set(row))>=n-3:
        for i in range(n):
            x=set(row[:i])
            if len(x)!=i:
                break
            y=set(row[i+1:])
            if len(y)==n-1-i and len(x&y)<=2:
                out.add(i)
    return out


def matching(sets):
    def rec(j,taken):
        if j==4:
            return ()
        for t in sets[j]:
            if t<0 or t not in taken:
                v=rec(j+1,taken|{t})
                if v is not None:
                    return (t,*v)
    return rec(0,set())


def explicit(rows,cuts):
    n=len(rows[0])
    allcost=[]
    for i,(r,t) in enumerate(zip(rows,cuts)):
        if t<0:
            assert len(set(r))==len(r)
            continue
        a=dict(enumerate(r[:t]))
        b=dict(enumerate(r[t+1:],t+1))
        cost=len(set(a.values())&set(b.values()))
        assert cost<=2 and minimum(a.items(),b.items())==cost
        z=r.index(r[t]) if r[t] in r[:t] else r.index(r[t],t+1) if r[t] in r[t+1:] else n+i
        assert z!=t
        a[z]=r[t]
        (pre,post),d=permutation_pair(a,b)
        assert d==cost
        assert all((pre if j<=t else post)[z if j==t else j]==x for j,x in enumerate(r))
        allcost.append(cost)
    verify(rows,cuts)
    return allcost


def count(ct,n,slow=False):
    totals=(c_int*3)()
    witness=(c_int*8)()
    masks=(c_uint64*512)()
    eligible=lib.distinct(b''.join(bytes([0,*r[1:]]) for r in ct),(c_int*9)(*map(len,ct)),n,totals,witness,masks)
    raw={}
    k=0
    by_panel=[[] for _ in range(9)]
    for p,r in enumerate(ct):
        for c in range(50,len(r)-n+1):
            v=opts(r[c:c+n])
            assert masks[k]==sum(1<<(i if i>=0 else n+p) for i in v)
            k+=1
            if v:
                raw[p,c]=v
                by_panel[p].append((p,c))
    assert len(raw)==totals[0]
    if slow or eligible<=500:
        signatures=set()
        actual=seen=0
        for ps in combinations([p for p,x in enumerate(by_panel) if x],4):
            for loc in product(*(by_panel[p] for p in ps)):
                if len({c for p,c in loc})!=4:
                    continue
                seen+=1
                if matching([raw[s] for s in loc]) is not None:
                    actual+=1
                    signatures.add(offset(loc))
        assert eligible==seen and list(totals[1:])==[actual,len(signatures)]
    if totals[1]:
        loc=tuple(zip(witness[::2],witness[1::2]))
        cuts=matching([raw[x] for x in loc])
        assert cuts is not None
        explicit(extract(ct,loc,n),cuts)
    return [*totals,eligible,int(slow or eligible<=500)]


def run():
    t=Timer()
    data={}
    for name,ct,tx,info in focus_cases():
        data[name]={n:count(ct,n,True) for n in (35,39)}
        print(name,data[name],flush=True)
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        out=[]
        for i in range(300):
            texts,loc,cuts,k,_=packet(*cell,i)
            item=[]
            for arm in ARMS:
                ct=model.encode(texts[arm],k)
                values=[count(ct,n,slow=i<5) for n in (35,39)]
                assert values[0][1]>=values[1][1] and values[0][2]>=values[1][2]
                item.append(values)
            out.append(item)
            if (i+1)%100==0:
                print(label,i+1,t.end()['cpu'],flush=True)
        record={}
        for arm,values in zip(ARMS,zip(*out)):
            summary={}
            for n,v in zip((35,39),zip(*values)):
                summary[n]=dict(any=sum(s[1]>0 for s in v),ge23=sum(s[1]>=23 for s in v),
                                 ge11=sum(s[2]>=11 for s in v),max_placements=max(s[1] for s in v),
                                 totals=list(map(sum,zip(*v))))
            record[arm]=summary
        p=OUT/('distinct_'+label+'.json')
        p.write_text(json.dumps(out,separators=(',',':'))+'\n')
        data[label]=dict(arms=record,file=model.receipt(p))
        print(label,[(a,v[35]['any'],v[39]['any']) for a,v in record.items()],flush=True)
        save('distinct',dict(cases=data,timing=t.end(),order=ARMS,
             columns=['windows','placements','offsets','before_distinct_cuts','direct_join']))


if __name__=='__main__':
    cap()
    run()

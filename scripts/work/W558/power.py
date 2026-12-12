"""Numerical sensitivity with only two keyword periods per marked panel."""
import json,sys,time
from functools import lru_cache
import trial as T
import replay as R
import returns as U


@lru_cache(None)
def tables(b,r):
    return {z:[R.tables[b,z*r,j] for j in range(83)] for z in R.shifts}


def scores(xs,keys):
    result=[]
    for n,b,r in R.specs:
        key=keys[n]
        order=list(dict.fromkeys(key+T.A))
        initial=bytes(order.index(c) for c in T.A)
        steps=tables(b,r)
        schedule=[]
        for ch in key:
            z=T.A.index(ch)
            schedule.append((bytes(int(T.A[j-z].isalpha() or T.A[j-z]==' ') for j in range(83)),steps[z]))
        schedule*=12
        best=0
        for x in xs:
            pos=initial
            count=0
            for c,(ok,tbl) in zip(x,schedule):
                j=pos[c]
                if ok[j]:
                    count+=1
                    if count>best:
                        best=count
                else:
                    count=0
                pos=pos.translate(tbl[j])
        result.append(best)
    return result


def simulated(arm,i,verses):
    h,lang,placement=i//6,i//3%2,i%3
    setting=T.menu(T.KEYS)[h]
    width=len(setting[0])*2
    g=T.seed(arm,i)
    packet=[]
    tries=[]
    offset=placement*100
    for j,length in enumerate(T.LENS):
        start=[0,37,length-1-width][placement]
        count=0
        while True:
            count+=1
            p=[g.randrange(83) for _ in range(length-1)]
            if arm=='Short' and j in [0,3,8]:
                p[start:start+width]=verses[lang][offset:offset+width]
            x=T.cipher(p,*setting,encrypt=True)
            if T.legal(x):
                break
        if j in [0,3,8]:
            offset+=width
        assert T.inverse(x,*setting)==p and T.inverse(p,*setting,encrypt=True)==x
        packet.append(x)
        tries.append(count)
    observed=scores(packet,T.KEYS)
    direct,_=T.evaluate(packet,T.KEYS)
    assert observed==[v[0] for v in direct['runs']]
    assert arm!='Short' or observed[h]>=width
    null=[]
    for kind in ['N1','Keyword']:
        maxima=[]
        for rep in range(199):
            rng=T.seed(f'{arm}-{i}-{kind}',rep)
            if kind=='N1':
                data=[T.shuffled(x,rng) for x in packet]
                keys=T.KEYS
            else:
                keys=[''.join(rng.sample(k,len(k))) for k in T.KEYS]
                data=packet
            s=scores(data,keys)
            if rep in (0,99,198) or not maxima or max(s)>max(maxima):
                ref,_=T.evaluate(data,keys)
                assert [v[0] for v in ref['runs']]==s
            maxima.append(max(s))
        null.append(maxima)
    ge=[sum(v>=max(observed) for v in row) for row in null]
    passed=min(ge)<=4 and max(ge)<=9
    return dict(case=i,arm=arm,tries=tries,observed=observed,ge=ge,passed=passed,null=null)


def prose():
    alphabet=U.SETS[1]|U.SETS[2]
    actual=json.loads((T.DEST/'screen.json').read_text())
    out=[]
    for h,panels in enumerate(actual['plaintext']):
        n=len(T.menu(T.KEYS)[h][0])*2
        stats=[]
        for text in panels:
            mask=[int(T.A.index(c) not in alphabet) for c in text]
            best=min(sum(mask[j:j+n]) for j in range(len(text)-n+1))
            borders=[-1]+[i for i,f in enumerate(mask) if f]+[len(text)]
            longest=max(b-a-1 for a,b in zip(borders,borders[1:]))
            assert (best==0)==(longest>=n)
            stats.append([sum(mask),best,longest])
        out.append(stats)
    return out


if __name__=='__main__':
    start=time.monotonic()
    R.build()
    verses=list(T.verse())
    arm=sys.argv[1]
    result={'cases':[]}
    if arm=='Short':
        result['prose']=prose()
        print([(sum(a),min(b),max(c)) for a,b,c in map(lambda v:zip(*v),result['prose'])])
    for i in range(48):
        rec=simulated(arm,i,verses)
        result['cases'].append(rec)
        result['seconds']=time.monotonic()-start
        (T.DEST/(arm+'.json')).write_text(json.dumps(result)+'\n')
        print(arm,i,rec['ge'],max(rec['observed']),round(result['seconds'],2),flush=True)

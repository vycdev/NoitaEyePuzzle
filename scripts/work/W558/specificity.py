"""Measure language-run retention versus exact characters on planted controls."""
from collections import Counter
import json,time
import trial as T
import replay as R
import returns as U


def restore(h,lang,place,rec,verse):
    setting=T.menu(T.KEYS)[h]
    g=T.seed('Short',rec['case'])
    w=2*len(setting[0])
    data=[]
    clips=[]
    for j,n in enumerate(T.LENS):
        for _ in range(rec['tries'][j]):
            p=[g.randrange(83) for _ in range(n-1)]
        if j in (0,3,8):
            start=(0,37,n-1-w)[place]
            a=100*place+(0,3,8).index(j)*w
            p[start:start+w]=verse[a:a+w]
            clips.append((j,start,p[start:start+w]))
        data.append(T.cipher(p,*setting,encrypt=True))
    return data,clips


def clip(data,first,key,b,r,start,w):
    # Independent ordered-deck and permutation map, in lockstep.
    d=list(dict.fromkeys([T.A.index(c) for c in first]+list(range(83))))
    order=''.join(dict.fromkeys(first+T.A))
    pos=bytes(order.index(c) for c in T.A)
    out=[]
    for t,c in enumerate(data[:start+w]):
        z=T.A.index(key[t%len(key)])
        j=d.index(c)
        assert j==pos[c]
        if t>=start:
            out.append((j-z)%83)
        d.remove(c)
        d.insert(82*b,c)
        if r:
            d=d[z:]+d[:z]
        pos=pos.translate(R.tables[b,r*z,j])
    return out


def measure(data,clips,first,key,b,r):
    stats=Counter()
    for j,start,p in clips:
        q=clip(data[j],first,key,b,r,start,len(p))
        ok=sum(y in U.SETS[2] for y in q)
        stats['cells']+=len(p)
        stats['L']+=ok
        stats['same']+=sum(a==y for a,y in zip(p,q))
        stats['clips']+=1
        stats['complete']+=int(ok==len(p))
        stats['exact']+=int(q==p)
    stats['draws']=1
    stats['any']=int(stats['complete']>0)
    return stats


def shuffles(arm,i):
    g=T.seed(arm,i)
    return [R.sample(k,g) for k in R.names]


def main():
    start=time.monotonic()
    R.build()
    short=json.loads((T.DEST/'Short.json').read_text())
    full=json.loads((T.DEST/'replay.json').read_text())
    report=dict(short=[],full=[])
    verse=list(T.verse())
    for rec in short['cases']:
        i=rec['case']
        h,lang,place=i//6,(i//3)%2,i%3
        n,b,r=R.specs[h]
        original=R.names[n]
        data,clips=restore(h,lang,place,rec,verse[lang])
        result=[Counter() for _ in range(3)]
        for rep in range(199):
            keys=shuffles(f'Short-{i}-Keyword',rep)
            direct,_=T.evaluate(data,keys)
            assert direct['score']==rec['null'][1][rep]
            k=keys[n]
            for counter,(first,key) in zip(result,[(k,k),(k,original),(original,k)]):
                counter.update(measure(data,clips,first,key,b,r))
        report['short'].append(result)
        if place==2 and lang==1:
            print(h,[sum((v[a] for v in report['short'][-6:]),Counter()) for a in range(3)],flush=True)
    for i,(h,starts,_) in enumerate(full['positive']):
        p=[verse[i//8][t:t+n-1] for t,n in zip(starts,T.LENS)]
        data=[T.cipher(x,*T.menu(T.KEYS)[h],encrypt=True) for x in p]
        assert all(T.legal(x) for x in data)
        maxima=[]
        true=0
        for rep in range(199):
            keys=shuffles(f'Full-{i}-Keyword',rep)
            rec,out=T.evaluate(data,keys)
            maxima.append(rec['score'])
            if rec['score']==135:
                true+=int(any(y[4]==T.render(p[4]) for y in out))
            if rep in (0,99,198) or rec['score']==135:
                check,decoded=R.replay(data,keys)
                assert check['score']==rec['score'] and decoded==out
        report['full'].append(dict(maxima=maxima,ties=maxima.count(135),exact=true))
        print(i, max(maxima),maxima.count(135),true,flush=True)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'specificity.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()

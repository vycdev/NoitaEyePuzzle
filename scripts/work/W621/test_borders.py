"""Inject at known parses, then change one whole transferred class."""
import link as c
import borders as b
import join
from collections import Counter
import itertools as it
import time,subprocess,json


def sample(r,w,p):
    boundaries=set(it.accumulate(map(len,w[:-1])))
    while True:
        i=m=skip=0
        while i<sum(map(len,w)):
            if i in boundaries and r.randrange(2):skip|=1<<i
            if i+1<sum(map(len,w)) and i not in boundaries and r.randrange(2):
                m|=1<<i;i+=2
            else:i+=1
        if skip and any(m>>(k-1)&1 for k in boundaries):break
    at=(p,0,m,skip)
    t,slots,free=b.decode(w,[4,0][p],range(60),at)
    return at,t,slots,free


def plant(words,i):
    r=c.rng('borders',i)
    while True:
        a,d=[sample(r,w,p) for p,w in enumerate(words)]
        if len(c.transfers((a[1],a[3]),(d[1],d[3]))['outside'])>=4:break
    symbols=r.sample(range(83),83)
    names={}
    rows=[]
    for _,t,slots,_ in (a,d):
        x=[80]*(slots[-1]+1)
        for k,v in zip(slots,t):x[k]=names.setdefault(v,symbols[len(names)])
        for k in range(len(x)):
            if k not in slots:x[k]=r.choice([z for z in range(83) if z not in x[max(0,k-1):k+2]])
        rows.append(x)
    for intact in (True,False):
        if not intact:
            key=r.choice(sorted(set(a[1])&set(d[1])))
            fresh=r.choice(sorted(set(range(83))-set(it.chain(*rows))))
            for k,v in zip(d[2],d[1]):
                if v==key:rows[1][k]=fresh
        for w,z in zip(words,(a,d)):
            assert z[0] in b.bitsets(w,rows)
        raw=join.packet(words,rows)+('\n'+' '.join(map(str,a[0]+d[0]))+'\n').encode()
        for args in ([],['packed']):
            result=subprocess.check_output([b.gen/'border_plant']+args,input=raw).decode().splitlines()
            assert list(map(int,result[-2].split()))==[int(intact)]*2+[0]*3
            if intact:join.check(words,rows,list(map(int,result[1].split()[1:])))


def local_stats(words,rows):
    hits,cut=b.profile(words,rows)
    hist=Counter((bool(m&cut),bool(g)) for _,_,m,g in hits)
    lengths=b.sizes(words)
    return dict(local=len(hits),by_panel=Counter(p for p,_,_,_ in hits),
                cells={f'{int(a)}{int(z)}':v for (a,z),v in hist.items()},
                parses=sum(lengths.values()),lengths=lengths,
                placements=[sum(n*(len(x)+1-l) for l,n in lengths.items()) for x in rows])


def main():
    start=time.monotonic()
    words=c.source()
    for i in range(1,25):
        plant(words,i)
        if i%4==0:print('plant',i,time.monotonic()-start,flush=True)
    rows=c.base.eyes()
    info=[local_stats(v,rows) for v in words]
    assert [z['cells']['00'] for z in info]==[668,214]
    n=sum(v*w for p,v in enumerate(info[0]['placements']) for q,w in enumerate(info[1]['placements']) if p!=q)
    valid=sum(v*w for p,v in info[0]['by_panel'].items() for q,w in info[1]['by_panel'].items() if p!=q)
    for mode in ('packed','divide'):
        result=json.loads((c.OUT/f'{mode}.json').read_text())
        assert result['local'][:2]==[z['local'] for z in info]
        assert result['counts']==[0]*5
    print(n,valid,time.monotonic()-start)
    (c.OUT/'borders.json').write_text(json.dumps(dict(local=info,menu=n,pairs=valid,seconds=time.monotonic()-start),indent=1)+'\n')


if __name__=='__main__':main()

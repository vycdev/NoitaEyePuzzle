"""Conditional trade between opening and short-run agreements. No seed outputs."""
import json
from random import Random
import sys
from math import prod
from common import P,G,run,DM,OUT,save,wires,zpair,decks,job

SITES=list(range(2,25))+[30,31,32]


def shape(row):
    assert len(row)==480
    return {d:{'joint':[[row[i+96*f+j*24:i+96*f+j*24+24] for j in range(4)] for f in (0,1)],
               'four_or_more':[row[i+192+24*f:i+216+24*f] for f in (0,1)]}
            for d,i in zip(DM,(0,240))}


def register(hist,word,count):
    short=word[23:].count('1')
    for fs in (0,1):
        opener=word[fs:23]
        hist['joint'][fs][short][opener.count('1')]+=count
        longest=max(map(len,opener.split('0')))
        if longest>=4: hist['four_or_more'][fs][longest]+=count


def tiny():
    rng=Random(707)
    jobs=[]
    truth=[]
    for p in (89,127,167,251,409,1009):
        for j in range(5):
            g=rng.randint(1,p-1)
            a=[rng.randint(1,83) for _ in range(36)]
            b=a[:]
            if j: b[23:27]=[rng.randint(1,83) for _ in range(4)]
            if j>1: b[31:35]=[rng.randint(1,83) for _ in range(4)]
            def literal(z):
                lookup={}
                for u in range(1,p):
                    path=[]
                    for x in z:
                        path.append(u)
                        u=u*x*g%p
                    lookup[u]=path
                return lookup
            e,w=literal(a),literal(b)
            ref=shape([0]*480)
            for x in e:
                for d in DM:
                    q=lambda y:round(81*y/p) if d=='R' else y%82
                    word=''.join('1' if q(e[x][t-2])==q(w[x][t-2]) else '0' for t in SITES)
                    register(ref[d],word,1)
            jobs.append([p,g]+a+b)
            truth.append(ref)
    got,_=run('trade',jobs)
    assert list(map(shape,got))==truth
    return len(truth)


def verify(table):
    previous=json.loads((OUT/'conditioned.json').read_text())['mul']
    for code,cell in table.items():
        for d,row in cell.items():
            ref=previous[code][d]
            for f,fs in enumerate(('c1','c3')):
                assert sum(map(sum,row['joint'][f]))==P-1
                assert row['joint'][f][3]==ref['short_'+fs]
                assert row['four_or_more'][f]==ref['long_'+fs]


def main(route):
    assert route in ('trade','sparse')
    data,_=wires()
    bank=decks()
    case=tiny() if route=='trade' else 0
    table={}
    times={}
    for code in ('label','D9','D'):
        B=None if code=='label' else bank[code][0]
        a,b=zpair(data,B,code,2,38)
        if route=='trade':
            rows,dt=run('trade',[[P,G]+a+b])
            item=shape(rows[0])
        else:
            ratio=prod(a)*pow(prod(b),-1,P)%P
            assert ratio!=1
            fake=job([[1]+a,[ratio]+b],'mul',1)+[len(SITES)]+[t-1 for t in SITES]
            rows,dt=run('sparse',[fake])
            item=shape([0]*480)
            for x,v in zip(rows[0][::2],rows[0][1::2]):
                d=DM[x>>26]
                register(item[d],f'{x&((1<<26)-1):026b}'[::-1],v)
        table[code]=item
        times[code]=dt
        verify(table)
        print(route,code,dt,flush=True)
    save('trade_'+route,dict(times=times,tiny=case,results=table))


def compare():
    table=json.loads((OUT/'trade_trade.json').read_text())['results']
    assert table==json.loads((OUT/'trade_sparse.json').read_text())['results']
    verify(table)
    for k,item in table.items():
        for d,w in item.items():
            print(k,d,[[max(i for i,v in enumerate(r) if v) for r in f] for f in w['joint']])


if __name__=='__main__':
    if sys.argv[1]=='compare': compare()
    else: main(sys.argv[1])

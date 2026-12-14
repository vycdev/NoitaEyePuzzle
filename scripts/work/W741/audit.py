"""Check compact W741 receipts and aggregate claims, without opening Eye data."""
import json
from collections import Counter
from itertools import product
from pathlib import Path
import math
import sys

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'results/work/W741'
tags=[[b,f] for b,f in product(('D9','D'),(1,3))]
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
lens=[99,103,118,102,137,124,119,120,114]
cap=5000000


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def d_tags():
    return [row+[a] for row in tags for a in (27,30,37)]


def primary():
    literal=read('literal')
    assert len(literal['rows'])==literal['summary']['distinct']==96
    assert len({tuple(row[:5]) for row in literal['rows']})==96
    trials=Counter((k,w) for row in literal['rows'] for k,w in row[-1])
    assert trials=={(0,'outside'):480,(1,'outside'):192,(2,'outside'):192}
    d=read('decision')
    assert d['tags']==[row+[a] for row in tags for a in (27,30,37)]
    for key,total in [('event',15427010),('words',2643537)]:
        assert len(d[key])==12 and sum(row[-1] for row in d[key])==total
        for row in d[key]:
            assert len(row)==13 and row[-3:-1]==[0,0]
            assert sum(x[1] for x in row[:-3])==row[-1]<cap
            assert row[9]==[0]*7
            for record in row[:9]:
                assert record[0]==record[2]==record[3]==0
                assert record[1]>0 and record[4]<min(lens)-3
    d=read('memo')
    assert d['tiny']['cases']==19120
    assert sum(x['bank_conflicts'] for x in d['tiny']['counts'])==2281
    assert len(read('guided')['nodes'])==20
    for name in ['memo','ahead']:
        packets=read(name)['large']['counts']
        assert len(packets)==20
        complete=0
        for packet in packets:
            for t in packet['null']+packet['fault']:
                assert t['possible']==t['joint']==0
            for t in packet['full']:
                if 'cap' in t:
                    raw,limit=t['cap'].split(' CAP ')
                    singles=json.loads(raw)
                    assert int(limit)==cap and len(singles)==9 and all(y[0] for y in singles)
                else:
                    assert t['joint']==1 and t['possible']==9
            complete+=all('cap' not in t for t in packet['full'])
            if name=='ahead':
                assert all(t['joint']==1 and t['possible']==9 for t in packet['given_h'])
        assert complete=={'memo':14,'ahead':16}[name]
    assert read('overlap')==[0,0]
    c=read('conflict')
    assert c['tags']==d_tags() and len(c['words'])==12
    assert all(r[-3:-1]==[1,0] for r in c['words'])
    assert all(isinstance(r,dict) or r[-3:-1]==[1,0] for r in c['event'])
    print('Literal, two traversals and controls OK')


def variants():
    for case,counts in [('windows',[28]*4),('landing',[0]*4),('protected',[7,7,6,6])]:
        z=read(case)
        assert z['tags']==tags
        assert sum(t[2] for t in z['checks']['tiny'])==81255
        for row,(_,f),num in zip(z['rows'],tags,counts):
            assert sum(x>0 for p in row[:-1] for x in p)==num
            assert len(row)==10 and row[-1][0]<=cap and row[-1][2]<=cap
            for p,n in zip(row[:-1],lens):
                assert all(v>0 for v in p[:-1])
                assert sum(map(abs,p))<=n-f
                if p[-1]!=0:assert sum(map(abs,p))==n-f
    z=read('switch')['runs'][0]
    assert [sum(r[:2]==[0,0] for r in row[:-1]) for row in z['rows']]==[6,7,7,6]
    for name in ('width','channel','free','timing'):
        d=read(name)
        assert d['tags']==tags
        assert all(len(row)==2 and row[0][:2]==[0,0] for row in d['rows'])
        if name!='width':
            controls=read(name+'_controls')
            assert len(controls['plants'])==36
            assert all(row[0][:2]==[1,1] for row in controls['plants'])
            assert all(row[0][:2]==[0,0] for row in controls['neg'])
    print('Timing, width, switch and window receipts OK')
    banks=read('catalog')
    assert banks['supports']==1148
    assert len(banks['orbits'])==27
    assert sum(sum(x['sizes'].values()) for x in banks['orbits'])*41==banks['total']==12505
    assert sum(banks['single'].values())==3709383
    assert [x['S'] for x in banks['orbits'] if not x['sizes']]==[[1,11],[1,13]]
    for name in ('channel','free'):
        assert all(r[-1][4]==banks['total'] for r in read(name)['rows'])
        print('Isolated random-gap control verdicts',name,Counter(tuple(r[0][:2]) for r in read('single')[name]['plants']))


def stops(complete):
    d=read('stops')
    expected=[[i,t] for i,n in enumerate(lens) for t in sorted(set(range(3,n-43,8))|{n-44})]
    assert expected==d['offsets'] and len(expected)==89
    hit=read('hit')['rows']
    assert len(hit)==len(d['rows'])==74
    counts=Counter()
    for k,(row,h) in enumerate(zip(d['rows'],hit),9):
        assert row[0]==h[0]==k and len(row[1])==89
        assert row[2][0]<cap and row[2][2]<cap
        assert all(1<=n<=44 or n==-44 for n in row[1])
        assert sum(n>0 for n in row[1])==h[1]
        assert len({t[0] for pair in h[2:] for t in pair})==1
        counts[h[2][0][0]]+=1
    assert counts=={3:8,4:66} and sum(row[1] for row in hit)==6583
    print('All stops and hitting bounds OK')
    if not complete:return
    r=read('perturb')
    assert sorted(x[0] for x in r['rows'])==list(range(9,83))
    cert=read('certificates')
    assert len(cert['stops'])==74 and sum(row[2] for row in r['rows'])==155776
    for k,status,n,hits,misses,fn,bn,fp,bp,base in r['rows']:
        a=r['meta'][str(k)]
        assert base==1 and max(fn,bn,a['branch'],a['direct'])<=cap
        assert a['direct']==sum(math.comb(83,l) for l in (2,3,4))
        assert status==0 and n==a['settings']==sum(
            a['counts'].get(str(j),0)*der for j,der in [(2,1),(3,2),(4,9)])
        entry=cert['stops'][str(k)]
        assert len(entry['windows'])==n and entry['nodes']<cap
        assert all(0<=ord(code)-33<89 and d['rows'][k-9][1][ord(code)-33]>0
                   for code in entry['windows'])
    print('Perturbation status',Counter(x[1] for x in r['rows']))
    print('Counts', [sum(x[i] for x in r['rows']) for i in range(2,10)])


if __name__=='__main__':
    primary()
    variants()
    stops('--partial' not in sys.argv)

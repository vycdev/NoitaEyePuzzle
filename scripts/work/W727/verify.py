"""Reconcile compact receipts. Run last. Only W727 files and the public inputs."""
import itertools
from collections import Counter
import math
from model import *


def read(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def table(nameA,nameB,keys):
    a=read(nameA)[keys]
    assert a==read(nameB)[keys]
    return a


def equal(left,right,keys):
    assert all(left[x]==right[x] for x in keys)


def verify_primary():
    p=read('primary')
    rows=p['rows']
    assert len(rows)==12 and p['cpu']<1200
    by_size=Counter()
    for r,f in zip(rows,read('prefix')['rows']):
        equal(r,f,['stop','pack'])
        assert r['frame']==f['start']
        assert r['edges'][0]>=3401 and r['wait']<=LIMIT and not r['branches']
        assert set(r['delays'])==set(map(str,WIDTH))
        for k,counts in r['delays'].items():
            assert counts=={'no':65535} and r['exact']['decisions'][k]=='no'
            outcomes=f['detail'][k]
            seq=sorted(map(int,outcomes))
            assert seq==list(range(seq[0],r['exact']['early'][k]['horizon']+1))
            assert outcomes[str(seq[0])]['outcome']=='yes'
            assert len(seq)>=2 and all(outcomes[str(t)]['outcome']=='no' for t in seq[1:])
        assert len(set(r['exact']['clique']))>=81
        assert set(r['delay_cliques'])<={'81','82','83'}
        by_size.update(r['delay_cliques'])
    assert sum(by_size.values())==12*65535
    print('primary',by_size)


def verify_private():
    a=read('separate')['rows']
    b=read('reverse')['rows']
    assert len(a)==len(b)==12
    for r,s in zip(a,b):
        equal(r,s,['stop','pack','start','joint','panels'])
        for side in (r,s):
            assert side['stats']['nesting']==65536*9
            assert not side['stats']['caps'] and side['cpp_cpu']<1200
            assert side['stats']['peak']<=2000000
        for tests in [r['joint']]+r['panels']:
            for k,(exact,y,n,u) in tests.items():
                assert exact in ('yes','no') and u==0 and y+n==65535
        assert r['joint']['27']==r['joint']['30']==['no',0,65535,0]
    totals=Counter()
    for r,s,t in zip(a,read('common_first')['rows'],read('common_second')['rows']):
        equal(s,t,['stop','pack','start','joint','pairs'])
        equal(r,s,['stop','pack','start'])
        assert r['joint']['37'][0]=='no' and r['joint']['37'][1]==s['joint']
        assert len(s['pairs'])==36 and sum(x>0 for x in s['pairs'])<=1
        totals[8]+=sum(s['pairs'])
        totals[9]+=s['joint']-sum(s['pairs'])
    print('private minimum tables',totals)


def verify_independent():
    for name in ('product','pairs','mixed'):
        a,b=[read(name+'_'+tag) for tag in ('first','second')]
        if name=='product':
            assert len(a['rows'])==len(b['rows'])==len(read('product_check')['two_panel'])==6
            for r,s in zip(a['rows'],b['rows']):
                equal(r,s,['stop','pack','maximum','order','sizes','roots','total','sha256','open'])
                assert r['total']==sum(r['cuts'])==sum(s['cuts'])==math.prod(s['roots'])
                assert r['open']==0 and max(s['nodes'][2:])==0
        elif name=='pairs':
            equal(a,b,['cases','sizes','roots','digest'])
            assert max(max(x['carry']['latest_hits']) for x in a['cases'])<=200000
            for r,s in zip(a['pairs'],b['pairs']):
                assert r['pair']==s['pair'] and r['bins'][0]==s['bins'][0]
                assert sum(r['bins'])==sum(s['bins'])
        else:
            assert a['digest']==b['digest'] and len(a['pairs'])==len(b['pairs'])==36
            for r,s in zip(a['pairs'],b['pairs']):
                equal(r,s,['p','q','left','right','total','feasible','open'])
                assert r['open']==r['caps']==s['caps']==0
                assert max(r['peak'],s['peak'])<=2000000
                assert max(r['cpp_cpu'],s['cpp_cpu'])<1200
            print('pairs with zero compatible root pairs',sum(not r['feasible'] for r in a['pairs']))


def anchors():
    for mode in ('short','replace','pack'):
        rows=table('overlap_'+mode+'_indexed','overlap_'+mode+'_direct','rows')
        assert len(rows)=={'short':6,'replace':2,'pack':3}[mode]
        assert all(r['max_gap']<=LIMIT and sum(r['event_cliques'].values())==r['roots'] for r in rows)
        if mode!='short':
            original=table(mode+'_indexed',mode+'_direct','rows')
            for r,s in zip(rows,original):
                equal(r,s,['stop','pack','length','roots','slots','max_gap'])
                assert r['length']==P-1
                assert max(map(int,s['absent']))<=18 and s['bound']>37
        else:
            assert all(r['length']==65535+3*LIMIT for r in rows)
        for tag in ('indexed','direct'):
            assert read('overlap_'+mode+'_'+tag)['cpu']<1200
        print(mode,[(r['stop'],r['pack'],r['event_cliques']) for r in rows])


if __name__=='__main__':
    decks()
    panels()
    verify_primary()
    verify_private()
    verify_independent()
    anchors()

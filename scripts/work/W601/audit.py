"""Cross-check compact W601 receipts and report inclusive tails with Holm correction."""
import json
from replay import out


def load(name):
    return json.loads((out/(name+'.json')).read_text())


def holm(counts,n):
    adjusted = [0]*len(counts)
    peak = 0
    for j,i in enumerate(sorted(range(len(counts)),key=counts.__getitem__)):
        peak = max(peak,(len(counts)-j)*(counts[i]+1))
        adjusted[i] = min(peak,n+1)/(n+1)
    return adjusted


def main():
    rows = load('primary')['rows']
    diagnostic = load('orders')
    assert len(rows)==32 and sum(r['starts'] for r in rows)==20552
    assert sum(r['starts'] for r in rows if len(r['bound'])>=4)==19002
    assert len(diagnostic)==448 and sum(r['starts'] for r in diagnostic)==274120
    assert not any(r['train'] or r['hits'] or r['local'] for r in rows+diagnostic)
    assert load('controls')==[[0]*8]*999
    for name in ('ABC','ARBC'):
        assert all(r['best'][0]==(9 if r['id'].split('-')[1][0]=='0' else 7)
                   for r in rows if r['id'].startswith(name+'-'))
    assert [r['minimum'] for r in load('local')]==[2,2]
    assert all(not counts.get('E',0) and not hits
               for arms in load('text_support').values() for counts,hits in arms)
    feasible = {(key,p) for key,arms in load('support')['menu'].items()
                for p,flag in enumerate(arms[1]) if flag=='yes'}
    from replay import panels
    plants=load('power')
    assert {(r['id'],panels.index(r['panel'])) for r in plants}==feasible
    assert len(plants)==38 and sum(r['call'] for r in plants)==20
    assert all(r['N']==r['text']=={'0':999} and len(r['hits'])==1 for r in plants)
    g=load('gaps')
    assert len(g['records'])==28 and min(r[-1] for r in g['records'])==21
    assert max(r[4][0] for r in load('ending')['fixed'])==2
    assert load('links')['top']==3
    gaps,dist = [],[]
    for sign in [1,-1]:
        draws=[g['results'][str(sign*i)] for i in range(1,1000)]
        gaps.append(sum(row[1]>=28 for row in draws))
        dist.append(sum(row[3]<=21 for row in draws))
    print('gaps',gaps+dist,holm(gaps+dist,999))
    scores=load('compact')['scores']
    assert scores['0']==[52,1,130,15] and load('second')['verified']==len(scores)==2998
    counts=[]
    for arm in [0,1000,2000]:
        draws=[scores[str(i+arm)] for i in range(1,1000)]
        counts.extend([sum(r[1]>=1 for r in draws),sum(r[2]<=130 for r in draws),
                       sum(r[3]<=15 for r in draws)])
    print('padded',counts,holm(counts,999))
    second=load('second')['rows']
    assert [sum(z) for z in zip(*second.values())]==[8694,357,1,8658,349,1]
    census=load('census')
    assert census['total']==sum(z[1] for z in census['tuples'])==71013482
    assert [census['supports'][i] for i in (1,6,23)]==[[5],[16],[77]]
    assert not load('flanks')['AC'][1]
    tr=load('training')
    assert min(r[3] for r in tr['earliest'])==49
    assert [tr['successful_tuples'],tr['extended']]==load('conditional')['observed'][:2]
    for distributions in [[load('conditional')],list(load('strata').values())]:
        counts=[]
        for data in distributions:
            hist=data['hist']
            assert sum(n for z,n in hist)==9999
            counts.extend([sum(n for z,n in hist if z[0]>=3),sum(n for z,n in hist if z[1]>=660)])
        print('suffix',counts,holm(counts,9999))
    roles=load('roles')['tables']
    assert roles['C']==load('rewards')['reports']['YOUR REWARD'][1]
    joint=load('joint')
    assert joint['total']==432*10080*8640
    assert [sum(z[5+i] for z in joint['rows'])*scale for i,scale in enumerate((2,2,4))]==[
        sum(n for bits,n in roles[k].items() if bits[0]=='1') for k in 'ABC']
    print('joint',joint['hits'],joint['total'],joint['hits']/joint['total'])
    names='primary orders controls support ending gaps text_support padding compact census training rewards conditional second power flanks roles links strata local joint'.split()
    sizes=[(out/(name+'.json')).stat().st_size for name in names]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(names),'receipts, bytes total and largest',sum(sizes),max(sizes))


if __name__=='__main__':
    main()

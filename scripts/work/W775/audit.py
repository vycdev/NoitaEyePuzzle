"""Reconcile the finite menus and runtime receipts. No search or decoding."""
from common import *

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def rep(S):
    return min(tuple(sorted((x-u)%82 for x in S)) for u in S)

def turns(K,alt):
    if K==2:
        return [rep([0,82-d if alt else d]) for d in range(1,42)]
    if not alt:
        return [(0,x,y) for x in range(1,81) for y in range(x+1,82)
                if (x,y)<=min((y-x,82-x),(82-y,82-y+x))]
    return [rep([0,u,u+v]) for u in range(1,81) for v in range(1,82-u)
            if 82-u-v>=u and 82-u-v>v]

def audit():
    names={name for name,w,d in packets()}
    cells=set(itertools.product(names,range(3),(1,3),'RF'))
    assert len(cells)==204
    key=lambda r:(r['packet'],r['stop'],r['frame'],r['sampler'])
    aa=read('arm_a')['rows']
    assert len(aa)==68 and {(x['packet'],x['deck'],x['sampler']) for x in aa}==set(itertools.product(names,('D9','D'),'RF'))
    assert all(not x['cap'] and x['result']=='NO' and sum(x['by_size'].values())==x['pools'] for x in aa)
    assert len(read('replay'))==4 and len(read('replay_null'))==64
    for v in read('replay')+read('replay_null'):
        orig=next(r for r in aa if r['packet']==v.get('packet','eye') and r['deck']==v['deck'] and r['sampler']==v['sampler'])
        assert all(v[k]==orig[k] for k in ('edges','pools'))
    b=read('arm_b')['rows']
    assert len(b)==612 and {(key(r),r['A']) for r in b}==set(itertools.product(cells,A_LIST))
    assert all(x['result']=='UNKNOWN' and x['leaves']==0 for x in b)
    for K in (2,3):
        l,r=turns(K,0),turns(K,1)
        allsets={rep((0,)+s) for s in itertools.combinations(range(1,82),K-1)}
        assert set(l)==set(r)==allsets and len(l)==len(r)==len(allsets)
        print('turn alphabets',K,len(l))
        x=read('images2_eye')+read('images2_null') if K==2 else read('images3_eye_0')+read('images3_eye_1')
        expected=cells if K==2 else {k for k in cells if k[0]=='eye'}
        for alt in (0,1):
            rows=[v for v in x if v['alt']==alt]
            assert len(rows)==len(expected) and set(map(key,rows))==expected
            for v in rows:
                assert v['total']==len(l)
                if v['done']==v['total']:
                    assert not v['cap'] and v['nodes']*(K-1)==K*(v['closures']-v['total'])
        for c in sorted(expected):
            a,h=sorted((z for z in x if key(z)==c),key=lambda z:z['alt'])
            if K==3:print(c,len(set(l[:a['done']]) & set(r[:h['done']])),a['cpu']+h['cpu'])
    null=read('images3_null')
    assert len(null)==384
    overlap=[]
    for c in sorted(cells-expected):
        a,b=sorted((z for z in null if key(z)==c),key=lambda z:z['alt'])
        assert a['cap'] and b['cap']
        overlap.append(len(set(l[:a['done']]) & set(r[:b['done']])))
    print('K3 null: CPU, common triples checked, range',sum(z['cpu'] for z in null),sum(overlap),min(overlap),max(overlap))
    forks=read('forks')['rows']
    assert len(forks)==16
    for x in forks:
        assert sum(x['hist'].values())==2000
        assert sum(v for k,v in x['hist'].items() if int(k)<=4)==x['le4']
    dist=read('distance')['rows']
    assert len(dist)==len(cells) and set(map(key,dist))==cells
    for z in dist:
        assert z['worst']==sorted(z['worst'],reverse=True)
        if z['packet']=='eye':
            assert len(z['all'])==163 and z['slot']==z['all'][1] and list(map(min,zip(*z['all'])))==z['worst']
    adaptive=read('adapt')['rows']
    assert len(adaptive)==len(cells) and set(map(key,adaptive))==cells
    checked=set()
    for i,f,s,j,prices,bounds in read('weight_replay')['rows']:
        assert all(0<=p<=64 for p in prices)
        z=next(t for t in adaptive if key(t)==('eye',i,f,s))
        assert z['all'][j]==bounds
        checked.add((i,f,s,j))
    for z,o in zip(adaptive,dist):
        assert key(o)==key(z)
        assert all(x>=y for k in ('slot','worst','largest') for x,y in zip(z[k],o[k]))
        if z['packet']=='eye':
            centers=z['all']
            assert len(centers)==163 and z['slot']==centers[1] and list(map(min,zip(*centers)))==z['worst']
            for j in {1}|{min(range(163),key=lambda k:centers[k][i]) for i in range(3)}:
                assert (*key(z)[1:],j) in checked
            assert all(x>=y for u,v in zip(centers,o['all']) for x,y in zip(u,v))
    print('All checks passed')
if __name__=='__main__':audit()

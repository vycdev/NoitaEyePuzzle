"""Read-only check of W813's compact receipts. No search or external input."""
from collections import Counter
import itertools
import json
from pathlib import Path

OUT=Path(__file__).resolve().parents[3]/'results/work/W813'
files={}
def read(stem):
    p=OUT/(stem+'.json')
    files[stem]=p.stat().st_size
    return json.loads(p.read_bytes())

def exhausted():
    # Every numeric menu has a fixed order. No choice of a best cell.
    tags={'':range(1,7),'mix':range(4,7),'longer':(7,8),'more':(9,10),
          'period11':(11,),'period12':(12,),'period13':(13,),
          'blocks':range(1,7),'half':range(4,7),'omit':range(4,7),'fast':range(4,7)}
    for scope in ('eye','comparisons'):
        packets=['eye'] if scope=='eye' else [f'{t}{i}' for t in ('labels','deck') for i in range(8)]
        costs=[0.,0.]
        print(scope)
        for tag,lens in tags.items():
            if tag=='omit' and scope!='eye':continue
            args=[packets,range(3),(1,3)]
            if tag in ('half','omit','fast'):
                args.append('H')
                if tag!='half':args.append(range(9))
            else:args.append('X' if tag else 'RF')
            expected=[list(x) for x in itertools.product(*args)]
            a,b=[read(tag+scope+str(r)) for r in (0,1)]
            for i,v in enumerate((a,b)):
                assert v.get('status','complete')=='complete'
                assert [x[0] for x in v['cells']]==expected
                costs[i]+=sum(x[-1] for x in v['cells'])
            for x,y in zip(a['cells'],b['cells']):
                for z in (x,y):assert [v[0] for v in z[1]]==list(lens)
                for r,t in zip(x[1],y[1]):
                    L=r[0]
                    if tag in ('','mix','longer'):
                        assert r[:6]+r[8:19]==t[:6]+t[8:19]
                        for v in (r,t):
                            assert v[2]==82**2*L*(L-1)//2
                            assert v[8:10]==[0,0] and sum(v[5:8])==82**L
                            assert v[7]==sum(v[-L:])
                    elif tag=='blocks':
                        assert r==t and r[1]==sum(82**min(3,L-i) for i in range(0,L,3))
                    elif tag in ('half','omit','fast'):
                        assert r[:4]==t[:4] and r[8+L:]==t[8+L:]
                        for v in (r,t):
                            assert v[3]==v[-1]==0 and sum(v[4:7])==82**L
                            assert v[7:7+L]==[82]+[82*j for j in v[7+L:-1]]
                    else:
                        assert r[2:]==t[2:] and r[2:4]==[0,0]
                        assert sum(r[-L:])==82**L
                        assert r[5:5+L]==[82]+[82*j for j in r[5+L:4+2*L]]
            print(tag or 'fixed',len(expected),[round(sum(x[-1] for x in v['cells']),4) for v in (a,b)])
        costs[0]+=read('return_'+scope)['cpu']+read('local_'+scope)['cpu']
        if scope=='eye':
            for route in [0,1]:
                a,b=[read(tag+scope+str(route)) for tag in ('omit','fast')]
                for x,y in zip(a['cells'],b['cells']):
                    for r,t in zip(x[1],y[1]):
                        assert r[:4]==t[:4] and r[7:]==t[7:]
            full=read('full')
            assert full['cells_checked']==18
            costs[1]+=sum(full['cpu'])
            reference=read('halfeye0')['cells']
            proof=read('proof')
            assert len(proof)==6
            for z,(h,rows,_) in zip(proof,reference):
                assert z['draws']==(9,82,83)[h[1]] and z['start']==h[2]
                assert z['tried']==[r[7:7+r[0]] for r in rows] and z['conflicts']
            d=read('deepest')
            assert [d['tried']]==[r[7:13] for _,rows,_ in a['cells'] for r in rows if r[0]==6 and r[12]]
            costs[0]+=sum(z['cpu'] for z in proof)+d['cpu']
        print('CPU',costs)
        assert max(costs)<(1800 if scope=='eye' else 600)

def practice():
    for tag in ('','mix','longer','ordered','wide'):
        p=read(tag+'practice')['value']['rows']
        assert len(p)==48 and all(x['S'] and x['wrap'] and x['ceil']<=int(x['lang'][2:]) for x in p)
        t=read(tag+'tiny')['value']
        assert t['words_with_book']+t['words_excluded']==t['words']
        for route in ['0','1']:
            assert t['cover_checks_'+route]-t['cover_fail_'+route]==t['words_with_book']
    for tag in ('half','omit','fast'):
        h=read(tag+'_controls')
        assert h['practice']['packets']==48 and h['practice']['outside_RF']>0
    assert all(min(i-j for i,j in zip(x,y))>=0 for _,x,y in read('exception_controls')['bounds'])
    for tag in ('positive','active'):
        for i in range(2):
            c=read(tag+str(i))
            print(tag,i,c['status'],len(c['cells']),sum(x[5]>0 for x in c['cells']))
    left=read('active0')['cells'];right=read('active1')['cells']
    assert len(left)==48
    for x,y in zip(left,right):assert x[:4]==y[:4]
    gap=read('gap_cover')
    assert [r[:2] for r in gap['rows']]==[[x[0],x[3]] for x in left]
    counts={x[0]:x[5] for x in left+right if x[5]}
    counts.update({r['i']:r['events'] for r in gap['proofs']})
    assert sorted(counts)==list(range(48))
    plants=read('practice')['value']['rows']
    assert all(n==1027-9*(plants[i]['cell'][1]-1) for i,n in counts.items())
    print('positive witnesses',len(counts),'events',sum(counts.values()))
    print('screen leaves',sum(x[3] for x in left),'one word',sum(x[3]==1 for x in left))
    names=read('return_controls')['simulation']
    for f,(lang,k,c) in zip(read('forks')['value'],names):
        assert f['k']==k and sum(f['counts'].values())==2000
        assert c['same']==2000 and f['quick']==c['quick_same']
    assert read('local_tiny')['decisions']==2574

def returns():
    for scope in ['eye','comparisons']:
        local=read('local_'+scope)['packets']
        total=Counter()
        for h,runs in read('return_'+scope)['cells']:
            bad=next(v for k,v in local[h[0]]['cells'] if k==h[1:])
            assert sum(len(v) for _,v in runs)==28
            total['half']+=len(bad)
            for i in (3,4,5):
                total[i]+=sum(int(x[i],16)==0 for _,v in runs for x in v)
            total['synced']+=sum(d==0 for d,_ in runs)
        if scope=='eye':assert local['eye']['cover']==[31,32,39]
        print(scope,total)

def uniqueness():
    base=read('active0')['cells']
    p=read('peers')
    sep=read('separate')
    extra=read('extra')
    last=read('common')
    replay=read('certificates')
    assert len(p['cells'])==len(base)==sep['full']==48
    assert p['tiny']['fits']==4561 and sep['controls']==1748 and last['tiny']==2460
    proofs={}
    remaining=set()
    for c in sep['cells']:
        for j,sites in c['certs']:
            key=(c['i'],j)
            assert key not in proofs
            proofs[key]=sites
        remaining.update((c['i'],j) for j in c['remaining'])
    assert len(proofs)==134 and len(remaining)==7
    for stage in (extra,last):
        assert remaining=={(stage['i'],r['j']) for r in stage['cells']}
        for r in stage['cells']:
            if not r['sites']:continue
            key=(stage['i'],r['j'])
            remaining.remove(key)
            assert key not in proofs
            proofs[key]=r['sites']
    assert len(proofs)==141 and not remaining
    counts=Counter()
    for (i,j),sites in proofs.items():
        assert 0<=j<base[i][3]
        assert len(set(sites))==len(sites)==base[i][1]+1
        assert min(sites)>=0 and max(sites)<82
        counts[i]+=1
    assert replay['rows']==[[i,k,k*base[i][1]*(base[i][1]+1)//2,82-base[i][1]]
                           for i,k in sorted(counts.items())]
    plants=read('practice')['value']['rows']
    eliminated=0
    for i,c in enumerate(p['cells']):
        assert [c['i'],c['G'],c['words']]==[i,base[i][1],base[i][3]]
        assert c['verified']==1027-9*(plants[i]['cell'][1]-1)
        assert sum(c['other_bounds'].values())==c['words']-1
        assert sum(v for k,v in c['other_bounds'].items() if int(k)<=c['G'])==c['unresolved']==counts[i]
        eliminated+=c['words']-1-counts[i]
    assert eliminated==1960
    print('alternative words excluded',eliminated,'by peers,',len(proofs),'by incompatible sites')
    print('certified site pairs',sum(x[2] for x in replay['rows']))

def reported_counts():
    """Reconstruct the principal counts from per-setting rows."""
    core=read('eye0')['cells']
    assert all(r[-1][15:19]==[0,0,1,0] for _,r,_,_ in core)
    table=[]
    for L in range(1,7):
        row=[r[L-1] for _,r,_,_ in core]
        by_single=sum(v[5] for v in row)//82**(L-1)
        by_pair=sum(v[4] for v in row)
        assert by_single+by_pair==12*82
        table.append((by_single,by_pair,sum(v[2]-v[3] for v in row)))
    assert table==[(984,0,0)]*3+[(923,61,0),(95,889,0),(0,984,3078)]
    assert sum(v[2] for _,rows,_,_ in core for v in rows)==2824080
    assert sum(sum(v[5:8]) for _,rows,_,_ in core for v in rows)==3693118082472
    mix=read('mixeye0')['cells']
    assert sum(r[-1][2]-r[-1][3] for _,r,_,_ in mix)==6466
    assert all(r[-1][4]==82 for _,r,_,_ in mix)
    deep=[]
    for tag in ('longer','more','period11','period12','period13'):
        rows=read(tag+'eye0')['cells']
        offset=19 if tag=='longer' else 5
        for seq in zip(*(x[1] for x in rows)):
            tries=[sum(v[offset+i] for v in seq) for i in range(seq[0][0])]
            assert not any(tries[5:])
            deep.append(tries[2:5])
    assert deep==[[6012,0,0],[1216953,880,0],[2361354,246,0],[3180206,240998,0],
                  [3305338,6956880,82],[3308126,53511806,37720],[3308208,170370990,3381188]]
    print('single rejections, pair rejections, passing shifts',table)
    bounds=read('blockseye0')['cells']
    minima=[[min(r[i][2][j] for _,r,_ in bounds) for j in range(4)] for i in range(6)]
    assert minima==[[77,50,47,40],[75,49,45,38],[73,47,44,36],
                    [65,44,39,29],[54,51,44,30],[52,50,43,29]]
    print('minimum groups and minimum free choices for 27,30,37',minima)
    assert sum(rows[-1][11] for _,rows,_ in read('halfeye0')['cells'])==164
    last=[(h,rows[-1][12]) for h,rows,_ in read('omiteye0')['cells'] if rows[-1][12]]
    assert last==[(['eye',2,3,'H',5],82)]
    assert len(files)==76


if __name__=='__main__':
    assert __debug__
    exhausted()
    practice()
    returns()
    uniqueness()
    reported_counts()
    assert max(files.values())<2**20 and sum(files.values())<5*2**20
    print(len(files),'receipts, bytes total',sum(files.values()),'largest',max(files.values()))

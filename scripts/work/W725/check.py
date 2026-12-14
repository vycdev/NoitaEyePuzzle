"""Audit compact receipts without rerunning either bounded tree."""
import json
from collections import Counter
from model import OUT, cells, sha, CAP


def get(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def check():
    names={c.name for c in cells()}
    assert len(names)==48
    literal=get('literal')['records']
    assert names==literal.keys()
    raw=get('faults')
    hist=Counter()
    for name in names:
        program=raw['programs'][name]
        assert len(program)==1312
        data=bytes(k for ident in program for k in raw['signatures'][ident])
        assert len(data)==2*9*1312 and sha(data)==literal[name]['first_fault_sha']
        assert all(v<82 for v in data[1::2])
        h=Counter(data[::2]);hist.update(h)
        assert sorted(h.items())==[tuple(x) for x in literal[name]['faults']]
    assert sum(hist.values())==566784 and max(hist)==9 and hist[9]==len(raw['longest'])==5
    print('prefix distribution',sorted(hist.items()))
    roots=get('bounds')['records']
    trees=get('trees')['records']
    masks=get('local')['records']
    links=get('coincide')['records']
    assert roots.keys()==masks.keys()==links.keys()==names
    assert len(trees)==96
    changes=get('changes')['records']
    assert changes.keys()==names
    mins=Counter()
    for name,r in changes.items():
        bybit,byedit=Counter(),Counter()
        for a,b,n in r['masks']:
            x,y=a//16,b//16
            assert bin(x).count('1')>=2 and bin(y).count('1')>=3
            bybit[a%16,b%16]+=n
            byedit[x,y]+=n
        assert bybit=={(i,j):n for i,j,n in masks[name]['masks']}
        assert byedit=={(i,j):n for i,j,n in r['changes']}
        mins[min(bin(i).count('1')+bin(j).count('1') for i,j in byedit)]+=1
    assert mins=={6:2,7:16,8:30}
    print('local minimum edits',mins)
    for c in cells():
        t=roots[c.name]
        assert t['events']==82 and t['roots']==1<<c.width
        for arm in ('-copy','-free'):
            d=trees[c.name+arm]
            if c.width==1:
                assert d['decision']==0 and t['bound']==(43 if c.stop=='D9' else 42)
            else:
                assert d['decision']==-1 and d['nodes']==CAP
        if c.width==2:
            for proof in ('single','second'):
                result=get(proof)['records'][c.name]
                assert result[0]==0 and 0<result[1]<=CAP
        x,y=(c.width-int(c.stop=='D9' and c.direction==direction) for direction in ('g','s'))
        expected={(i,j) for i in range(0,16,1<<x) for j in range(0,16,1<<y)}
        assert expected=={(i,j) for i,j,n in masks[c.name]['masks'] if n>0}
        assert links[c.name]['exact']==len(expected)<=links[c.name]['bound']
        assert all(sum(masks[c.name][field].values())<=CAP for field in ('forward','backward'))
    print('direct slot proof gaps before c30 refinement',sum(r['exact']!=r['bound'] for r in links.values()))
    print('refinement',get('coincide')['at30'])
    for test in ('capacity','conditional'):
        pair=[]
        for tag in (test,test+'_audit'):
            receipt=get(tag)
            records=receipt['records']
            suffix='-30' if test=='capacity' else ''
            assert all(c.name+suffix in records for c in cells([3,4]))
            proved=set()
            sums=Counter()
            for k,rec in records.items():
                a=rec['counts']
                if a is None:
                    sums['timeout']+=1
                    continue
                assert a[1]<=CAP
                if a[0]==0:
                    assert a[6]==a[7]==0
                    proved.add(k)
                fields='status nodes prefixes reads moves merges remaining complete latest initial second third forced'.split()
                sums.update(dict(zip(fields,a)))
            pair.append(proved)
            print(tag,len(records),'wall',round(receipt['seconds'],2),
                  'proved',len(proved),dict(sums))
        for m in (3,4):
            expected={c.name+('-30' if test=='capacity' else '') for c in cells([m])}
            print(test,m,'verified',len(expected&pair[0]&pair[1]),'open',sorted(expected-(pair[0]&pair[1])))
    sizes={p.name:p.stat().st_size for p in OUT.glob('*.json')}
    assert max(sizes.values())<1<<20 and sum(sizes.values())<5<<20
    print(len(sizes),'receipts',sum(sizes.values()),'bytes')


if __name__=='__main__':check()

"""Read-only cross-checks and table totals from the named compact receipts."""
from pathlib import Path
from collections import Counter
import json

root=Path(__file__).resolve().parents[3]
out=root/'results/work/W700'
sizes={}


def receipt(name):
    p=out/(name+'.json')
    sizes[p.name]=p.stat().st_size
    return json.loads(p.read_bytes())


def primary():
    doc=receipt('primary')
    rows=doc['rows']
    assert len(rows)==doc['packet_classes']==128 and not doc['packet_aliases']
    assert len(doc['readings'])==36 and all(v[2]=='CANON82' for v in doc['readings'])
    assert all(r['support']==82 for r in rows)
    panel=[x for r in rows for x in r['panels']]
    assert len(panel)==1152 and sum(x[1] for x in panel)==130304
    assert min(x[2] for x in panel)==51 and all(x[4] is None for x in panel)
    print('primary, first literal failures',Counter(x[7] for x in panel))
    comp=receipt('components')
    assert all(z==list(range(83)) for z in comp['coverage'].values())
    for i,r in comp['summary'].items():
        assert all(m[0]>37 for n,m in r['lengths'].items() if int(n)<=44)
    d=receipt('intervals_1_82')
    assert not d['survivors'] and d['embedded']==1152
    n=sum(int(x['counts'][0]) for x in d['by_frame_panel'].values())
    assert n==54883584
    for v in d['by_frame_panel'].values():
        assert v['counts'][1:3]==[0,0]
        assert all(sum(v[key].values())==v['counts'][0] and '0' not in v[key]
                   for key in ('support','en','fi'))
    p=out/'triples.txt'
    sizes[p.name]=p.stat().st_size
    lines=p.read_text().splitlines()
    assert len(lines)==13
    for line in lines[:-1]:
        fields=line.split()
        assert [int(fields[i]) for i in [4,8,12]]==[6,14,14]
    for name,total,zeros in [('warm',120819456,94464),('affine',17643776,0)]:
        entry=receipt(name)
        assert not entry['survivors']
        rows=[s.split() for s in entry['report']]
        count=[list(map(int,s[2:])) for s in rows if s[0]=='counts']
        sums=[sum(t) for t in zip(*count)]
        assert sums[:3]==[total,zeros,0]
        print(name,sums)
        for key in ['en','fi']:
            assert sum(int(x[2:]) for r in rows if r[0]==key for x in r[2:] if x.startswith('0:'))==zeros
        if name=='affine':
            literal=[s for s in rows if s[0]=='literalHist']
            assert len(literal)==36
            for row in literal:
                assert sum(int(x.split(':')[1]) for x in row[4:])==total//2


def timing():
    prior=receipt('clocks')['rows']
    assert all(len(v)==1968 for v in prior.values())
    for a in [27,30,37]:
        for first in [0,1]:
            v=prior[f'{first},{a}']
            print('initial',first,a,sum(row[4]==-1 for row in v))
    sets=receipt('sets')
    print('refined',sets['seconds'],sets['completed'],sets['planned'])
    assert len(sets['rows'])==min(sets['completed'])
    for a in [27,30,37]:
        pending={tuple(z[:4]) for z in prior['0,'+str(a)] if z[4]<0}
        part=[row for row in sets['rows'] if row[4]==a]
        assert {tuple(z[:4]) for z in part}<=pending
        alive=sum(row[5]<0 for row in part)
        print('hold-last',a,'paired, new exclusions, alive, missing',
              len(part),len(part)-alive,alive,len(pending)-len(part))
    for dr in [1,-1]:
        p=receipt(f'phase_{dr}')
        q=receipt(f'stride_{dr}')
        print(dr,'minimum', [x.split()[-1] for x in p['report'] if x.startswith('minimum')])
        print(dr,q['report'][-1])
        for a in [37,30,27]:
            rows=[list(map(int,s.split()[1:])) for s in q['report']
                  if s.startswith('step ') and int(s.split()[4])==a]
            assert len(rows)==40*4 and len(set(tuple(x[:3]) for x in rows))==160
            assert not any(x[-2] for x in rows if x[0]==1)
            assert all(x[-2]<=x[-3]<=82 and x[-2]<=x[-1]<=x[-2]*367688 for x in rows)
            print('step',dr,a,'tested, passed, phase pairs',*[sum(r[i] for r in rows) for i in [-3,-2,-1]])
    combined=Counter()
    for dr in [1,-1]:
        hist=receipt(f'history_{dr}')
        print('history',dr,hist['seconds'],hist['tiny'],hist['plants'])
        assert len(hist['rows'])==44
        for f,h,w,tested,nb,nt,tr,tt,cb,ct in hist['rows']:
            assert 0<=cb<=tr<=nb<=tested<=3280
            assert 0<=ct<=tt<=nt<=nb*367688
            for i,val in enumerate((nb,nt,tr,tt,cb,ct)):
                combined[w,i]+=val
    for w in range(37,26,-1):
        row=[combined[w,i] for i in range(6)]
        assert all(w==37 or combined[w+1,i]>=row[i] for i in range(6))
        print(w,*row)
    reset=receipt('reset')
    print('restart',reset['seconds'],reset['controls'],reset['capped_controls'],len(reset['rows']))
    for a in [27,30]:
        sub=[r for r in reset['rows'] if r[5]==a]
        print(a,Counter((r[6],r[9] if len(r)==12 else None) for r in sub))

    depth=receipt('depth')
    old={tuple(r[:6]):r[6::3] for r in reset['rows']}
    hits=joint=0
    assert len({tuple(r[:6]) for r in depth['rows']})==len(depth['rows'])
    for row in depth['rows']:
        for x,y in zip(old.get(tuple(row[:6]),[]),row[6::2]):
            if x>=0 and y>=0:
                assert x==y
                hits+=int(x==0)
                joint+=1
    assert hits==depth['confirmed'] and joint==depth['joint_decisions']
    print('depth joint',joint,hits)
    for a in [27,30]:
        print(a,Counter(tuple(r[6::2]) for r in depth['rows'] if r[5]==a))
    longer=receipt('long')
    print('long',longer['seconds'],longer['controls'],longer['short'],
          longer['planned'],len(longer['rows']))
    plan=sorted((t,m,h,A,d,first) for d,first,t,m,h,A,*result in depth['rows']
                if min(result[::2])==1)
    assert len(plan)==longer['planned']
    assert [tuple(r[:6]) for r in longer['rows']]==plan[:len(longer['rows'])]
    for a in [27,30]:
        sub=[r for r in longer['rows'] if r[3]==a]
        assert all(r[7]<=5000 and (r[6]!=0 or r[8] in (-1,0)) for r in sub)
        print(a,Counter((r[6],r[8]) for r in sub),
              'unreached',sum(r[3]==a for r in plan)-len(sub))


if __name__=='__main__':
    primary()
    timing()
    assert max(sizes.values())<2**20 and sum(sizes.values())<5*2**20
    print(len(sizes),'receipts, bytes total and largest',sum(sizes.values()),max(sizes.values()))

"""Audit the scope of reported bounds, without treating unresolved work as failure."""
import json,re
from pathlib import Path
from collections import Counter
OUT=Path('results/work/W630')
W={5,6,11,15,22,33}

def load(name):
    return json.loads((OUT/(name+'.json')).read_text())

def main():
    actual=load('N')
    assert len(actual['actual'])==72 and len(actual['null'])==199
    assert len({tuple(x['text']) for x in actual['actual']})==72
    for i,x in enumerate(actual['actual']):
        assert i==x['id']
        assert x['run']==max(len(s) for row in x['text'] for s in re.findall('[A-ZÅÄÖ ]+',row))
        assert x['extended']==max(len(s) for row in x['text'] for s in re.findall('[A-ZÅÄÖ a-o]+',row))
    assert [x['id'] for x in actual['actual'] if x['run']>=9]==[41,47]
    assert sum(x[0]>=9 for x in actual['null'])==187
    assert sum(x[0]>=9 for x in load('recount')['P'])==177
    assert len(load('bounds')['common'])==135
    assert all(row[10]>0 for row in load('bounds')['common'][:47])
    assert not any(sum(row[2:]) for row in load('chunks')['counts'][1:])
    assert min(min(row) for row in load('chart')['lower'])>0
    assert min(r['bound'] for r in load('overlap').values())>30
    assert len(load('overlap'))==3*135
    records=load('large')['records']
    assert sorted(i for r in records for i in r['ids'])==list(range(72))
    needed=[r['ids'] for r in records if r['high']<=45 and not all(x[0]==0 for x in r['result'])]
    distinct=load('distinct')['records']
    assert needed==[r['ids'] for r in distinct]
    assert all(all(x[0]==0 for x in r['result']) for r in distinct)
    assert load('affine')['counts']['weighted0']+sum(load('residual')['widths'].values())==67230
    assert load('residual')['remain']==0
    assert sum(x[0] for a in load('verse')['detail'].values() for b in a.values() for x in b)==241770720
    assert all(sum(h.values())==645120 and int(max(h))==8 for h in load('local')['hist'])
    assert load('radius')['hits']['EN-letters'][:3]==[[0,0],[0,0],[1,1]]
    base=load('domains')['counts']
    assert [x[0] for x in base]==list(range(1,136))
    assert all(sum(x[1:5])==sum(x[5:])==6889 for x in base)
    for k,slot,label in [(30,4,'free'),(45,8,'wide')]:
        open_widths=set()
        reach={w:f for w,size,e,f,c,m in load('reach')['counts'] if size==k and c==0 and e+f==6889}
        assert set(reach)==W
        remaining={w:v for w,v in reach.items() if v}
        if k==30:
            for w,j,n,total,tests,left,caps in load('word')['counts']:
                assert remaining.pop(w)==total and total*n==tests and not left+caps
        else:
            for w,first,excluded,other,cap,unrun,nodes in load('branch')['counts']:
                assert remaining.pop(w)==excluded and first+excluded==6889 and not other+cap+unrun
        assert not remaining
        if not (OUT/(label+'.json')).exists():
            print(label,'pending')
            continue
        other={x[0] for x in base if x[slot] and x[0] not in W}
        obj=load(label)
        assert sorted(other)==sorted(w for group in obj['profiles'] for w in group)
        starts={x[1]:x[3] for x in obj['counts'] if x[0]==0}
        ends={x[1]:x[2] for x in obj['counts'] if x[0]==1}
        for group in obj['profiles']:
            key=group[0]
            if key not in starts or starts[key]!=ends.get(key,0):
                open_widths.update(group)
        print(k,'ranks, profile count',len(starts),'pairs reaching branches',sum(starts.values()),
              'excluded there',sum(ends.values()),'calls',sum(x[-1] for x in obj['counts'] if x[0]==1),
              'unresolved widths',sorted(open_widths))
    if (OUT/'family.json').exists():
        fam=load('family')
        assert sum(fam['height'].values())==810 and min(map(int,fam['height']))>45
        assert fam['single']['distinct']+sum(x['distinct'] for x in fam['summaries'].values())==33118
        assert fam['single']['declared']+sum(x['declared'] for x in fam['summaries'].values())==67230
        left=set(fam['unresolved_indices'])
        assert len(left)==33118-fam['single']['distinct']-fam['summaries']['excluded']['distinct']
        if (OUT/'hard.json').exists():
            hard=load('hard')
            assert set(hard['remaining'])<=left
            assert len(hard['remaining'])+hard['counts'].get('excluded',0)==len(left)
            ext=load('extend')
            last=load('last')
            both=load('both')
            assert len(hard['remaining'])==ext['counts']['excluded']+len(ext['remaining'])
            assert set(ext['remaining'])<=set(hard['remaining'])
            assert ext['remaining']==[last['index']]==[both['index']]
            assert both['schedule']==last['schedule']==[41,0,1,52]
            assert both['records'][-1][1::2]==[0,0]
            assert sum([fam['single']['declared'],fam['summaries']['excluded']['declared'],
                        hard['counts']['excluded_declarations'],ext['counts']['excluded_declarations'],
                        ext['counts']['unknown_declarations']])==67230
            print('45-symbol affine exclusions verified from counts, no vectors left')
        else:
            print('hard pending')
    else:
        print('family pending')
    files=list(OUT.iterdir())
    assert max(x.stat().st_size for x in files)<2**20
    size=sum(x.stat().st_size for x in files)
    assert size<5*2**20
    for f in files:
        json.loads(f.read_text())
    print('Checked',len(files),'receipts, bytes',size)
if __name__=='__main__':
    main()

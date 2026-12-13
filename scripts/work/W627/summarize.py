"""Check compact receipts. All results are computed, never selected keys."""
from collections import Counter
import hashlib,json,itertools
from trial import OUT, BULK, MENU, ABC, L, load

def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def literal():
    trial=read('trial')
    summary=trial['summary']
    records=trial['records']
    assert [list(x) for x in MENU]==[r['key'] for r in records]
    assert len(set(x['first'] for x in records))==80
    assert sum(x>=10 for x in trial['null'])==53
    assert sum(x>=10 for x in read('audit')['labels'])==53
    assert all(v[:2]==[66,5] for v in load().values())
    for i,r in enumerate(records):
        for v,n in zip(r['visits'],L):
            assert sum(v)==n-1
            base=(i%40)//8
            if i<40:
                assert v[(4+base)%5]==0 and sorted(v)[1]>=9
            else:
                assert 6<=v[(3+base)%5]<=8 and sorted(v)[1]>=9
    print('full-rank run histogram',Counter(x['score'] for x in records))
    print('length-135 ties',Counter(x[0] for x in read('audit')['plants']))
    review=BULK/'reads.txt'
    if review.exists():
        blob=review.read_bytes()
        assert len(blob)==summary['bytes']
        assert hashlib.sha256(blob).hexdigest()==summary['sha256']
        lines=blob.decode().splitlines()
        assert len(lines)==810
        for i in range(81):
            rows=lines[10*i+1:10*i+10]
            assert list(map(len,rows))==[n-1 for n in L]
            longest=max((len(list(group)) for row in rows
                        for flag,group in itertools.groupby(row,lambda x:x in ABC[:30]) if flag),default=0)
            assert longest==(records[i]['score'] if i<80 else 13)
    for k,data in read('routes').items():
        if k=='seconds':continue
        i,s=map(int,k.split('/'))
        correct=MENU[i][3]==s
        assert data['count']==int(correct)
        assert data['periods']==([[8,16] if i<40 else [16]] if correct else [])
    a=read('power')
    for i,r in enumerate(a['results']):
        assert sum(r['null'].values())==199
        assert r['numerator']==1+sum(v for k,v in r['null'].items() if int(k)>=r['observed'])
        if i<80:assert i in r['winners'] and r['observed']==135
    print('numerical calls',*[sum(r['numerator']<=10 for r in group)
          for group in (a['results'][:80],a['results'][80:])])

def costs():
    for name in ('capacity','punct','mixed','affine'):
        records={}
        for line in (OUT/(name+'.txt')).read_text().splitlines():
            tag,n,*values=line.split()
            if tag.isdigit():
                assert int(n)==sum(L[int(i)]-1 for i in tag)
                records[tag]=(int(n),list(map(int,values)))
        assert len(records)==(94 if name in ('capacity','punct') else 85)
        groups=[(0,8,2),(8,40,2)] if len(records)==94 else [(0,8,2)] if name=='mixed' else [(0,16,4)]
        for start,end,step in groups:
            for i in range(step):
                def metric(tag):
                    n,values=records[tag]
                    v=min(values[start+i:end:step])
                    return v/n,v,n,tag
                print(name,start,i,'all',metric('012345678')[1])
                for size in (3,1):
                    tmp=[metric(tag) for tag in records if len(tag)==size]
                    if tmp:
                        print(' panels',size,'best',min(tmp)[1:],'at 100/95/90',
                              [sum(100*v<=k*n for _,v,n,_ in tmp) for k in (0,5,10)])
    assert read('combined')['True']['upper'][18]==48
    assert read('combined')['True']['cost']==19
    assert read('combined')['False']['cost']==11
    for name,item in read('bulk').items():
        f=BULK/name
        if f.exists():
            blob=f.read_bytes()
            assert len(blob)==item['bytes'] and hashlib.sha256(blob).hexdigest()==item['sha256']
    files=list(OUT.iterdir())
    assert max(x.stat().st_size for x in files)<2**20
    assert sum(x.stat().st_size for x in files)<5*2**20
    print(len(files),'result files',sum(x.stat().st_size for x in files),'bytes')

if __name__=='__main__':
    literal()
    costs()

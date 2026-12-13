"""Cross-check compact receipts. Use --controls for extra null and plant recounts."""
import json,sys
from common import OUT,wire,shuffle,data
from matched import masks
from main import invoke,plant

def read(k):return json.loads((OUT/(k+'.json')).read_text())

def verify_controls():
    s=data()
    ans={}
    for arm,name in [('N','primary'),('M','matched')]:
        fix=masks() if arm=='M' else None
        jobs=''.join(str(j)+'\n'+wire(shuffle(s,arm,i,fix)) for i in range(19) for j in [0,2])
        rows,t=invoke('inverse',jobs)
        ref=read(name)[arm]
        assert len(rows)==38
        for i,v in enumerate(ref):
            assert rows[i//8*2+(i%4)//2][:9]==v
        ans[arm]=dict(seconds=t,prefix_totals=[list(map(sum,zip(*rows[j::2])))[:9] for j in (0,1)])
    cases=[plant(i) for i in range(24)]
    jobs=''.join(str(h[2]%2+2)+'\n'+wire([v[::-1] for v in s]) for h,s in cases)
    # inverse arm 2 expects reversed processing, so pass the raw rows reversed above
    rows,t=invoke('inverse',jobs)
    assert [v[:9] for v in rows]==read('primary')['plants']
    ans['plants_seconds']=t
    print(ans)
    (OUT/'null_replay.json').write_text(json.dumps(ans,indent=1)+'\n')

def verify():
    assert read('mixed')['counts']==read('recount')['counts']
    for d in [0,1]:
        a=read(f'trim{d}_0')
        b=read(f'trim{d}_1')
        a.pop('seconds')
        b.pop('seconds')
        assert a==b
        assert a['cells'][0]==max(i+1 for i,n in enumerate(read('primary')['eyes'][d*2][9:]) if n)
        assert a['cells'][1]+len(read(f'trim{d}_repair')['ways'])==9
    print('All cross-checks passed')

if __name__=='__main__':
    if '--controls' in sys.argv:verify_controls()
    else:verify()

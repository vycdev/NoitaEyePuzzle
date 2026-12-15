"""Check W835 receipts and write a compact manifest of reproducible bulk files."""
import hashlib
import json
from pathlib import Path
import statistics

here=Path(__file__).parent
tmp=Path('generated/work_W835')
out=Path('results/work/W835')
names="""alias conditional context controls cutoff cutoff_controls flags flags_controls
frontier full gaps inputs localize openings openings_controls phase phase_controls proof
radius radius_practice recheck relaxed repeat repeat_controls restricted returns spacing
split split_controls word word_controls""".split()
all_data={f:json.loads((out/(f+'.json')).read_text()) for f in names}
def rows(name,size):
    rec=all_data[name]['rows']
    assert len(rec)==size,name
    return rec

def check():
    main=rows('full',24)
    restricted=rows('restricted',408)
    front=rows('frontier',48)
    starts=all_data['inputs']['books']
    assert 12*sum(book['starts']**2 for book in starts.values())==317141227020
    for table in (main,restricted):
        for tag,r in table.items():
            assert not r['cap'] and not r['joins'] and len(r['levels'])==1
            x,y=r['levels'][0]['local']
            assert x['paths']==0 and x['last']<24
            assert sum(sum(p['counts'][1:]) for p in (x,y))==r['visits']<50000000
            for z,n in zip([x,y],[24,20]):
                assert z['paths']==(z['mass'][n] if z['last']==n else 0)
                assert z['mass'][0]==(1000 if table is restricted else starts[tag.split('.')[1]]['starts'])
    assert sum(v['visits'] for v in main.values())==2489294
    assert sum(v['visits'] for v in restricted.values())==6091643
    assert all(r['levels'][0]['pairs']==0 for r in main.values())
    assert sum(r['levels'][0]['local'][1]['starts'] for r in restricted.values())==1
    assert sum(r['levels'][0]['local'][1]['paths'] for r in main.values())==316
    for tag,r in main.items():
        cell=tag[4:]
        lang=cell[:2]
        x,y=r['levels'][0]['local']
        f=front[cell]
        assert f[0]<=f[1]<=min(x['last'],f[2])
        assert f[3]==y['starts'] and f[4]<=f[3]
        short=rows('openings',24)[cell]
        assert short[1:4]==[0,0,0] and short[6]==y['paths']
        for k,last in enumerate((x['last'],f[2])):
            p=all_data['proof'][lang][('east1','east4')[k]]
            assert p['individual'][cell[3:]][0]==last
            assert sum(p['hist'].values())==starts[lang]['starts']
            assert rows('flags',48)[cell+'.'+str(k)][4]==last
            assert rows('repeat',48)[cell+'.'+str(k)][0]>=last
            for arm in '01':
                split=rows('split',96)[cell+'.'+str(k)+'.'+arm]
                assert split[2]<50000000 and split[10]==0
                assert split[0]==short[3+3*k]
                # Terminal 1-edit substitutions and insertions can coincide.
                assert short[4+3*k]<=split[1]<=2*short[4+3*k]
        cond=rows('conditional',24)[cell]
        assert cond['local']==short[6]
        assert cond['paths']==rows('split',96)[cell+'.1.0'][7]
    assert all(v[4]==v[1] for v in rows('localize',576).values() if v[0])
    assert sum(v[4] for v in rows('localize',576).values() if not v[0])==1
    assert all_data['alias'][2:]==[2,0,True]
    assert all(v[4]==0 and v[3]<50000000 for v in rows('cutoff',96).values())
    assert all(v['survivors']==0 and v['visits']<50000000 for v in rows('radius',48).values())
    assert all(not(v[7] or v[11]) and v[0]<50000000 for v in rows('gaps',24).values())
    assert len(all_data['spacing']['screen']['rows'])==96
    assert all_data['word']['cells']==4752
    assert all(v[-1]==22 and not(v[4] or v[5]) for v in all_data['word']['groups'].values())
    assert all_data['phase']['checked']==54460
    assert all_data['phase']['visits']==6522781940
    assert all_data['relaxed']['rows']['D.1.1'][-6:]==[1584,0,0,0,0,0]
    assert all_data['recheck']['checks']==[[24,3,53478,53475,3,0]]*2
    assert all_data['controls']['tiny'][0]==205356
    assert len(all_data['controls']['plants']['checks'])==96
    assert sum(v['all']['fast'] for v in all_data['controls']['X4'].values())==20
    assert all(v['merge']==0 for law in all_data['returns']['rows'].values() for v in law.values())
    context=rows('context',399)
    assert context['eye']==[0,43,21,21,0,0,0,24]
    assert all(r[7]==24 and not any(r[4:7]) for r in context.values())
    for arm in ['label','head']:
        a=[r[1] for k,r in context.items() if k.startswith(arm)]
        print(arm,'E4 minimum, median, maximum, inclusive rank',min(a),statistics.median(a),max(a),1+sum(x>=43 for x in a))
    for a in ('EN','FI'):
        for panel in ('east1','east4'):
            h=all_data['proof'][a][panel]['hist']
            print(a,panel,'median, max',statistics.median(int(j) for j,n in h.items() for _ in range(n)),max(map(int,h)))
    print('All receipt checks passed')

def manifest():
    # Only deterministic data, excluding executables and timing logs.
    files=['EN','FI','sweepA','sweepB','word.txt','context.txt','localize.txt',
           'openingsfull0.txt','openingsfull1.txt','splitfull0.txt','splitfull1.txt']
    data={}
    for name in files:
        p=tmp/name
        data[name]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    assert data['sweepA']==data['sweepB'] and data['openingsfull0.txt']==data['openingsfull1.txt']
    dest=out/'bulk.json'
    dest.write_text(json.dumps(data,indent=1)+'\n')
    sizes=[(out/(name+'.json')).stat().st_size for name in names+['bulk']]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print(len(sizes),'receipts, bytes total and largest',sum(sizes),max(sizes))

if __name__=='__main__':
    check()
    manifest()

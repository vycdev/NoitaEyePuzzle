"""Cross-check decision order, input commitments, packet geometry and CPU accounting."""
from collections import Counter
import json
import subprocess
from common import GEN, HERE, ROOT, OUT, ROUTES, IDS, prepare, digest, read, save, clock
from suffix import cases


def collect(kind):
    batch=list(cases(kind))
    meta=read(kind+'_run')
    for f,h in meta['source'].items():
        assert digest((HERE/f).read_bytes())==h
    native=[read(kind+'_'+r) for r in ROUTES]
    suffix=[read('suffix_'+kind+str(i)) for i in (0,1)]
    for record in native+suffix:
        spent=0.
        assert len(record['records'])==len(batch)
        budget=record.get('budget',25 if kind=='eyes' else 30)
        for i,(r,(data,*_)) in enumerate(zip(record['records'],batch)):
            assert abs(r['limit']-(budget-spent)/(len(batch)-i))<1e-5
            spent+=r['sec']
            assert r['tag']==data.partition(' ')[0]
            assert r['branches']<=5000000 and (r['status']!='YES' or r['physical'])
            if 'sha' in r:
                assert r['sha']==digest(data.partition(' ')[2].encode())
        assert spent<=budget and abs(spent-record['cpu'])<1e-6
    inputs=read(kind+'_inputs')
    out=dict(cpu=[r['cpu'] for r in native+suffix],distinct=inputs['distinct'])
    for h in (['eyes'] if kind=='eyes' else ['R','H']):
        fail=Counter(str(v.get('failure','open')) for tag,v in inputs['data'].items() if tag.startswith(h))
        assert sum(fail.values())==len(IDS)*(1 if kind=='eyes' else 8)
        out[h]=dict(filters=fail)
        for s,grid in [('main',native),('suffix',suffix)]:
            hist=Counter()
            for a,b in zip(grid[0]['records'],grid[1]['records']):
                if a['tag'].startswith(h):
                    assert a['tag']==b['tag']
                    assert a['status']==b['status'] or 'CAP' in [a['status'],b['status']]
                    hist[a['status']+'_'+b['status']]+=1
            assert sum(hist.values())==fail['open']*2
            out[h][s]=hist
    if kind=='eyes':
        old=json.loads((ROOT/'results/work/W821/free_second_segments.json').read_text())
        hh={r['tag']:r['sha'] for r in old['records']}
        for r in native[0]['records']:
            a,b,c=r['tag'].split('_')
            assert hh[a+'_'+b+'_2_'+('ZV' if c=='0' else 'Z+')]==r['sha']
        data=''.join('30 -1 '+p for p,*_ in batch)
        proc=subprocess.run([GEN/'recount'],input=data,text=True,capture_output=True,check=True)
        lines=proc.stdout.splitlines()
        assert len(lines)==len(batch)
        geom={}
        for line,r in zip(lines,native[0]['records']):
            tag,*z,cpu=line.split()
            assert tag==r['tag']
            vals=list(map(int,z))
            assert vals[:6]==r['tables']
            geom[tag]=dict(tuples=vals[0],active=vals[1],lengths=vals[2:6],histories=vals[6],
                           links=vals[7],sec=float(cpu))
        print('recount',sum(x['sec'] for x in geom.values()))
        save('recount',geom)
        for i,r in enumerate(native):
            print(ROUTES[i],{v:sum(a[v] for a in r['records']) for v in ['nodes','branches','conflicts','extra']})
        for a,b in zip(native[0]['records'],native[1]['records']):
            print(a['tag'],*(f"{r['status']} {r['branches']} {r['sec']:.2f}" for r in (a,b)))
    print(kind,out)
    return out


if __name__=='__main__':
    start=clock()
    prepare(True)
    report={k:collect(k) for k in ('null','eyes')}
    report.update(start=start,end=clock())
    save('audit',report)
    sizes=[p.stat().st_size for p in OUT.glob('*.json')]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

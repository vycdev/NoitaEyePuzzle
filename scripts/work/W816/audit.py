"""Check W816's own receipts and the artifact budget without staging files."""
from pathlib import Path
from hashlib import sha256
import sys
import json
from collections import Counter
import totals as T

ROOT=T.root
HERE=Path(__file__).resolve().parent
OUT=T.out
TEMP=ROOT/'generated/work_W816'
RECEIPTS="""main compact residual tiny practice forks columns clock retry lags
omissions finish_omit digits phases finish_controls bias bias_test bias_eyes
bias_null biasfinish proof opening open_null open_small open_13 open_23 finite cycles
quick openfinish delays delayfinish""".split()
TEMP_FILES="""finite square signed.hpp bias biasrun difference.hpp initial initialrun phases plain quick rows
scan shared weighted delays in/deck.json in/kalevala_english_pg5186.txt
in/kalevala_finnish_pg7000.txt in/messages.json in/trigrams.csv""".split()

def describe(path):
    data=path.read_bytes()
    return dict(size=len(data),sha256=sha256(data).hexdigest())

def verify():
    m=T.load('main')
    assert len(m['packets'])==17 and len(m['rejected'])==36
    for name,rows in m['packets'].items():
        assert len(rows)==12
        if name=='eyes':
            assert all(z['empty'] and z['reset'] for z in rows)
            assert all(len(q['literal'])==16 for q in rows)
            assert all(not comp for q in rows for _,_,ss,comp in q['literal'])
        else:
            assert all(z.get('reason') or (z['shared']=={'proof':60} and
                       z['independent']['status']=='proof') for z in rows)
    finite=T.load('finite')
    assert sum(z['yes']+z['empty']+z['nonlocal_rejections'] for z in finite.values())==23068672
    paired=T.load('cycles')['rows']
    assert len(paired)==48
    for z in paired:
        assert all(q['status']=='yes' for q in z['positive'])
        assert all(q['status']=='proof' and q['checked']==q['nodes'] for q in z['negative'])
        assert z['changed']<=65 and z['forced'] not in z['residues'][-1]
    stats=T.load('practice')['results']
    assert len(stats)==48 and all(x['shared']['status']==x['independent']['status']=='yes' for x in stats)
    assert len(T.load('compact')['eyes']['twelve']['observations'])==15
    assert len(T.load('compact')['eyes']['all']['observations'])==18
    assert T.load('proof')['unique']==192
    assert all(z['shared']=={'proof':60} and z['independent']['status']=='proof'
               for z in T.load('residual')['packets']['eyes'])
    assert all(not z['UNKNOWN'] and not z['yes'] for rows in T.load('lags')['packets'].values() for z in rows)
    assert all(not z['unresolved'] for z in T.load('digits')['eyes']['cases'])
    assert all(row[-1][0] in ('proof','local') for *_,row in T.load('omissions')['eyes']['cases'])
    assert len(T.load('omissions')['eyes']['cases'])==432
    delays=T.load('delays')
    for name,cid,z in T.load('delayfinish')['retries']:
        assert delays['null']['packets'][name][cid]['local_pass']==z['local_pass']
        delays['null']['packets'][name][cid].update(z)
    dt={}
    for part in ('eyes','null'):
        q=[z for packet in delays[part]['packets'].values() for z in packet]
        assert all(z.get('reset') or (z['proof']==z['local_pass'] and z['nodes']==z['checked']) for z in q)
        assert sum(z['total'] for z in q)==24*(3**9+5**9)*(1 if part=='eyes' else 16)
        dt[part]=dict(menu=sum(z['total'] for z in q),reset=sum(z['total'] for z in q if z.get('reset')),
                      proofs=sum(z.get('proof',0) for z in q),nodes=sum(z.get('nodes',0) for z in q))
    t,counts=T.summarize()
    T.detail(t)
    limits={'eyes':1500,'null':600}
    for part,entries in t.items():
        assert max(map(sum,zip(*entries.values())))<limits[part]
    results={}
    for part in ('eyes','null'):
        b=T.combine('bias',part,['bias_'+part],['biasfinish'] if part=='null' else [],2)
        op=T.combine('opening',part,['open_null'] if part=='null' else ['open_small','open_13','open_23'],
                     ['openfinish'] if part=='null' else ['openrest'])
        if part=='eyes':
            assert sum(b[0].values())==1134315 and not sum(b[-1].values())
            assert sum(op[0].values())==9181456 and not sum(op[-1].values())
        else:
            assert not b[-1][3] and all(not op[-1][j] for j in (1,2,3))
        results[part]=dict(bias=b,opening=op)
    return dict(cpu=t,extended=results,delays=dt)

def main():
    report=verify()
    paths=[OUT/(s+'.json') for s in RECEIPTS]
    if (OUT/'openrest.json').exists():paths.append(OUT/'openrest.json')
    for p in paths:json.loads(p.read_bytes())
    for p in HERE.glob('*.py'):compile(p.read_text(),str(p),'exec')
    report['receipts']={p.name:describe(p) for p in paths}
    manifest=OUT/'manifest.json'
    if '--record' in sys.argv:
        names=TEMP_FILES+['rebuild/'+q for q in TEMP_FILES if (TEMP/'rebuild'/q).is_file()]
        report['temporary']={s:describe(TEMP/s) for s in names}
        manifest.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
    else:
        stored=json.loads(manifest.read_text())
        stored.pop('temporary')
        assert stored==json.loads(json.dumps(report))
    lengths=[p.stat().st_size for p in paths+[manifest]]
    assert max(lengths)<2**20 and sum(lengths)<5*2**20
    print(len(lengths),max(lengths),sum(lengths))
    print(report['delays'])
    for part,d in report['cpu'].items():print(part,list(map(sum,zip(*d.values()))))
    print('Opening unchecked',report['extended']['eyes']['opening'][-1])

if __name__=='__main__':main()

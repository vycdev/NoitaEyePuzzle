"""Final budget and cross-stage checks."""
from trial import G,R,S,read,write,utc,pin,ROOT
from ft1578_runtime import verify
from collections import Counter
import sys,pysat

def main():
    for stage in ['tapes','filter','remote','prefix']:
        files=read(G/(stage+'_manifest.json'))
        for info in files.values():
            assert not info['failure']
            for f in info['files']: verify(f)
    scores=read(R/'scores.json')
    horizon=read(R/'horizons.json')
    assert len(scores['rows'])==len(horizon['rows'])==12
    tallies=Counter()
    for i,r in scores['rows'].items():
        h=horizon['rows'][i]
        tape=G/'tapes'/r['pair']
        known={tuple(m) for m in r['offers']}
        packet=read(tape/'packet.json')
        prefix=read(G/'prefix'/('direct_'+r['pair'])/'out.json')
        actual={tuple(t['move']) for t in prefix['rows']}
        put=set()
        for d in h['fails']:
            m=r['generator'][:]
            for j,v in d['delta']: m[j]=v
            assert tuple(m) not in put
            put.add(tuple(m))
            assert 31<=d['first_fail']<=36
            tallies[str(d['first_fail'])]+=1
        put.add(tuple(r['generator']))
        assert known<=put and actual<=put and len(put)==h['n']
        assert r['keep']['plant']==[r['rank']] and r['offers'][r['rank']-1]==r['generator']
        assert all(not v for k,v in r['keep'].items() if k!='plant')
        if h['status']=='EXHAUSTED':
            assert actual==put
        assert h['lower']==max([30]+[d['first_fail'] for d in h['fails']])
        tallies['n']+=len(put)
        tallies['no_rivals']+=len(put)==1 and h['status']=='EXHAUSTED'
    assert tallies['n']==horizon['counts']['moves']
    assert read(R/'mutations.json')['counts']['SAT']==len(read(R/'nulls.json')['mutations'])==3
    assert len(read(R/'adverse.json')['adverse'])>=1
    bulk=[pin(f) for f in sorted(G.rglob('*')) if f.is_file()]
    write(R/'bulk.json',dict(utc=utc(),files=bulk,bytes=sum(f['bytes'] for f in bulk)))
    write(R/'receipt.json',dict(utc=utc(),python=sys.version,pysat=pysat.__version__,counts=tallies,
          scripts=[pin(f) for f in sorted(S.rglob('*')) if f.is_file()],
          results=[pin(f) for f in sorted(R.iterdir()) if f.is_file() and f.name!='receipt.json']))
    sizes=[p.stat().st_size for p in R.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes),tallies)

if __name__=='__main__': main()

"""Cross-check compact W688 receipts. With --sources also audit the public cache."""
import json
from pathlib import Path
import sys
from history import pin,R,G


def report(name):
    return json.loads((R/(name+'.json')).read_text())


def cache_manifest():
    data={}
    def add(name,expected):
        file=G/name
        contents=file.read_bytes()
        meta=pin(contents)
        assert meta==expected
        data[name]=dict(bytes=len(contents),sha256=meta['sha256'])
    for s,files in report('timeline')['snapshots'].items():
        for f,meta in files.items():
            if meta is not None:
                add(s[:8]+'_'+Path(f).name,meta)
    for s,meta in report('timeline')['include'].items():
        add(s[:8]+'_macros.h',meta)
    for row in report('callers'):
        add(row['cache'],row['text'])
    for h,entry in report('utility')['blobs'].items():
        path=G/entry['cache']
        meta=pin(path.read_bytes())
        assert meta['blob']==h and meta['bytes']==entry['bytes']
        add(entry['cache'],meta)
    add('handoff.md',report('source')['handoff'])
    return data


def verify():
    sources=report('source')
    timeline=report('timeline')
    for s,files in sources['files'].items():
        assert files==timeline['snapshots'][s]
    assert set(sources['files'])==set(report('lifetime')['dispatch'])
    for s,x in report('parents')['pairs'].items():
        assert x['parent']==sources['refs'][s]['parent']
    for sha,entry in timeline['profiles'].items():
        for k in ('named','pick'):
            if entry[k]:
                assert len(entry['pm'])==2 and all('high-low+1' in x for x in entry['pm'])
    v=report('replay')
    a=report('ambiguity')
    w=report('wrappers')['runs']
    target=v['eye']
    d=v['deals']
    assert d['exact']['82']['deck']==d['R']['82']['deck']==d['F']['82']['deck']
    assert d['floor']['82']['deck']==d['T']['82']['deck']
    for t in w:
        ref='T' if t['rule']=='MathFloor' else 'R'
        assert d[ref]['82']['deck']==t['direct']['82']['deck']
    for r in report('census')['pm'].values():
        assert r[0]['target']==target
        assert all(z['hits']==[z['seed']] for z in r if z['group']=='plant')
        assert not any(z['hits'] for z in r if z['group']=='shuffled')
    for f,b,s in zip(report('future')['runs'],report('boundary')['runs'],report('precision')['scan']):
        assert f['adapter']==b['adapter']==s['rule']
        assert f['bins']==b['counts']['index_disagreements']
        group=a['groups'][int(f['adapter']=='T')]
        stat=group['pairs'][f['ref']+'/'+f['adapter']]
        assert stat['distinct_full']==b['cases']
        assert stat['same_nine_different_full']==b['counts']['only_head']
        assert stat['distinct_nine']==b['counts']['tail_changes']
        for t in f['earliest']:
            if t['period']==0:
                assert t['stop']+t['after']==s['first']
    # Completely independent timestamp union by iterating the entire set one clock at a time.
    p=(1<<31)-1
    clock=v['clock']
    seconds={start+i for start,_ in clock['minutes'] for i in range(60)}
    assert len(seconds)==480
    groups=[seconds,{128*round(t/128) for t in seconds}]
    for item in clock['coverage'].values():
        reached=[]
        for initial in groups:
            layer=initial
            targets=set()
            for k in range(85):
                if k in item['offsets']:
                    targets.update(layer)
                layer={t*16807%p for t in layer}
            reached.append(targets)
        assert len(reached[0])==item['integer'] and len(reached[1])==item['floatarg']
        assert len(set.union(*reached))==item['combined']
        assert 234899046 not in set.union(*reached)
    for row in v['inversion']['arguments']:
        assert row['arg']*pow(16807,row['advances'],p)%p==234899046
    if '--sources' in sys.argv:
        data=cache_manifest()
        if (R/'public_text.json').exists():
            assert data==report('public_text')
        else:
            (R/'public_text.json').write_text(json.dumps(data,indent=2)+'\n')
        print('public source text files',len(data),'bytes',sum(t['bytes'] for t in data.values()))
    if '--complete' in sys.argv:
        six=report('six')['rows']
        assert len(six)==8 and len({(z['d'],*z['laws']) for z in six})==8
        assert a['proof']['possible_differences'][5:]==[4,0,0,0]
        delta=report('reflection')['differences']
        exact={}
        for z,d in zip(six,delta):
            assert (z['d'],z['laws'])==(d['d'],d['laws'])
            restored=z['collision_count']-d['actual_minus_exact']
            assert exact.setdefault(z['d'],restored)==restored
        assert len(exact)==4
        print('exact total restored by reflection',2*sum(exact.values()))
        for z in six:
            for w in z['witnesses']:
                assert w['start'][0]!=w['start'][1]
                for arg,law,cards in zip(w['start'],z['laws'],w['cards']):
                    array=list(range(83))
                    for card in cards:
                        arg=arg*16807%p
                        # Rational arithmetic on the exact decimal scale (margin proved in precision.py).
                        n=len(array)
                        q=4656612875*arg
                        j=((n-1)*q+5*10**18)//10**19 if law=='R' else (n*q)//10**19
                        assert array[j]==card
                        array[j]=array[-1]
                        array.pop()
                assert w['cards'][0][:6]==w['cards'][1][:6] and w['cards'][0][6]!=w['cards'][1][6]
        print('distinct input pairs with six equal dealt cards',sum(z['collision_count'] for z in six))
    sizes=[f.stat().st_size for f in R.iterdir()]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print('receipts',len(sizes),'total bytes',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    verify()

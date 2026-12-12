"""Cross-check compact results and print partial-plant comparisons."""
import json, statistics, math
from collections import Counter
import trial570 as t
import replay, power, partial

def read(name):
    return json.loads((t.out/(name+'.json')).read_text())

def main():
    report=read('screen')
    assert len(set(s for r in report['actual'] for s in r['texts']))==144
    assert tuple(map(len,replay.source()))==power.LENGTHS and sum(power.LENGTHS)==1018
    for arm in [report['N1'],report['Title'],read('replay')['Chart']]:
        assert len(arm['summary'])==199 and arm['hits']==sum(r['score']>=14 for r in arm['summary'])
    assert sorted(power.LENGTHS)[-3]==118
    for tag in ('L','Q'):
        rows=read('directions')[tag]
        shared=read('shared')[tag]
        assert max(row['best'][0] for row in rows)==max(r['best']['1'] for r in shared.values())
        print(tag,sum(r['choices'] for r in rows),sum(r['best'][-1] for r in rows),min(r['best'][2] for r in rows))
        assert all(r['best'][2]>0 for r in rows)
    for tag in ('U','P','L'):
        vals=[sum(s[0] for s in x) for row in read('bounds')[tag]['rows'] if row['sign']==1 for x in row['fixed'].values()]
        print(tag,min(vals),max(vals))
    cases=[r for j in range(2) for r in read('partial'+str(j))['rows']]
    assert sorted(r['j'] for r in cases)==list(range(128))
    for mode in ('14','24','40','40P'):
        rows=[r for r in cases if r['mode']==mode]
        assert len(rows)==32
        print(mode,Counter((r['true']>r['other'])-(r['true']<r['other']) for r in rows),
              'passed',sum(r['pass'] for r in rows))
        for arm in ['N1','Title']:
            v=[len(r[arm]) for r in rows]
            print(arm,'hits',min(v),statistics.median(v),max(v),'p>.05',sum(n>9 for n in v))
        for r in rows:
            a,b=sorted((len(r['N1']),len(r['Title'])))
            assert r['pass']==((a+1)/200<=.025 and (b+1)/200<=.05)
            xs,offset=partial.plant(r['j'],r['key'],r['kind'],partial.verse(r['lang'],mode=='40P'),int(mode[:2]))
            assert offset==r['offset']
            for arm in ['N1','Title']:
                for i in [3,67,198]:
                    wire,menu=replay.draw(xs,arm,i)
                    v=max(y['score'] for y in t.evaluate(wire,menu))
                    assert (v>=max(r['true'],r['other']))==(i in r[arm])
    for name in ['partial0','partial1']: print(name,read(name)['seconds'])
    sizes=[p.stat().st_size for p in t.out.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__': main()

"""Reconcile the independent receipts and write a compact local regeneration manifest."""
import json
from collections import Counter
from prepare import A_SET, GEN, KEYWORDS, OUT, core, inputs, reset, save, sha


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def digest(path):
    return dict(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))


def main():
    source = read('inputs')
    tables = (GEN/'tables').read_bytes()
    assert len(tables)==167*82*82
    assert len(source['certificates'])==source['distinct']==167
    for i,cert in enumerate(source['certificates']):
        assert sha(tables[i*82**2:(i+1)*82**2])==cert['sha256']
        assert cert['endpoint']==234899046 and sum(cert['lengths'])==cert['draws']
    assert len(source['plants'])==48 and len(source['forks'])==16
    assert all(r['hist']=={'41':2000} and not r['le4'] for r in source['forks'])
    assert read('control')['rows'][:2]==['tiny 18579456 2050272 12174624 616896','plants 48 49008 24 98208 286']
    # Audit the keyed letter addresses separately from the reader sets.
    named = iter((GEN/'named').read_bytes())
    for key in KEYWORDS:
        for a,abc in A_SET.items():
            order = sorted(abc,key=(key+abc).index)
            for spread in range(2):
                readers = [next(named) for _ in abc]
                assert [readers[abc.index(c)] for c in order]==list(
                    1+(82*j//a if spread else j) for j in range(a))
    assert next(named,None) is None
    wire,decks = inputs()
    opening = []
    first = 0
    for deck,b in enumerate(decks):
        for frame in [1,3]:
            choices = []
            for v in wire:
                r = reset(b,v[:frame]).index(v[frame])
                allowed = [i for i,c in enumerate(core.CODES) if r-1 in c]
                first += (4-len(allowed))*8*167*2
                choices.append(dict(glyph=v[frame],slot=r,layouts=allowed))
            opening.append(dict(deck=deck,frame=frame,choices=choices))
    e = read('eyes')
    g = e['groups']
    comps = read('comparisons')
    assert all(not x['read'] and x['unique']==1969 for x in [e,*comps['packets']])
    assert len(comps['packets'])==16
    assert first==sum(row['first'].get('1',0) for name,row in g.items() if name.startswith('literal/'))
    literal = [row for name,row in g.items() if name.startswith('literal/')]
    assert len(literal)==32 and all(r['n']==1336*9 and not r['complete'] for r in literal)
    assert max(int(t)-1 for r in literal for t in r['first'])==11
    # Regroup the same decisions in two independent ways. Check multiplicities
    # against the number of primitive binary words of each divisor length.
    primitive = {}
    by_length = Counter()
    for length in range(1,11):
        periods = [p for p in primitive if length%p==0]
        primitive[length] = 2**length-sum(primitive[p] for p in periods)
        for p in [*periods,length]:
            cell = g[f'length/{length}/{p}']
            assert cell['n']==sum(cell['first'].values())==1336*primitive[p]
            by_length.update(cell['first'])
    by_start = Counter()
    for key,row in g.items():
        if key.startswith('arm/'):
            by_start.update(row['first'])
    assert sum(primitive.values())==1966
    assert by_length==by_start==g['width/37']['first']
    assert g['width/37']['n']==2046*1336 and all(not row.get('e1',0) for row in g.values())
    assert max(map(int,g['width/37']['first']))==80
    for r in comps['packets']:
        assert all(not row['e1'] for row in r['summary'].values())
    width = read('width')
    for key in ('lists','positions'):
        assert all(r['n']==1336*(sum(primitive.values())+3) for r in width[key])
        assert width[key][-1]['short']==[43,80] and width[key][-1]['long']==[45,81]
    clocks = dict(primary=[comps['total_cpu'],e['cpu']],
                  width=[[width[k][j]['cpu'] for k in ('lists','positions')] for j in (-2,-1)])
    for name,key in [('interval','rows'),('extended','results'),('blocks','records'),
                     ('affine','records'),('exceptions','records'),('panels','records'),
                     ('error','records'),('deadline','records'),('schedule','records')]:
        info = read(name)
        rows = info[key]
        assert [x['packet'] for x in rows]==[*range(1,17),0]
        penalty = info.get('extra_comparison_allowance',0)
        clocks[name]=[[t+penalty for t in rows[-2]['cumulative']],rows[-1]['cumulative']]
        for x in rows:
            if name=='interval':
                assert x['n']==1336*2460 and not x['joint'] and not sum(x['first_bad_panel_or_pass'][2:])
            elif name=='extended':
                assert sum(r['n'] for r in x['cells'])==1336*14848
                assert not any(r['e1'] or r['joint'] for r in x['cells'])
            elif name=='blocks':
                assert not any(x['lists'][k] for k in ('all_2','all_3','e1_2','e1_3'))
                for k in ['e1_2','all_2','last_2','e1_3','all_3','last_3']:
                    assert x['lists'][k]==x['positions'][k]
            elif name=='affine':
                assert info['per_packet']==920784560
                assert sum(x['through_panel'])==x['verified']
                assert x['through_panel'][0]==sum(x['e1_by_layout'])==sum(x['e1_by_stride_0_41_even_unit'])
                assert not any(x['through_panel'][2:])
            elif name=='exceptions':
                assert sum(r['n'] for r in x['cells'])==1336*sum(info['sizes'])
                assert not any(r['e1'] or r['joint'] for r in x['cells'])
            elif name=='error':
                assert x['n']==1336*4*9 and not any(x['hits'])
            elif name=='schedule':
                hits = 0
                for key in ('c1_EN','c1_FI','c3_EN','c3_FI'):
                    assert sum(x[key].values())==668
                    hits += x[key].get('32',0)
                # Each path can certify at most two languages in its own frame.
                assert hits<=2*x['replayed'] and bool(hits)==bool(x['replayed'])
                if not x['packet']:
                    assert not hits
            elif name=='deadline':
                legal=1336-(334 if x['packet'] in (9,11) else 0)
                assert x['leaves']==legal*2**17
                for frame in ('c1','c3'):
                    series=x[frame]['deadlines']
                    assert len(series)==18 and series[0]==1
                    assert all(p<q or q==255 for p,q in zip(series,series[1:]))
            else:
                assert name=='panels' and not any(r['passed'] for r in x['cells'])
                assert sum(r['n'] for r in x['cells'])==1336*2049*8
    cert = read('certificate')
    for x in cert['records']:
        assert x['settings']==sum(x['hist_earliest'].values())==5344
        if x['plan']:
            assert not x['steps'][-1][-1] and sum(x['plan'])<=x['single']
    clocks['certificate']=[[cert['comparison_cpu']],[cert['records'][-1]['cpu']]]
    for c,t in clocks.values():
        assert max(c)<600 and max(t)<1500
    returns = read('returns')
    assert max(returns['cells'][-1]['cumulative'])<600
    for r in returns['cells']:
        n=r['language']
        assert r['trials']==(source['books'][str(n)][0]-63)*(n-1)*334
        assert r['checks']==4*sum(r['first'])
    assert sum(r['checks'] for r in returns['cells'])==419100
    assert sum(r['trials'] for r in returns['cells'])==195407726048
    paths = ['tables','keywords','named','EN','FI','plants','classes','block_plants',
             'extra_plants','interval_plants','exception_plants','affine_plants','schedule_plants']+[f'packet{i}' for i in range(17)]
    save('verification',dict(command='sh scripts/work/W822/run.sh',local={f:digest(GEN/f) for f in paths},
                             opening=opening,first_literal_failures=first,comparison_then_eyes_cpu=clocks))
    names = ('inputs','control','eyes','comparisons','width','interval','extended','blocks','affine',
             'returns','exceptions','panels','certificate','error','deadline','schedule','verification')
    sizes = [(OUT/(name+'.json')).stat().st_size for name in names]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Checks passed.',len(names),'results. Largest and total bytes:',max(sizes),sum(sizes))


if __name__=='__main__':
    main()

"""Check W831's compact receipts. Run after the final sweep."""
from model import *

A_CONTROLS='validation clips controls errors_controls'.split()
B_CONTROLS=('wider_controls reverse_errors_controls heads interval_controls depart_controls '
            'core_controls gaps_controls free local_null conditional sweep_controls').split()
EYES=('eyes proof wider_eyes errors_eyes reverse_errors_eyes interval_eyes depart_eyes '
      'windows0 windows1 trim0 trim1 nobar0 nobar2 gaps_forward gaps_reverse recheck sweep_eyes').split()
INPUTS=['data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json',
        'results/schedprice_2027_20261128/TIES.json','results/work/W818/count_split.json',
        'data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt']

def pin(p):
    data=Path(p).read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def core():
    rows=preflight()
    assert len(w.TIES['trim_edges'])==246
    assert len(set(d.j.LABELS.values()))==93
    assert len(d.j.PAIRS)==333
    assert len(holes.locations(1)[0])==85
    checks=read('validation')
    plants=checks['practice']
    clips=read('clips')['cases']
    assert len(clips)==24 and all(x['nominal']<x['observed'] and x['holds'][0]>0 for x in clips)
    assert len(plants)==48 and all(x['unused'] and x['clip'] and x['wrong_conflicts'] for x in plants)
    assert Counter(x['rule'] for x in plants)==Counter({name(rule):4 for rule in RULES})
    assert sum(r['n'] for r in checks['forks'])==16000
    ref=json.loads(Path(INPUTS[4]).read_text())
    old=next(x['cases'] for x in ref['packets'] if x['tag']=='eyes')
    main=read('eyes')['packets'][0]['cases']
    proof=read('proof')['cases']
    for cell,x,y,z in zip(d.CELLS,main,old,proof):
        assert x['cell']==y['cell']==z['cell']==list(cell)
        assert x['legal']==y['legal']
        assert x['ways']==y['ways']==z['ways']
        assert not x['tables'] and len(x['rules'])==12
        if not x['ways']:continue
        assert cell==(83,1,1) and z['n']==x['projection']['projections']==230656
        assert set(z['weighted_gaps'])==set(x['shape']['gap_patterns'])
        assert sum(z['weighted_gaps'].values())==x['ways']
        for m,v in x['rules'].items():
            assert not v['projection']['interior'] and not v['forced']['codes']
            assert sum(z['rules'][m]['first'].values())==z['n']
    controls=read('controls')['packets']
    assert len(controls)==16 and all(not x['tables'] for r in controls for x in r['cases'])
    ab=read('wider_eyes')['packets'][0]
    assert ab['minimum']==8
    for hit in ab['cases']:
        assert not hit['unknown_above83'] and all(not p['hits'] for p in hit['single'].values())
    total=sum(15**rule[-1] for cell,rule in STREAMS)
    assert total==585630000
    return dict(settings=total,holds=main[9]['ways'],forward_nodes=sum(
        m['direct']['nodes'] for x in main for m in x['rules'].values()),
        aliases=sum('alias' in x for r in controls for x in r['cases']),
        pairs_per_frame=[len(d.geometry(frame)[0]) for frame in (1,3)],
        nominal_horizons=[max(map(len,rows))-frame for frame in (1,3)])

def gap_certificate():
    # Verify both small logical cases directly on every accepted trace.
    rows=preflight()
    frame=1
    proj=tm.raw(c.body(rows,frame),d.runs(frame,2),83,1,w.DECKS[83][0],name='calendar')
    n=proj['projections']
    assert n==230656
    buf=(C.c_uint64*(2*n))()
    native().export_marks(buf)
    starts=Counter()
    endings=Counter()
    for i in range(0,n*2,2):
        bits=(buf[i]+(buf[i+1]<<64))<<(proj['lo']+frame)
        seq=[u for u in (56,57,71,72,73,75,77,82,84,85,87,90,92) if bits>>u&1]
        assert [x for x in seq if 77<=x<=82]==[77,82]
        if 73 in seq:
            starts['73/77']+=1
        else:
            assert seq[:4]==[56,72,75,77]
            starts['56/72/75']+=1
        assert (84 in seq)!=(85 in seq)
        if 84 in seq:
            endings['82/84']+=1
        else:
            assert seq[-4:]==[82,85,87,92]
            endings['85/87']+=1
    for rule in RULES:
        def equal(a,b):
            bins0=bins2(83,136,rule)
            return bins0[a-1]==bins0[b-1]
        if rule[0]==1:
            assert equal(73,77) and (equal(56,75) or equal(72,75))
        else:
            assert equal(82,84) and equal(85,87)
    return dict(first=starts,last=endings)

def sensitivity():
    packet=read('errors_eyes')['packets'][0]
    rev=read('reverse_errors_eyes')['packets'][0]
    assert sorted(rev['coordinates'])==sorted(read('recheck')['positions'])
    rows=[rule for x in packet['cases'] for rule in x['rules']]
    assert len(rows)==144
    hist=[sum(x['hist'][j] for x in rows) for j in range(52)]
    assert sum(hist)==sum(x['legal'] for x in rows)
    assert hist[:2]==[0,5722]
    assert sum(x.get('positive',0) for x in rev['cases'])==hist[1]
    eligible=[j for j in range(51) if any(x['one'][j] for x in rows)]
    for tag in ('eyes','controls'):
        a,b=[read(prefix+'errors_'+tag)['packets'] for prefix in ('','reverse_')]
        assert len(a)==len(b)==(8 if tag=='controls' else 1)
        for f,r in zip(a,b):
            assert f['tag']==r['tag'] and r['coordinates']
            assert [x['minimum'] for x in f['cases']]==[x['minimum'] for x in r['cases']]
    assert len(read('heads')['packets'])==8
    return dict(legal=sum(hist),classes=sum(x['classes'] for x in rows),
                single_groups=len(eligible),minimum_histogram=hist[:11],
                coordinates=len(rev['coordinates']))

def reduction():
    a,b=read('windows0'),read('windows1')
    assert a['cases']==b['cases'] and a['decision']==b['decision']
    x=a['decision']
    rejected=sum(x['failure_by_size'].values())
    assert x['minimum_sets']==[[3,7,15]] and rejected==68096
    a,b=read('trim0'),read('trim1')
    for key in ('minimal','maximal','digest','counts','best'):assert a[key]==b[key]
    assert sum(a['counts'])==2 and a['best']==59
    r=read('gaps_reverse')['cases']
    p=list(zip(*read('gaps_forward')['counts']))
    assert len(r)==len(p)==61 and all(tuple(x['counts'])==y for x,y in zip(r,p))
    assert all(x['total'] for x in r[:59]) and not any(x['total'] for x in r[59:])
    assert read('nobar0')['cases']==read('nobar2')['cases']
    assert [v['total'] for v in read('nobar0')['cases']]==[0,0,40]
    for f,g in zip(read('core_controls')['packets'],read('gaps_controls')['packets']):
        assert f['tag']==g['tag'] and bool(f['winner'])==bool(g['cases']['60-0']['total'])
    local=read('free')['packets']
    assert len(local)==9 and local[-1]['tag']=='eyes'
    assert all(sum(sum(x['totals']) for x in p['cases']) for p in local[:-1])
    counts=[x['projections'] for x in local[-1]['cases']]
    assert sum(counts)==555 and not any(sum(x['totals']) for x in local[-1]['cases'])
    null=read('local_null')
    assert len(null['maximal'])==26 and len(null['first_failed'])==255
    assert all(len(plan['failures'])==255 for plan in read('conditional')['plans'])
    return dict(rejected=rejected,accepted=(1<<18)-rejected,positions=counts,
                free_rule_checks=sum(counts)*12,local_negative_controls=sum(map(bool,null['first_failed'])))

def sweep():
    opts=list(it.product(range(1,83),'RF',(4,5,6)))
    def tally(packet):
        result={}
        for tag in ('short','full','anchored'):
            settings=[opts[int(j)] for x in packet['cases'] for j in x[tag]]
            result[tag]=dict(n=len(settings),draws=len({r[0] for r in settings}),
                rules=Counter(op+str(q) for i,op,q in settings))
        return result
    packets=read('sweep_controls')['packets']+read('sweep_eyes')['packets']
    assert len(packets)==9
    for p in packets:
        assert len(p['cases'])==12
        for x in p['cases']:
            assert set(map(int,x['anchored']))<=set(x['full'])<=set(x['short'])
    assert all(opts[j][0] not in (1,82) for x in packets[-1]['cases'] for j in x['short'])
    return {p['tag']:tally(p) for p in packets}

def six():
    r=read('minimum')
    win=r['windows']
    assert win==[0,2,3,6,7,15] and r['minimum']==6
    assert r['trials'][-1]['tries']==r['independent']['tries']==5904
    assert Counter(len(x['windows']) for x in r['trials'])=={3:1,4:7,5:14,6:3}
    assert not r['trials'][-1]['passed'] and not r['independent']['passed']
    assert all(x['passed'] for x in r['trials'][:-1])
    assert len(r['comparisons'])==8
    edges={(160*p+a+j,160*q+b+j) for i,(p,a,q,b,n) in enumerate(w.TIES['trim_windows'])
           if i in win for j in range(n)}
    same={(u,v) for u,v in d.transitive(edges) if not (v-u)%2}
    assert same=={(u,v) for u,v in d.transitive(d.edges(1)) if not (v-u)%2 and u%160>=32}
    return dict(direct=len(edges),implied=len(same),control_seconds=r['control_cpu'])

def run():
    data=dict(main=core(),gap_proof=gap_certificate(),losses=sensitivity(),subsets=reduction(),wider=sweep(),six=six())
    # Six selected windows have exactly the full comparison set. Check
    # their control decisions against the separately run all-window sweep.
    for x in read('minimum')['comparisons']:
        assert bool(data['wider'][x['tag']]['full']['n'])==x['passed']
    assert [data['wider']['eyes'][k]['n'] for k in ('short','full','anchored')]==[210,0,0]
    assert data['six']['direct']==114 and data['six']['implied']==159
    assert [sum(map(bool,x['failures'])) for x in read('conditional')['plans']]==[0,2,1]
    assert [x['minimum'] for x in read('wider_controls')['packets'][:8]]==[None,3,9,None,9,8,7,8]
    flex=read('interval_eyes')['packets'][0]['cases'][0]
    assert Counter(q for j,q in flex['minima'])=={4:1,5:6,6:23,7:1}
    assert not any(flex['single'].values())
    assert {str(x['exception']):min(x['scores'].values())
            for x in read('depart_eyes')['packets'][0]['cases']}=={'22':6,'53':5,'None':2}
    names=A_CONTROLS+B_CONTROLS+EYES+['minimum']
    files={s:pin(OUT/(s+'.json')) for s in names}
    data['inputs']={s:pin(s) for s in INPUTS}
    data['receipts']=files
    data['completed_cpu']=[sum(read(s)['cpu'] for s in part) for part in (A_CONTROLS,B_CONTROLS,EYES)]
    data['completed_cpu'][1]+=data['six']['control_seconds']
    data['completed_cpu'][2]+=read('minimum')['cpu']-data['six']['control_seconds']
    print(data['main'],data['losses'],data['subsets'],data['wider']['eyes'],data['completed_cpu'])
    save('checked',data)
    sizes=[v['bytes'] for v in files.values()]+[(OUT/'checked.json').stat().st_size]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':run()

"""Cross-check compact W710 receipts without native libraries or raw inputs."""
from collections import Counter
import json
from pathlib import Path

OUT=Path(__file__).resolve().parents[3]/'results/work/W710'
FILES=('checks primary replay short short_replay free private masks masks_verify space space_verify '
       'edit edit_full edit_verify inside inside_verify pieces pieces_verify counts counts_join '
       'free_spaces count_audit event_bounds event_test event_verify universal stress').split()

def audit():
    sizes={name:(OUT/(name+'.json')).stat().st_size for name in FILES}
    assert max(sizes.values())<2**20 and sum(sizes.values())<5*2**20
    D={n:json.loads((OUT/(n+'.json')).read_bytes()) for n in FILES}
    checks=D['checks']
    assert checks['tiny']['tested']==3379232
    assert checks['total']['injected']==checks['total']['stride_conflicts']==48
    assert D['stress']['controls']['count_controls']==D['stress']['controls']['packets']==16
    p=D['primary']
    assert p['scores']==[0]*200 and not any(p['caps']) and p['p_upper']==1
    assert len(p['eye'])==8
    totals=Counter()
    for tag,r in p['eye'].items():
        lang,name,f=tag.split('-')
        count=p['inputs']['books'][lang]['offsets']
        totals['raw_pairs']+=count**2
        totals['local_tests']+=count*2
        assert r['examined']==r['possible']==0 and not r['cap']
        null=p['nulls'][tag]
        assert null['hist_sha256']==D['replay']['per_cell'][tag]['sha256']
        assert null['examined']==0 and null['tiers']==[0,0,0]
        assert len(null['local_kept'])==199
        for a,b in null['local_kept']:
            assert not (a*b)
            totals['null_single']+=a+b
        for s in r['local']:
            totals['matching_first']+=sum(s['matching'])
            totals['domain_first']+=sum(s['domain'])
            assert sum(s['matching'])+sum(s['domain'])==count
            assert s['longest']==max(i for i,v in enumerate(zip(s['domain'],s['matching'])) if sum(v))
        sh=D['short']['eye'][tag]
        a,b=D['short_replay']['eye'][tag]['rows']
        assert sh['depth']==b['k']==a['k']-1 and sh['count']==b['count'] and not a['count']
        assert sum(x[-1] for x in sh['steps'])<=2000000
        assert sum(row['tried'] for row in (a,b))<=2000000
        x=D['space']['eye'][tag]
        for q,z in zip(x['local'], D['space_verify']['eye'][tag]):
            for k in ('hits','sha','total'): assert q[k]==z[k]
            assert q['none']==0
            totals['space_placements']+=q['total']
            totals['space_survivors']+=q['hits']
        assert x['joint']['tiers']==[0] and not x['joint']['cap']
        assert sum(x['joint']['examined'])==x['local'][0]['hits']*x['local'][1]['hits']<=2000000
        totals['space_pairs']+=sum(x['joint']['examined'])
        x=D['inside']['eye'][tag]
        y=D['inside_verify']['eye'][tag]
        assert x['max_joint']==y['depth'] and y['counts']==[x['pairs'],0] and y['trials']<=2000000
        for side in ('E1','E4'):
            key=tag+'-'+side
            data=D['masks']['eye'][name+'-'+f+'-'+side]
            for t,row in enumerate(data):
                m=row[lang]
                assert row['k']==32+16*t
                assert sum(m['hist'].values())==count
                assert m['minimum']==min(map(int,m['hist'])) and m['winners']==m['hist'][str(m['minimum'])]
            ed=D['edit']['eye'][key]
            totals['boundaries']+=ed['boundaries']
            totals['other_halves']+=sum(ed['opposite'])
            for h in ed['cheap']: assert sum(h.values())==ed['boundaries']
            full=D['edit_full']['eye'].get(key,[])
            ref=D['edit_verify']['eye'][key]['full']
            assert len(full)==len(ref)==sum(ed['admitted'].values())
            for l,v in zip(full,ref):
                assert min(map(int,l['losses']))>5 and v['kept']==0
                assert sum(l['losses'].values())==l['left']*l['right']
                totals['gap_pairs']+=l['left']*l['right']
                totals['match_pairs']+=v['sizes'][0]*v['sizes'][1]
            chunks=D['pieces']['eye'][key]
            assert len(chunks['cases'])==85
            seen=0
            for block,val in zip(D['pieces']['blocks'],chunks['cases']):
                if val is None:
                    assert max(block[1],block[3])>chunks['bound']
                else:
                    seen+=1
                    assert val[2]==0
                    totals['spliced_cartesian']+=max(0,val[0]*val[1])
            totals['spliced_checked']+=seen
            assert seen==D['pieces_verify']['eye'][key]['checked']
        x=D['counts_join']['eye'][tag]
        assert x['nonempty']==x['matched']==0
        assert sum(x['unsupported_letters'].values())==x['raw']<=2000000
        totals['anagram_pairs']+=x['raw']
        y=D['free_spaces']['eye'][tag]['joint']
        h=D['count_audit']['eye'][tag]
        assert y['nonempty']==h['nonempty']==sum(h['first_hall_failure_by_size'].values())<=2000000
        assert y['kept']==h['matched']==0 and not y['cap']
        totals['free_pair_product']+=y['raw']
        totals['free_pair_trials']+=y['nonempty']
        for k in ('book','free'):
            x=D['event_test']['eye'][tag+'-'+k]
            ref=D['event_verify']['eye'][tag+'-'+k]
            assert x['nonempty']==ref['pairs']==sum(ref['first_failure'].values())<=2000000
            assert not x['cap'] and x['passing']==0
            totals['event_'+k]+=x['nonempty']
    assert totals['local_tests']==totals['domain_first']+totals['matching_first']
    assert totals['local_tests']*200==D['replay']['checked']
    assert 3*totals['local_tests']==D['masks_verify']['decisions']
    for name in ('short','inside'):
        r=D[name]
        assert len(r['scores'])==200
        assert (1+sum(x>=r['scores'][0] for x in r['scores'][1:]))/200==r['upper']==1
        print(name,r['scores'][0],Counter(r['scores'][1:]))
    assert not any(D['short']['caps'])
    for k,r in D['free']['eye'].items():
        row=D['private']['eye'][k]['counts']
        assert r['rows'][0][1]==row['first32']==row['impossible_tape']
        assert r['rows'][-1][1]==0
        totals['first32']+=row['first32']
        totals['first48']+=row.get('first48',0)
    assert sum(r['reset'] for r in D['universal']['eye'].values())==4
    assert not any(r['interior'] for r in D['universal']['eye'].values())
    print(dict(totals))
    print(len(sizes),'receipts, bytes',sum(sizes.values()),'largest',max(sizes.values()))
    print('Recorded process wall seconds',round(sum(d['seconds'] for d in D.values()),3))

if __name__=='__main__':
    audit()

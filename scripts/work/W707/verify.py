"""Fast internal consistency check of W707's compact receipts. No corpus access."""
import json
from pathlib import Path

OUT=Path(__file__).resolve().parents[3]/'results/work/W707'
P=2147483647
G=16807


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def last_nonempty(row):
    return max(i for i,v in enumerate(row) if v)


def main():
    stops=read('inputs')['stops']
    assert len(stops)==36==len({v['before_c25'] for v in stops.values()})
    assert all(v[d]['first_conflict']==38 for v in stops.values() for d in ('R','mod'))
    primary=read('census')
    gap=read('difference')
    mask=read('masks')['streams']
    history=read('history')['counts']
    opening=read('openings')
    conditioned=read('conditioned')
    trade=read('trade_trade')['results']
    assert trade==read('trade_sparse')['results']
    assert len(primary)==9
    for name,row in primary.items():
        code,fb=name.split('/')
        assert row['independent_counts_equal']
        assert row['first_faults']==[0 if fb=='mul' else 2]*25
        assert row['legal']==P-1-sum(row['first_faults'])
        rel=gap['transition'][name]
        assert not rel['merged']
        if fb=='addG':
            assert rel['shift']==G*gap['transition'][code+'/add']['shift']%P
        for d in ('R','mod'):
            bands=gap['counts'][(code if fb=='mul' else 'additive')+'/'+d]
            assert bands.index(0)==5
            v=mask[name][d]
            freq=v['masks']
            assert all(len(k)==15 and set(k)<={'0','1'} for k in freq)
            assert all(n>0 and (fb!='mul' or n%2==0) for n in freq.values())
            assert sum(freq.values())==row['legal']
            prefix=[sum(n for k,n in freq.items() if k[3:3+j]=='1'*j) for j in range(1,13)]
            suffix=[sum(n for k,n in freq.items() if k[3+j:]=='1'*(12-j)) for j in range(13)]
            assert prefix==v['prefix']==row[d]['through_endpoint']==row[d]['through_end']
            assert prefix[5]==0 and prefix[0]==row[d]['before_first_update']
            assert suffix==history[name][d] and suffix.index(next(x for x in suffix if x))>=7
            for key,lo in [('main',3),('joint',0)]:
                hist=[0]*(16-lo)
                for k,n in freq.items(): hist[k[lo:].count('1')]+=n
                assert hist==v[key]
                if fb=='mul': assert last_nonempty(hist)==6
                else: assert last_nonempty(hist)<=2
            assert v['longest']==max(len(run) for k in freq for run in k[3:].split('0'))<=5
            if fb=='mul':
                for frame,fs in enumerate(('c1','c3')):
                    result=trade[code][d]
                    joint=result['joint'][frame]
                    assert sum(map(sum,joint))==P-1
                    assert sum(joint[3])==opening['short'][name][d]
                    assert max(map(last_nonempty,joint))<=8
                    assert joint[3]==conditioned['mul'][code][d]['short_'+fs]
                    assert result['four_or_more'][frame]==conditioned['mul'][code][d]['long_'+fs]
                    assert last_nonempty(result['four_or_more'][frame])==5
            else:
                assert opening['short'][name][d]['count']==0
                assert len(conditioned['additive_possible'][name][d])<=1
    radius=read('radius')
    assert all(min(v[0],v[2])>4*radius['bins']['maximum'] for v in radius['minimum'].values())
    ranks=read('ranks')['summary']
    assert not ranks['unresolved'] and sum(ranks['verified'].values())==1332
    stride=read('stride')
    assert all(not any(x['bounds']) for x in stride['counts_by_max_stride_1_to_8'].values())
    for k,item in stride['mergers'].items():
        assert not any(item['additive'].values())
        assert item['ratio']==gap['transition'][k+'/mul']['ratio']!=1
    phase=read('phase')['streams']
    for k,v in phase.items():
        if k.endswith('mul'):
            assert gap['transition'][k]['ratio'] in {pow(G,i*v['min_difference'],P) for i in (-1,1)}
        else: assert v['placements']==v['admitted']==26 and v['named_hits']==0
    switches=read('switches')
    assert all(not x['merged'] for w in switches['mergers'].values() for x in w.values())
    assert all(v==[0,0] for v in switches['suffix_signed_R_mod'].values())
    triggers=read('triggers')['settings']
    join=read('join')
    assert len(triggers)==24
    assert sum(x['hits'] for x in triggers.values())==1988
    assert min(i for x in triggers.values() for i,n in enumerate(x['by_weight']) if n)==10
    for k,v in triggers.items():
        w=join['E1_W1']['counts'][k]
        assert v['by_weight']==w['weight']
        assert w['R'][0]==w['mod'][0]==sum(w['weight'])==v['hits']
    for name in ('E1_W1','shuffle1','shuffle2'):
        q=join[name]['counts']
        assert len(q)==24 and all(x[d][0] and x[d][2:]==[0,0] for x in q.values() for d in ('R','mod'))
    print('All receipt cross-checks passed')


if __name__=='__main__': main()

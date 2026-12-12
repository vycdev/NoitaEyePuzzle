"""Read-only certificate replay. No LP, MILP or unknown-key solver is invoked."""
from itertools import combinations
from collections import Counter
import math
from replay import evaluate,packet,t,OUT,perf_counter,np
from nodes import NODES,audit
from minimal import prove
from transfer import TRIE
from prices import audit as audit_edge


def load(name):
    return t.load(OUT/(name+'.json'))


def canonical(src,rows):
    # Check that every declared copy really is identical, independently
    # of the projection comparison, before using any node certificate.
    pos={ (j%25,TRIE[j%25][j//25]):j for j in NODES }
    ix=[pos[i%25,TRIE[i%25][i//25]] for i in range(225)]
    assert np.array_equal(rows,rows[:,ix])
    assert np.array_equal(src,src[ix])
    left=np.unique(src[NODES],return_inverse=True)[1]
    return np.array([27*left+np.unique(r[NODES],return_inverse=True)[1] for r in rows])


def failures(src,rows,cells):
    a,b=np.array(list(combinations(cells,2))).T
    return ((src[a]==src[b])!=(rows[:,a]==rows[:,b])).any(axis=1)


def cohort(which):
    d=load(which)
    curve=load('curve_'+which)
    binary=load('answers')
    full=load('minimal')['results']
    single=load('single_'+which)
    four=load('four')['records']
    # Regrade price survivors without packed masks or first-occurrence maps.
    exact=load('exact_'+which)
    assert exact['records'][0]['direct']==exact['records'][1]['direct']
    survivors=exact['records'][0]['direct']
    assert all(r['hits']*10<9*d['D'] for r in survivors)
    parts=[]
    projected=[]
    assert d['kills']==sum(r['kills'] for r in d['records'])
    assert d['D']==sum(r['D'] for r in d['records'])
    assert d['selected']==curve['order'][:12]
    assert len(single['records'])==12
    for i,r in enumerate(d['records']):
        p,key=packet(r['index'])
        st,src,rows,keep,ids=evaluate(p,key,True,True)
        assert Counter(r['stages'])==st
        assert np.array_equal(keep,~failures(src,rows,NODES))
        assert not failures(src,rows[keep],d['selected']).any()
        rows=rows[~keep]
        parts.append(canonical(src,rows))
        for z in survivors:
            cells=[NODES[j] for j in z['indices']]
            assert int(failures(src,rows,cells).sum())==z['values'][i]
            assert sum(z['values'])==z['hits']
        for z in load('fourteen_'+which)['records']:
            if z['status']=='sat':
                cells=[NODES[j] for j in z['nodes']]
                assert int(failures(src,rows,cells).sum())==z['values'][i]

        a,b=np.array(binary['pairs']).T
        mismatch=(src[a]==src[b])!=(rows[:,a]==rows[:,b])
        assert int(mismatch.any(axis=1).sum())==r['kills']
        projected.extend(frozenset(np.flatnonzero(row).tolist()) for row in mismatch if row.any())
        for name in (which,'both'):
            assert failures(src,rows,full[name]['cells']).all()
        # Check both order thresholds, including the preceding sizes.
        for k in {v-offset for tag,v in curve['summary'].items()
                  if tag in ('ninety','joint','exact') for offset in (0,1)}:
            assert failures(src,rows,curve['order'][:k]).sum()==curve['records'][i]['fixed'][k]
        record=single['records'][i]
        trace=record['trace']
        assert trace[-1]['status']=='sat' and all(e['status']=='unsat' for e in trace[:-1])
        assert [x['n'] for x in trace]==list(range(2,trace[-1]['n']+1))
        assert failures(src,rows,trace[-1]['cells']).sum()==trace[-1]['hits']>=record['target']
        for k,val in enumerate(four[r['rune']],2):
            assert (val>=record['target'])==(k>=trace[-1]['n'])
        for arm in ['all','equal']:
            q=binary['records'][i+(12 if which=='test' else 0)][arm]
            assert q['status']=='exact'
            a,b=np.array(q['pairs']).T
            assert arm!='equal' or (src[a]==src[b]).all()
            assert ((src[a]==src[b])!=(rows[:,a]==rows[:,b])).any(axis=1).sum()==q['score']
        for label in ('joint','witness'):
            f=OUT/(label+'_'+which+'.json')
            if f.exists():
                obj=t.load(f)
                cases=obj.get('records') or [z for s in obj['trace']
                                             for z in [s['best'],s['success']] if z]
                for z in cases:
                    assert failures(src,rows,z['cells']).sum()==z['values'][i]
    pairs,w=np.unique(np.concatenate(parts),axis=0,return_counts=True)
    stats=load('nodes_'+which)
    assert stats['nodes']==NODES and w.sum()==stats['D']==d['D']
    assert audit(which,pairs,w)==stats['verified']<.90*d['D']
    f=OUT/('prices_'+which+'.json')
    if f.exists():
        for rec in t.load(f)['records']:
            if 'verified' in rec:
                k=rec['k']
                assert audit_edge(OUT/f'edge_{which}_{k}.txt',pairs,w,k)==rec['verified']<.90*d['D']
    print(which,d['kills'],d['D'],stats['verified'],flush=True)
    return pairs,set(projected)


def lower(which,pairs,projected):
    record=load('minimal')['results'][which]
    clauses=[]
    # Every candidate has at least one mismatched edge. Each stored cover
    # must touch every such edge for the representative named by the proof.
    a,b=np.triu_indices(116,1)
    for indices,i in record['clauses']:
        x,y=divmod(pairs[i],27)
        bad=(x[a]==x[b])!=(y[a]==y[b])
        assert all(j in indices or k in indices for j,k in zip(a[bad],b[bad]))
        clauses.append(set(indices))
    assert record['cells']==[NODES[j] for j in record['order']]
    assert prove(clauses,len(record['order']))[0]
    ans=load('answers')['fixed'][which]
    assert all(set(ans['chosen'])&c for c in projected)
    clauses=[frozenset(c) for c in ans['constraints']]
    assert set(clauses)<=projected and prove(clauses,len(ans['chosen']))[0]
    print(which,'minimum cells',len(record['order']),'minimum answers',len(ans['chosen']))


if __name__=='__main__':
    start=perf_counter()
    d=load('test')
    assert load('train')['selected']==d['selected']
    assert t.digest(OUT/'train.json')==d['train_digest']
    assert (1+sum(v>=d['kills'] for v in d['nulls']))/1000==d['p']
    assert load('rekey_test')['freeze']==t.digest(OUT/'rekey_train.json')
    a,x=cohort('train')
    b,y=cohort('test')
    lower('train',a,x)
    lower('test',b,y)
    lower('both',np.concatenate((a,b)),x|y)
    print('full enumeration per packet through four:',sum(math.comb(116,k) for k in range(2,5)))
    print('verified',perf_counter()-start)

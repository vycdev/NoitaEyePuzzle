"""Separate serialized-data consumer. Does not import either numerical engine."""
import os
for _var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_var]='1'
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations
import argparse
import json
from math import comb
from pathlib import Path
import time
from writer635 import write_result

ROOT=Path(__file__).resolve().parent
GEN=ROOT/'generated'


def dump(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')


def rational_count(hist, length, weights):
    numerator=0
    for ones,hits in enumerate(hist):
        numerator += hits*weights[1]**ones*weights[0]**(length-ones)
    return Fraction(numerator,sum(weights)**length)


def matrix_predictions(key,fork,delay,weights):
    """Build actual rational M and w, using literal queue windows."""
    n=key['n']
    maps=[]
    for edge_list in key['edges']:
        switch={}
        for x,y in edge_list:
            switch[x]=y
            switch[y]=x
        maps.append([(switch.get(i,i)+1)%n for i in range(n)])
    inverse={image:i for i,image in enumerate(maps[fork[0]])}
    vector=[Fraction(inverse[maps[fork[1]][i]]==i) for i in range(n)]
    matrix=[[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for c in (0,1):
            matrix[i][maps[c][i]] += Fraction(weights[c],sum(weights))
    reader=[Fraction(0) for _ in range(n)]
    for word in product((0,1),repeat=delay+1):
        current=word[0]
        queue=word[1:]
        site=2*((current+sum(c+1 for c in queue))%(n//2))
        mass=Fraction(1)
        for c in word:
            mass *= Fraction(weights[c],sum(weights))
        reader[site] += mass
    predictions=[Fraction(0)]*delay
    for _ in range(3):
        predictions.append(sum((p*v for p,v in zip(reader,vector)),Fraction(0)))
        vector=[sum((matrix[i][j]*vector[j] for j in range(n)),Fraction(0)) for i in range(n)]
    return predictions


def physical_trace(key,sequence,delay,fault=None):
    """Third physical implementation: distribute cards into fresh site slots."""
    n=key['n']
    deck=list(range(n))
    queue=[None]*delay
    trace=[]
    for letter in sequence:
        shift=0 if fault=='omit_queue' else sum(q+1 for q in queue if q is not None)
        reader=2*((letter+shift)%(n//2))
        out=deck[reader]
        trace.append(dict(deck=deck[:],queue=[-1 if q is None else q for q in queue],
                          output=out,reader=reader))
        if delay:
            old=queue.pop(0)
            queue.append(letter)
        else:
            old=letter
        # Invert S first: each old site moves to site-1. Then exchange
        # destinations for the committed edge pairs. No pull-map helper.
        if fault=='opposite_composition':
            working=deck[:]
            if old is not None:
                for a,b in key['edges'][old]:
                    working[a],working[b]=working[b],working[a]
            deck=working[1:]+working[:1]
        else:
            working=deck[1:]+deck[:1]
            if old is not None:
                for a,b in key['edges'][old]:
                    working[a],working[b]=working[b],working[a]
            deck=working
    return trace


def replay_counts(key,fork,delay):
    rows=[]
    visits=0
    # Enumerate literal words separately at each lag, avoiding the runner's
    # recursive prefix traversal and mutable accumulation organization.
    for lag in range(1,delay+4):
        hist=[0]*(delay+lag+1)
        for word in product((0,1),repeat=delay+lag):
            pre,suffix=word[:delay],word[delay:]
            a=physical_trace(key,pre+(fork[0],)+suffix,delay)
            b=physical_trace(key,pre+(fork[1],)+suffix,delay)
            hist[sum(word)] += a[-1]['output']==b[-1]['output']
            assert all(x['output']!=y['output'] for trace in (a,b) for x,y in zip(trace,trace[1:]))
            visits+=1
        rows.append(hist)
    return rows,visits


def matching_rebuild():
    rows=[]
    for m in (3,4,5):
        for j in range(m//2+1):
            involutions=[p for p in permutations(range(m))
                         if all(p[p[i]]==i for i in range(m)) and
                         sum(p[i]!=i for i in range(m))==2*j]
            hist=Counter()
            for a,b in product(involutions,repeat=2):
                # Involutions are their own inverses.
                hist[sum(a[b[i]]!=i for i in range(m))]+=1
            mean=Fraction(sum(k*v for k,v in hist.items()),len(involutions)**2)
            rows.append(dict(m=m,j=j,matchings=len(involutions),ordered_pairs=len(involutions)**2,
                support_histogram={str(k):v for k,v in sorted(hist.items())},
                mean=str(mean),formula=str(4*j-Fraction(4*j*j,m-1))))
    assert rows==json.loads((ROOT/'MATCHINGS.json').read_text())
    return rows


def replay_controls():
    boundary_rows=json.loads((ROOT/'BOUNDARIES.json').read_text())
    for row in boundary_rows:
        a=physical_trace(row['key'],row['prehistory']+[row['fork'][0]]+row['suffix'],row['d'])[-1]
        b=physical_trace(row['key'],row['prehistory']+[row['fork'][1]]+row['suffix'],row['d'])[-1]
        assert a['deck']==row['deck_a'] and b['deck']==row['deck_b']
        assert a['queue']==row['queue_a'] and b['queue']==row['queue_b']
        assert a['output']==row['output_a'] and b['output']==row['output_b']
    controls=json.loads((ROOT/'CONTROLS.json').read_text())
    for row in controls['mutations']:
        mutation=row['mutation']
        if mutation in ('omit_queue','opposite_composition'):
            w=row['witness']['witness']
            good=[]
            bad=[]
            for fork_letter in w['fork']:
                word=w['prehistory']+[fork_letter]+w['suffix']
                good.append(physical_trace(w['key'],word,w['d'])[-1]['output'])
                bad.append(physical_trace(w['key'],word,w['d'],mutation)[-1]['output'])
            assert good==w['direct_outputs'] and bad==w['inverse_outputs'] and good!=bad
        elif mutation=='flush_shift':
            w=row['witness']
            expected=matrix_predictions(w['key'],w['fork'],w['d'],w['pi'])
            assert str(expected[w['lag']-1])==w['direct']
            assert str(expected[w['lag']])==w['formula']
            assert w['direct']!=w['formula']
        elif mutation=='wrong_matching_weighting':
            vectors=[(0,2,1),(1,0,2),(2,1,0)]
            normal=Counter()
            bad=Counter()
            for a,b in product(vectors,repeat=2):
                moved=sum(a[b[i]]!=i for i in range(3))
                normal[moved]+=1
                bad[moved]+=(2 if a[0]==1 else 1)*(2 if b[0]==1 else 1)
            assert {str(k):str(Fraction(v,sum(normal.values()))) for k,v in normal.items()}==row['expected']
            assert {str(k):str(Fraction(v,sum(bad.values()))) for k,v in bad.items()}==row['faulty']
            assert normal!=bad
    return len(boundary_rows),len(controls['mutations'])


def consume(name,out):
    started=time.monotonic()
    out=Path(out)
    assert not out.exists(), 'consumer requires empty owned destination'
    out.mkdir(parents=True)
    keylist=[json.loads(line) for line in (GEN/(name+'_keys.jsonl')).open()]
    keymap={key['id']:key for key in keylist}
    by_n=Counter(key['n'] for key in keylist)
    selected=set()
    for n in sorted(by_n):
        ids=[key['id'] for key in keylist if key['n']==n]
        selected.update(ids[i] for i in sorted({0,1,len(ids)//3,len(ids)//2,len(ids)-2,len(ids)-1}))
    summary=defaultdict(Fraction)
    errors=[]
    counter=Counter()
    witness_replays=0
    seen=set()
    for line in (GEN/(name+'_paths.jsonl')).open():
        row=json.loads(line)
        key=keymap[row['key_id']]
        d=row['d']
        fork=row['fork']
        identity=(row['key_id'],tuple(fork),d)
        assert identity not in seen
        seen.add(identity)
        counter['records']+=1
        counter['suffix_prefix_visits']+=row['visits']
        counter['maximal_suffix_paths']+=2**(2*d+3)
        counter['prehistory_fork_roots']+=2**d
        counter['rational_cells']+=2*(d+3)
        counter['integer_lag_rows']+=d+3
        counter['doubles']+=row['doubles']
        counter['state_errors']+=row['state_errors']
        row_errors=[]
        if row['first_engine_error']:
            row_errors.append(dict(kind='physical_engine',witness=row['first_engine_error']))
        # Preserve the runner's error ordering, rebuilding values from counts.
        predictions={pi:matrix_predictions(key,fork,d,pi) for pi in ((1,1),(1,2))}
        for lag,(direct,inverse) in enumerate(zip(row['direct'],row['inverse']),1):
            assert len(direct)==d+lag+1
            assert all(0<=hits<=comb(d+lag,k) for k,hits in enumerate(direct))
            if direct!=inverse:
                row_errors.append(dict(kind='integer_counts',key=key,fork=fork,d=d,
                                       lag=lag,direct=direct,inverse=inverse))
            for pi in ((1,1),(1,2)):
                actual=rational_count(direct,d+lag,pi)
                expected=predictions[pi][lag-1]
                label=f"N{key['n']}/d{d}/pi{pi[0]}-{pi[1]}/lag{lag}"
                summary[label]+=actual
                if actual!=expected:
                    row_errors.append(dict(kind='formula',key=key,fork=fork,d=d,lag=lag,
                        pi=list(pi),direct=str(actual),formula=str(expected)))
        if row['doubles'] or row['state_errors']:
            row_errors.append(dict(kind='physical_control',key=key,fork=fork,d=d,
                doubles=row['doubles'],state_errors=row['state_errors']))
        errors+=row_errors
        if key['id'] in selected or row_errors:
            counts,visits=replay_counts(key,fork,d)
            assert counts==row['direct'] and visits==row['visits']
            counter['physically_replayed_records']+=1
            counter['physically_replayed_visits']+=visits
            witness_replays+=bool(row_errors)
    for key in keylist:
        for fork in ((0,1),(1,0)):
            for d in (0,2,3):
                assert (key['id'],fork,d) in seen
    counter['keys']=len(keylist)
    expected=json.loads((ROOT/(name.upper()+'.json')).read_text())
    rational_summary={k:str(v/(2*by_n[int(k.split('/')[0][1:])])) for k,v in summary.items()}
    assert rational_summary==expected['mean_occupancy']
    actual_errors=json.loads((GEN/(name+'_discrepancies.json')).read_text())
    assert errors==actual_errors
    for k,v in expected['totals'].items():
        if k!='budget_stop':
            assert counter[k]==v,(k,counter[k],v)
    matching=matching_rebuild()
    boundary_count,mutation_count=replay_controls()
    # Rehearse both actual serialization formats after reconstruction.
    evidence=dict(controls_pass=True,covered_cells=counter['rational_cells'],
        expected_cells=len(keylist)*56,discrepancies=len(errors),independent_replay=True,
        budget_stop=False)
    write_result(out,evidence)
    dump(out/'OCCUPANCY.json',rational_summary)
    dump(out/'MATCHINGS.json',matching)
    dump(out/'DISCREPANCIES.json',errors)
    receipt=dict(pass_all=True,name=name,elapsed_seconds=time.monotonic()-started,
        counts=dict(counter),stratified_keys=sorted(selected),
        boundary_witnesses_replayed=boundary_count,mutations_replayed=mutation_count,
        scientific_witness_records_replayed=witness_replays,discrepancies=len(errors),
        reconstructed_rational_summary_rows=len(summary),empty_destination=True)
    dump(out/'CONSUMER.json',receipt)
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('name',choices=('pilot','full'))
    parser.add_argument('output')
    args=parser.parse_args()
    consume(args.name,args.output)

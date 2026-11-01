from common801 import *
from copy import deepcopy
from itertools import product
from observer801 import observe,metrics
from model801 import construct,engine,incidence,orders,unknown_bounds
from validate801 import compare,validate_row,reduce_graph

def fixtures():
    cases=[]
    def add(name,bases,book='',plan=(),L=3,s=0):
        cases.append((name,construct(bases,[book],list(plan)),L,s))
    add('Lminus1',['xabz','yyabq'])
    add('L',['xabcz','yyabcq'])
    add('Tminus1',['xabcz','yyabcq'],s=1)
    add('T',['xabcdz','yyabcdq'],s=1)
    add('zero',['xabc','yabc'])
    add('context',['xcabcdz','yycabcdq'],'ab',[(0,2,0,0,2,'A'),(1,3,0,0,2,'A')],s=1)
    # Four donor positions connected through common normalized coordinates.
    add('shared',['zabcxabc','zzabcxxx','zzzabcxx'],'abc',
        [(0,1,0,0,3,'A'),(1,2,0,0,3,'A'),(0,5,0,0,3,'B'),(2,3,0,0,3,'B')])
    add('disjoint',['xabcxdef','yyabcydef'],'abcdef',
        [(0,1,0,0,3,'A'),(1,2,0,0,3,'A'),(0,5,0,3,3,'B'),(1,6,0,3,3,'B')])
    add('clip',['xxabc','yyyabcdz'],'abcd',[(0,2,0,0,4,'A'),(1,3,0,0,4,'A')])
    add('clip_context',['xcabc','yycabcdz'],'abcd',[(0,2,0,0,4,'A'),(1,3,0,0,4,'A')],s=1)
    add('overwrite',['xabcdeq','yyabcdez'],'abcde',
        [(0,1,0,0,5,'A'),(1,2,0,0,5,'A'),(0,3,0,2,1,'B')],s=1)
    add('periodic',['ababab','cababab'],'ababab',[(0,0,0,0,6,'A'),(1,1,0,0,6,'A')])
    add('residual',['xabcq','yyabcq'])
    add('mixed',['xabcdeq','yyabcdez','zzzabcde'],'abcde',
        [(0,1,0,0,3,'A'),(1,2,0,0,3,'A'),(1,5,0,3,2,'B'),(2,6,0,3,2,'B')])
    unknown=deepcopy(cases[5][1]);unknown['provenance'][0][2]=None
    cases.append(('unknown',unknown,3,1))
    return cases

def run_controls(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=[];truths={};summaries=[];varied=False
    for name,case,L,s in fixtures():
        observed=observe(case['bodies'],L,s);result=engine(case,L,s)
        truth=compare(case,L,s,observed,result);truths[name]=truth
        assert incidence(case,result['forced'],result['edges']-result['forced'])==truth['literal']['parts']
        state=passing()
        if result['categories']['U']:state['complete']=False
        label=finalizer(read_roundtrip(state))
        row=dict(id=name,label=label,**{k:observed[k] for k in ('R','J','M','largest')})
        rows.append(row)
        if name!='unknown':
            increments=orders(result)
            varied |= any(len(v)>1 for v in increments.values())
        else:
            lower,upper=unknown_bounds(case,L,s)
            assert lower<=result['edges']<=upper
        summaries.append(dict(id=name,L=L,s=s,metrics=row,
          category_edges={k:len(v) for k,v in result['categories'].items()},
          promotions=result['promotions'],forced_largest=result['forced_metrics']['largest']))
    assert truths['Lminus1']['literal']['R']==0
    assert truths['L']['literal']['R']>0
    assert truths['Tminus1']['literal']['R']==0
    assert truths['T']['literal']['R']>0
    assert truths['zero']['literal']['R']==0
    assert truths['context']['categories']['C']
    assert truths['shared']['literal']['largest']>2
    assert truths['shared']['forced_metrics']['largest']==2
    assert varied,'category-order sensitivity absent'
    save(out/'packets.json',summaries)
    wire=json.loads(canonical(rows));table=render(wire);(out/'TABLE.md').write_text(table)
    parsed=parse(table)
    for row in parsed:validate_row(row,truths[row['id']],row['label'])
    assert parsed==wire
    mutants=[]
    def reject(name,action):
        try:action()
        except (AssertionError,ValueError,KeyError):
            state=passing();state['controls']=False
            # Other failures must not conceal the failed control.
            state['complete']=False;state['budget']=False
            assert finalizer(read_roundtrip(state))=='FAILED_CONTROL'
            mutants.append(dict(name=name,rejected=True,first_match='FAILED_CONTROL'))
        else:raise AssertionError('surviving mutant '+name)
    for col in ('R','J','M','largest'):
        def numeric(col=col):
            bad=deepcopy(wire);bad[0][col]+=1
            parsed=parse(render(bad))
            for row in parsed:validate_row(row,truths[row['id']],row['label'])
        reject('rendered_'+col,numeric)
    def wrong(name,truth,**change):
        row=dict(id=name,label='THEOREM_COMPLETE',**{k:truth['literal'][k] for k in ('R','J','M','largest')})
        row.update(change);validate_row(parse(render([row]))[0],truth,'THEOREM_COMPLETE')
    reject('degree_as_literal_cap',lambda:wrong('shared',truths['shared'],largest=2))
    reject('omit_context',lambda:assert_same(truths['context']['edges'],truths['context']['forced']))
    def wrong_trim():
        name,case,L,s=fixtures()[3];t=truths[name]
        bad={((i,p+u),(j,q+u)) for i,j,p,q,n in t['runs'] for u in range(n-s)}
        assert_same(bad,t['edges'])
    reject('trim_wrong_end',wrong_trim)
    t=truths['L'];reject('M_equals_RminusJ',lambda:wrong('L',t,M=t['literal']['R']-t['literal']['J']))
    reject('unique_category_causation',lambda:assert_same(varied,False))
    reject('zero_offset_inclusion',lambda:assert_same(truths['zero']['literal']['R'],6))
    reject('threshold_before_s',lambda:assert_same(truths['Tminus1']['literal']['R'],6))
    reject('unknown_forced_assignment',lambda:assert_same(truths['unknown']['categories']['U'],set()))
    name,case,L,s=fixtures()[10]
    bad=deepcopy(case);bad['provenance'][0][3]['donor']='A';bad['provenance'][0][3]['write']=0
    from validate801 import rebuild
    reject('stale_overwrite_provenance',lambda:rebuild(bad))
    a,b=(0,0),(1,1)
    assert metrics([(a,b)],[(0,1,1,0,2),(0,1,1,2,4)])['M']==2
    assert metrics([(a,b)],[(0,1,1,0,3),(0,1,1,2,4)])['M']==1
    assert metrics([(a,b)],[(0,1,1,0,2),(0,1,1,3,4)])['M']==2
    reject('merge_touching_intervals',lambda:assert_same(metrics([(a,b)],[(0,1,1,0,2),(0,1,1,2,4)])['M'],1))
    labelcounts={}
    keys=list(passing())
    for values in product((False,True),repeat=len(keys)):
        state=dict(zip(keys,values));label=finalizer(read_roundtrip(state))
        if not state['controls']:expected='FAILED_CONTROL'
        elif not state['control_order']:expected='CONTROL_ORDER_MISSED'
        elif not (state['inputs'] and state['complete']):expected='INPUT_LIMITED/INCOMPLETE'
        elif not (state['sensitive'] and state['budget']):expected='INSTRUMENT_WEAK/PILOT_TOO_SLOW'
        elif state['theorem']:expected='THEOREM_COMPLETE'
        else:expected='THEORY_PARTIAL'
        assert label==expected
        labelcounts[label]=labelcounts.get(label,0)+1
    receipt=dict(pass_all=True,fixtures=len(rows),mutants=mutants,
      finalizer_states=2**len(keys),label_counts=labelcounts,category_order_sensitive=varied,
      serialized_rows=len(rows),renderer_parsed=True,unknown_is_missing=True)
    save(out/'CONTROLS.json',receipt)
    return receipt

def assert_same(a,b):assert a==b
def read_roundtrip(x):return json.loads(canonical(x))

if __name__=='__main__':
    checkpoint('stage2_instrument_before')
    receipt=run_controls(G/'prepilot_controls')
    save(D/'CONTROLS.json',receipt)
    checkpoint('stage2_instrument_after')

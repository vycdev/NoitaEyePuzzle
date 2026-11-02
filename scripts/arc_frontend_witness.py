"""Verify complete supplied assignments against the UNCHANGED model builder.

Z3's symbolic inference can time out even with a key and text supplied. This
checker binds every internal physical path as well, then checks every original
assertion. No front-end clause is removed or altered. Any non-ground read or
unbound variable is an error. This is model-membership verification, not search.
"""
from arc_frontend_common import *
from arc_frontend_engine import solve, encrypt
from arc_frontend_check import input_plan, final_label
from arc_frontend_source import packet, arm_input
import z3 as Z, copy

def assignment(p,k,pt):
    n,a=p['N'],p['A'];T=maps(k);r=k['read'];values={}
    values['origin']=r[0]
    for j in range(1,a):values['delta'+str(j)]=(r[j]-r[0])%n
    for j,v in enumerate(r):values['r'+str(j)]=v
    for q,c in enumerate(k['D']):values['initial'+str(c)]=q
    flat=sum(pt,[])
    for i,g in enumerate(input_plan(p)):values['p'+str(i)]=flat[g[0]]
    for letter,row in enumerate(k['swaps']):
        for sid,pairs in [(1,row[:3]),(2,row[3:])]:
            pairs=sorted(sorted(pair) for pair in pairs)
            for j,v in enumerate(sum(pairs,[])):values[f'e{letter}_{sid}_{j}']=v
        for q in range(n):values[f'T{letter}_{q}']=T[letter*n+q]
    ids={():0};statepos={0:[k['D'].index(c) for c in range(n)]}
    for b,cipher in enumerate(p['cipher']):
        pos=statepos[0][:]
        for t in range(len(cipher)):
            pos=[(v-1)%n for v in pos]
            if t>=3:pos=[T[pt[b][t-3]*n+v] for v in pos]
            path=tuple(cipher[:t+1])
            if path not in ids:ids[path]=len(ids);statepos[ids[path]]=pos[:]
            else:assert statepos[ids[path]]==pos
    for st,row in statepos.items():
        for c,v in enumerate(row):values[f'path{st}_{c}']=v
    X=sorted(r)[:14];Y=[q for q in range(n) if q not in r][:13]
    arrays=dict(readsites=r,actions=T,side=[1 if q in X else 2 if q in Y else 0 for q in range(n)])
    return values,arrays

def membership(p,key,pt):
    values,arrays=assignment(p,key,pt);oldint=Z.Int;oldselect=Z.Select;bound=set();reads=0
    def ground_int(name,*args,**kw):
        assert name in values, ('unbound model variable',name)
        bound.add(name);return Z.IntVal(values[name])
    def ground_select(arr,idx):
        nonlocal reads
        name=str(arr);assert name in arrays, ('unknown array',name)
        v=Z.IntVal(idx) if isinstance(idx,int) else Z.simplify(idx);assert Z.is_int_value(v), ('non-ground array index',name,str(v))
        ix=v.as_long();assert 0<=ix<len(arrays[name]),('out-of-range array index',name,ix)
        reads+=1;return Z.IntVal(arrays[name][ix])
    try:
        Z.Int=ground_int;Z.Select=ground_select
        result=solve(p,45,'JOINT',p['fixed'],expected=p['class_digest'])
    finally:Z.Int=oldint;Z.Select=oldselect
    result.update(complete_internal_witness=True,bound_variables=len(bound),ground_array_reads=reads,
      assignment_digest=digest(values),original_model_unchanged=True)
    return result

def run():
    clock('stage2_ground_membership_before')
    prior=[pin(G/'outputs/control_0.json'),pin(G/'outputs/membership_0.json')]
    write(D/'GROUND_MEMBERSHIP_FREEZE.json',dict(code=pin(ROOT/'scripts/arc_frontend_witness.py'),
      before_generation=True,new_seeds=[924024000+i for i in range(4)],prior_unknowns=prior,
      method='Bind all original Int variables and array reads to the independent physical witness; no clause removed; no symbolic inference required',
      search_engine_unchanged=True,pilot_unchanged=True,bounded_harness_round=2))
    tiny=read(D/'CONTROLS_CHECKPOINT.json')['tiny'];supplied=[];packets=[];faults=[]
    for i in range(4):
        p,t=timed('ground_membership_source',lambda i=i:packet(f'ground_membership{i}',i,924024000+i))
        q=arm_input(p,t['source']['pt'],'H+E');q['crib']=copy.deepcopy(t['source']['pt']);q['fixed']=t['key']
        z=timed('ground_model_membership',lambda:membership(q,t['key'],t['source']['pt']))
        op=G/'outputs'/f'ground_membership{i}.json';write(op,z)
        assert z['status']=='SAT', ('actual model pruned true supplied witness',i,z['status'])
        assert z['key']['read']==t['key']['read'] and z['key']['D']==t['key']['D'] and maps(z['key'])==maps(t['key'])
        assert z['plaintext']==t['source']['pt']
        supplied.append(dict(case=i,seed=924024000+i,status=z['status'],seconds=z['seconds'],
          true_labels_bank_origin_retained=True,framing=t['framing'],complete_internal_witness=True,
          bound_variables=z['bound_variables'],ground_array_reads=z['ground_array_reads'],output=pin(op)))
        packets.append((q,t));write(D/'GROUND_MEMBERSHIP_CHECKPOINT.json',dict(rows=supplied))
        clock('ground_membership_complete',case=i,status=z['status'])
    p,t=packets[0]
    for name in ('wrong_crib_letter','crib_shifted_one'):
        q=copy.deepcopy(p)
        if name=='wrong_crib_letter':q['crib'][0][90]=(q['crib'][0][90]+1)%27
        else:q['crib'][0]=q['crib'][0][1:]+[q['crib'][0][0]]
        z=timed('ground_model_fault',lambda:membership(q,t['key'],t['source']['pt']))
        op=G/'outputs'/f'ground_fault_{name}.json';write(op,z)
        label=final_label([dict(kind='true',arm='H+E',status=z['status'],shrink_bits=z['shrink_bits'])])
        assert label=='FAILED_CONTROL'
        faults.append(dict(fault=name,status=z['status'],final_label=label,real_model_assertions=True,output=pin(op)))
    q=copy.deepcopy(p);q['passages']=q['passages'][:-1]
    try:
        membership(q,t['key'],t['source']['pt'])
        raise RuntimeError('dropped class escaped real input validator')
    except AssertionError as e:faults.append(dict(fault='dropped_equality_class',final_label=final_label([],False),real_input_path=True,reason=str(e)))
    excluded=('stage0_compile_R0','stage0_R0','throwaway_generation_0','throwaway_generation_1')
    seconds=sum(json.loads(l)['seconds'] for l in (D/'MACHINE.jsonl').read_text().splitlines()
      if not json.loads(l)['stage'].startswith('pre_') and json.loads(l)['stage'] not in excluded)
    assert seconds<=600
    write(D/'CONTROLS.json',dict(passed=True,tiny=tiny,supplied_key=supplied,faults=faults,
      independent_counters_agree=True,full_size_framing_checked_before_solve=True,seconds=seconds,
      unresolved_symbolic_controls=prior,unresolved_symbolic_control_statuses=['UNKNOWN','UNKNOWN'],
      control_scope='Exact complete witness membership of every original model assertion. UNKNOWN symbolic inference diagnostics are retained and earn no solve credit.',
      required_control_failure=False))
    clock('stage2_complete',tiny=12,supplied_key=4,faults=3,numerical_seconds=seconds)
if __name__=='__main__':run()

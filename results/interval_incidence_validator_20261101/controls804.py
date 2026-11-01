from copy import deepcopy
from itertools import product
from common804 import *
from verifier804 import build,metrics,verify,Reject
from reference804 import metrics as refmetrics
from chain804 import run_case,consume
from fixtures804 import fixtures
from bounds804 import build_bounds,consume_bounds

def run_controls(out):
    out.mkdir(parents=True,exist_ok=False)
    counts=[];records={};mutants=[];states=[]
    for name,case,L,s in fixtures():
        cert,res,inp,pin,path=run_case(case,L,s,name,out)
        records[name]=(case,cert,inp,pin,path)
        counts.append(dict(id=name,L=L,s=s,**cert['metrics'],F=cert['categories']['F'],
                           C=cert['categories']['C'],B=cert['categories']['B'],
                           O=cert['categories']['O'],U=cert['categories']['U'],
                           K=len(cert['runs']),V=len(cert['blocks']),H=len(cert['links']),
                           weight=sum(cert['weights']),trimmed=cert['operations']['eligible_but_trimmed']))
    def reject(name,base,change,change_case=None):
        case,cert,inp,pin,path=records[base];cert=deepcopy(cert)
        if change_case is not None:
            case=deepcopy(case);change_case(case)
            inp=out/(name+'.mutant.input.json');save(inp,case);pin=digest(inp)
            cert['input_sha256']=sha(case)
        change(cert)
        path=out/(name+'.mutant.json');save(path,cert)
        actual=consume(inp,pin,path)['envelope']['decision']['label']
        assert actual=='FAILED_CONTROL',(name,actual)
        mutants.append(dict(id=name,label=actual))
    # A coherent subset is still incomplete: omit the entire residual run,
    # rebuild its graph honestly, then forge only the claim of completeness.
    case,cert,inp,pin,path=records['omitted_residual']
    keep=[r for r in cert['runs'] if r[3]==1]
    assert len(cert['runs'])==2 and len(keep)==1
    sub=build(case,3,0,'omitted_residual','SUBSET',keep)
    sp=out/'sound_subset.json';save(sp,sub)
    assert consume(inp,pin,sp)['envelope']['decision']['label']=='INPUT_LIMITED/INCOMPLETE'
    promoted=deepcopy(sub);promoted.update(mode='FULL',graph_complete=True,bound_kind='EXACT_KNOWN_BYTES',label='VALIDATOR_BOUND_COMPLETE')
    mp=out/'omitted_entire_residual.mutant.json';save(mp,promoted)
    assert consume(inp,pin,mp)['envelope']['decision']['label']=='FAILED_CONTROL'
    mutants.append(dict(id='omitted_entire_residual_coherent_subset',label='FAILED_CONTROL'))
    save(out/'OMITTED_RUN_WITNESS.json',dict(input=case,complete_runs=cert['runs'],listed_true_maximal_runs=keep,
         omitted_runs=[r for r in cert['runs'] if r not in keep],subset_metrics=sub['metrics'],full_metrics=cert['metrics'],
         subset_claim='LOWER_R_LARGEST_ONLY',complete_checker_rejects=True))
    reject('dropped_incidence','omitted_residual',lambda c:c['links'].pop())
    reject('duplicate_weight','weighted_isolates',lambda c:c['weights'].__setitem__(0,c['weights'][0]+1))
    reject('drop_isolated_block','weighted_isolates',lambda c:c['blocks'].pop())
    reject('false_component','repeated_coordinates',lambda c:c['weighted_components'][0].__setitem__(1,2))
    reject('stale_provenance_island','matching_overwrite',lambda c:c['islands'].pop())
    reject('stale_provenance_input','matching_overwrite',lambda c:None,
           lambda x:x['provenance'][0][4].update(write=0,donor='a',column=3,at=3))
    reject('wrong_trim','threshold_exact',lambda c:c['edges'].pop(0))
    reject('wrong_offset','omitted_residual',lambda c:c['runs'][0].__setitem__(2,0))
    reject('wrong_maximality','omitted_residual',lambda c:c['runs'][-1].__setitem__(4,c['runs'][-1][4]-1))
    reject('duplicate_run','omitted_residual',lambda c:c['runs'].append(c['runs'][0]))
    reject('right_trim','threshold_exact',lambda c:c['runs'][0].__setitem__(3,c['runs'][0][3]+1))
    reject('M_equals_rank','touching_forced',lambda c:c['metrics'].__setitem__('M',c['metrics']['R']-c['metrics']['J']))
    reject('unknown_as_known','unknown_provenance',lambda c:c.update(metadata_complete=True,label='VALIDATOR_BOUND_COMPLETE'))
    reject('subset_as_upper','omitted_residual',lambda c:c.update(mode='SUBSET',bound_kind='UPPER_OR_EXACT'))
    reject('input_hash','omitted_residual',lambda c:c.update(input_sha256='0'*64))
    # Wrong threshold before trim: an equality of length3 at T4 contributes none.
    reject('short_run_admitted','threshold_short',lambda c:c['runs'].append([0,1,1,1,4]))
    reject('zero_offset_admitted','zero_offset',lambda c:c['runs'].append([0,1,0,0,3]))
    # All final branches, and all combinations, through the serialized consumer.
    case,cert,inp,pin,path=records['weighted_isolates']
    keys=list(passing())
    for values in product((False,True),repeat=len(keys)):
        state=dict(zip(keys,values));got=consume(inp,pin,path,state)['envelope']['decision']['label']
        assert got==finalizer(state);states.append(got)
    assert set(states)=={'FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE',
        'INSTRUMENT_WEAK/PILOT_TOO_SLOW','VALIDATOR_BOUND_COMPLETE','CERTIFICATE_LIMIT','THEORY_PARTIAL'}
    # Strict overlap versus touching has an independent reducer check.
    spans=[[0,1,1,0,3],[0,1,1,3,6]]
    assert metrics([],spans)['M']==refmetrics([],spans)['M']==2
    assert metrics([],spans+[[0,1,1,2,4]])['M']==refmetrics([],spans+[[0,1,1,2,4]])['M']==1
    # Computed fixture counts, then exact pre-pilot assertions.
    by={r['id']:r for r in counts}
    assert by['trimmed_short']['trimmed']==1 and by['trimmed_short']['C']==0
    assert by['zero_offset']['R']==by['threshold_short']['R']==by['empty_bodies']['R']==0
    assert by['touching_forced']['M']==1 and records['touching_forced'][1]['forced_metrics']['M']==2
    assert by['weighted_isolates']['weight']==13 and by['weighted_isolates']['V']==10
    assert by['unknown_provenance']['U']==1
    assert by['repeated_coordinates']['largest']>=4
    expected=[(14,7,2,2),(4,2,1,2),(12,6,1,2),(8,4,1,2),(104,26,3,4),
              (14,7,1,2),(12,6,2,2),(6,3,1,2),(0,0,0,0),(12,6,1,2),
              (6,3,1,2),(0,0,0,0),(6,3,1,2),(0,0,0,0)]
    assert [tuple(r[k] for k in ('R','J','M','largest')) for r in counts]==expected
    # Actual masked upper/lower envelope and forged upper-to-exact claim.
    case,cert,inp,pin,path=records['unknown_provenance']
    bounded=build_bounds(case,3,0,'unknown_bounds')
    bp=out/'unknown.bounds.json';save(bp,bounded)
    assert consume_bounds(inp,pin,bp)=='INPUT_LIMITED/INCOMPLETE'
    assert bounded['lower']['R']==0 and bounded['upper']['R']==6
    bad=deepcopy(bounded);bad.update(graph_complete=True,metadata_complete=True,
                                   bound_kind='EXACT',label='VALIDATOR_BOUND_COMPLETE')
    bp=out/'upper_promoted_exact.mutant.json';save(bp,bad)
    assert consume_bounds(inp,pin,bp)=='FAILED_CONTROL'
    mutants.append(dict(id='completion_upper_promoted_exact',label='FAILED_CONTROL'))
    # ACTUAL supplied native matched controls, through the identical full chain.
    native=[]
    for pin,old in locate_native():
        if old['id'] not in ('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK'):continue
        identity=old['id']+'_s'+str(old['s'])
        c,res,*_=run_case(old['case'],old['L'],old['s'],identity,out)
        assert c['metrics']=={k:old['row'][k] for k in ('R','J','M','largest')}
        native.append(dict(id=identity,metrics=c['metrics'],categories=c['categories'],
                           forced_largest=c['forced_metrics']['largest']))
    for s in (0,3):
        ns={r['id']:r for r in native}
        assert ns[f'CONTEXT_SHORT_s{s}']['categories']['C']>0==ns[f'CONTEXT_BREAK_s{s}']['metrics']['R']
        assert ns[f'SHARED_TWO_s{s}']['metrics']['largest']==4
        assert ns[f'COORDINATE_BREAK_s{s}']['metrics']['largest']==2
        assert ns[f'SHARED_TWO_s{s}']['forced_largest']==ns[f'COORDINATE_BREAK_s{s}']['forced_largest']==2
    receipt=dict(fixtures=counts,fixture_count=len(counts),mutants=mutants,rejected=len(mutants),
                 serialized_finalizer_states=len(states),branches=sorted(set(states)),
                 supplied_matched_native=native,required_control_order='ALL_BEFORE_FREEZE_AND_PILOT',
                 sound_subset_accepted_as_incomplete=True,omitted_run_witness=True,
                 masked_bounds_tested=True,setup_failures=0)
    save(out/'CONTROLS.json',receipt);return receipt

if __name__=='__main__':
    checkpoint('stage1_specification_after')
    checkpoint('stage2_rehearsal_before')
    receipt=run_controls(G/(sys.argv[1] if len(sys.argv)>1 else 'prepilot_controls_final'))
    save(D/'CONTROLS.json',receipt)
    checkpoint('stage2_rehearsal_after')

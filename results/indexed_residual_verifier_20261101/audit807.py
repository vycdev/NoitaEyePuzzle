"""Supplementary control audit, explicitly late; never changes frozen main grading."""
from copy import deepcopy
from common807 import *
from core807 import graph,offsets
from chain807 import consume
from reference807 import oracle,components,metrics

def audit():
    out=G/'supplemental_audit';out.mkdir()
    base=G/'controls/omitted_residual'
    inp=base.with_suffix('.input.json');case=read(inp);original=read(base.with_suffix('.certificate.json'))
    truth=oracle(case,3,0);assert len(truth['runs'])==2
    kept=truth['runs'][:1];omitted=truth['runs'][1:]
    assert kept==[[0,1,1,1,4]] and omitted==[[0,1,1,5,9]]
    # Retain all original F runs/context belonging to the retained literal run.
    fruns=truth['forced_runs'];context=[c for c in truth['context'] if c[3]<4]
    bad=deepcopy(original);bad.update(graph(case,3,0,kept,fruns,context,{}))
    # Independently check every endpoint/category/block/link of the subset graph.
    off=offsets(case['bodies']);P=off[-1]
    pairs=[(off[0]+p,off[1]+p+1) for p in range(1,4)]
    parts=components(range(P),pairs);assert parts==bad['parts']==bad['blocks']
    assert bad['categories']==dict(F=3,C=0,B=0,O=0,U=0)
    assert bad['links']==[] and bad['metrics']==metrics(parts,[[0,1,1,1,4]])
    assert bad['forced_runs']==truth['forced_runs'] and bad['forced_metrics']==truth['forced_metrics']
    assert bad['metrics']==dict(R=6,J=3,M=1,largest=2)
    assert truth['metrics']==dict(R=14,J=7,M=2,largest=2)
    path=out/'coherent_residual_omission.json';save(path,bad)
    got=consume(inp,digest(inp),path);assert got['row']['label']=='FAILED_CONTROL'
    # The retained intervals are genuinely valid maximal runs; they give only
    # lower R/largest. Exactness fails specifically by the missing residual run.
    assert all(r in truth['runs'] for r in kept)
    assert bad['metrics']['R']<=truth['metrics']['R'] and bad['metrics']['largest']<=truth['metrics']['largest']
    # A precise left-maximality counterexample stays above threshold: EFG is
    # equal but has a matching preceding D. It must not become a maximal run.
    left=deepcopy(original);left['runs'][1]=[0,1,1,6,9]
    assert case['bodies'][0][6:9]==case['bodies'][1][7:10]
    assert case['bodies'][0][5]==case['bodies'][1][6] and 9-6>=left['L']
    p=out/'eligible_nonmaximal_left.json';save(p,left)
    leftgot=consume(inp,digest(inp),p);assert leftgot['row']['label']=='FAILED_CONTROL'
    st=passing();st['control_order']=False
    # Propagate qualification through the real consumer/finalizer/render/parser.
    qualified=out/'qualified_original.json';save(qualified,original)
    q=consume(inp,digest(inp),qualified,state=st)
    assert q['row']['label']=='CONTROL_ORDER_MISSED'
    result=dict(label='CONTROL_ORDER_MISSED',identified_after='pilot and main',
        reason='Original coherent-omission mutant also removed the retained forced classification; left-extension mutant also fell below threshold',
        original_mutant_preserved=digest(G/'controls/coherent_omitted_residual.mutant.json'),
        original_left_mutant_preserved=digest(G/'controls/skip_left_extension.mutant.json'),
        corrected_omission_rejected=got['row']['label'],corrected_left_rejected=leftgot['row']['label'],
        subset_metrics=bad['metrics'],full_metrics=truth['metrics'],all_remaining_forced_semantics_retained=True,
        supplementary_checks_do_not_repair_order=True,frozen_main_or_solver_changed=False,
        final_qualification_through_actual_consumer=q['row']['label'])
    save(D/'CONTROL_ORDER_AUDIT.json',result)

if __name__=='__main__':
    setup();arm_budget();checkpoint('supplemental_control_audit_before');audit();checkpoint('supplemental_control_audit_after')

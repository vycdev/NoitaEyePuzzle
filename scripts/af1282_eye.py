"""Single frozen structural Eye run; no language model or text decoder."""
from af1282_maximum import *
def run():
    clock('stage3_before');assert read(R/'STAGE2.json')['complete'];protocol=read(R/'PROTOCOL.json')
    for item in protocol['code_pins']:assert pin(ROOT/item['path'])==item
    out=[]
    for tag in ('S3','U'):
        clock('stage3_branch_before',branch=tag);packet=read(G/f'eye_{tag}.json');runs=packet['runs'];maps=[w['arrows'] for w in runs]
        strict=solve(maps,cap=35);assert strict['status']=='UNSAT','SAT_ENUMERATION_REQUIRED'
        cert=strict['certificate'];core=cert['core'];minimality=[]
        for i in core:
            remaining=[j for j in core if j!=i];z=solve([maps[j] for j in remaining],cap=10)
            assert z['status']=='SAT','DELETION_MINIMALITY_NOT_PROVED'
            minimality.append(dict(removed_run=i,status='SAT',remaining=remaining,phi=z['phi'],parameters=z['parameters']))
        subgroup={g:solve(maps,group=g,cap=35) for g in ('translations','dihedral','index2')}
        byrun=maximum(maps,cap=protocol['maximum_budget_seconds'],solve_cap=protocol['subset_decision_seconds'])
        parents=sorted({w['parent_window'] for w in runs});groups=[[i for i,w in enumerate(runs) if w['parent_window']==p] for p in parents]
        bywindow=maximum(maps,groups,cap=protocol['maximum_budget_seconds'],solve_cap=protocol['subset_decision_seconds'])
        write(G/f'eye_{tag}_maximum_runs.json',byrun);write(G/f'eye_{tag}_maximum_windows.json',bywindow)
        record=dict(branch=tag,strict=strict,minimal_refuting_runs=[dict(run=i,parent_window=runs[i]['parent_window'],geometry={k:runs[i][k] for k in ('i','s','j','t','n')},arrows=maps[i]) for i in core],minimality=minimality,subgroups=subgroup,maximum_runs={k:byrun[k] for k in ('status','lower','upper','total','selected','seconds')},maximum_windows={k:bywindow[k] for k in ('status','lower','upper','total','selected','seconds')},window_order=parents,maximum_receipts=[pin(G/f'eye_{tag}_maximum_runs.json'),pin(G/f'eye_{tag}_maximum_windows.json')],conditional_consequence='If this selected repaired branch consists of literal copies under the shared-reset right-action model and G is transitive, G contains A83.',source_provenance='Deletion minimality is for the fixed, closure-enriched per-run maps. Their arrows depend on the entire repaired source branch; this is not a deletion-minimal source-window hypothesis.',naming_proposals=0,decode_calls=0)
        out.append(record);dump('STAGE3',dict(branches=out,complete=tag=='U',comparisons_descriptive=not read(R/'STAGE2.json')['powered'],scope='Window maximum requires all repaired runs belonging to a window. It uses the full-branch certified maps from1269, unlike raw detected synthetic windows, so repair/closure selection is an additional comparison caveat.'))
        clock('stage3_branch_checkpoint',branch=tag,strict=strict['status'],runs=[byrun['lower'],byrun['upper']],windows=[bywindow['lower'],bywindow['upper']])
    clock('stage3_complete')
if __name__=='__main__':run()

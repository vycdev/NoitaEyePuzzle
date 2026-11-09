"""Deduce full18closure bounds from sealed subset witnesses; no Eye bytes.

Adding window equations cannot reduce minimum release cost. Conversely, a
subset witness remains legal after further releases, so releasing every target
of the omitted windows extends it to all18without reading those observations.
This is equality-chart containment, never a complete TC plaintext/key fit.
"""
from tk1231_model import *
def main():
    clock('subset_bound_deduction',True);data=read(R/'DROP_ACTUAL1231.json');models={m['name']:m for m in read(R/'DROP_ACTUAL_FREEZE1231.json')['models']};rows=[]
    for pool,allowed in POOLS.items():
        rr=[r for r in data['rows'] if r['pool']==pool];infeasible=[r for r in rr if r['status']=='INFEASIBLE_POOL']
        if infeasible:
            rows.append(dict(pool=pool,status='DEDUCED_INFEASIBLE_POOL',lower='infinity',upper='infinity',source_models=[r['model'] for r in infeasible],proof='Each named model drops whole windows but keeps the same pool and run-splitting semantics. A full18solution would restrict to a subset solution; a proved infeasible subset therefore makes full18infeasible.',raw_Eye_input_bytes_read=0,new_solver_calls=0));continue
        lower=max([2]+[r['lower'] for r in rr if r.get('lower') is not None]);upper=196 if pool=='P_ALL' else None;best=None;sources=[]
        for r in rr:
            if r.get('V') is None:continue
            removed=models[r['model']]['removed'];missing={(W[j]['j'],W[j]['other_start']+t) for j in removed for t in range(W[j]['length'])};vv=set(map(tuple,r['V']))|missing
            if not vv<=set(allowed):continue
            wp=G/f'outputs/dropactual_{r["model"]}_{pool}_witness.json';witness=pin(wp);item=dict(source_model=r['model'],source_upper=r['upper'],source_release_set=r['V'],fully_released_windows=removed,added_target_cells=sorted(missing),full18_release_set=sorted(vv),full18_upper=len(vv),source_witness=witness)
            sources.append(item)
            if upper is None or len(vv)<upper:upper=len(vv);best=item
        assert upper is None or lower<=upper
        rows.append(dict(pool=pool,status='DEDUCED_OPTIMAL' if upper is not None and lower==upper else 'DEDUCED_BOUNDS',lower=lower,upper=upper,k_min=upper if upper is not None and lower==upper else None,best_extension=best,candidates=sources,proof='The max subset lower is a full18lower. A subset chart assignment remains valid after additional incoming-tie releases because every new retained run is a subrun of an old one. Releasing every target in each omitted window removes that whole window. Thus the saved assignment extends without any new Eye fit; all releases remain in the same legal pool.',raw_Eye_input_bytes_read=0,new_solver_calls=0,label=None))
    dump('ALL18_CONTAINMENT1231',dict(utc=utc(),rows=rows,inputs=pin(R/'DROP_ACTUAL1231.json'),labels_withheld=True,scope='Deduction from committed/frozen subset results only; not the unentered main all18Eye minimization or its missing null distribution. Equality charts, not full legal TC keys.'))
if __name__=='__main__':main()

def check_synthetic_extensions():
    """Test the extension calculation on already-sealed practice inputs."""
    from tk1231_fastclosure import solve,audit,observations
    from tk1231_audit import replay_assignment
    clock('containment_synthetic_control',True);rows=[];cases=[r for r in read(R/'PILOT1231.json')['rows'] if r['pool']=='P_ALL' and r['count']==1][:8]
    for i,row in enumerate(cases):
        j=i*2;ws=[w for k,w in enumerate(W) if k!=j];ct=read(ROOT/row['input']['path'])['ciphertext'];obs=observations(ct,ws);rr=solve(obs,POOLS['P_ALL'],8,known=row['planted_V'],windows=ws);assert rr.get('V') is not None
        witness=audit(obs,rr['V'],ws,need_witness=True,deadline=time.monotonic()+8);assert 'assignment' in witness
        vv=set(map(tuple,rr['V']))|{(W[j]['j'],W[j]['other_start']+t) for t in range(W[j]['length'])};checks=replay_assignment(observations(ct,W),W,vv,witness['assignment']);rows.append(dict(case=i,removed_window=j,subset_cost=rr['upper'],extended_full18_cost=len(vv),independent_equalities_checked=checks))
    dump('CONTAINMENT_CHECK1231',dict(utc=utc(),status='PASS',cases=len(rows),rows=rows,source='Already sealed Stage2synthetic inputs; no new plants, no Eye/parent bytes, no fit-label or owner-gate credit.',method='Compute arbitrary complete subset chart witnesses, add every omitted-window target release, then independently replay all remaining full18equalities using the unchanged witness.'))

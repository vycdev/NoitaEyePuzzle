"""Audit the whole-rule simulator against the actual saved-row finalizer."""
from analysis685 import *
def main():
    clock('power_independent_audit_before')
    # Exact order-statistic endpoint: one upper-tail value out of40 is exactly
    # 2.5%, so ceil(.975*40)=39 selects a low value and excludes the target.
    # The simulator's ceil(.025*C) condition instead admits that boundary.
    a='PORTAL41';A=[];K=[];N=[]
    for t in range(400):
        for id,out,corner_count,E_count in [(a,A,40,1),('K0',K,12,0),(a+'_NULL',N,1,0)]:
            E=t<E_count;r=dict(id=id,trial=t,language='en' if t%2==0 else 'fi',joint=t<200,group_corner=t<corner_count,E=E,point=E)
            r.update(dict(R=365 if E else 361,J=112 if E else 110,M=253 if E else 251));out.append(r)
    actual=arm_verdict(A,K,N);simulated_band=1>=math.ceil(.025*40) and 1<=math.floor(.975*40)
    discrepancy=actual['band_gate']!=simulated_band
    save('POWER_AUDIT.json',dict(status='FAILED_CONTROL' if discrepancy else 'PASS',actual_finalizer_band_gate=actual['band_gate'],simulator_band_gate=simulated_band,corner_count=40,E_count=1,actual_bands=actual['bands'],exact_endpoint='nearest-rank upper endpoint at ceil(.975*40)=39 is low; at least2 high values required, simulator accepts1',logic_fault_number=2,first_fault='Guarded K0 negative fixture accidentally used commuting cyclic actions; REPAIR.json',repair='NOT_APPLIED: one allowed logic repair already spent',effect='Invalid whole-rule power certification. Existing pilot MAP_KILL counts remain descriptive and independently auditable. No main or new cohort.',prior_POWER_json_preserved=pin(D/'POWER.json')))
    if discrepancy:
        rs=list(rows(G/'pilot/rows.jsonl'));elig=load(D/'ELIGIBILITY.json')['eligible'];kills=load(D/'SELECTION.json')['kills'];z=finalizer(rs,elig,'FAILED_CONTROL',kills)
        save('VERDICT.json',dict(stage='PILOT_RULE_STOP_AND_POWER_AUDIT_FAILURE',main_n=0,pilot_n=256,scopes=z,weights={},power='FAILED_CONTROL',readable_unknown_text=False,descriptive_kills=kills))
        (D/'VERDICT.md').write_text('Authoritative FAILED_CONTROL: second logic fault, in the power/finalizer boundary. No repair or new cohort. The independently audited pilot kills remain descriptive.\n\n'+markdown(z))
        save('MAIN_STATUS.json',dict(status='NOT_RUN_RULE_STOP',verdict='FAILED_CONTROL',main_n=0,blocker='Both eligible arms already hit MAP_KILL. Independent whole-rule power audit then found a second logic fault (nearest-rank 97.5% boundary mismatch), exhausting the one-repair rule. No further cohort or scientific repair permitted.',kept=[],time_is_not_blocker=True))
    clock('power_independent_audit_checkpoint')
if __name__=='__main__':main()

from runtime903 import *
from cohort903 import cohort
from forecast903 import ALLOC
def pilot():
    clock('PILOT_BEFORE');t=time.monotonic();rs={}
    for cell in ['HDR_I','HDR_K']:
        rs[cell]=cohort('pilot','U1',cell,256)
    rates={c:r['machine_seconds']/256 for c,r in rs.items()}
    forecast=sum(n*rates['HDR_K' if c=='HDR_K' else 'HDR_I'] for b,cols in ALLOC.items() for c,n in cols.items())
    # Sequential elapsed charges conservatively include I/O and waited child time.
    total=machine_seconds()+forecast+900+60
    cuts=[];original={b:cols.copy()for b,cols in ALLOC.items()}
    for b,c,new in [('U2','HDR_K',1024),('U1','HDR_I',4096),('U1','DRF_I',2048)]:
        if total<=3600:break
        old=ALLOC[b][c];ALLOC[b][c]=new;lost=(old-new)*rates['HDR_K'if c=='HDR_K'else'HDR_I'];total-=lost;cuts.append(dict(book=b,cell=c,old_n=old,new_n=new,saved_seconds=lost))
    if total>3600:raise RuntimeError('60-minute numerical budget prevents main even after mandated cuts')
    from forecast903 import probabilities
    fr=json.loads((P/'FORECAST.json').read_text())
    for cut in cuts:
        vals={}
        for label,f in fr['cells'][cut['book']+'/'+cut['cell']]['forecasts'].items():
            if 'joint_rate' not in f:continue
            m='K_N1'if cut['cell']=='HDR_K'else'I_ARC';vals[label]=dict(before=probabilities(cut['old_n'],f['MAPW_rate'],f['joint_rate'],m),after=probabilities(cut['new_n'],f['MAPW_rate'],f['joint_rate'],m))
        cut['verdict_power_before_after']=vals
    save('PILOT.json',dict(status='PASS',scope_line=SCOPE,cells=rs,seconds_per_parent_pair=rates,main_projected_seconds=forecast,total_projected_seconds_with_full_15m_FI_and_60s_closeout=total,allocations=ALLOC,original_allocations=original,cuts=cuts,pilot_is_disjoint_from_main=True))
    clock('STAGE3_CHECKPOINT',cuts=cuts,projected_total_machine_minutes=total/60)
def main():
    clock('MAIN_BEFORE');t=time.monotonic()
    alloc=json.loads((P/'PILOT.json').read_text())['allocations'];cells={}
    for book,cols in alloc.items():
        for cell,n in cols.items():
            r=cohort('main',book,cell,n);r['verdict']=verdict(r);r['scope_line']=SCOPE;cells[book+'/'+cell]=r
    labels={k:r['verdict']for k,r in cells.items()};label=label903(labels)
    save('MAIN.json',dict(label=label,scope_line=SCOPE,cells=cells,verdicts=labels,drift_control=cells['U1/DRF_I'],readable_unknown_plaintext=False,synthetic_only=True,actual_eye_inputs_read_hashed_or_fit=False,ready_for_pre_diagnosis_commit=True))
    clock('STAGE4_LABELS_CHECKPOINT',label=label,verdicts=labels)
    print(canonical(dict(label=label,verdicts=labels)))
if __name__=='__main__':
    import sys
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='main':main()

print('784_FINISHMAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables784 import *
z=build('main');rs=readrows('main');allocation=read(D/'MAIN_ALLOCATION.json')
expected={a:allocation['n'] for a in QS+REFS};expected.update({a+'_NULL':allocation['nulln'] for a in QS});validate(rs,expected,'main')
assert all(sum(r['id']==a and r['language']==lang for r in rs)==n//2 for a,n in expected.items() for lang in ['en','fi'])
st=state();st['complete']=allocation['n']>=3072;seal(st);formal=finalizer(rs,expected,'main')
counterfactual=dict(st);counterfactual['failed_control']=False
write(D/'FINAL_LABEL.json',{'utc':utc(),'labels':formal,'zero_weight_numerical_branch_if_control_order_ignored':decisions(z['primitives'],counterfactual),'no_score_update':True,'lead_review_only':True,'control_failure':st['failure_reason'],'ledger_hash':filehash(D/'CONTROL_LEDGER.json'),'primitives':z['primitives']})
pred=read(D/'PROJECTIONS_FROZEN.json')['predictions'];kp=read(D/'KERNEL_PROJECTIONS_FROZEN.json')['predictions'];errors={}
for a in QS:
    q=a[1];rr=[r for r in rs if r['id']==a];means=np.mean([r['gap_counts'] for r in rr],axis=0);pr=np.asarray(pred[q]['gap_means']);om=float(means[1::2].sum()/means.sum());bins=np.mean([r['bins'] for r in rr],axis=0)
    errors[a]={'predicted_mean_gaps':pr.tolist(),'observed_mean_gaps':means.tolist(),'gap_RMSE':float(np.sqrt(np.mean((means-pr)**2))),'predicted_Omega_ratio_of_means':pred[q]['Omega'],'observed_Omega_ratio_of_means':om,'predicted_mean_raw_bins':kp[q]['raw_bin_means'],'observed_mean_raw_bins':bins.tolist(),'predicted_LATE5':kp[q]['LATE5'],'observed_LATE5':event(r['LATE5'] for r in rr),'predicted_CMm5':kp[q]['CMm5'],'observed_CMm5':event(r['CMm5'] for r in rr)}
write(D/'PROJECTION_SCORE.json',{'utc':utc(),'all_q_reported_no_selection':True,'cells':errors})
steps={}
by={a:{r['trial']:r for r in rs if r['id']==a} for a in QS}
for a,b in zip(QS,QS[1:]):
    ts=sorted(by[a]);assert by[a].keys()==by[b].keys();out={}
    for f in ['Omega','S2']:
        dif=[by[b][t][f]-by[a][t][f] for t in ts];w=sum(x>0 for x in dif);l=sum(x<0 for x in dif);out[f]={'second_minus_first':T.desc(dif),'second_higher':w,'first_higher':l,'exact_sign_p_second_higher':tail(w,l)}
    dif=[by[b][t]['bins'][3]-by[a][t]['bins'][3] for t in ts];w=sum(x>0 for x in dif);l=sum(x<0 for x in dif);out['bin4']={'second_minus_first':T.desc(dif),'second_higher':w,'first_higher':l,'exact_sign_p_second_higher':tail(w,l)}
    out['LATE4']=paired(rs,a,b,'LATE4');out['LATE5']=paired(rs,a,b,'LATE5');steps[a+'->'+b]=out
write(D/'DOSE_STEPS.json',{'utc':utc(),'steps':steps,'all_steps_frozen':True})
fork={};legacy={};f=T.S.FORK[0,1];wanted={t-f for i,j,t in T.BASE83 if (i,j)==(0,1) and 1<=t-f<=32}
for slot in [0,1]:
    for line in (G/'main'/f'part{slot}'/'packets.jsonl').open():
        p=json.loads(line);actual={g for g in range(1,33) if f+g<min(T.L[0],T.L[1]) and p['S'][0][f+g]==p['S'][1][f+g]};legacy[p['trial'],p['id']]=actual==wanted
for a in expected:
    for langcode in ['all','en','fi']:
        rr=[r for r in rs if r['id']==a and (langcode=='all' or r['language']==langcode)]
        fork[a+'/'+langcode]={'E1W1_first32_mask':event(legacy[r['trial'],r['id']] for r in rr),'E1W1_full64_mask':event(r['fork_report_only']['E1W1']['exact'] for r in rr),'E4E5_full64_relation_string':event(r['fork_report_only']['E4E5']['exact'] for r in rr),'E1W1_first_return4':event(r['fork_report_only']['E1W1']['first_return4'] for r in rr),'E4E5_first_return4':event(r['fork_report_only']['E4E5']['first_return4'] for r in rr)}
write(D/'FORK_ZERO_WEIGHT.json',{'utc':utc(),'status':'LATE_DESCRIPTIVE','zero_weight':True,'scope':'Binary same-clock return-relation strings from committed SITES; all1..64, plus the legacy first32 E1/W1 mask. No literal output-label naming or raw Eye labels.','groups':fork})
counts=[read(D/f'MAIN_COUNTS_PART{slot}.json') for slot in [0,1]]
write(D/'MAIN_COMPLETE.json',{'utc':utc(),'input_counts':expected,'source_drops':sum(len(c['drops']) for c in counts),'dropped_trials':[d for c in counts for d in c['drops']],'no_value_drops':0,'actual_quota_complete':True,'nominal_main_stage_cut_no_cell':True,'labels':formal})
checkpoint('stage4_primary',counts=expected,labels=formal)

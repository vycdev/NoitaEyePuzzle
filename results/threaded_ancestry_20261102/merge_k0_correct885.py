from runtime885 import *
clock('K0_correct_merge_before')
rows=[json.loads(l)for l in(G/'reference_report/rows.jsonl').open()if l.strip()];real=[r for r in rows if r['law']=='REAL'];new=[]
for w in [0,1]:
 assert read(D/f'K0_CORRECT_WORKER{w}.json')['keys']==256
 new +=[json.loads(l)for l in(G/'k0_corrected'/f'rows{w}.jsonl').open()]
assert len(new)==2048 and len({(r['cell'],r['index'])for r in new})==2048
rows=sorted(real+new,key=lambda r:(r['cell'],r['index']));folder=G/'reference_report_final';folder.mkdir(exist_ok=True)
with(folder/'rows.jsonl').open('w')as f:
 for r in rows:f.write(canon(r)+'\n')
z=read(D/'REFERENCE_REPORT.json');z['groups']={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})}
for c in list(z['audits']):
 if c.endswith('__K0P'):z['audits'][c]=sum(read(D/f'K0_CORRECT_WORKER{w}.json')['audits'].get(c,0)for w in [0,1])
cl=[json.loads(l)for l in(D/'CLOCK.jsonl').open()];start=min(datetime.datetime.fromisoformat(r['utc'])for r in cl if r['stage']=='K0_correct_before');end=max(datetime.datetime.fromisoformat(r['utc'])for r in cl if r['stage']in ['K0_correct_complete_0','K0_correct_complete_1']);seconds=(end-start).total_seconds();budget=read(D/'STAGE_BUDGET.json');budget['K0_prior_correction_full_window_seconds']=seconds;budget['conservative_all_mains_seconds']+=seconds;budget['all_mains60m_pass']=budget['conservative_all_mains_seconds']<3600;budget['K0_prior_corrected']=True;write(D/'STAGE_BUDGET.json',budget);assert budget['all_mains60m_pass'],budget
z['seconds']+=seconds;z['correction']=dict(prior='881 K0P fixed-reader regional frame, unchanged d0/fixed naming/guard',n_per_law=512,new_key_seed_base=886400000,fresh_source_and_keys=True,workers=2,full_repair_window_seconds=seconds,wrong_prior_report_preserved='REFERENCE_REPORT_BEFORE_K0_PRIOR_FIX.json');write(D/'REFERENCE_REPORT.json',z)
write(D/'K0_CORRECTION.json',dict(passed=True,n_per_law=512,total_rows=2048,total_unique_keys=512,seconds=seconds,all_mains_seconds=budget['conservative_all_mains_seconds'],groups={c:v for c,v in z['groups'].items()if c.endswith('__K0P')},old_rows_preserved=True))
checkpoint('K0_correct_merge_complete',all_mains_seconds=budget['conservative_all_mains_seconds'])

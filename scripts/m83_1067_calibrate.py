"""Genre-matched full-root puzzle legality controls, never an Eye fit."""
from m83_1067_common import *
from m83_1067_census import Census
from m83_1067_templates import GENRES

def main():
 clock('stage2_calibration_before');groups=[];full=[];controls=[]
 definitions(ROOT/'scripts/ac1066_readout.py',{'forced'},globals())
 with Census(27)as b:
  for genre in GENRES:
   truths=[];wrong=[];per=[];decoys=read(G/f'{genre}_cal_decoy.json')
   for case in [v for v in read(R/'PLANTS1067.json')['cases']if v['candidate']==genre]:
    i=case['case'];p=read(case['packet']['path']);ans=read(case['answer']['path']);root=27*ans['w'][0]+ans['w'][1]
    s=b.call(f'cal_{genre}_truth{i}',p,'calibration_truth',i);truths.append(dict(case=i,true_root=root,kept=root in s['survivor_ids'],survivor_ids=s['survivor_ids']))
    z=forced(p,root);assert z['legal']and all(row==t[:len(row)]for row,t in zip(z['text'],ans['text']));controls.append(dict(candidate=genre,case=i,root=root,forced_outside=z['forced_outside_counts'],all_correct=True))
    these=[]
    for j,d in enumerate(decoys[16*i:16*i+16]):
     s=b.call(f'cal_{genre}_wrong{i}_{j}',dict(p,cr=d['cr']),'calibration_decoy',j)
     these.append(dict(candidate=genre,case=i,decoy=j,prefix=d['prefix'],survivor_ids=s['survivor_ids'],wall_seconds=s['wall_seconds'],seconds=s['seconds'],output=s['output']))
    wrong+=these;per.append(dict(case=i,dead=sum(not s['survivor_ids']for s in these),entries=16,min_dead_at_any_root=min(sum(r not in s['survivor_ids']for s in these)for r in range(729))))
   dead=sum(not s['survivor_ids']for s in wrong);kept=sum(s['kept']for s in truths);status='PASS'if kept==4 and dead>=61 and min(v['dead']for v in per)>=12 else'CALIB_WEAK'
   group=dict(candidate=genre,status=status,truths_kept=kept,truths=truths,wrong_dead=dead,wrong_entries=64,all_root_death_rate=dead/64,per_plant=per,surviving_wrong_pairs=sum(len(s['survivor_ids'])for s in wrong),mean_seconds=sum(s['wall_seconds']for s in wrong)/64,max_seconds=max(s['wall_seconds']for s in wrong),native_seconds=sum(s['seconds']for s in wrong));groups.append(group);full+=wrong
   write(R/'CALIBRATION1067.json',dict(groups=groups,all_draws_retained=True,full_wrong_receipt=pin(G/'calibration_wrong.json')if(G/'calibration_wrong.json').exists()else None));write(G/'calibration_wrong.json',full);clock('stage2_genre_complete',candidate=genre,status=status,truths=kept,wrong_dead=dead,per_plant=per)
 write(G/'readout_controls.json',controls)
 write(R/'CALIBRATION1067.json',dict(status='COMPLETE',groups=groups,all_draws_retained=True,full_wrong_receipt=pin(G/'calibration_wrong.json'),synthetic_forced_readout_controls=pin(G/'readout_controls.json'),shape=SHAPE,new_shapes=0,new_faults_required=0,inherited_fault_control=pin(ROOT/'results/a4_census48_1066_20261105/CALIBRATION1066.json'),rule=read(R/'PROPOSALS1067.json')['calibration_rule'],gate_credit=0,eye_read=False,language_evaluations=0,naming_branches=0))
 # Calibration price is conservative and uses no Eye-parent access. A fixed
 # full menu costs six sweeps: four null parents, real parent, genre decoys.
 prices=[]
 for z in groups:
  count=len(read(G/f'{z["candidate"]}_real.json'));cost=1.5*z['max_seconds']*6*count+60
  prices.append(dict(candidate=z['candidate'],entries=count,per_entry_mean=z['mean_seconds'],per_entry_max=z['max_seconds'],conservative_six_sweep_seconds=cost,eligible=z['status']=='PASS'))
 write(R/'PRICE1067.json',dict(prices=prices,pricing_inputs='Synthetic genre decoy calls only;1.5x observed maximum plus60seconds per candidate',total_seconds=sum(z['conservative_six_sweep_seconds']for z in prices if z['eligible'])))
 freeze=dict(status='FROZEN_BEFORE_EYE_NULL_BUILDER_AND_CENSUS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),engine=pin(ROOT/'scripts/hy1019_engine.cpp'),wrapper=pin(ROOT/'scripts/cr1033_roots.cpp'),binary=pin(G/'m83_1067_census'),actions=pin(G/'tables/A27.actions'),templates=pin(ROOT/'scripts/m83_1067_templates.py'),calibration=pin(R/'CALIBRATION1067.json'),menus=pin(R/'MENUS1067.json'),price=pin(R/'PRICE1067.json'),null_builder=pin(ROOT/'scripts/hy1019_eye_nulls.py'),null_seeds=read(R/'PINS1067.json')['null_seeds'],candidates=[dict(candidate=z['candidate'],real=pin(G/f'{z["candidate"]}_real.json'),decoy=pin(G/f'{z["candidate"]}_eye_decoy.json'))for z in groups if z['status']=='PASS'],shape=SHAPE,rank_order=GENRES,root_order='All729 numeric xthenk, no ranking',run_order='For each eligible candidate: all four rebuilt/hash-checked1066 null menus, seal and push, real menu, same-genre decoy menu. Next candidate only after previous fixed census.',per_call_cap_seconds=60,stop_utc=(START+dt.timedelta(minutes=175)).isoformat(),numerical_stop_utc=(START+dt.timedelta(minutes=185)).isoformat(),overall_stop_utc=(START+dt.timedelta(minutes=200)).isoformat(),stage4_deadline_utc=(START+dt.timedelta(minutes=190)).isoformat(),verdict_rule='EYE_PARTIAL with untouched range if incomplete; EYE_ALL_DIE if real survivors zero; otherwise SURVIVORS_EXCESS only if real rate exceeds decoy and pooled null rates and both one-sided Fisher exact p<=.01; else SURVIVORS_LIKE_DECOYS',scope='Fixed potentially dependent entries, not a random population or family exclusion',no_naming=True,no_language=True,menu_limit=50000)
 write(R/'FREEZE1067.json',freeze);clock('stage2_complete',eligible=[z['candidate']for z in groups if z['status']=='PASS'])
if __name__=='__main__':main()

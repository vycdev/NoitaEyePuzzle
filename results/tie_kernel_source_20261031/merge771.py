print('771_MERGE_CONTROL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision771 import *
def h(a,b,d=0):return dict(i=0,j=1,start=a,other_start=a+d,length=b-a,offset=d)
def run():
 clock('late_merge_control_before');native();cases=[('touch',[h(0,24),h(24,48)],2),('overlap',[h(0,25),h(24,49)],1),('separate',[h(0,24),h(25,49)],2),('chain',[h(0,24),h(23,47),h(46,70)],1),('offset',[h(0,24),h(0,24,1)],2)];checks=[]
 for name,hh,want in cases:assert len(merged(hh))==want;checks.append(dict(name=name,strict=len(merged(hh)),legacy_contiguous=len(O.merged(hh))))
 eye=load(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'];assert len(merged(eye))==12 and closures(merged(eye))['total']==7
 # Identify the exact legacy rows; no primary metric, source rank, or paired
 # test consumes windows_m/closures_m/CMm5. Frozen rows remain preserved.
 diffs={}
 for stage in ['frontier','pilot']:
  changed=[];n=0
  old={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')}
  for q in stream(G/stage/'packets.jsonl'):
   _,hs,nn=R.detect(q['S']);hh=O.hslist(hs,nn);legacy=O.merged(hh);strict=merged(hh);n+=1
   if len(legacy)!=len(strict):
    r=old[q['trial'],q['id']];cm=closures(strict)['total'];mf=len(strict)>=12 and cm>=7 and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0;cm5=mf and all(v for k,v in r['gates'].items()if k not in R.FLOORS)and r['largest']<=5
    changed.append(dict(trial=q['trial'],id=q['id'],legacy_M=len(legacy),strict_M=len(strict),legacy_closures_m=r['closures_m'],strict_closures_m=cm,legacy_CMm5=r['CMm5'],strict_CMm5=cm5))
  diffs[stage]=dict(rows=n,changed_rows=changed,count=len(changed))
 predictions=[]
 for s in stream(G/'source_audit/sources.jsonl'):
  hh=literal(s['pt']);mm=merged(hh);predictions.append(dict(trial=s['trial'],law=s['law'],source_hash=s['source_hash'],graph_M=plainstats(s['pt'])['M'],merged_windows_M=len(mm),windows_X=len(hh)-len(mm),literal_passages=len(hh),closures_u=closures(hh)['total'],closures_m=closures(mm)['total']))
 save('SOURCE_MERGE_PREDICTIONS_LATE.json',dict(status='LATE_DESCRIPTIVE',rows=predictions,meaning='The pre-cipher source prediction M was graph surplus R-J; this explicit merged-window arithmetic is late and has zero verdict weight. Maximal ciphertext isomorph windows can differ from these literal-source windows.'))
 save('MERGE_OVERLAP_CONTROL.json',dict(status='LATE_DESCRIPTIVE',checks=checks,Eye_merged_unchanged=dict(M=12,closures_m=7),historical_descriptors=diffs,primary_values_changed=False,main_definition='Positive overlap only; touching end-exclusive windows are distinct.',policy='Report-only descriptor correction; no frozen primary row, source choice, CM, CM5, CM5F, null channel, key law or detector is changed or regraded. Main records use strict overlap from the written task definition.'))
 r=load(P/'REPAIRS.json');r.setdefault('late_descriptive',[]).append(dict(event='STRICT_OVERLAP',detail='767 helper merged touching intervals. Task771 says overlap, so a task-owned strict reducer is used for main/report-only merged descriptors. Frozen frontier/pilot legacy descriptors are preserved and differences enumerated. Primary metrics and every label branch are unchanged.'))
 save('REPAIRS.json',r);s=load(P/'CONTROL_LEDGER.json');s['repairs']=r;s['items']['CMm5']=dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt='MERGE_OVERLAP_CONTROL.json');seal(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',items=s['items'],descriptive_rule='Late/failed descriptive tables have zero verdict role. CMm5 is explicitly report-only in task771.'));clock('late_merge_control_checkpoint')

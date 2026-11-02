from runtime903 import *
from observe901 import source,observe,cm
from keys901 import encode
from finalize901 import checks
final_label=label903
import random,copy

def run():
 clock('STAGE2_BEFORE');t=time.monotonic();old=json.loads((ROOT/'results/record_window_20261102/CONFIRM.json').read_text())['study']['groups'];selected=set(random.Random(seed('903|REAL-control-subset')).sample(range(2048),512));rr=collections.defaultdict(list);errors=[];exact=0;fixture=None
 with(G/'real_control_rows.jsonl').open('w')as out:
  for line in(ROOT/'results/record_window_20261102/generated/study_packets.jsonl').open():
   q=json.loads(line);row=q['row'];m=row['machine']
   if not row['cell'].startswith('REAL')or row['index']not in selected:continue
   k=q['key'];k.setdefault('guard',False);k.setdefault('spare',0)
   S,_=encode(q['pt'],k);assert S==q['S'],'inherited encoder differs on REAL'
   r=observe(S);s=source(q['pt']);r.update(s);r['CMm5']=cm(S,r);r.update(joint=bool(r['MAPW']and r['LATE5']),map_packet_id='903|REAL|'+str(row['index']),late_packet_id='903|REAL|'+str(row['index']))
   packet=dict(id=r['map_packet_id'],source=dict(pt=q['pt'],cell='DRF_I',common_masks=[[False]*n for n in L]),machine=m,row=r)
   err=checks(packet);errors+=err;rr[m].append(r);exact+=1;out.write(canonical(dict(machine=m,index=row['index'],**r))+'\n')
 comparisons={}
 for m in ['I_ARC','K_N1']:
  assert len(rr[m])==512;e=old['REAL__'+m]
  comparisons[m]={f:dict(k=sum(r[f]for r in rr[m]),n=512,reference=e['events'][f],reference_n=e['n'],p=prop(sum(r[f]for r in rr[m]),512,e['events'][f],e['n']))for f in ['MAPW','LATE5']}
 # Actual serialized source/null/cipher row from the completed rebuild path.
 fixture=None
 for line in (G/'agreement_study_HDR_I/packets.jsonl').open():
  candidate=json.loads(line)
  if 'null_pt' not in candidate:continue
  wrong=[sum(candidate['row']['lag'][a-1:b])for a,b in [(1,5),(6,9),(10,17),(18,33),(34,64)]]
  if wrong!=candidate['row']['bins']:fixture=candidate;break
 assert fixture is not None and not checks(fixture)
 state={'U1/DRF_I':'FAILS','U1/HDR_I':'HOLDS','U2/HDR_I':'HOLDS','U1/HDR_K':'UNRESOLVED','U2/HDR_K':'UNRESOLVED'}
 faults={}
 a=copy.deepcopy(fixture);a['row']['bins']=[sum(a['row']['lag'][l-1:h])for l,h in [(1,5),(6,9),(10,17),(18,33),(34,64)]]
 faults['lag_bin_off_by_one']=dict(errors=checks(a),label=final_label(state,checks(a)))
 a=copy.deepcopy(fixture);a['row']['late_packet_id']='903|different-packet';faults['cross_packet_joint']=dict(errors=checks(a),label=final_label(state,checks(a)))
 a=copy.deepcopy(fixture);a['null_pt']=copy.deepcopy(a['source']['pt']);a['null_receipt']['changed']=0;a['null_receipt']['independent_per_body']=False;faults['retained_shared_records']=dict(errors=checks(a),label=final_label(state,checks(a)))
 a=copy.deepcopy(fixture);b=0;pos=OPEN[b]+33
 while pos<L[b]and(a['source']['appendix'][b][pos]or pos%9==8):pos+=1
 assert pos<L[b];a['source']['common_masks'][b][pos]=True;a['source']['pt'][b][pos]=a['source']['pt'][1][pos]
 a['S'],_=encode(a['source']['pt'],a['key']);new=observe(a['S']);new.update(source(a['source']['pt']));new.update(CMm5=cm(a['S'],new),joint=bool(new['MAPW']and new['LATE5']),map_packet_id=a['id'],late_packet_id=a['id']);a['row']=new
 faults['header_shares_past_bound']=dict(errors=checks(a),label=final_label(state,checks(a)))
 
 for v in faults.values():v['scope_line']=SCOPE
 clean=final_label(state,checks(fixture));passed=not errors and all(v['p']>=.01 for z in comparisons.values()for v in z.values())and all(v['label']=='FAILED_CONTROL'for v in faults.values())and clean=='RED_TEAM_HOLDS'
 result=dict(scope_line=SCOPE,status='PASS'if passed else'FAILED_CONTROL',passed=passed,REAL=comparisons,REAL_design='Frozen903| deterministic512-index subset of saved2048 REAL; exact native re-encryption, independent inverse and observer, replay control not fresh source validation',REAL_exact_reencryptions=exact,faults=faults,clean_label=clean,integrity_errors=errors,machine_seconds=charge('controls',t));save('CONTROLS.json',result);clock('STAGE2_CHECKPOINT',status=result['status']);print(canonical(result),flush=True)
if __name__=='__main__':run()

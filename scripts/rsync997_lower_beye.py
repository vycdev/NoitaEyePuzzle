from rsync997_common import *
import rsync997_lower_models as M
import rsync997_lower_reference as V
from rsync997_lower_native import Native
from rsync997_nulls import null904
from rsync997_lower_bcerts import record_certs
from rsync997_nullcert import certificate

def main():
 freeze=read(R/'EYE_LOWER_B_FREEZE997.json');assert(R/'PUSHED_GATE_LOWER_B_RESULTS997.json').exists()
 assert all(sha(ROOT/p)==h for p,h in freeze['files'].items()),'FROZEN_SOURCE_CHANGED'
 assert sha(G/'lower_sweep.dylib')==freeze['binary_sha256']and sha(G/'null.dylib')==freeze['null_binary_sha256'],'FROZEN_BINARY_CHANGED'
 assert sha(G/'EYE_INPUT.json')==PACKET_SHA
 ct=read(G/'EYE_INPUT.json')['ciphertext'];eng=Native();calls=[];rows=[];certs=[];seals=[]
 qs=[r['proposal']for r in read(R/'GATE_LOWER_B997.json')['rows']if r['label']=='GATE_PASS']
 assert not(R/'EYE_LOWER_B_CALLS997.json').exists(),'NO_EYE_CAMPAIGN_RETRY'
 for j in qs:
  boundary('stage4_'+M.IDS[j])
  if elapsed()>=12900:
   write(R/'REQUEST_LOWER_B_DRAFT_997.json',dict(submitted=False,proposals=[k for k in qs if k>=j],reason='Frozen3h35 latest-start cutoff',domain=M.DOMAIN,forecast_seconds_per_call=max(c['seconds']for c in calls)if calls else None));break
  nc=[];blocked=False
  for i in range(4):
   name=f'lowerb_eye_null_{j:02d}_{i}';seed=997900000+4*(40+j)+i;null,prod=null904(ct,seed)
   if null is None:
    certs.append(dict(name=name,seed=seed,production=prod,label='NULL_BUILD_FAILED'));blocked=True;break
   ind=certificate(ct,null,prod['permutation']);certs.append(dict(name=name,seed=seed,production=prod,independent=ind))
   if ind['label']!='NULL_CERTIFIED':blocked=True;break
   write(G/'inputs'/f'{name}.json',dict(ciphertext=null,proposal=j));path=G/'outputs'/f'{name}.json';z=eng.run(j,null,path,1200)
   call=dict(name=name,proposal=j,kind='eye_parent_null',seed=seed,keys=len(z['hits']),seed_count=sum(v['seed_count']for v in z['rows']),seconds=z['seconds'],complete=z['complete'],input_sha256=digest(null),output_sha256=sha(path));calls.append(call);nc.append(call);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
  write(R/'EYE_LOWER_B_CALLS997.json',dict(calls=calls));record_certs('eye',certs);write(R/f'EYE_LOWER_B_NULL_SEAL_{j:02d}997.json',dict(rows=seals[-len(nc):],before_eye=True,blocked=blocked))
  if blocked or len(nc)!=4 or any(not z['complete']or z['keys']for z in nc):
   rows.append(dict(proposal=j,id=M.IDS[j],label='LEGALITY_LOOSE'if any(z['keys']for z in nc)else'NULL_CONTROL_FAILED',eye_calls=0));continue
  marker=R/f'EYE_LOWER_B_STARTED_{j:02d}997.json';assert not marker.exists(),'ONE_EYE_CALL_ONLY'
  write(marker,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),proposal=j,domain=[0,M.DOMAIN],null_seal_sha256=sha(R/f'EYE_LOWER_B_NULL_SEAL_{j:02d}997.json')))
  name=f'lowerb_eye_{j:02d}';path=G/'outputs'/f'{name}.json';z=eng.run(j,ct,path,1200)
  call=dict(name=name,proposal=j,kind='eye',keys=len(z['hits']),seed_count=sum(v['seed_count']for v in z['rows']),seconds=z['seconds'],complete=z['complete'],input_sha256=PACKET_SHA,output_sha256=sha(path));calls.append(call);seals.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
  witnesses=[]
  for key in z['hits']:
   text=M.decode(j,key,ct);assert text is not None and V.encoder(j,key,text)==ct
   witnesses.append(dict(key=key,plaintext=[''.join(ALPH['A'+str(M.AA[j])][a]for a in row)for row in text],independent_reencryption=True))
  rows.append(dict(proposal=j,id=M.IDS[j],label='EYE_EMPTY'if not witnesses and z['complete']else'EYE_LEGAL_REVIEW_REQUIRED'if witnesses else'EYE_CAPPED',domain=[0,M.DOMAIN],keys=len(witnesses),complete=z['complete'],eye_calls=1,witnesses=witnesses,nulls=nc))
  write(R/'EYE_LOWER_B_RESULTS997.json',dict(rows=rows,readable=False if not witnesses else None));write(R/'EYE_LOWER_B_CALLS997.json',dict(calls=calls));write(R/'EYE_LOWER_B_OUTPUT_SEAL997.json',dict(rows=seals))
  if witnesses:write(R/'EYE_LOWER_B_LEGAL_REVIEW997.json',dict(witnesses=witnesses,all_other_research_stopped=True));return
  clock('eye_member_checkpoint',id=M.IDS[j],keys=0,complete=z['complete'])
 if not(R/'REQUEST_LOWER_B_DRAFT_997.json').exists():write(R/'REQUEST_LOWER_B_DRAFT_997.json',dict(submitted=False,requests=[],reason='All authorized finite whole-key domains completed locally.'))
if __name__=='__main__':stage('stage4_eye_searches',main)

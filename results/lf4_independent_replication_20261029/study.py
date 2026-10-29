"""Frozen single-worker main, sealing measurements before inference."""
import os,json,hashlib,math,time,datetime,subprocess
from pathlib import Path
from scipy.stats import beta
from pilot import select,stage
from pipeline import create,report,canon,digest,signs
from detector_audit import prefix
from floors import LIMIT
O=Path(__file__).resolve().parent;G=O/'generated'; START=datetime.datetime.fromisoformat('2026-10-29T20:57:50+00:00')
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def clock(stage,reserve=0):
 now=datetime.datetime.now(datetime.timezone.utc);used=(now-START).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'charged_seconds':used,'remaining_seconds':10800-used})+'\n')
 if used+reserve>=10800:raise RuntimeError('awake time budget/reserve')
 return used
def sha(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def geometry(groups):
 for g in groups:
  assert g['language']==('en' if g['trial']%9<3 else 'fi') and g['equal_common_arrays']
  for arm in ('LF4','K0','TB3'):
   S=g['arms'][arm]['S'];assert [len(s) for s in S]==LENGTHS
   assert [prefix(S[i],S[j]) for i in range(9) for j in range(i+1,9)]==PREFIX
   assert not any(a==b for s in S for a,b in zip(s,s[1:]))
def bounds(k,n):
 return [0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
def enrich(result,rows):
 for name,c in result['cells'].items():
  n=c['n'];c['group_event_intervals']={k:bounds(v,n) for k,v in {**c['six_floors'],'joint_six':c['joint_six'],'run13':c['groups_with_run13'],'template':c['groups_with_template']}.items()}
  if c['groups_with_run13']==0:c['zero_run13_upper95_one_sided']=1-.05**(1/n)
  if c['groups_with_template']==0:c['zero_template_upper95_one_sided']=1-.05**(1/n)
 for lang in ('en','fi'):
  result['signs_'+lang]=signs([r for r in rows if r['language']==lang])
 c=result['cells']['LF4/original/pooled']; s=result['signs']; inside=lambda stat,ref:c[stat]['central95'][0]<=ref<=c[stat]['central95'][1]
 result['decision']={'alpha':.01,'required_floor':7,'sign_pass':s['p']<.01 and s['missing']==0,'floors_pass':all(v>=7 for v in c['six_floors'].values()),'zero_doubles':c['doubles']==0,'central_containment':{'b':inside('b',110.9041095890411),'C6':inside('C6',32.50913242009129),'S2':inside('S2',66)}}
 d=result['decision'];d['replication_pass']=d['sign_pass'] and d['floors_pass'] and d['zero_doubles'] and all(d['central_containment'].values())
 return result

def main():
 clock('pre_main_check',reserve=8400)
 controls=json.loads((O/'CONTROLS.json').read_text());cal=json.loads((O/'PARTIAL_SUMMARY.json').read_text());assert controls['planted_shift']['p']<.01 and cal['projected_n64_attainable_floor']<.01 and cal['assumed_0_8_sign_power_pilot_tie_rate']>=.8
 ids=select(305100000,64);replay_ids=ids[:8];assert len(ids)==len(set(ids))==64
 code=['instrument.py','counts.py','detector_audit.py','detect.cjs','floors.py','block_null.py','pipeline.py','pilot.py','factory.cjs','preflight.py','controls.py','export_control.py','partial_summary.py','study.py','INPUTS.json','CONVENTION.md','PROTOCOL.json','NULL_LAW.md','CONTROLS.json','PARTIAL_SUMMARY.json']
 protocol={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'main_ids':ids,'replay_ids':replay_ids,'source':'271 A+BE3 unchanged; 283 TC8 K0 and TC16 TB3; LF4 per CONVENTION.md','EDIT_NAMESPACE':305000000,'arms':['LF4','K0','TB3'],'n':64,'endpoint':'one-sided exact rational paired LF4 E8 < K0 E8; omit exact ties; alpha .01, one comparison','success':'p < .01, no missing E8, zero doubles, all six floors >=7, empirical central95 b/C6/S2 contain published values','null':'NULL_LAW.md; one per original, no mixing certification','forecast_seconds':7200,'forecast_basis':'conservative allowance including 64 source draws, 192 nulls, detection, scoring, full validation, controls and eight replays; 20 minute delivery reserve separate; pilot source 19.43s/8, control suite 30.10s','pins':[sha(O/p) for p in code]}
 (O/'STUDY_SEAL.json').write_text(json.dumps(protocol,indent=2)+'\n');clock('study_sealed',reserve=8400)
 groups=stage('main',305100000,64);assert [g['trial'] for g in groups]==ids;geometry(groups);clock('originals_generated',reserve=1200)
 closed=G/'main_closed.jsonl';create(groups,closed,True);closed_seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'raw':sha(G/'main.jsonl'),'closed':sha(closed),'records':384,'inference_started':False};(O/'CLOSED_SEAL.json').write_text(json.dumps(closed_seal,indent=2)+'\n');clock('originals_and_nulls_sealed',reserve=1200)
 expected=[(t,a,c) for t in ids for a in ('LF4','K0','TB3') for c in (False,True)]
 from pipeline import validate
 rows=validate(closed,expected);result=enrich({'cells':__import__('pipeline').summarize(rows),'signs':signs(rows)},rows)
 (O/'MAIN.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');clock('inference_complete',reserve=1200)
 # Replay fixed IDs, with independent physical decoder and fresh factory generation.
 replay=stage('replay',0,8,ids=replay_ids);lookup={g['trial']:g for g in groups};assert all(g==lookup[g['trial']] for g in replay);geometry(replay);clock('eight_replay_complete',reserve=1200)
 # A clean directory and fresh read, validation and full table reconstruction.
 clean=G/'clean';clean.mkdir(exist_ok=False); rows2=validate(closed,expected);again=enrich({'cells':__import__('pipeline').summarize(rows2),'signs':signs(rows2)},rows2);assert canon(result)==canon(again);(clean/'main.json').write_bytes(canon(again))
 (O/'VALIDATION.json').write_text(json.dumps({'records':len(rows),'original_packets':192,'null_packets':192,'original_characters':192*1027,'physical_roundtrips':'both encoders and decoders per original during generation','null_invariants':'fixed prefix/fork, common block permutation, exact body histograms, no doubles','replay_ids':replay_ids,'replay_exact':True,'clean_tables_equal':True,'clean_sha256':sha(clean/'main.json')['sha256'],'closed_sha256':sha(closed)['sha256']},indent=2)+'\n');clock('validation_complete')
 print(json.dumps({'decision':result['decision'],'signs':result['signs']},indent=2),flush=True)
if __name__=='__main__':main()

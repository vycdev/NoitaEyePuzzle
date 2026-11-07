"""The sole permitted Eye stage: requires passed R gate and pushed freeze."""
from em1170_pipeline import *
def main():
 clock('stage5_before');fp=R/'FREEZE1170.json'
 if not fp.exists():
  route='CRIB_ONLY_NO_EYE' if (R/'CRIB_MENU_DRAFT_1170_READY.json').exists() else 'EYE_NOT_RUN_UNGATED';write(R/'STAGE5_NOT_RUN1170.json',dict(status=route,Eye_input_reads=0));clock('stage5_complete',Eye='NOT_RUN');checkpoint('stage5 Eye run not released by ciphertext-only recovery gate');return
 fr=read(fp);gate=read(R/'GATE1170.json');assert gate['passed'] and gate['rung']=='R';assert subprocess.check_output(['git','show','origin/main:results/emdec_1170_20261107/FREEZE1170.json'])==fp.read_bytes();assert not (R/'EYE_IMPORT_STARTED1170.json').exists()
 for rel in ('scripts/em1170_hmm.py','scripts/em1170_cert.cpp','scripts/em1170_cert.py','scripts/em1170_pipeline.py'):
  assert pin(ROOT/rel)==next(x for x in read(R/'DECODER_FREEZE1170.json')['code'] if x['path']==rel)
 if clock('stage5_time_precheck')+920>11400:
  write(R/'STAGE5_NOT_RUN1170.json',dict(status='TIME_LIMIT',Eye_input_reads=0,reason='One full frozen900secondcall does notfit beforestage5deadline.'));checkpoint('stage5 gated R Eye call unrun at frozen time limit');return
 # This exact public packet was authenticated by1167. No import, read or hash
 # occurs until the pushed freeze and Rgate assertions above have passed.
 source=ROOT/'generated/zs1167/inputs/EYE_INPUT1167.json';write(R/'EYE_IMPORT_STARTED1170.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),one_import=True));raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f';ct=json.loads(raw)['ciphertext'];ip=G/'inputs/EYE1170.json';write(ip,dict(ciphertext=ct));out,se=run(dict(ciphertext=ct,model='M1'),900,'EYE1170');rows=[];o=out['result'];readable=False
 if o['status']=='SAT':
  from em1170_score import score
  from em1170_replay import literal_encode
  verify(o['key'],o['plaintext'],ct);assert literal_encode(o['key'],o['plaintext'])==ct;sc=score(o['plaintext']);readable=sc['accepted_v3'];o['A27_v3']=sc
  if readable:write(R/'READABLE_ALERT1170.json',dict(plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']],key=o['key'],score=sc,freeze=pin(fp),seal=se,exact_reencryption=True))
 rows.append(dict(kind='Eye',status=o['status'],readable=readable,seal=se))
 # The null constructor runs only inside this authorized Eye stage.
 if not readable:
  from em1170_inputs import random_packet,parent_null
  for i,seed in enumerate(fr['parent_nulls']):
   if clock('Eye_parent_null_schedule')+440>11400:rows.append(dict(kind='parent_null',seed=seed,status='UNRUN_TIME_LIMIT'));continue
   np=G/f'inputs/eye_null{i}.json';mon=child('scripts/em1170_eye_null.py',[ip,np,seed],120,'eye_null_build'+str(i))
   if mon['reason']!='EXIT':rows.append(dict(kind='parent_null',seed=seed,status='CAPPED_CONSTRUCTOR'));continue
   null=read(np)
   if null['status']!='PASS':rows.append(dict(kind='parent_null',seed=seed,status='CAPPED_CONSTRUCTOR'));continue
   no,ns=run(dict(ciphertext=null['ciphertext'],model='M1'),300,'eye_parentnull'+str(i));rows.append(dict(kind='parent_null',seed=seed,status=no['result']['status'],seal=ns))
  for i,seed in enumerate(fr['random_strings']):
   if clock('Eye_random_schedule')+320>11400:rows.append(dict(kind='random',seed=seed,status='UNRUN_TIME_LIMIT'));continue
   no,ns=run(dict(ciphertext=random_packet(seed),model='M1'),300,'eye_random'+str(i));rows.append(dict(kind='random',seed=seed,status=no['result']['status'],seal=ns))
 write(R/'EYE1170.json',dict(rows=rows,readable=readable,source_reads=1));clock('stage5_complete',readable=readable);checkpoint('stage5 one gated R Eye decode and frozen null comparisons')
if __name__=='__main__':main()

"""Only authorized Stage4 may import public Eye packet, after gate and push."""
from em1173_search import *
def main():
 clock('stage4_before');gate=read(R/'GATE1173.json') if (R/'GATE1173.json').exists() else read(R/'GATE_NOT_POWERED.json')
 if not gate.get('passed'):
  write(R/'EYE_NOT_RUN_UNGATED.json',dict(status='EYE_NOT_RUN_UNGATED',gate=gate['status'],Eye_read=False,Eye_hash=False,Eye_import=False,Eye_fit=False,Eye_calls=0));clock('stage4_complete');checkpoint('stage4 Eye stays closed without recovery gate');return
 if gate['rung']!='R':
  write(R/'CRIB_MENU_DRAFT_1173.json',dict(status='CRIB_MENU_DRAFT_1173',rung=gate['rung'],reason='No frozen Eyecribmenu exists in thisstep. Cribgate cannotrelease Rrun.',Eye_read=False));clock('stage4_complete');checkpoint('stage4 crib menu draft only no Eye import');return
 # No Eye bytes or hashes are accessed before the committed pushed freeze.
 write(R/'FREEZE1173.json',dict(status='ONE_R_EYE_RUN_AFTER_PUSH',gate=pin(R/'GATE1173.json'),decoder=pin(R/'DECODER_FREEZE1173.json'),call_cap=200,parent_nulls=[1173300000,1173300001],opening_randoms=[1173600000,1173600001],packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',rule='Complete legal exact reencryption; read all certified decryption text; A27report-only.'));checkpoint('stage4 pushed freeze before one R Eye run');assert subprocess.check_output(['git','show','origin/main:results/emsa_1173_20261107/FREEZE1173.json'])==(R/'FREEZE1173.json').read_bytes();assert not (R/'EYE_STARTED1173.json').exists()
 if clock('Eye_budget_check')+1120>11400:
  write(R/'EYE_TIME_LIMIT1173.json',dict(status='NOT_RUN_TIME_LIMIT',Eye_read=False));checkpoint('stage4 gated Eye call omitted at stage deadline');return
 write(R/'EYE_STARTED1173.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),single_import=True));raw=(ROOT/'generated/zs1167/inputs/EYE_INPUT1167.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==read(R/'FREEZE1173.json')['packet_sha256'];ct=json.loads(raw)['ciphertext'];ip=G/'inputs/EYE1173.json';write(ip,dict(ciphertext=ct));out,se=run(dict(ciphertext=ct,model='M1'),200,'EYE1173');outputs=[dict(kind='Eye',output=out,seal=se)]
 (G/'independent.dylib').write_bytes((ROOT/'generated/em1170/independent.dylib').read_bytes())
 for kind,seeds in [('parent',[1173300000,1173300001]),('opening_random',[1173600000,1173600001])]:
  for i,seed in enumerate(seeds):
   np=G/f'inputs/Eye_{kind}{i}.json';mon=child('scripts/em1173_eye_null.py',[ip,np,kind,seed],30,f'Eye_{kind}{i}_construct')
   obj=read(np) if mon['reason']=='EXIT' else dict(status='CAPPED')
   if obj['status']!='PASS':outputs.append(dict(kind=kind,seed=seed,status='CAPPED_CONSTRUCTOR'));continue
   no,ns=run(dict(ciphertext=obj['ciphertext'],model='M1'),200,f'Eye_{kind}{i}');outputs.append(dict(kind=kind,seed=seed,output=no,seal=ns))
 from em1173_score import score
 for row in outputs:
  if row.get('output',{}).get('result',{}).get('status')=='SAT':
   ans=row['output']['result'];row['score']=score(ans['plaintext']);row['text']=[''.join(ABC[a] for a in body) for body in ans['plaintext']];print(row['kind'],row['text'],flush=True)
 write(G/'outputs/EYE_ALL_TEXT1173.json',outputs);write(R/'EYE1173.json',dict(rows=[{k:v for k,v in x.items() if k not in ('output','text')}|dict(status=x.get('output',{}).get('result',{}).get('status',x.get('status')),text=pin(G/'outputs/EYE_ALL_TEXT1173.json') if 'text' in x else None) for x in outputs],one_Eye_call=True,readable=any(x.get('score',{}).get('accepted_v3',False) for x in outputs if x['kind']=='Eye')));clock('stage4_complete');checkpoint('stage4 one gated Eye run matched controls and certified texts')
if __name__=='__main__':main()

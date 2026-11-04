"""Replacement inputs for the administrative abort; no old solver outputs exist.
Cipher, source recipe, native solver and selection are unchanged.
"""
from rsync997_common import *
import rsync997_lower_models as M
import rsync997_lower_reference as V
from rsync997_lower_native import Native
from rsync997_lower_source import prepare_for
from rsync997_lower_bcerts import record_certs
from rsync997_nulls import null904
from rsync997_models import facts
from rsync997_nullcert import certificate

def compatible():return[r['index']for r in read(R/'SCREEN_LOWER997.json')['rows']if r['label']=='MECH_COMPATIBLE']
def eligible():return[r['proposal']for r in read(R/'PILOT_LOWER997.json')['rows']if r['label']=='PILOT_PASS']
def freeze_pilot():
 assert read(R/'CONTROLS_LOWER997.json')['label']=='PASS'
 write(R/'PILOT_LOWER_FREEZE997.json',dict(before_plants=True,proposals=compatible(),domain=[0,M.DOMAIN],selection='Smallest numeric complete legal key, all survivors retained, no language score or crib.',success='2/2 EXACT plaintext, independent exact full-packet re-encryption, zero keys in both matched structural nulls. Exact rule is deliberately stronger than98% equivalence; no uniqueness assumption is needed.',seeds='997700000 source,997710000 key,997720000 null;+10*j+i;i0..1',source_recipe_sha256=sha(ROOT/'scripts/rsync997_lower_source.py'),models_sha256=sha(ROOT/'scripts/rsync997_lower_models.py'),solver_sha256=sha(ROOT/'scripts/rsync997_lower_sweep.cpp'),seconds_per_call=1200,cap_survivors=1000,cohort_seal_before_all_answers=True,separation='Input-only solver in separate invocations; same executor procedural separation, no OS/human blinding claimed.'))

def generate(kind):
 n=2 if kind=='pilot'else 4;qs=compatible()if kind=='pilot'else eligible()
 if kind=='gate':assert all(sha(ROOT/p)==h for p,h in read(R/'GATE_LOWER_B_FREEZE997.json')['files'].items()),'FROZEN_SOURCE_CHANGED'
 assert not(R/f'{kind.upper()}_LOWER_B_GENERATED997.json').exists(),'NO_COHORT_RETRY'
 assert(R/('PILOT_LOWER_FREEZE997.json'if kind=='pilot'else'PUSHED_GATE_LOWER_B997.json')).exists()
 plans=[];certs=[];plants=[]
 for j in qs:
  alpha='A'+str(M.AA[j]);books=read(R/'LOWER_FREEZE997.json')['books'][alpha]if kind=='pilot'else read(R/'GATE_LOWER_SOURCES997.json')['chosen'][alpha]
  for i in range(n):
   base=997700000 if kind=='pilot'else 997830000;name=f'lowerb_{kind}_{j:02d}_{i}'
   src=prepare_for(j,alpha,books[i],base+10*j+i);key=random.Random(base+10000+10*j+i).randrange(M.DOMAIN);ct=M.encode(j,key,src['plaintext']);assert V.encoder(j,key,src['plaintext'])==ct
   write(G/'inputs'/f'{name}.json',dict(ciphertext=ct,proposal=j));write(G/'answers'/f'{name}.json',dict(key=key,source=src))
   plans.append(dict(name=name,kind='plant',proposal=j));f=facts(ct,src)
   protected=[p for p in src['pairs']if pattern(ct[p[0]][p[1]:p[1]+p[4]])==pattern(ct[p[2]][p[3]:p[3]+p[4]])]
   null,prod=null904(ct,base+20000+10*j+i,protected)
   if null is None:
    certs.append(dict(name=name+'_null',label='NULL_BUILD_FAILED',production=prod));plans.append(dict(name=name+'_null',kind='null',proposal=j,blocked=True,reason='Frozen structural null builder returned no output; counts as pilot/gate failure, no retry.'))
   else:
    ind=certificate(ct,null,prod['permutation'],extra_pairs=protected);certs.append(dict(name=name+'_null',label=ind['label'],production=prod,independent=ind))
    if ind['label']!='NULL_CERTIFIED':plans.append(dict(name=name+'_null',kind='null',proposal=j,blocked=True,reason='Independent structural null certificate failed; no retry.'))
    else:write(G/'inputs'/f'{name}_null.json',dict(ciphertext=null,proposal=j));plans.append(dict(name=name+'_null',kind='null',proposal=j))
   plants.append(dict(name=name,source_book=books[i],source_seed=src['seed'],source_attempt=src['construction_attempt'],facts=f,input_sha256=sha(G/'inputs'/f'{name}.json'),answer_sha256=sha(G/'answers'/f'{name}.json')));clock(kind+'_generated',id=M.IDS[j],index=i)
 write(R/f'{kind.upper()}_LOWER_B_GENERATED997.json',dict(proposals=qs,plan=plans,plants=plants,source_recipe_sha256=sha(ROOT/'scripts/rsync997_lower_source.py'),no_encrypted_packet_retries=True))
 record_certs(kind,certs)

def solve(kind):
 assert not(R/f'{kind.upper()}_LOWER_B_OUTPUT_SEAL997.json').exists(),'NO_REPEAT_SOLVE'
 eng=Native();calls=[];seals=[]
 for p in read(R/f'{kind.upper()}_LOWER_B_GENERATED997.json')['plan']:
  name=p['name'];outpath=G/'outputs'/f'{name}.json'
  if p.get('blocked'):
   assert not outpath.exists();write(outpath,dict(blocked=True,complete=False,hits=[],reason=p['reason']));z=read(outpath)
  else:
   inp=read(G/'inputs'/f'{name}.json');z=eng.run(p['proposal'],inp['ciphertext'],outpath,1200)
  seals.append(dict(path=str(outpath.relative_to(ROOT)),sha256=sha(outpath)));calls.append(dict(name=name,proposal=p['proposal'],kind=p['kind'],keys=len(z['hits']),seed_count=sum(r['seed_count']for r in z.get('rows',[])),seconds=z.get('seconds',0),complete=z['complete'],blocked=p.get('blocked',False),output_sha256=sha(outpath)))
  write(R/f'{kind.upper()}_LOWER_B_CALLS997.json',dict(calls=calls));clock(kind+'_solved',name=name,keys=len(z['hits']))
 write(R/f'{kind.upper()}_LOWER_B_OUTPUT_SEAL997.json',dict(before_answer_reveal=True,rows=seals,procedural_only=True,all_outputs_sealed=True))

def grade(kind):
 assert not(R/f'{kind.upper()}_LOWER_B997.json').exists(),'NO_REGRADE'
 seal=read(R/f'{kind.upper()}_LOWER_B_OUTPUT_SEAL997.json');assert all(sha(ROOT/z['path'])==z['sha256']for z in seal['rows'])
 gen=read(R/f'{kind.upper()}_LOWER_B_GENERATED997.json');rows=[]
 for j in gen['proposals']:
  grades=[];nulls=[]
  for p in gen['plan']:
   if p['proposal']!=j:continue
   name=p['name'];z=read(G/'outputs'/f'{name}.json')
   if p['kind']=='null':nulls.append(dict(name=name,keys=len(z['hits']),complete=z['complete'],readable=0 if not z['hits']and z['complete']else None));continue
   inp=read(G/'inputs'/f'{name}.json');ans=read(G/'answers'/f'{name}.json');truth=ans['source']['plaintext'];recovered=z['selected_plaintext'];key=z['selected_key']
   assert V.source_replay(ans['source'])==1027
   assert V.encoder(j,ans['key'],truth)==inp['ciphertext']
   # Every legal survivor is checked independently by the separate literal rule.
   for hit in z['hits']:
    text=M.decode(j,hit,inp['ciphertext']);assert text is not None and V.encoder(j,hit,text)==inp['ciphertext']
   correct=sum(a==b for a,b in zip(flatten(truth),flatten(recovered)))if recovered is not None else 0
   replay=recovered is not None and V.encoder(j,key,recovered)==inp['ciphertext'];exact=correct==1027
   grades.append(dict(name=name,correct=correct,total=1027,accuracy=correct/1027,exact_plaintext=exact,qualifies=exact and replay and z['complete'],reencryption=replay,all_survivors_independently_reencrypted=True,selected_key=key,planted_key=ans['key'],legal_keys=len(z['hits']),residuals_certified=exact and replay,residual_count=1027-correct,unique_plaintext_in_complete_domain=len({digest(M.decode(j,k,inp['ciphertext']))for k in z['hits']})==1))
  count=sum(g['qualifies']for g in grades);null_ok=all(z['complete']and z['keys']==0 for z in nulls)
  label=('PILOT_PASS'if count==2 and null_ok else'PILOT_FAIL')if kind=='pilot'else('GATE_PASS'if count>=3 and null_ok else'GATE_FAIL')
  if not null_ok:label='LEGALITY_LOOSE'if any(z['keys']for z in nulls)else'NULL_CONTROL_FAILED'
  rows.append(dict(proposal=j,id=M.IDS[j],label=label,qualifying=count,exact=sum(g['exact_plaintext']for g in grades),grades=grades,nulls=nulls));clock(kind+'_graded',id=M.IDS[j],label=label,exact=rows[-1]['exact'])
 write(R/f'{kind.upper()}_LOWER_B997.json',dict(rows=rows,output_seal_sha256=sha(R/f'{kind.upper()}_LOWER_B_OUTPUT_SEAL997.json'),answers_after_cohort_seal=True,rule='Exact plaintext stronger rule; no failed-cohort retries.'))
if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':stage('stage3_pilot_freeze',freeze_pilot)
 else:stage('stage3_'+action+'_'+sys.argv[2],lambda:{'generate':generate,'solve':solve,'grade':grade}[action](sys.argv[2]))

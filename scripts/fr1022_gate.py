"""Four fresh Finnish form plants, unchanged1017gate law; seal then compare."""
from fr1022_common import *
from fr1022_preparation import entries
from fr1022_constructor import make_return,known
from fr1022_nulls import null904
from fr1022_plants import PAIRS
from fr1022_physical import encrypt,decode
from fr1022_pilot import fixed_input

def checkfreeze():
 f=read(R/'GATE1022.json');p=read(R/'FREEZE_PUSHED1022.json');assert p['pushed_before_plants']and p['freeze_sha256']==sha(R/'GATE1022.json')
 for n,h in f['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(ROOT/'scripts/fr1022_relation.cpp')==f['native_source_sha256']
 assert sha(G/f'engine_{f["consumer"]}')==f['engine_sha256']and sha(G/'null1022.dylib')==f['null_sha256']
 for A in[27,30]:assert sha(G/'tables'/f'{A}_M61_A4.actions')==f['tables'][str(A)]
 return f

def prepare(f):
 A=30;es=entries(A);eff=read(G/'EFFECTIVE_A30.json');real=[e for e in es if e['kind']=='real'];jobs=[];answers=[];certs=[]
 for i,book in enumerate(f['books']):
  check(315);rng=random.Random(1022300000+100*A+i);e=rng.choice(real);idx=next(z['rank']for z in eff if z['known']==known(e,A));source=(ROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
  ans,ct=make_return(e,source,A,1022310000+100*A+i);validate_framing(ct);ans.update(book=book['book'],hidden_index=idx,truth_entry=e['id'],return_conditioned=True)
  p=G/'answers'/f'GATE_A30_{i}.json';assert not p.exists();write(p,ans);answers.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  indices=sorted(rng.sample([z['rank']for z in eff if z['rank']!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
  for k in range(2):
   nul,cert=null904(ct,1022400000+100*A+4*i+k,PAIRS);assert nul is not None,cert;certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
  for tag,cipher in parents:
   for j in indices:jobs.append(dict(name=f'GATE_A30_{tag}_m{j:03}',tag=tag,plant=i,index=j,ct=cipher,known=eff[j]['known']))
 write(G/'GATE_JOBS1022.json',jobs);write(R/'GATE_INPUT_SEAL1022.json',dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['known']]))for j in jobs],sealed_before_calls=True));write(R/'GATE_NULL_CERTIFICATES1022.json',certs);return jobs

def witnesses(name):return[h for h in records(G/'outputs'/f'{name}.jsonl')if'q'in h]
def certificate(h,ans,ct):
 assert sorted(h['q'])==list(range(83))and h['w'][2:]==[0,0]and all(0<=a<30 for a in h['w'][:2]);assert list(map(len,h['text']))==L
 assert encrypt('M61_A4',h['w'],h['q'],h['text'],30)==ct and decode('M61_A4',h['w'],h['q'],ct,30)==h['text']
 assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],30)==ct
 residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
 return dict(status='CERTIFIED_COMPLETE_KEY_EQUIVALENCE'if residual else'EXACT',correct=1027-len(residual),total=1027,residual=residual,complete_legal_alternative_key=dict(w=h['w'],q=h['q']),same_ciphertext_sha256=digest(ct),all9_reencrypted=True)

def grade(jobs,rows,halt,used):
 seal=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];write(R/'GATE_OUTPUT_SEAL1022.json',dict(outputs=seal,digest=digest(seal),sealed_before_answer_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));grades=[];negs=[]
 for i in range(4):
  ans=read(G/'answers'/f'GATE_A30_{i}.json');hs=[dict(call=s['name'],**h)for s in rows if s['tag']==f'p{i}'for h in witnesses(s['name'])];hs.sort(key=lambda h:(h['w'],h['q']));cert=None
  if hs:cert=certificate(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']))
  neg=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])];negs+=neg
  grades.append(dict(plant=i,book=ans['book'],passed=bool(cert and cert['correct']>=1007),correct=cert['correct']if cert else 0,total=1027,certificate=cert,selected_call=hs[0]['call']if hs else None,keys=len(hs),negative_calls=len(neg),negative_caps=sum(not s['exhaustive']for s in neg),conditioning_attempts=ans['return_conditioning_attempts']))
 passing=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(negs)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negs)
 arm=dict(A=30,passed=passing,status='PASS'if passing else halt or'FAIL',complete=len(rows)==252,calls=len(rows),remaining_calls=252-len(rows),grades=grades,plant_passes=sum(g['passed']for g in grades),negative_calls=len(negs),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negs),negative_keys=sum(s['hits']for s in negs),negative_caps=sum(not s['exhaustive']for s in negs),all_caps=sum(not s['exhaustive']for s in rows),null_calls=sum(s['tag'].startswith('n')for s in rows),null_keys=sum(s['hits']for s in rows if s['tag'].startswith('n')),null_caps=sum(not s['exhaustive']for s in rows if s['tag'].startswith('n')),wall_seconds=used,rows_sha256=digest(rows));write(R/'GATE_RESULT1022.json',arm);return arm

def main():
 clock('stage3_gate_before');f=checkfreeze();start=time.monotonic();jobs=prepare(f);rows=[];halt=None;price=None;failed_blocks=0
 for j in jobs:
  used=time.monotonic()-start
  if used+300>2700 or elapsed()+300>f['gate_deadline_awake_seconds'] or elapsed()+300+1200>12000:halt='PRICING_OR_STAGE3_TIME_LIMIT';break
  ip=fixed_input(j,j['name']);s,hs=execute(j['name'],ip,variant=f['consumer'],A=30);rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s));write(G/'GATE_ROWS1022.json',rows);used=time.monotonic()-start
  if j['plant']==0 and len(rows)>=3 and used>=60 and used/len(rows)*252>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
  if len(rows)==63:
   price=dict(first_plant_calls=63,seconds=used,projected_gate_seconds=used*4,limit_seconds=2700,first_plant_keys=sum(s['hits']for s in rows if s['tag']=='p0'))
   if used*4>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
   if not any(s['hits']for s in rows if s['tag']=='p0'):halt='FIRST_PLANT_NO_RECOVERY';break
  if j['tag'].startswith('n')and(not s['exhaustive']or hs):halt='NULL_NEGATIVE_NOT_EXHAUSTIVE_EMPTY';break
  if len(rows)%63==0:
   i=j['plant'];failed_blocks+=not any(s['hits']for s in rows if s['tag']==f'p{i}')
   if failed_blocks>=2:halt='TWO_FAILED_POSITIVES';break
  if len(rows)%21==0:print('gate progress',len(rows),round(used,2),flush=True)
 used=time.monotonic()-start;price=price or dict(calls=len(rows),seconds=used,projected_gate_seconds=used/max(1,len(rows))*252,limit_seconds=2700,halt=halt);write(R/'GATE_PRICE1022.json',price);arm=grade(jobs,rows,halt,used);clock('stage3_gate_done',passed=arm['passed'],plants=arm['plant_passes'],calls=len(rows),caps=arm['all_caps'],status=arm['status'])
if __name__=='__main__':main()

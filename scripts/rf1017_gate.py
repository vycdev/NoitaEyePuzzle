"""Fresh synthetic relation-form owner gates; seal before grading."""
from rf1017_common import *
from rf1017_freeze import entries,effective
from rf1017_relation import known,make_return,run
from rf1017_nulls import null904
from rf1017_plants import PAIRS
from rf1017_physical import encrypt,decode

def checkfreeze():
 f=read(R/'GATE_FREEZE1017.json');p=read(R/'FREEZE_PUSHED1017.json');assert p['pushed_before_plants']and p['freeze_sha256']==sha(R/'GATE_FREEZE1017.json')
 for n,h in f['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(G/'relation_engine')==f['engine_sha256']and sha(G/'null1017.dylib')==f['null_sha256']
 for A in[27,30]:assert sha(G/'tables'/f'{A}_M61_A4.actions')==f['tables'][str(A)]
 return f

def witnesses(name):return [json.loads(s)for s in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()if '"q"'in s]

def certify(h,ans,ct,A):
 assert len(h['w'])==4 and h['w'][2:]==[0,0]and all(0<=x<A for x in h['w'][:2])and sorted(h['q'])==list(range(83))
 assert list(map(len,h['text']))==L and all(0<=a<A for b in h['text']for a in b)
 assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
 assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==ct
 residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],h['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]
 return dict(status='CERTIFIED_COMPLETE_KEY_EQUIVALENCE'if residual else'EXACT',correct=1027-len(residual),total=1027,residual=residual,complete_legal_alternative_key=dict(w=h['w'],q=h['q']),same_ciphertext_sha256=digest(ct),all9_reencrypted=True)

def prepare(A,books):
 es=entries(A);eff=effective(A);real=[e for e in es if e['kind']=='real'];jobs=[];answers=[];certs=[]
 for i,book in enumerate(books):
  rng=random.Random(1017300000+100*A+i);e=rng.choice(real);idx=next(z['rank']for z in eff if z['known']==known(e,A));source=(ROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
  ans,ct=make_return(e,source,A,1017310000+100*A+i);validate_framing(ct);ans.update(book=book['book'],hidden_index=idx,truth_entry=e['id'],return_conditioned=True)
  p=G/'answers'/f'GATE_A{A}_{i}.json';assert not p.exists();write(p,ans);answers.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  indices=sorted(rng.sample([z['rank']for z in eff if z['rank']!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
  for k in range(2):
   nul,cert=null904(ct,1017400000+100*A+4*i+k,PAIRS);assert nul is not None,cert;certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
  for tag,cipher in parents:
   for j in indices:jobs.append(dict(name=f'GATE_A{A}_{tag}_m{j:03}',tag=tag,plant=i,index=j,ct=cipher,known=eff[j]['known']))
 write(G/f'GATE_A{A}_jobs.json',jobs);write(R/f'GATE_INPUT_SEAL_A{A}_1017.json',dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['known']]))for j in jobs],sealed_before_calls=True));write(R/f'GATE_NULL_CERTIFICATES_A{A}_1017.json',certs);return jobs

def grade(A,jobs,rows,halt,seconds):
 seal=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];write(R/f'GATE_OUTPUT_SEAL_A{A}_1017.json',dict(outputs=seal,digest=digest(seal),sealed_before_answer_read=True));grades=[];negs=[]
 for i in range(4):
  ans=read(G/'answers'/f'GATE_A{A}_{i}.json');hs=[dict(call=s['name'],**h)for s in rows if s['tag']==f'p{i}'for h in witnesses(s['name'])];hs.sort(key=lambda h:(h['w'],h['q']));cert=None
  if hs:cert=certify(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']),A)
  neg=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])];negs+=neg
  grades.append(dict(plant=i,book=ans['book'],passed=bool(cert and cert['correct']>=1007),correct=cert['correct']if cert else 0,total=1027,certificate=cert,selected_call=hs[0]['call']if hs else None,keys=len(hs),negative_calls=len(neg),negative_caps=sum(not s['exhaustive']for s in neg),conditioning_attempts=ans['return_conditioning_attempts']))
 passing=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(negs)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negs)
 arm=dict(A=A,passed=passing,status='PASS'if passing else halt or'FAIL',complete=len(rows)==252,calls=len(rows),remaining_calls=252-len(rows),grades=grades,plant_passes=sum(g['passed']for g in grades),negative_calls=len(negs),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negs),negative_keys=sum(s['hits']for s in negs),negative_caps=sum(not s['exhaustive']for s in negs),all_caps=sum(not s['exhaustive']for s in rows),null_calls=sum(s['tag'].startswith('n')for s in rows),null_keys=sum(s['hits']for s in rows if s['tag'].startswith('n')),null_caps=sum(not s['exhaustive']for s in rows if s['tag'].startswith('n')),wall_seconds=seconds,rows_sha256=digest(rows));write(G/f'GATE_A{A}_rows.json',rows);return arm

def main():
 clock('stage2_before');f=checkfreeze();arms=[]
 for A in[30,27]:
  clock('stage2_alphabet_before',A=A);books=[b for b in f['books']if b['A']==A]
  if len(books)<4:arms.append(dict(A=A,passed=False,status='FEWER_THAN_FOUR_FRESH_BOOKS',calls=0));continue
  start=time.monotonic();jobs=prepare(A,books);rows=[];halt=None;price=None
  for j in jobs:
   used=time.monotonic()-start
   if used+f['cap_seconds']>2700 or elapsed()+f['cap_seconds']>7200:halt='PRICING_OR_STAGE2_TIME_LIMIT';break
   s,hs=run(j['name'],j['ct'],j['known'],A,cap=f['cap_seconds']);rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s));used=time.monotonic()-start
   if j['plant']==0 and len(rows)>=3 and used>=60 and used/len(rows)*252>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
   if len(rows)==63:
    price=dict(first_plant_calls=63,seconds=used,projected_gate_seconds=used*4,limit_seconds=2700,first_plant_keys=sum(s['hits']for s in rows if s['tag']=='p0'))
    if used*4>2700:halt='FIRST_PLANT_PRICE_EXCEEDS_45_MINUTES';break
    if not any(s['hits']for s in rows if s['tag']=='p0'):halt='FIRST_PLANT_NO_RECOVERY';break
   if s['tag']!=f'p{j["plant"]}'and(not s['exhaustive']or hs):halt='NEGATIVE_NOT_EXHAUSTIVE_EMPTY';break
   if len(rows)%21==0:print('gate progress',A,len(rows),round(used,2),flush=True)
  used=time.monotonic()-start;price=price or dict(calls=len(rows),seconds=used,projected_gate_seconds=used/max(1,len(rows))*252,limit_seconds=2700,halt=halt)
  write(R/f'PRICE_A{A}_1017.json',price);arm=grade(A,jobs,rows,halt,used);arms.append(arm);write(R/'GATE_RESULT1017.json',dict(arms=arms,authorized=[a['A']for a in arms if a['passed']]))
  clock('stage2_alphabet_done',A=A,passed=arm['passed'],plants=arm['plant_passes'],calls=len(rows),caps=arm['all_caps'],status=arm['status'])
 clock('stage2_checkpoint',authorized=[a['A']for a in arms if a['passed']])
if __name__=='__main__':main()

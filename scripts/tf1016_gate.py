"""New frozen form-conditioned tolerant puzzle gates; answers open after sealing."""
from tf1016_common import *
from tf1016_freeze import entries
from tf1016_errors import truecrib
from tf1016_plants import menu_plant,PAIRS
from tf1016_nulls import null904
from tf1016_search import call
from tf1016_packet import witnesses
from tf1016_certificate import certificate,passes

def checkfreeze():
 f=read(R/'GATE_FREEZE1016.json');p=read(R/'FREEZE_PUSHED1016.json')
 assert p['pushed_before_plants']and p['freeze_sha256']==sha(R/'GATE_FREEZE1016.json')
 for n,h in f['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(G/'engine')==f['engine_sha256']and sha(G/'null1016.dylib')==f['null_sha256']
 return f

def prepare(A,books):
 es=entries(A);real=[e for e in es if e['kind']=='real'];jobs=[];answers=[];certs=[]
 for i,book in enumerate(books):
  seed=1016300000+100*A+i;rng=random.Random(seed);e=rng.choice(real);idx=next(j for j,z in enumerate(es)if z['id']==e['id']);base=[[ABC[A].index(c)for c in s]for s in e['prefixes']]
  actual,edits=truecrib(base,A,1016350000+100*A+i);edited=dict(e,prefixes=[''.join(ABC[A][a]for a in b)for b in actual])
  src=(ROOT/book['path']).read_text();assert hashlib.sha256(src.encode()).hexdigest()==book['normalized_sha256']
  ans,ct=menu_plant(edited,src,A,1016310000+100*A+i);ans.update(book=book['book'],hidden_index=idx,truth_entry=e['id'],base_crib=base,true_crib=actual,edits=edits)
  p=G/'answers'/f'GATE_A{A}_{i}.json';assert not p.exists();write(p,ans);answers.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  indices=sorted(rng.sample([j for j in range(408)if j!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
  for k in range(2):
   nul,cert=null904(ct,1016400000+100*A+4*i+k,PAIRS);assert nul is not None,cert
   certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
  for tag,cipher in parents:
   for j in indices:jobs.append(dict(name=f'GATE_A{A}_{tag}_m{j:03}',tag=tag,plant=i,index=j,ct=cipher,crib=[[ABC[A].index(c)for c in s]for s in es[j]['prefixes']]))
 write(G/f'GATE_A{A}_jobs.json',jobs)
 write(R/f'GATE_INPUT_SEAL_A{A}_1016.json',dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']]))for j in jobs],sealed_before_calls=True))
 write(R/f'GATE_NULL_CERTIFICATES_A{A}_1016.json',certs)
 return jobs

def grade(A,jobs,rows,halt,seconds):
 seal=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];write(R/f'GATE_OUTPUT_SEAL_A{A}_1016.json',dict(outputs=seal,digest=digest(seal),sealed_before_answer_read=True))
 grades=[];negs=[];truthcaps=0
 for i in range(4):
  ans=read(G/'answers'/f'GATE_A{A}_{i}.json');hs=[]
  for s in rows:
   if s['tag']==f'p{i}':hs.extend(dict(call=s['name'],**h)for h in witnesses(G/'outputs'/(s['name']+'.jsonl')))
  hs.sort(key=lambda h:(h['w'],h['q']));cert=None
  if hs:
   ct=next(j['ct']for j in jobs if j['name']==hs[0]['call']);cert=certificate(hs[0],ans,ct,A)
  neg=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])];negs+=neg
  truthcaps+=sum(not s['exhaustive']and not s['hits']for s in rows if s['tag']==f'p{i}'and s['index']==ans['hidden_index'])
  grades.append(dict(plant=i,book=ans['book'],passed=bool(cert and passes(cert)),correct=cert['correct']if cert else 0,total=1027,exact=bool(cert and cert['status']=='EXACT'),certified_equivalent=bool(cert and cert['status']=='CERTIFIED_LEADING'),certificate=cert,selected_call=hs[0]['call']if hs else None,positive_keys=len(hs),negative_calls=len(neg),negative_keys=sum(s['hits']for s in neg),negative_caps=sum(not s['exhaustive']for s in neg)))
 passed=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(negs)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negs)and truthcaps==0
 arm=dict(A=A,passed=passed,status='PASS'if passed else halt or'FAIL',complete=len(rows)==252,calls=len(rows),remaining_calls=252-len(rows),grades=grades,plant_passes=sum(g['passed']for g in grades),negative_calls=len(negs),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negs),negative_caps=sum(not s['exhaustive']for s in negs),negative_keys=sum(s['hits']for s in negs),truth_empty_caps=truthcaps,total_keys=sum(s['hits']for s in rows),all_caps=sum(not s['exhaustive']for s in rows),null_calls=sum(s['tag'].startswith('n')for s in rows),null_keys=sum(s['hits']for s in rows if s['tag'].startswith('n')),null_caps=sum(not s['exhaustive']for s in rows if s['tag'].startswith('n')),wall_seconds=seconds,all_rows_sha256=digest(rows))
 write(G/f'GATE_A{A}_rows.json',rows);return arm

def main():
 clock('stage2_before');f=checkfreeze();arms=[]
 for A in [27,30]:
  clock('stage2_alphabet_before',A=A);books=[b for b in f['books']if b['A']==A]
  if len(books)<4:arms.append(dict(A=A,passed=False,status='FEWER_THAN_FOUR_FRESH_BOOKS',calls=0));continue
  start=time.monotonic();jobs=prepare(A,books);rows=[];halt=None
  for j in jobs:
   used=time.monotonic()-start
   if used+60>1800 or elapsed()+60>5700:halt='PRICING_OR_STAGE2_TIME_LIMIT';break
   s,h=call(j['name'],A,j['ct'],j['crib'],e=1,orth=True,cap=60)
   rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s))
   used=time.monotonic()-start
   if j['plant']==0 and len(rows)>=3 and used>=60 and used/len(rows)*252>1800:
    halt='FIRST_PLANT_PRICE_EXCEEDS_30_MINUTES';break
   if len(rows)==63:
    write(R/f'PRICE_A{A}_1016.json',dict(first_plant_calls=63,seconds=used,projected_gate_seconds=used*4,limit_seconds=1800,first_plant_witnesses=sum(s['hits']for s in rows if s['tag']=='p0')))
    if used*4>1800:halt='FIRST_PLANT_PRICE_EXCEEDS_30_MINUTES';break
    if not any(s['hits']for s in rows if s['tag']=='p0'):halt='FIRST_PLANT_NO_RECOVERY';break
   if len(rows)%21==0:print('progress',A,len(rows),round(used,2),flush=True)
  used=time.monotonic()-start
  if not(R/f'PRICE_A{A}_1016.json').exists():write(R/f'PRICE_A{A}_1016.json',dict(calls=len(rows),seconds=used,projected_gate_seconds=used/max(1,len(rows))*252,limit_seconds=1800,halt=halt))
  arm=grade(A,jobs,rows,halt,used);arms.append(arm);write(R/'GATE_RESULT1016.json',dict(arms=arms,authorized=[a['A']for a in arms if a['passed']]))
  clock('stage2_alphabet_done',A=A,passed=arm['passed'],plants=arm['plant_passes'],calls=len(rows),caps=arm['all_caps'],status=arm['status'])
 clock('stage2_checkpoint',authorized=[a['A']for a in arms if a['passed']])
if __name__=='__main__':main()

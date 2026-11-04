"""Four fresh Finnish form plants, unchanged1017gate law; seal then compare."""
from fl1024_common import *
from fl1024_entries import entries
from fl1024_constructor import make_return,known
from fl1024_nulls import null904
from fl1024_plants import PAIRS
from fl1024_physical import encrypt,decode
from fl1024_pilot import fixed_input

def checkfreeze():
 f=read(R/'GATE1024.json');p=read(R/'FREEZE_PUSHED1024.json');assert p['pushed_before_plants']and p['freeze_sha256']==sha(R/'GATE1024.json')
 for n,h in f['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(ROOT/'scripts/fl1024_relation.cpp')==f['native_source_sha256']
 assert sha(G/f'engine_{f["consumer"]}')==f['engine_sha256']and sha(G/'null1024.dylib')==f['null_sha256']
 for A in[27,30]:assert sha(G/'tables'/f'{A}_M61_A4.actions')==f['tables'][str(A)]
 return f

def prepare(f):
 A=30;es=entries(A);eff=read(G/'EFFECTIVE_A30.json');real=[e for e in es if e['kind']=='real'];jobs=[];answers=[];certs=[];partition={}
 for i,book in enumerate(f['books']):
  check(f['cap_seconds']+15);rng=random.Random(1024300000+100*A+i);e=rng.choice(real);idx=next(z['rank']for z in eff if z['known']==known(e,A));source=(ROOT/book['path']).read_text();assert hashlib.sha256(source.encode()).hexdigest()==book['normalized_sha256']
  ans,ct=make_return(e,source,A,1024310000+100*A+i);validate_framing(ct);ans.update(book=book['book'],hidden_index=idx,truth_entry=e['id'],return_conditioned=True);partition[str(i)]=idx
  p=G/'answers'/f'GATE_A30_{i}.json';assert not p.exists();write(p,ans);answers.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  indices=sorted(rng.sample([z['rank']for z in eff if z['rank']!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
  for k in range(2):
   nul,cert=null904(ct,1024400000+100*A+4*i+k,PAIRS);assert nul is not None,cert;certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
  for tag,cipher in parents:
   for j in indices:jobs.append(dict(name=f'GATE_A30_{tag}_m{j:03}',tag=tag,plant=i,index=j,ct=cipher,known=eff[j]['known']))
 write(G/'GATE_PARTITION1024.json',partition);write(G/'GATE_JOBS1024.json',jobs);write(R/'GATE_INPUT_SEAL1024.json',dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['known']]))for j in jobs],sealed_before_calls=True));write(R/'GATE_NULL_CERTIFICATES1024.json',certs);return jobs

def witnesses(name):return[h for h in records(G/'outputs'/f'{name}.jsonl')if'q'in h]
def certificate(h,ans,ct):
 from fl1024_certificate import certificate as cert
 result=cert(h,ans,ct,30)
 assert result['selected_reencrypts'] and result['planted_reencrypts']
 return result

def grade(jobs,rows,halt,used):
 seal=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];write(R/'GATE_OUTPUT_SEAL1024.json',dict(outputs=seal,digest=digest(seal),sealed_before_answer_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));grades=[];negs=[]
 for row in rows:
  ct=next(j['ct']for j in jobs if j['name']==row['name']);knowns=next(j['known']for j in jobs if j['name']==row['name'])
  for h in witnesses(row['name']):
   assert sorted(h['q'])==list(range(83))and h['w'][2:]==[0,0]and all(0<=a<30 for a in h['w'][:2]);assert list(map(len,h['text']))==L and all(0<=a<30 for body in h['text']for a in body)
   assert encrypt('M61_A4',h['w'],h['q'],h['text'],30)==ct and decode('M61_A4',h['w'],h['q'],ct,30)==h['text']
   assert all(a<0 or h['text'][b][t]==a for b,k in enumerate(knowns)for t,a in enumerate(k))
 for i in range(4):
  ans=read(G/'answers'/f'GATE_A30_{i}.json');assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],30)==next(j['ct']for j in jobs if j['tag']==f'p{i}');hs=[dict(call=s['name'],**h)for s in rows if s['tag']==f'p{i}'for h in witnesses(s['name'])];hs.sort(key=lambda h:(h['w'],h['q']));cert=None
  if hs:cert=certificate(hs[0],ans,next(j['ct']for j in jobs if j['name']==hs[0]['call']))
  neg=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])];negs+=neg
  grades.append(dict(plant=i,book=ans['book'],passed=bool(cert and cert['correct']>=1007 and cert['certified']),correct=cert['correct']if cert else 0,total=1027,certificate=cert,selected_call=hs[0]['call']if hs else None,keys=len(hs),negative_calls=len(neg),negative_caps=sum(not s['exhaustive']for s in neg),conditioning_attempts=ans['return_conditioning_attempts']))
 passing=len(rows)==252 and sum(g['passed']for g in grades)>=3 and len(negs)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negs)
 arm=dict(A=30,passed=passing,status='PASS'if passing else halt or'FAIL',complete=len(rows)==252,calls=len(rows),remaining_calls=252-len(rows),grades=grades,plant_passes=sum(g['passed']for g in grades),negative_calls=len(negs),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negs),negative_keys=sum(s['hits']for s in negs),negative_caps=sum(not s['exhaustive']for s in negs),all_caps=sum(not s['exhaustive']for s in rows),null_calls=sum(s['tag'].startswith('n')for s in rows),null_keys=sum(s['hits']for s in rows if s['tag'].startswith('n')),null_caps=sum(not s['exhaustive']for s in rows if s['tag'].startswith('n')),wall_seconds=used,rows_sha256=digest(rows));write(R/'GATE_RESULT1024.json',arm);return arm

def main():
 clock('stage3_gate_before');f=checkfreeze();start=time.monotonic();jobs=prepare(f);rows=[];halt=None
 # The controller gets the positive/negative partition at construction. The
 # native consumer receives only its declared ciphertext/form packet.
 partition=read(G/'GATE_PARTITION1024.json')
 pos=[next(j for j in jobs if j['tag']==f'p{i}'and j['index']==partition[str(i)])for i in range(4)]
 neg=[j for j in jobs if j not in pos];queue=pos+neg;empty_pos=0
 for j in queue:
  used=time.monotonic()-start;C=f['cap_seconds']
  if used+C>3600 or elapsed()+C>10500 or elapsed()+C+1200>12600:halt='60_MINUTE_OR_STAGE_BUDGET';break
  ip=fixed_input(j,j['name'],C);s,hs=execute(j['name'],ip,variant=f['consumer'],A=30,cap=C);rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s));write(G/'GATE_ROWS1024.json',rows)
  if len(rows)<=4:
   empty_pos+=not bool(hs)
   if empty_pos>=2:halt='TWO_FAILED_POSITIVES';break
  elif not s['exhaustive']or hs:clock('stage3_negative_failure_recorded',call=s['name'],status=s['status'],keys=len(hs))
  if len(rows)<=4 or len(rows)%21==0:clock('stage3_gate_checkpoint',calls=len(rows),positive_outputs=sum(bool(z['hits'])for z in rows[:4]),negative_calls=max(0,len(rows)-4))
 used=time.monotonic()-start;write(R/'GATE_PRICE1024.json',dict(calls=len(rows),seconds=used,limit_seconds=3600,halt=halt,first_plant_estimator=False));arm=grade(jobs,rows,halt,used);clock('stage3_gate_done',passed=arm['passed'],plants=arm['plant_passes'],calls=len(rows),caps=arm['all_caps'],status=arm['status'])
if __name__=='__main__':main()

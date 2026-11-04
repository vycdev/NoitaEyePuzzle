"""Fresh whole-text power pilot and crib-free numeric ladder; puzzle only."""
from nfn994_common import *
from nfn994_models import *
from nfn994_sources import make
from nfn994_nulls import null904
from nfn994_search import call,hits,seal,selected

def gen(stage,m,alpha,j,count):
 base={'pilot':994100000,'ladder':994200000,'gate':994500000}[stage];packets=[];receipts=[]
 for i in range(count):
  kind='document'if i<(1 if count==2 else 2)else'grammar';seed=base+10000*j+i;ans,ct=make(m,alpha,seed,kind,i)
  name=f'{stage}_{j}_{i}';ap=G/'answers'/(name+'.json');assert not ap.exists();write(ap,ans)
  packets.append((ct,ans['text']if stage=='pilot'else None));receipts.append(dict(name=name,seed=seed,kind=kind,source=ans['source'],answer_sha256=sha(ap),ciphertext_sha256=digest(ct),forks=36,passages=18))
 write(R/f'{stage.upper()}_INPUTS_{j}.json',dict(rows=receipts,answers_sealed_before_solving=True));return packets

def nulls(stage,j,i,ct):
 base={'pilot':994300000,'ladder':994400000,'gate':994700000}[stage];out=[];cert=[]
 for k in range(2):
  seed=base+10000*j+4*i+k;nu,ce=null904(ct,seed,PAIRS);out.append(nu);cert.append(ce)
 return out,cert

def pilot(m,alpha,j):
 n=len(ALPH[alpha]);clock('stage2_pilot_before',model=m,alpha=alpha);packets=gen('pilot',m,alpha,j,2);names=[];certs=[];stats=[]
 for i,(ct,pt)in enumerate(packets):
  nu,ce=nulls('pilot',j,i,ct);certs+=ce
  for kind,body in [('truth',ct)]+[(f'null{k}',body)for k,body in enumerate(nu)]:
   if body is None:continue
   name=f'pilot_{j}_{i}_{kind}';s,h=call(name,m,n,body,pt,60);names.append(name);stats.append(s)
 seal(names,R/f'PILOT_SEAL_{j}.json');rows=[]
 for i,(ct,pt)in enumerate(packets):
  name=f'pilot_{j}_{i}_truth';s=next(x for x in stats if x['name']==name);hs=hits(name);classes=set()
  observed=set(flatten(ct))
  for h in hs:classes.add((digest([action(m,tuple(h['w']),a,n)for a in range(n)]),tuple(h['q'][y]for y in sorted(observed))))
  neg=[x for x in stats if x['name'].startswith(f'pilot_{j}_{i}_null')];ok=s['exhaustive']and len(classes)==1 and bool(hs)and all(h['text']==pt for h in hs)and len(neg)==2 and all(x['exhaustive']and x['hits']==0 for x in neg)
  rows.append(dict(plant=i,key_classes=len(classes),exact=bool(hs)and all(h['text']==pt for h in hs),passed=ok,truth_status=s['status'],null_status=[x['status']for x in neg],null_keys=sum(x['hits']for x in neg)))
 result=dict(model=m,alpha=alpha,j=j,label='PILOT_PASS'if all(x['passed']for x in rows)else'PILOT_FAILS',rows=rows,calls=stats,null_certificates=certs)
 write(R/f'PILOT_{j}.json',result);clock('stage2_pilot_checkpoint',model=m,alpha=alpha,label=result['label']);return result

def ladder(m,alpha,j):
 n=len(ALPH[alpha]);clock('stage2_ladder_before',model=m,alpha=alpha);packets=gen('ladder',m,alpha,j,4);allnull=[];certs=[]
 for i,(ct,_)in enumerate(packets):
  nu,ce=nulls('ladder',j,i,ct);allnull.append(nu);certs+=ce
 write(R/f'LADDER_NULL_CERTIFICATES_{j}.json',dict(rows=certs))
 names=[];stats=[];stop=False
 # Needed answers are read only for prescribed supplied prefixes, never passed at0x.
 for ri,rung in enumerate([0,.5,1]):
  for i,(ct,_)in enumerate(packets):
   if rung:
    ans=read(G/'answers'/f'ladder_{j}_{i}.json');crib=[b[:math.floor(o*rung)]for b,o in zip(ans['text'],OPEN)]
   else:crib=[[]for _ in range(9)]
   for kind,body in [('truth',ct)]+[(f'null{k}',body)for k,body in enumerate(allnull[i])]:
    if body is None:continue
    name=f'ladder_{j}_r{ri}_{i}_{kind}';s,h=call(name,m,n,body,crib,60);names.append(name);stats.append(s)
    append(R/'LADDER_PROGRESS.jsonl',dict(j=j,rung=rung,plant=i,kind=kind,status=s['status'],keys=s['hits'],seconds=s['wall_seconds']))
    if kind!='truth'and h:stop=True;break
   if stop:break
  if stop:break
 seal(names,R/f'LADDER_SEAL_{j}.json');rows=[]
 for ri,rung in enumerate([0,.5,1]):
  grade=[]
  for i in range(4):
   s=next((x for x in stats if x['name']==f'ladder_{j}_r{ri}_{i}_truth'),None)
   if s is None:continue
   h=selected(hits(s['name']));answer=read(G/'answers'/f'ladder_{j}_{i}.json');correct=0 if h is None else sum(a==b for a,b in zip(flatten(h['text']),flatten(answer['text'])))
   neg=[x for x in stats if x['name'].startswith(f'ladder_{j}_r{ri}_{i}_null')]
   grade.append(dict(plant=i,correct=correct,exact=correct==1027,positive_complete=s['exhaustive'],status=s['status'],null_keys=sum(x['hits']for x in neg),null_empty=len(neg)==2 and all(x['exhaustive']and not x['hits']for x in neg)))
  rows.append(dict(rung=rung,exact=sum(x['exact']for x in grade),completed=sum(x['positive_complete']for x in grade),null_keys=sum(x['null_keys']for x in grade),nulls_empty=bool(grade)and len(grade)==4 and all(x['null_empty']for x in grade),rows=grade))
 zero=rows[0];label='N_LOOSE'if stop else'N_0X'if zero['exact']>=3 and all(x['nulls_empty']for x in rows)else'N_WALL'if zero['completed']<4 else'N_NOT_EXACT'
 result=dict(model=m,alpha=alpha,j=j,label=label,rows=rows,shortest_exact_rung=next((x['rung']for x in rows if x['exact']>=3),None),calls=stats,scope='finite caps are unresolved; null witnesses stop cell; zero-key exhaustive search required for null empty')
 write(R/f'LADDER_{j}.json',result);clock('stage2_ladder_checkpoint',model=m,alpha=alpha,label=label);return result

def fallback(cells):
 walls=[x for x in cells if x.get('label')=='N_WALL']
 if not walls:return None
 def rank(x):
  zero=x['rows'][0];calls=[s for s in x['calls']if '_r0_'in s['name']and s['name'].endswith('_truth')]
  return(-zero['completed'],-sum(s['words']for s in calls),x['j'])
 chosen=min(walls,key=rank);m,alpha,j=chosen['model'],chosen['alpha'],chosen['j'];n=len(ALPH[alpha]);clock('stage2_fallback_before',j=j);names=[];stats=[]
 for i in range(4):
  # Reuse exact sealed inputs; do not regenerate a new favorable cohort.
  for kind in ['truth','null0']:
   oldname=f'ladder_{j}_r0_{i}_{kind}';old=next(s for s in chosen['calls']if s['name']==oldname);args=list(map(float,(G/'inputs'/(oldname+'.in')).read_text().split()))
   # Original ciphertext is reconstructed from its packet serialization; no answers.
   z=list(map(int,args));pos=9
   for _ in range(4):le=z[pos];pos+=le+1
   pos+=83;ct=[]
   for _ in range(9):le,cl=z[pos:pos+2];pos+=2;ct.append(z[pos:pos+le]);pos+=le+cl
   name=f'fallback_{j}_{i}_{kind}';s,h=call(name,m,n,ct,[[]for _ in range(9)],300);stats.append(s);names.append(name)
 seal(names,R/'FALLBACK_SEAL994.json');grades=[]
 for i in range(4):
  s=next(x for x in stats if x['name']==f'fallback_{j}_{i}_truth');h=selected(hits(s['name']));ans=read(G/'answers'/f'ladder_{j}_{i}.json');correct=0 if h is None else sum(a==b for a,b in zip(flatten(h['text']),flatten(ans['text'])));grades.append(dict(plant=i,complete=s['exhaustive'],correct=correct,exact=correct==1027,status=s['status']))
 done=sum(x['complete']for x in grades);label='N_SLOW_0X'if done>=2 else'N_WALL_300';result=dict(j=j,model=m,alpha=alpha,label=label,completed=done,exact=sum(x['exact']for x in grades),rows=grades,calls=stats)
 write(R/'FALLBACK994.json',result)
 if done>=2:
  draft=dict(submitted=False,slot='lane3 after964 collection; not touched or queued here',task='Fresh owner-gated crib-free numeric Eye census',cell=dict(model=m,alpha=alpha),cap_seconds=300,owner_gate_required=True,nulls_required_empty=True,per_call_seconds=[s['wall_seconds']for s in stats],current_ladder_result=label)
  write(R/'REQUEST_DRAFT_994.json',draft)
 clock('stage2_fallback_checkpoint',label=label,completed=done);return result

def main():
 clock('stage2_before');controls=read(R/'CONTROLS994.json')['rows'];pilots=[];cells=[]
 for mi,m in enumerate(PRIORS):
  for ai,alpha in enumerate(ALPH):
   j=2*mi+ai
   if not any(x['model']==m and x['alpha']==alpha and x['status']=='PASS'for x in controls):continue
   # Optional A1 admitted only if its whole worst-case grid plus fallback fits.
   if m=='M61_A1'and(elapsed()+2160+2400>10000 or used()+2160+2400>10000):
    cells.append(dict(model=m,alpha=alpha,j=j,label='OPTIONAL_TIME_NOT_ADMITTED'));continue
   p=pilot(m,alpha,j);pilots.append(p)
   if p['label']=='PILOT_PASS':cells.append(ladder(m,alpha,j))
   else:cells.append(dict(model=m,alpha=alpha,j=j,label='PILOT_FAILS'))
   write(R/'STAGE2_CHECKPOINT994.json',dict(pilots=[{k:v for k,v in p.items()if k not in['calls','null_certificates']}for p in pilots],cells=[{k:v for k,v in x.items()if k!='calls'}for x in cells]))
 fb=fallback(cells)if not any(x['label']=='N_0X'for x in cells)else None
 write(R/'STAGE2_994.json',dict(cells=[{k:v for k,v in x.items()if k!='calls'}for x in cells],fallback=None if fb is None else{k:v for k,v in fb.items()if k!='calls'}));clock('stage2_checkpoint')
if __name__=='__main__':main()

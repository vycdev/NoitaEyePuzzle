"""One two-symbol-memory puzzle gear: change h when previous state is0."""
from st1081_engine import *
from st1081_nulls import plaintext,opening,lcp,canon
from st1081_sources import sources
from concurrent.futures import ThreadPoolExecutor

def tables(n=83,A=27):
 units=[v for v in range(1,n)if math.gcd(v,n)==1];out=[]
 for flag in [0,1]:
  out.append([[(s+(a+1)*pow(units[((s//7)%A+flag)%len(units)],-1,n))%n for a in range(A)]for s in range(n)])
 return out

def forward(q,pt,sig=None,n=83,A=27,fault=0):
 Ts=tables(n,A);sig=list(range(n))if sig is None else sig;out=[];s=prev=q
 for bi,r in enumerate(pt):
  if fault!=2 or bi==0:s=prev=q
  row=[]
  for a in r:
   nxt=Ts[prev==0][s][a]
   row.append(sig[s]if fault==1 else sig[nxt]);prev,s=s,nxt
  if fault==3:row[-1]=(row[-1]+1)%n
  out.append(row)
 return out

def msolve(ct,label,cap=120,n=83,A=27,limit=4096):
 clock('MEM2_before_call',label=label,cap=cap);Ts=tables(n,A);data='\n'.join(' '.join(map(str,r))for T in Ts for r in T)+'\n'+packet(ct);ip=G/'inputs'/f'{label}.txt';op=G/'outputs'/f'{label}.json';ip.write_text(data);start=time.monotonic()
 try:p=subprocess.run([str(G/'memory'),'TABLE','free',str(cap),str(limit),str(n),str(A)],input=data,text=True,capture_output=True,timeout=cap+20,check=True);obj=json.loads(p.stdout)
 except subprocess.TimeoutExpired:obj=dict(status='UNRESOLVED_EXTERNAL_CAP',witnesses=[])
 write(op,obj);call=dict(machine='MEM2',label=label,cap=cap,n=n,A=A,seconds=time.monotonic()-start,status=obj['status'],witnesses=len(obj['witnesses']),input=pin(ip),output=pin(op),binary=pin(G/'memory'),native=pin(G/'memory_native'))
 with(G/'MEMORY_CALLS1081.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 print('MEMORY_CALL',label,obj['status'],len(obj['witnesses']),round(call['seconds'],3),flush=True);return obj,call

def source(q,seed,corpus):
 pt,provenance=plaintext(seed,corpus);Ts=tables();rng=random.Random(seed+5000);ref=forward(q,pt)[0];joins=[];pt[1][29:32]=pt[0][29:32];pt[1][37:49]=pt[0][37:49]
 for start,end in [(24,29),(32,37)]:
  s=prev=q
  for a in pt[1][:start]:prev,s=s,Ts[prev==0][s][a]
  for attempt in range(10000):
   off=rng.randrange(len(corpus)-4);part=[ALPH.index(c)for c in corpus[off:off+5]]
   if start==24 and part[0]in [pt[0][24],pt[2][24]]:continue
   cur,pr=s,prev;em=[]
   for a in part:pr,cur=cur,Ts[pr==0][cur][a];em.append(cur)
   if em[-1]==ref[end-1]and all(a!=b for a,b in zip(em[:-1],ref[start:end-1]))and(pr==0)==(ref[end-2]==0):
    pt[1][start:end]=part;joins.append(dict(body=1,start=start,length=5,offset=off,attempts=attempt+1,rejoins_memory_predicate=True));break
  else:raise RuntimeError('Frozen10000memory prose bridge draws exhausted; no redraw')
 ct=forward(q,pt);mask=''.join('='if a==b else'!'for a,b in zip(ct[0][:49],ct[1][:49]));assert mask=='='*24+'!'*4+'='*4+'!'*4+'='*13 and opening_ok(ct)
 return pt,dict(base_windows=provenance,bridges=joins,law='1079verbatim5character bridge rule plus equality of the one-bit previous-state memory predicate after rejoin; no source/key/result redraw.')

def exclusion(pt,child):
 out=[]
 for q in range(83):
  physical=forward(q,pt);f={};iv={};bad=None
  for bi,(r,c)in enumerate(zip(physical,child)):
   for t,(s,y)in enumerate(zip(r,c)):
    if s in f and f[s]!=y:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_glyph=f[s],kind='function');break
    if y in iv and iv[y]!=s:bad=dict(q=q,body=bi,offset=t,physical=s,glyph=y,conflicting_state=iv[y],kind='injectivity');break
    f[s]=y;iv[y]=s
   if bad:break
  if bad is None:return None
  out.append(bad)
 return out

def null(parent,seed,pt=None):
 # Same1079block RNG and rejection criteria. Its truth-exclusion function is
 # replaced by literal two-symbol-memory encryption over all83resets.
 import st1081_nulls as law
 orig=law.exclusion;law.exclusion=lambda m,truth,child:exclusion(truth,child)
 try:return law.make_null('MEM2',parent,seed,truth=pt)
 finally:law.exclusion=orig

def controls():
 clock('stage3_controls_before');rows=[]
 for n in [7,8]:
  A=3;rng=random.Random(1081004000+n);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A)for _ in range(25)]for _ in range(2)];ct=forward(q,pt,sig,n,A);obj,call=msolve(ct,f'MEM2_reduced{n}',cap=120,n=n,A=A);classes=set();legal=0;Ts=tables(n,A);Ds=[[{v:a for a,v in enumerate(r)}for r in T]for T in Ts]
  for sigma in itertools.permutations(range(n)):
   pos=[0]*n
   for x,y in enumerate(sigma):pos[y]=x
   for qq in range(n):
    text=[];ok=True
    for r in ct:
     s=prev=qq;row=[]
     for y in r:
      nxt=pos[y];a=Ds[prev==0][s].get(nxt)
      if a is None:ok=False;break
      row.append(a);prev,s=s,nxt
     if not ok:break
     text.append(tuple(row))
    if ok:classes.add(tuple(text));legal+=1
  actual={tuple(map(tuple,w['text']))for w in obj['witnesses']};assert obj['status']=='COMPLETE'and actual==classes,(n,obj['status'],len(actual),len(classes));rows.append(dict(n=n,A=A,all_namings=math.factorial(n),all_resets=n,legal_keys=legal,classes=len(classes),exact_complete_set_match=True,call=call))
 rng=random.Random(1081004100);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=forward(q,pt,sig);faults=[forward(q,pt,sig,fault=f)!=ct for f in [1,2,3]];assert all(faults);fp=G/'outputs/MEM2_roundtrip.json';write(fp,dict(key=q,naming=sig,plaintext=pt,ciphertext=ct));obj,call=msolve(ct,'MEM2_price',cap=120);write(R/'MEM2_CONTROLS1081.json',dict(reduced=rows,semantic_faults=faults,full_roundtrip=pin(fp),price=call));return call

def freeze():
 clock('stage3_freeze_before');write(R/'MEM2_FREEZE1081.json',dict(before_any_fresh_memory_plant=True,law='h(s,previous)=1+((floor(s/7)+I(previous==0))mod27); s_next=s+(a+1)/hmod83, then emit. At each body both states reset toq; after emission previous=s_old. All83commonq; arbitrary83glyph bijection.',paid_keys=83,paid_bits=math.log2(83),free_naming='83!names excluded from paid cost as1079; unused completions canonical.',identifiability='Memory modifies theCYL7base only when the second-to-last physical state is0. Choose which observed glyph names0 (or unobserved), and whetherq=0. This makes every observed transition a known base/alternate graph arc. Exact global embedding plus literal pair-state replay enumerates every naming/reset; duplicate full plaintexts quotient equivalent keys. No uniqueness claim; nearCYL7rigidity forecasts usable recovery, checked prospectively.',source='1079source/join/windows; bridge must also rejoin the previous==0predicate. One key/book draw, max10000verbatim5char bridge windows, no result redraw.',null='1079post-opening4block permutations, same geometry/signature tests; literal pair-state all83reset parenttruth-exclusion certificates replace memoryless encryption. Four matched pilot/gate nulls and fourEye-parentnulls. Any nonempty or capped null blocks; >=2emittingNULL_LOOSE.',seeds={'pilot':1081500000,'gate':1081510000,'eye_null':1081590000},selector='A27_V3_PIN1075 fourgrammaximum, then(q,naming,text), no language pruning',caps=dict(seconds=120,classes=4096),owner_rule=read(R/'FIXED_FREEZE1081.json')['owner_rule'],files=[pin(ROOT/'scripts/st1081_memory.cpp'),pin(ROOT/'scripts/st1081_memory.py'),pin(ROOT/'scripts/st1081_memory_build.py'),pin(G/'memory_native')],eye='Only freshpilot>=3/4thenfreshgate>=3/4, allnullssilent; syntheticcompleteprice<1800seconds, fourparentnulls, onefrozencensus, sealbeforetextreview.'));checkpoint('freeze one bounded two-symbol-memory variant before pilot plants')
 price=controls();write(R/'MEM2_IMPLEMENTATION1081.json',dict(before_power_plants=True,controls=pin(R/'MEM2_CONTROLS1081.json'),price=price,cap_seconds=120,storage_cap=4096));checkpoint('qualify and price memory graph reduction before fresh plants')

def prepare(co):
 books=sources('MEM2','free',co);cases=[]
 for i,b in enumerate(books):
  ss=(1081500000 if co=='pilot'else 1081510000)+i;q=random.Random(ss).randrange(83);pt,prov=source(q,ss,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(ss+3000).shuffle(sig);ct=forward(q,pt,sig);child,cert=null(ct,ss+1000,pt);base=G/'MEM2'/co;ip=base/f'plant{i}.json';ap=base/f'answer{i}.json';np=base/f'null{i}.json';cp=R/f'MEM2_{co}_NULLCERT{i}_1081.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=q,naming=sig,plaintext=pt,book=b['book'],source_provenance=prov));write(np,dict(ciphertext=child));write(cp,cert);cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np),certificate=pin(cp)))
 return cases

def cohort(co):
 clock('stage3_'+co+'_before');cases=prepare(co);write(R/f'MEM2_{co}_INPUT_SEAL1081.json',dict(cases=cases,before_solving=True));checkpoint(f'MEM2 seal {co} inputs');tasks=[(c,k)for c in cases for k in ['plant','null']]
 model()
 def work(t):
  c,k=t;ct=read(ROOT/c[k]['path'])['ciphertext'];o,call=msolve(ct,f'MEM2_{co}_{k}{c["i"]}');w,s=select(o);p=G/'outputs'/f'MEM2_{co}_{k}{c["i"]}_select.json';write(p,dict(selected=w,score=s));return dict(i=c['i'],kind=k,call=call,selection=pin(p))
 with ThreadPoolExecutor(max_workers=2)as pool:calls=list(pool.map(work,tasks))
 seal=R/f'MEM2_{co}_OUTPUT_SEAL1081.json';write(seal,dict(calls=calls,all_outputs_before_answers=True));checkpoint(f'MEM2 seal {co} outputs before answers');pushed(seal);rows=[]
 for c in cases:
  pc=next(v for v in calls if v['i']==c['i']and v['kind']=='plant');nc=next(v for v in calls if v['i']==c['i']and v['kind']=='null');o=read(ROOT/pc['call']['output']['path']);nu=read(ROOT/nc['call']['output']['path']);a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];tr=a['plaintext'];texts={tuple(map(tuple,v['text']))for v in o['witnesses']};present=tuple(map(tuple,tr))in texts;correct=sum(x==y for r,s in zip(tr,w['text'])for x,y in zip(r,s))if w else 0;complete=o['status']=='COMPLETE';cert=complete and present and bool(w)and forward(w['key'],w['text'],w['naming'])==ct and forward(a['key'],tr,a['naming'])==ct;unique=len(texts)==1;rank=None
  if complete and present:
   scores={tuple(map(tuple,v['text'])):score(v)for v in o['witnesses']};ts=scores[tuple(map(tuple,tr))];rank=1+sum(v>ts for v in scores.values())
  residual=[dict(body=i,offset=j,truth=x,selected=y)for i,(r,s)in enumerate(zip(tr,w['text']))for j,(x,y)in enumerate(zip(r,s))if x!=y]if w else[];rows.append(dict(i=c['i'],correct=correct,success=cert and correct>=.98*sum(L)and(not unique or correct==sum(L)),complete=complete,classes=len(texts)if complete else None,saved_classes=len(texts),true_class_present=present,true_class_rank=rank,residuals_certified=cert,residuals=residual if cert else[],null_silent=nu['status']=='COMPLETE'and not nu['witnesses'],null_witnesses=len(nu['witnesses']),seconds=pc['call']['seconds']))
 success=sum(v['success']for v in rows);result=dict(machine='MEM2',cohort=co,successes=success,passed=success>=3 and all(v['null_silent']for v in rows),rows=rows);write(R/f'MEM2_{co}_GRADE1081.json',result);checkpoint(f'MEM2 {co} owner grade{success}/4');return result

def eye():
 from st1081_eye import load_eye
 clock('stage3_eye_before');gp=R/'MEM2_gate_GRADE1081.json';pushed(gp);assert read(gp)['passed'];assert not(R/'MEM2_EYE_ACCESS1081.json').exists();price=read(R/'MEM2_IMPLEMENTATION1081.json')['price']
 if price['status']!='COMPLETE'or price['seconds']>=1800:
  write(R/'REQUEST_DRAFT_1081_READY_MEM2.json',dict(submitted=False,price=price));checkpoint('MEM2 unsubmitted expensive request draft');return
 write(R/'MEM2_EYE_FREEZE1081.json',dict(before_packet_access=True,gate=pin(gp),price=price,cap_seconds=120,storage_cap=4096,runs=1,packet_sha256=PACKET_SHA));checkpoint('freeze single authorized memory Eye census');ct,ap=load_eye();write(R/'MEM2_EYE_ACCESS1081.json',dict(status='STARTED',runs=0,**ap));ns=[]
 for i in range(4):
  child,cert=null(ct,1081590000+i);obj,call=msolve(child,f'MEM2_eye_null{i}');cp=R/f'MEM2_EYE_NULLCERT{i}_1081.json';cert['whole_memory_family_empty_exhaustion']=call if obj['status']=='COMPLETE'and not obj['witnesses']else None;write(cp,cert);ns.append(dict(call=call,certificate=pin(cp)))
 write(R/'MEM2_EYE_NULL_SEAL1081.json',dict(nulls=ns,before_parent=True));checkpoint('seal four memory Eye-parent nulls')
 if any(v['call']['status']!='COMPLETE'or v['call']['witnesses']for v in ns):
  write(R/'MEM2_EYE1081.json',dict(verdict='PARENT_BLOCKED_BY_NULLS',eye_keys=None,eye_seconds=None));return
 obj,call=msolve(ct,'MEM2_eye_parent');seal=R/'MEM2_EYE_KEY_SEAL1081.json';write(seal,dict(call=call,sealed_before_text_review=True));checkpoint('seal sole memory Eye key set');pushed(seal)
 from st1081_readability import features,model
 review=[]
 for w in obj['witnesses']:
  assert forward(w['key'],w['text'],w['naming'])==ct;rs=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);words=' '.join(rs).split();review.append(dict(witness=w,text=rs,card=card,word_review=dict(words=len(words),known_training_words=sum(z in model()['counts']for z in words))));print('MEM2 LEGAL EYE CLASS\n'+'\n'.join(rs),flush=True)
 rp=G/'outputs/MEM2_eye_review.json';write(rp,dict(classes=review));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not review else'LEGAL_TEXT',eye_keys=len(review)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp),readable_v3=sum(v['card']['accepted_v3']for v in review));write(R/'MEM2_EYE1081.json',result);write(R/'MEM2_EYE_ACCESS1081.json',dict(status='COMPLETE',runs=1,**ap));checkpoint(f'MEM2 Eye result {result["verdict"]}')

def main():
 clock('stage3_start');assert not(G/'STAGE2_RUNNING').exists(),'Stage3skipped whileStage2running';freeze();p=cohort('pilot')
 if p['passed']:
  g=cohort('gate')
  if g['passed']:eye()
 clock('stage3_complete');checkpoint('two-symbol-memory stage complete')
if __name__=='__main__':main()

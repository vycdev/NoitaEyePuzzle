from sp1083_engine import *
from sp1083_selector import train,score,select,review
from concurrent.futures import ThreadPoolExecutor
COMBOS=[(m,k)for k in ['FI29','EN32']for m in ['CYL7','MATRIX9','P']]
def solve_arm(ct,arm,kind,label,cap,limit):
 A=len(ALPHABETS[kind])
 if arm in ['H27','C82']:return run(ct,arm,label,cap=cap,limit=limit,A=A)
 if arm!='P':return run(ct,arm,label,cap=cap,limit=limit,A=A,fixed=table(arm,A=A))
 clock('P_union_before',label=label,cap=cap);tick=time.monotonic();allw={};calls=[];status='COMPLETE'
 for k in range(5,13):
  remaining=cap-(time.monotonic()-tick)
  if remaining<.01:status='UNRESOLVED_TIME';break
  obj,call=run(ct,'P',f'{label}_k{k}',cap=remaining,limit=limit,A=A,fixed=table(f'P{k}',A=A));calls.append(call)
  for w in obj['witnesses']:
   key=tuple(map(tuple,w['text']))
   if key not in allw:w['parameter_k']=k;allw[key]=w
  if obj['status']!='COMPLETE':status=obj['status'];break
  if len(allw)>limit:status='UNRESOLVED_STORAGE';break
 obj=dict(status=status,witnesses=list(allw.values()),component_calls=calls);ip=G/'inputs'/f'{label}.json';op=G/'outputs'/f'{label}.json';write(ip,dict(ciphertext=ct));write(op,obj);call=dict(arm=arm,label=label,n=83,A=A,cap=cap,storage_cap=limit,status=status,seconds=time.monotonic()-tick,classes=len(allw)if status=='COMPLETE'else None,saved_classes=len(allw),input=pin(ip),output=pin(op),component_calls=calls)
 with(G/'UNION_CALLS1083.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 return obj,call
def settings(arm,kind):
 f=read(R/'UNKNOWN_IMPLEMENTATION1083.json'if arm in ['H27','C82']else R/'WIDE_ALPHABETS_FREEZE1083.json');return f['cap_seconds'],f['storage_classes']
def tag(arm,kind):return arm+'_'+kind
def prepare(arm,kind,co):
 t=tag(arm,kind);dest=R/f'{t}_{co}_INPUT_SEAL1083.json'
 if dest.exists():return read(dest)['cases']
 books=sources(kind,f'{t}_{co}');cases=[];A=len(ALPHABETS[kind]);base_seed=(1083100000+20000*(arm=='C82'))if arm in ['H27','C82']else 1083400000+100000*COMBOS.index((arm,kind))
 for i,b in enumerate(books):
  ss=base_seed+(10000 if co=='gate'else 0)+i;rng=random.Random(ss)
  if arm in ['H27','C82']:hs=[rng.randrange(1,28 if arm=='H27'else 83)for _ in range(83)];cs=[pow(h,-1,83)for h in hs];T=[[(s+(a+1)*cs[s])%83 for a in range(A)]for s in range(83)];k=None
  else:
   k=rng.choice(list(range(5,13)))if arm=='P'else None;T=table(f'P{k}'if k else arm,A=A);cs=[(r[0]-s)%83 for s,r in enumerate(T)]
  q=rng.randrange(83);corpus=(ROOT/b['normalized']['path']).read_text();pt,prov=source_join(T,q,ss,corpus,ALPHABETS[kind]);sig=list(range(83));random.Random(ss+3000).shuffle(sig);w=dict(key=q,naming=sig,c=cs)
  if k:w['parameter_k']=k
  ct=forward(w,pt);base=G/t/co;ip=base/f'plant{i}.json';ap=base/f'answer{i}.json';write(ip,dict(ciphertext=ct));write(ap,dict(witness=w,plaintext=pt,book=b['book'],source_provenance=prov));ns=[]
  for j in range(2 if co=='pilot'else 1):
   ssn=ss+1000*(j+1);child,cert=make_null(T,ct,ssn,truth=pt);strong=edge_conflict(pt,child);assert strong,'Frozen null lacks whole-family two-edge certificate; no outcome redraw';verify(pt,child,strong);cert['whole_family_two_edge_exclusion']=strong;np=base/f'null{i}_{j}.json';cp=R/f'{t}_{co}_NULLCERT{i}_{j}_1083.json';write(np,dict(ciphertext=child));write(cp,cert);ns.append(dict(seed=ssn,input=pin(np),certificate=pin(cp)))
  cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(ip),answer=pin(ap),nulls=ns))
 return cases

def cohort(arm,kind,co):
 t=tag(arm,kind);grade=R/f'{t}_{co}_GRADE1083.json'
 if grade.exists():return read(grade)
 clock('cohort_prepare',arm=arm,kind=kind,cohort=co);cap,limit=settings(arm,kind);train(kind);pushed(R/'UNKNOWN_IMPLEMENTATION1083.json'if arm in ['H27','C82']else R/'WIDE_ALPHABETS_FREEZE1083.json');cases=prepare(arm,kind,co);ins=R/f'{t}_{co}_INPUT_SEAL1083.json';write(ins,dict(arm=arm,kind=kind,cohort=co,cases=cases));checkpoint(f'{t} seal fresh{co}inputs before solving');tasks=[]
 for c in cases:
  tasks.append((c['i'],'plant',c['plant']));tasks.extend((c['i'],f'null{j}',v['input'])for j,v in enumerate(c['nulls']))
 def work(task):
  i,k,p=task;ct=read(ROOT/p['path'])['ciphertext'];obj,call=solve_arm(ct,arm,kind,f'{t}_{co}_{k}_{i}',cap,limit);w,s=select(obj,kind);sp=G/'outputs'/f'{t}_{co}_{k}_{i}_select.json';write(sp,dict(selected=w,score=s));return dict(i=i,kind=k,call=call,selection=pin(sp))
 with ThreadPoolExecutor(max_workers=2)as pool:calls=list(pool.map(work,tasks))
 seal=R/f'{t}_{co}_OUTPUT_SEAL1083.json';write(seal,dict(calls=calls,all_outputs_and_selections_before_answers=True));checkpoint(f'{t} seal{co}outputs before revealing answers');pushed(seal);rows=[]
 for c in cases:
  pc=next(v for v in calls if v['i']==c['i']and v['kind']=='plant');obj=read(ROOT/pc['call']['output']['path']);w=read(ROOT/pc['selection']['path'])['selected'];ans=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];truth=ans['plaintext'];texts={tuple(map(tuple,v['text']))for v in obj['witnesses']};present=tuple(map(tuple,truth))in texts;complete=obj['status']=='COMPLETE';correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))if w else 0;rank=None
  if complete and present:
   vals={tuple(map(tuple,v['text'])):score(v,kind)for v in obj['witnesses']};ts=vals[tuple(map(tuple,truth))];rank=1+sum(s>ts for s in vals.values())
  reen=bool(w)and forward(w,w['text'])==ct;trueen=forward(ans['witness'],truth)==ct;cert=complete and present and reen and trueen;unique=len(texts)==1;res=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if w else[]
  rows.append(dict(i=c['i'],book=c['book'],status=obj['status'],complete_classes=len(texts)if complete else None,saved_classes=len(texts),true_class_present=present,true_class_rank=rank,correct=correct,total=sum(L),success=cert and correct>=.98*sum(L)and(not unique or correct==sum(L)),residuals_certified=cert,residuals=res if cert else[],selected_reencrypts=reen,planted_reencrypts=trueen,seconds=pc['call']['seconds'],search=pc['call'].get('search',{})))
 nullcalls=[v['call']for v in calls if v['kind']!='plant'];em=sum(v['saved_classes']>0 for v in nullcalls);silent=all(v['status']=='COMPLETE'and v['saved_classes']==0 for v in nullcalls);success=sum(v['success']for v in rows);passed=success>=3 and silent;result=dict(arm=arm,kind=kind,cohort=co,passed=passed,successes=success,null_emissions=em,nulls=len(nullcalls),null_unresolved=sum(v['status']!='COMPLETE'for v in nullcalls),rows=rows,verdict='NULL_LOOSE'if em>=2 else'PASS'if passed else'UNRESOLVED'if any(v['status']!='COMPLETE'for v in rows)or not silent else'OWNER_GATE_FAIL');write(grade,result);checkpoint(f'{t}{co}{result["verdict"]}');return result

def price_freeze():
 clock('stage1_price_before');assert read(R/'REDUCED_CONTROLS1083.json');assert read(R/'RESTRICTED_EYE_CONTROLS1083.json');rows=[]
 for j,arm in enumerate(['H27','C82']):
  rng=random.Random(1083001000+j);hs=[rng.randrange(1,28 if arm=='H27'else 83)for _ in range(83)];sig=list(range(83));rng.shuffle(sig);w=dict(key=rng.randrange(83),naming=sig,c=[pow(h,-1,83)for h in hs]);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=forward(w,pt);obj,call=run(ct,arm,f'price_{arm}',cap=60,limit=4096);p=G/'outputs'/f'price_{arm}_truth.json';write(p,dict(witness=w,plaintext=pt,ciphertext=ct));rows.append(dict(call=call,truth=pin(p)))
 write(R/'UNKNOWN_PRICE1083.json',dict(rows=rows,before_power_plants=True));write(R/'UNKNOWN_IMPLEMENTATION1083.json',dict(before_power_plants=True,arms=['H27','C82'],cap_seconds=180,storage_classes=4096,storage_bytes=536870912,price=pin(R/'UNKNOWN_PRICE1083.json'),files=[pin(ROOT/p)for p in ['scripts/sp1083_star.cpp','scripts/sp1083_engine.py','scripts/sp1083_campaign.py','scripts/sp1083_source.py','scripts/sp1083_models.py','scripts/sp1083_common.py']]+[pin(G/'star')],gauge=read(ROOT/'results/steptable_1081_20261105/UNKNOWN_ARMS_FREEZE1081.json')['gauge'],propagation='Joint(state,h)domains per glyph; whole outgoing star injective letter/successor matching; reverse support across in-stars and step-aware reciprocal-edge supports; global naming Hall; reset star plus shared step on equality; largest outstar first; first searchglyph(largestoutstar,leastglyph tie)state0 and C82h1; same1081affinequotient with a different deterministic anchor. Language ranks complete plaintext classes after legality only.',forecast='Sparse outstars can admit many distinct texts. Stronger propagation may still cap; incomplete counts/ranksUNKNOWN. Two emittingnullsNULL_LOOSE; zero saved on a cap never rejection.',source='Unchanged SOURCE_JOIN_FREEZE1079, fresh disjoint English prose per arm/cohort; no answers in search.',nulls='8pilot blocklaw nulls with literal twoedge family-wide parent exclusion;4freshgate nulls. Allnulls must completeempty.',owner_rule=read(R/'PINS1083.json')['owner_rule'],power='>=3/4ownerpasses and all8nullscompleteempty=>freshsealedgate;passedgate=>fourEye-parentnulls thenoneexhaustiveEyeifprice<1800s,otherwise unsubmittedREQUEST_DRAFT_1083_READY.',seeds='H27pilot1083100000+i,C82pilot1083120000+i;gate+10000,naming+3000,null+1000*(j+1)',sealing='Same executor procedural separation. Inputs/answers pinned and pushed before solving; outputs/selections pushed before answers reopen.'))
 train('A27');clock('stage1_cap_frozen',cap=180,classes=4096);checkpoint('price both arms and freeze180second star power checks')
def unknown_main():
 for arm in ['H27','C82']:
  p=cohort(arm,'A27','pilot')
  if p['passed']:
   g=cohort(arm,'A27','gate')
   if g['passed']:eye(arm,'A27')
 clock('stage1_complete');checkpoint('complete both outgoing-star power checks')
def eye(arm,kind):
 from sp1083_eye import load_eye
 t=tag(arm,kind);clock('eye_before',arm=arm,kind=kind);gp=R/f'{t}_gate_GRADE1083.json';pushed(gp);assert read(gp)['passed'];assert not(R/f'{t}_EYE_ACCESS1083.json').exists();cap,limit=settings(arm,kind);price=max(v['seconds']for v in read(gp)['rows'])
 if price>=1800:
  write(R/f'REQUEST_DRAFT_1083_READY_{t}.json',dict(submitted=False,gate=pin(gp),price_seconds=price));checkpoint(f'{t}unsubmitted price request draft');return
 seed=1083980000+100*(COMBOS.index((arm,kind))if arm not in ['H27','C82']else 20+(arm=='C82'));write(R/f'{t}_EYE_FREEZE1083.json',dict(before_packet_access=True,gate=pin(gp),packet_sha256=PACKET_SHA,cap_seconds=cap,storage_classes=limit,runs=1,nullseeds=[seed+i for i in range(4)],alphabet=ALPHABETS[kind],naming='All83!namings,unusedcompletionsquotiented',price_seconds=price));checkpoint(f'{t}freeze single authorized Eye census');ct,ap=load_eye();access=R/f'{t}_EYE_ACCESS1083.json';write(access,dict(status='STARTED',runs=0,**ap));ns=[]
 for i in range(4):
  child,cert=make_null(table('CYL7',A=len(ALPHABETS[kind])),ct,seed+i);obj,call=solve_arm(child,arm,kind,f'{t}_eye_null{i}',cap,limit);cert['complete_empty_exclusion']=call if obj['status']=='COMPLETE'and not obj['witnesses']else None;cp=R/f'{t}_EYE_NULLCERT{i}_1083.json';write(cp,cert);ns.append(dict(call=call,certificate=pin(cp)))
 write(R/f'{t}_EYE_NULL_SEAL1083.json',dict(nulls=ns,before_parent=True));checkpoint(f'{t}seal four Eye-parent nulls')
 if any(v['call']['status']!='COMPLETE'or v['call']['saved_classes']for v in ns):
  write(R/f'{t}_EYE1083.json',dict(verdict='PARENT_BLOCKED_BY_NULLS',eye_keys=None,eye_seconds=None));return
 obj,call=solve_arm(ct,arm,kind,f'{t}_eye_parent',cap,limit);sp=R/f'{t}_EYE_KEY_SEAL1083.json';write(sp,dict(call=call,sealed_before_text_review=True));checkpoint(f'{t}seal sole Eye class set before review');pushed(sp);rev=[]
 for w in obj['witnesses']:
  assert forward(w,w['text'])==ct;card=review(w,kind);rev.append(card);print('LEGAL EYE CLASS',t,'\n'+'\n'.join(card['text']),flush=True)
 rp=G/'outputs'/f'{t}_eye_review.json';write(rp,dict(classes=rev));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not rev else'LEGAL_TEXT',eye_keys=len(rev)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp));write(R/f'{t}_EYE1083.json',result);write(access,dict(status='COMPLETE',runs=1,**ap));checkpoint(f'{t}Eye{result["verdict"]}')
def wide_main():
 for arm,kind in COMBOS:
  elapsed=clock('wide_combination_before',arm=arm,kind=kind)
  if elapsed>=9900:write(R/f'{tag(arm,kind)}_SKIP1083.json',dict(reason='Combination notstartedby2:45',awake_seconds=elapsed));continue
  p=cohort(arm,kind,'pilot')
  if p['passed']:
   g=cohort(arm,kind,'gate')
   if g['passed']:eye(arm,kind)
 clock('stage2_complete');checkpoint('complete wider alphabet fixed-table campaigns')
if __name__=='__main__':
 {'price':price_freeze,'unknown':unknown_main,'wide':wide_main}[sys.argv[1]]()

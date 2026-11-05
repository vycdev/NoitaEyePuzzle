from st1081_unknown import *
from st1081_sources import sources
from st1081_certificates import edge_conflict,verify
from concurrent.futures import ThreadPoolExecutor

def prepare(arm,cohort):
 existing=R/f'{arm}_{cohort}_INPUT_SEAL1081.json'
 if existing.exists():return read(existing)['cases']
 books=sources(arm,'free',cohort);cases=[]
 for i,b in enumerate(books):
  ss={'H27':1081300000,'C82':1081320000}[arm]+(10000 if cohort=='gate'else 0)+i;rng=random.Random(ss);hs=[rng.randrange(1,28 if arm=='H27'else 83)for _ in range(83)];cs=[pow(v,-1,83)for v in hs];T=[[(s+(a+1)*cs[s])%83 for a in range(27)]for s in range(83)];q=rng.randrange(83);corpus=(ROOT/b['normalized']['path']).read_text();pt,prov=source_join(T,q,ss,corpus);sig=list(range(83));random.Random(ss+3000).shuffle(sig);w=dict(key=q,naming=sig,c=cs);ct=forward(w,pt);base=G/arm/cohort;ip=base/f'plant{i}.json';ap=base/f'answer{i}.json';write(ip,dict(ciphertext=ct));write(ap,dict(witness=w,plaintext=pt,book=b['book'],source_provenance=prov));nulls=[]
  for j in range(2 if cohort=='pilot'else 1):
   ns=ss+1000*(j+1);child,cert=make_null(T,ct,ns,truth=pt);strong=edge_conflict(pt,child);assert strong is not None,'No arbitrary-table truth-exclusion certificate; no redraw';verify(pt,child,strong);cert['whole_unknown_family_exclusion']=strong;np=base/f'null{i}_{j}.json';cp=R/f'{arm}_{cohort}_NULLCERT{i}_{j}_1081.json';write(np,dict(ciphertext=child));write(cp,cert);nulls.append(dict(seed=ns,input=pin(np),certificate=pin(cp)))
  cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(ip),answer=pin(ap),nulls=nulls))
 return cases

def cohort(arm,co):
 existing=R/f'{arm}_{co}_GRADE1081.json'
 if existing.exists():return read(existing)
 clock('stage2_'+co+'_prepare',arm=arm);settings=read(R/'UNKNOWN_IMPLEMENTATION1081.json');pushed(R/'UNKNOWN_ARMS_FREEZE1081.json');pushed(R/'UNKNOWN_IMPLEMENTATION1081.json');cases=prepare(arm,co);ins=R/f'{arm}_{co}_INPUT_SEAL1081.json';write(ins,dict(cases=cases,arm=arm,cohort=co));checkpoint(f'{arm} seal fresh {co} plants and certified block nulls');tasks=[]
 for c in cases:
  tasks.append((c['i'],'plant',c['plant']))
  tasks.extend((c['i'],f'null{j}',v['input'])for j,v in enumerate(c['nulls']))
 def work(t):
  i,k,ip=t;ct=read(ROOT/ip['path'])['ciphertext'];obj,call=run(ct,arm,f'{arm}_{co}_{k}_{i}',cap=settings['cap_seconds'],limit=settings['storage_cap_classes']);w,s=select(obj);sp=G/'outputs'/f'{arm}_{co}_{k}_{i}_select.json';write(sp,dict(selected=w,score=s));return dict(i=i,kind=k,call=call,selection=pin(sp))
 model()
 with ThreadPoolExecutor(max_workers=2)as pool:calls=list(pool.map(work,tasks))
 seal=R/f'{arm}_{co}_OUTPUT_SEAL1081.json';write(seal,dict(calls=calls,all_outputs_before_answers=True));checkpoint(f'{arm} seal {co} outputs before answers');pushed(seal);rows=[]
 for c in cases:
  pc=next(t for t in calls if t['i']==c['i']and t['kind']=='plant');o=read(ROOT/pc['call']['output']['path']);w=read(ROOT/pc['selection']['path'])['selected'];a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];truth=a['plaintext'];texts={tuple(map(tuple,v['text']))for v in o['witnesses']};present=tuple(map(tuple,truth))in texts;complete=o['status']=='COMPLETE';correct=sum(x==y for r,s in zip(truth,w['text'])for x,y in zip(r,s))if w else 0;rank=None
  if complete and present:
   vals={tuple(map(tuple,v['text'])):score(v)for v in o['witnesses']};ts=vals[tuple(map(tuple,truth))];rank=1+sum(v>ts for v in vals.values())
  reen=bool(w)and forward(w,w['text'])==ct;trueen=forward(a['witness'],truth)==ct;cert=complete and present and reen and trueen;unique=len(texts)==1;res=[dict(body=i,offset=j,truth=x,selected=y)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(x,y)in enumerate(zip(r,s))if x!=y]if w else[];rows.append(dict(i=c['i'],status=o['status'],complete_classes=len(texts)if complete else None,saved_classes=len(texts),true_class_present=present,true_class_rank=rank,correct=correct,success=cert and correct>=.98*sum(L)and(not unique or correct==sum(L)),residuals_certified=cert,residuals=res if cert else[],selected_reencrypts=reen,planted_reencrypts=trueen,seconds=pc['call']['seconds']))
 nullcalls=[t['call']for t in calls if t['kind']!='plant'];em=sum(v['saved_classes']>0 for v in nullcalls);silent=all(v['status']=='COMPLETE'and v['saved_classes']==0 for v in nullcalls);success=sum(v['success']for v in rows);passed=success>=3 and silent;result=dict(arm=arm,cohort=co,passed=passed,successes=success,null_emissions=em,nulls=len(nullcalls),null_unresolved=sum(v['status']!='COMPLETE'for v in nullcalls),rows=rows,verdict='NULL_LOOSE'if em>=2 else'PASS'if passed else'UNRESOLVED'if any(not v['status']=='COMPLETE'for v in rows)or not silent else'OWNER_GATE_FAIL');write(R/f'{arm}_{co}_GRADE1081.json',result);checkpoint(f'{arm} {co} {result["verdict"]}');return result

def price_and_freeze():
 clock('stage2_price_before');rows=[]
 for i,arm in enumerate(['H27','C82']):
  rng=random.Random(1081001000+i);hs=[rng.randrange(1,28 if arm=='H27'else 83)for _ in range(83)];sig=list(range(83));rng.shuffle(sig);w=dict(key=rng.randrange(83),naming=sig,c=[pow(v,-1,83)for v in hs]);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=forward(w,pt);obj,call=run(ct,arm,f'price_{arm}',cap=60);p=G/'outputs'/f'price_{arm}_truth.json';write(p,dict(witness=w,plaintext=pt,ciphertext=ct));rows.append(dict(call=call,truth=pin(p)))
 write(R/'UNKNOWN_PRICE1081.json',dict(rows=rows,before_power_plants=True));write(R/'UNKNOWN_IMPLEMENTATION1081.json',dict(before_power_plants=True,cap_seconds=60,storage_cap_classes=4096,storage_cap_bytes=536870912,price=pin(R/'UNKNOWN_PRICE1081.json'),reduced_controls=pin(R/'UNKNOWN_REDUCED_CONTROLS1081.json'),files=[pin(ROOT/'scripts/st1081_unknown.py'),pin(ROOT/'scripts/st1081_unknown_campaign.py'),pin(ROOT/'scripts/st1081_certificates.py')],cap_reason='60seconds is the engineering price cap and production budget, frozen before power plants; at most24pilot calls across botharms, atmost2singlethread numericalworkers. Incomplete class sets and true ranksUNKNOWN.',null_certificate_upgrade='Repeated directed glyph edge requiring two distinct known parent source ranks excludes every memoryless nonzero step table, naming and reset. Verify before accepting any unknown-family null; frozen1079block selection remains unchanged.'))
 checkpoint('price unknown-table calls and freeze60second power cap and family-wide null certificates')

def main():
 if sys.argv[1]=='price':price_and_freeze();return
 for arm in ['H27','C82']:
  p=cohort(arm,'pilot')
  if p['passed']:
   g=cohort(arm,'gate')
   if g['passed']:
    from st1081_unknown_eye import eye
    eye(arm)
 clock('stage2_unknown_complete');checkpoint('complete arbitrary-table power checks')
if __name__=='__main__':main()

"""Frozen1079 fixed-table procedure; batched seals, fresh source pools."""
from st1081_engine import *
from st1081_sources import sources
from concurrent.futures import ThreadPoolExecutor

def prepare(m,cohort):
 books=sources(m,'free',cohort);cases=[]
 for i,b in enumerate(books):
  ss=1081100000+100000*FIXED.index(m)+(10000 if cohort=='gate'else 0)+i;rng=random.Random(ss);q=rng.randrange(83);corpus=(ROOT/b['normalized']['path']).read_text();pt,prov=source_join(m,q,ss,corpus);sig=list(range(83));random.Random(ss+3000).shuffle(sig);ct=encode(m,q,pt,sig);nul,cert=make_null(m,ct,ss+1000,truth=pt)
  base=G/m/cohort;ip=base/f'plant{i}.json';ap=base/f'answer{i}.json';np=base/f'null{i}.json';cp=R/f'{m}_{cohort}_NULLCERT{i}_1081.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=q,naming=sig,plaintext=pt,book=b['book'],source_provenance=prov));write(np,dict(ciphertext=nul));write(cp,cert);cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np),certificate=pin(cp)))
 return dict(machine=m,cohort=cohort,cases=cases)

def batch(models,cohort):
 clock('stage1_'+cohort+'_prepare');pushed(R/'FIXED_FREEZE1081.json');inputs=[prepare(m,cohort)for m in models];sp=R/f'FIXED_{cohort}_INPUT_SEAL1081.json';write(sp,dict(cohorts=inputs,before_solving=True));checkpoint(f'seal nine-table {cohort} inputs before solving')
 tasks=[(r['machine'],r['cohort'],c,k)for r in inputs for c in r['cases']for k in ['plant','null']]
 def work(t):
  m,co,c,k=t;ct=read(ROOT/c[k]['path'])['ciphertext'];o,call=solve(m,ct,f'{m}_{co}_{k}{c["i"]}');w,s=select(o);p=G/'outputs'/f'{m}_{co}_{k}{c["i"]}_select.json';write(p,dict(selected=w,score=s));return dict(machine=m,cohort=co,i=c['i'],kind=k,call=call,selection=pin(p))
 with ThreadPoolExecutor(max_workers=2)as pool:calls=list(pool.map(work,tasks))
 seal=R/f'FIXED_{cohort}_OUTPUT_SEAL1081.json';write(seal,dict(calls=calls,all_outputs_before_answer_reveal=True));checkpoint(f'seal all fixed-table {cohort} outputs before answer reveal');pushed(seal);grades=[]
 for r in inputs:
  m=r['machine'];rows=[]
  for c in r['cases']:
   pc=next(v for v in calls if v['machine']==m and v['i']==c['i']and v['kind']=='plant');nc=next(v for v in calls if v['machine']==m and v['i']==c['i']and v['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);nul=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];grade=certify(m,obj,w,ans,ct);grade.update(i=c['i'],book=c['book'],seconds=pc['call']['seconds'],null_witnesses=len(nul['witnesses']),null_silent=nul['status']=='COMPLETE'and not nul['witnesses']);rows.append(grade)
  successes=sum(v['success']for v in rows);result=dict(machine=m,cohort=cohort,successes=successes,passed=successes>=3 and all(v['null_silent']for v in rows),rows=rows);write(R/f'{m}_{cohort}_GRADE1081.json',result);grades.append(result);print('GRADE',m,cohort,successes,'/4',result['passed'],flush=True)
 checkpoint(f'grade fixed-table {cohort} under frozen owner rule');return grades

def controls():
 clock('stage1_controls');rows=[]
 for m in ['CYL7','MATRIX9']:
  for co in ['pilot','gate']:
   seal=read(ROOT/f'results/marathon85_1079_20261105/{m}_free_{co}_INPUT_SEAL1079.json')
   for c in seal['cases']:
    ct=read(ROOT/c['plant']['path'])['ciphertext'];old=read(ROOT/f'generated/m85_1079/outputs/{m}_free_{co}_plant{c["i"]}.json');new,call=solve(m,ct,f'adapter_{m}_{co}_{c["i"]}');a={tuple(map(tuple,w['text']))for w in old['witnesses']};b={tuple(map(tuple,w['text']))for w in new['witnesses']};assert new['status']==old['status']=='COMPLETE'and a==b;rows.append(dict(machine=m,cohort=co,i=c['i'],classes=len(b),exact_set_match=True,call=call))
 validity=[]
 for m in FIXED:
  T=table(m);valid=all(len(set(r))==27 and s not in r for s,r in enumerate(T));assert valid;validity.append(dict(machine=m,status='VALID_TABLE',injective_rows=True,self_loops=0,table=T))
 model();assert sha(G/'readability27.npy')=='2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3'
 write(R/'FIXED_CONTROLS1081.json',dict(adapter_regression=rows,tables=validity));prior=read(ROOT/'results/marathon85_1079_20261105/FREEZE1079.json');write(R/'FIXED_FREEZE1081.json',dict(before_any_fresh_plant=True,models=FIXED,owner_rule=prior['owner_rule'],source_join=pin(ROOT/'results/marathon85_1079_20261105/SOURCE_JOIN_FREEZE1079.json'),null_law=prior['null_law'],selector=pin(ROOT/'results/exact_census2_1075_20261105/A27_V3_PIN1075.json'),caps=dict(seconds=300,classes=65536),seeds='1081100000+100000*tableindex+10000*gateflag+i; keyseed, namingseed+3000, nullseed+1000',sealing='All cohort inputs pushed before solving; all cohort outputs and selections pushed before answers reopen. Same executor procedural separation.',source='First4eligible of20fresh reserved bookIDs pertable/cohort; no result-based redraw.',files=[pin(p)for p in [ROOT/'scripts/st1081_fixed.cpp',ROOT/'scripts/st1081_engine.py',ROOT/'scripts/st1081_sources.py',ROOT/'scripts/st1081_fixed_campaign.py',G/'fixed',G/'fixed_native',ROOT/'scripts/st1081_worker.py']]));checkpoint('qualify explicit-table adapter and freeze nine-table procedure')

def main():
 if sys.argv[1]=='controls':controls();return
 if sys.argv[1]=='pilot':batch(FIXED,'pilot');return
 if sys.argv[1]=='gate':
  ms=[m for m in FIXED if read(R/f'{m}_pilot_GRADE1081.json')['passed']];grades=batch(ms,'gate')
  from st1081_eye import eye
  out=[]
  for g in grades:
   if g['passed']:out.append(dict(machine=g['machine'],**eye(g['machine'])))
  write(R/'FIXED_STATUS1081.json',dict(rows=out));clock('stage1_complete');checkpoint('nine deferred tables completed')
if __name__=='__main__':main()

from m85_1079_solver import *
from m85_1079_nulls import source_join,make_null,opening_ok,windows,shifted_pairs
from m85_1079_sources import sources

def settings():return read(R/'FREEZE1079.json')
def physical(m,q,pt,sig):
 if m=='FOLDMOB':
  from m85_1079_fold_model import forward
  return forward(q,pt,sig)
 return encode(m,q,pt,sig)
def seeds(m,mode,cohort):
 if m=='FOLDMOB':return settings()['fold_'+cohort+'_seed']
 return settings()[(('affine_'if mode=='affine'else'')+cohort+'_seeds')][m]
def prepare(m,mode,cohort):
 clock('prepare',machine=m,mode=mode,cohort=cohort);path=R/f'{m}_{mode}_{cohort}_INPUT_SEAL1079.json'
 if path.exists():return read(path)['cases']
 pushed(R/'FREEZE1079.json');pushed(R/'IMPLEMENTATION1079.json');pushed(R/'SOURCE_JOIN_FREEZE1079.json')
 if m=='FOLDMOB':pushed(R/'FOLD_FREEZE1079.json')
 books=sources(m,mode,cohort);checkpoint(f'{m} {mode} {cohort} freeze fresh source IDs before plants');cases=[]
 for i,b in enumerate(books):
  ss=seeds(m,mode,cohort)+i;rng=random.Random(ss);key=rng.randrange(531360 if m=='FOLDMOB'else 83);corpus=(ROOT/b['normalized']['path']).read_text()
  if m=='FOLDMOB':
   from m85_1079_nulls import plaintext
   text,prov=plaintext(ss,corpus)
  else:text,prov=source_join(m,key,ss,corpus)
  if mode=='free':sig=list(range(83));random.Random(ss+3000).shuffle(sig);aff=None
  else:aff=[rng.randrange(1,83),rng.randrange(83)];sig=[(aff[0]*y+aff[1])%83 for y in range(83)]
  ct=physical(m,key,text,sig)
  if m=='FOLDMOB':
   pi=list(range(83));random.Random(ss+1000).shuffle(pi);null=[[pi[y]for y in r]for r in ct];cert=dict(law='Retained1077commonuniform83glyphpermutation, affine naming only',permutation=pi)
  else:null,cert=make_null(m,ct,ss+1000,truth=text)
  inp=G/f'{m}/{mode}/{cohort}/plant{i}.json';ans=G/f'{m}/{mode}/{cohort}/answer{i}.json';nul=G/f'{m}/{mode}/{cohort}/null{i}.json';cp=R/f'{m}_{mode}_{cohort}_NULLCERT{i}_1079.json';write(inp,dict(ciphertext=ct));write(nul,dict(ciphertext=null));write(ans,dict(key=key,naming=sig,affine=aff,plaintext=text,book=b['book'],source_provenance=prov));write(cp,cert)
  counts=collections.Counter(sum(ct,[]));chi=sum((counts[j]-sum(L)/83)**2/(sum(L)/83)for j in range(83));facts=dict(openings=opening_ok(ct),doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),mask49=''.join('='if a==b else'!'for a,b in zip(ct[0][:49],ct[1][:49])),labels=len(counts),pearson=chi,max_count=max(counts.values()),postopening_shifted34_pairs=len(shifted_pairs(windows(ct))))
  cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(nul),null_certificate=pin(cp),facts=facts))
 write(path,dict(machine=m,mode=mode,cohort=cohort,cases=cases,sources=pin(R/f'{m}_{mode}_{cohort}_SOURCE1079.json'),same_executor_procedural_separation=True));checkpoint(f'{m} {mode} {cohort} seal four plants and nulls before solving');return cases

def certify(m,obj,w,ans,ct):
 truth=ans['plaintext'];total=sum(L);complete=obj['status']=='COMPLETE';texts={tuple(map(tuple,x['text']))for x in obj['witnesses']};true=tuple(map(tuple,truth))in texts;correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))if w else 0;unique=len(texts)==1
 sr=bool(w)and physical(m,w['key'],w['text'],naming(w))==ct;tr=physical(m,ans['key'],truth,ans['naming'])==ct;certified=complete and true and sr and tr;residual=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if w else[];rank=None
 if complete and true:
  best={}
  for x in obj['witnesses']:best[tuple(map(tuple,x['text']))]=score(x)
  ts=best[tuple(map(tuple,truth))];rank=1+sum(s>ts for s in best.values())
 return dict(success=certified and correct>=.98*total and(not unique or correct==total),complete=complete,correct=correct,total=total,exact=correct==total,witnesses=len(obj['witnesses']),distinct_plaintexts=len(texts),true_class_present=true,true_class_rank=rank,selected_reencrypts=sr,planted_reencrypts=tr,residuals_certified=certified,residual_certificate=residual if certified else[],unique_plaintext=unique)

def cohort(m,mode,stage):
 gp=R/f'{m}_{mode}_{stage}_GRADE1079.json'
 if gp.exists():return read(gp)
 cases=prepare(m,mode,stage);calls=[]
 for row in cases:
  for kind in ['plant','null']:
   ct=read(ROOT/row[kind]['path'])['ciphertext'];obj,call=solve(m,ct,f'{m}_{mode}_{stage}_{kind}{row["i"]}',mode=mode,cap=120 if m=='FOLDMOB'else 300,limit=100000 if m=='FOLDMOB'else 65536);w,s=select(obj);sp=G/'outputs'/f'{m}_{mode}_{stage}_{kind}_select{row["i"]}.json';write(sp,dict(selected=w,score=s));calls.append(dict(i=row['i'],kind=kind,call=call,selection=pin(sp)))
 seal=R/f'{m}_{mode}_{stage}_OUTPUT_SEAL1079.json';write(seal,dict(machine=m,mode=mode,cohort=stage,calls=calls,all_outputs_and_selections_before_answers=True));checkpoint(f'{m} {mode} {stage} seal all outputs before answer reveal');pushed(seal);clock('reveal',machine=m,mode=mode,cohort=stage);rows=[]
 for row in cases:
  pc=next(c for c in calls if c['i']==row['i']and c['kind']=='plant');nc=next(c for c in calls if c['i']==row['i']and c['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);nul=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];r=certify(m,obj,w,ans,ct);r.update(i=row['i'],book=row['book'],null_witnesses=len(nul['witnesses']),null_silent=nul['status']=='COMPLETE'and not nul['witnesses'],seconds=pc['call']['seconds'],facts=row['facts']);rows.append(r)
 successes=sum(r['success']for r in rows);bad=sum(not r['null_silent']for r in rows);emit=sum(r['null_witnesses']>0 for r in rows);result=dict(machine=m,mode=mode,cohort=stage,passed=successes>=3 and bad==0,successes=successes,null_nonsilent_or_unresolved=bad,null_emitting=emit,null_loose=emit>=2,rows=rows,input_seal=pin(R/f'{m}_{mode}_{stage}_INPUT_SEAL1079.json'),output_seal=pin(seal));write(gp,result);print('GRADE',m,mode,stage,successes,'of4',bad,'null failures',flush=True);checkpoint(f'{m} {mode} {stage} owner recoveries{successes}of4 null failures{bad}');return result

def pilot_stage():
 clock('stage2_pilots_start');out=[]
 for m in KEPT:out.append(cohort(m,'free','pilot'))
 write(R/'PILOTS1079.json',dict(rows=[dict(machine=x['machine'],passed=x['passed'],successes=x['successes'])for x in out]));clock('stage2_complete');checkpoint('free naming pilot stage complete')
def gated_stage():
 clock('stage3_start');pilots=[read(R/f'{m}_free_pilot_GRADE1079.json')for m in KEPT];mode='free'
 if not any(x['passed']for x in pilots):
  mode='affine';pilots=[cohort(m,mode,'pilot')for m in KEPT]
 results=[]
 for p in sorted(pilots,key=lambda p:max(r['seconds']for r in p['rows'])):
  entry=dict(machine=p['machine'],mode=mode,pilot=p['successes'],passed_pilot=p['passed'])
  if p['passed']:
   gate=cohort(p['machine'],mode,'gate');entry.update(gate=gate['successes'],passed_gate=gate['passed'])
   if gate['passed']:
    from m85_1079_eye import eye
    entry.update(eye(p['machine'],mode))
  results.append(entry)
 write(R/'STATUS1079.json',dict(machines=results,affine_scope='6806of83!namings only'if mode=='affine'else'All arbitrary83!naming classes, unused completions quotiented'));clock('stage3_complete');checkpoint('complete fresh gates and single permitted Eye runs')
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot_stage()
 elif sys.argv[1]=='gate':gated_stage()

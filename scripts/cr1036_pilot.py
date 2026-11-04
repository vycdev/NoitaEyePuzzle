"""Frozen synthetic variant-discrimination pilot, with answer-free census packets."""
from cr1036_models import *
from cr1036_physical import physical
from cr1036_nulls import null,ctx as nullctx
import shutil,statistics

def freeze():
 clock('stage2_freeze_before');models=read(R/'PRICING1036.json')['admitted'];assert read(R/'CONTROLS1036.json')['status']=='PASS'
 chosen=random.Random(1036200000).sample(models,4)
 write(R/'PILOT_PROTOCOL1036.json',dict(status='FROZEN_BEFORE_PLANTS',admitted=models,chosen_variants=chosen,variant_seed=1036200000,books=[56600,56601,56600,56601],source_seed='1036210000+j',key_seed='1036220000+j',null_seeds='1036230000+4*j+i,i=0..3',source='Pinned1023 public-window36fork/18copied-passage English A27 construction on exposed1032 books, not continuous documents; no full Eye-mask requirement or gate credit.',consumer='All729roots under every admitted table, no supplied key/variant hint or naming; each true151-letter opening across9bodies. All pilot outputs sealed before answer-file grading; procedural, not OS-enforced blindness.',pass_rule='True keyword under its true variant survives in>=3/4 parents; median fraction of other admitted variants killing each true opening>=0.8; no unresolved call counted as a death.',low_power_rule='Per-variant fraction of16matched nulls with a surviving root>0.25 marks LOW_POWER; never SIGNAL.',null_law='Use pinned1030law whenever parent has all83labels and no doubles. For variants whose parents lack either property, use the frozen generalized synthetic law: preserve label set, per-bodyhistograms, all fixed opening/fork positions, all detected blocks literally, and every adjacent-equality bit; bounded random within-body swaps on free sites,>=30changed and>=10percentfreechanged. This extension is only for synthetic power controls; actual Eye null law remains exactly1030.',cap_seconds_per_entry=30,implementation=[pin(ROOT/'scripts'/s)for s in['cr1036_pilot.py','cr1036_models.py','cr1036_physical.py','cr1036_nulls.py']],eye_payload_read=False))
 clock('stage2_frozen',chosen=chosen)

def synthetic_null(parent,seed):
 flat=sum(parent,[])
 if set(flat)==set(range(83))and all(x!=y for row in parent for x,y in zip(row,row[1:])):return null(parent,seed)
 # Same protected spans and forks; exact source adjacency profile allows turn0/2.
 C=nullctx['C'];Hit=nullctx['Hit'];arr=nullctx['arr'];lib=C.CDLL(str(G/'null947.dylib'));lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];hits=(Hit*4096)();nh=lib.discover881(arr(flat),hits,4096);assert 0<=nh<4096
 off=[sum(L[:j])for j in range(9)];fixed=[False]*1027;blocks=[]
 for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[True]*(n+1)
 for h in hits[:nh]:
  d={k:getattr(h,k)for k in ['i','j','s','t','u','v','d','n','rich','literal']};blocks.append(d)
  for j,s in[(d['i'],d['s']),(d['j'],d['u'])]:
   for p in range(max(0,s-1),min(L[j],s+d['n']+1)):fixed[off[j]+p]=True
 rng=random.Random(seed);child=[r[:]for r in parent];accepted=0
 for j,row in enumerate(child):
  free=[p for p in range(L[j])if not fixed[off[j]+p]];eq=[x==y for x,y in zip(parent[j],parent[j][1:])]
  if len(free)<2:continue
  for it in range(20000):
   p,q=rng.sample(free,2)
   if row[p]==row[q]:continue
   edges={v for v in[p-1,p,q-1,q]if 0<=v<L[j]-1};row[p],row[q]=row[q],row[p]
   if all((row[v]==row[v+1])==eq[v]for v in edges):accepted+=1
   else:row[p],row[q]=row[q],row[p]
 cf=sum(child,[]);free=[p for p in range(1027)if not fixed[p]]
 checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(flat),histograms=all(collections.Counter(p)==collections.Counter(q)for p,q in zip(parent,child)),adjacency=all([x==y for x,y in zip(p,p[1:])]==[x==y for x,y in zip(q,q[1:])]for p,q in zip(parent,child)),fixed=all(not f or x==y for f,x,y in zip(fixed,flat,cf)),changed=sum(x!=y for x,y in zip(flat,cf))>=30,free_changed=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10))
 assert all(checks.values()),checks
 return child,dict(status='CERTIFIED_GENERALIZED_SYNTHETIC',seed=seed,checks=checks,blocks=blocks,accepted_swaps=accepted,changed=sum(x!=y for x,y in zip(flat,cf)),law='frozen synthetic adjacency-profile generalization; no new independent cases or mixing guarantee')

def run():
 clock('stage2_pilot_before');f=read(R/'PILOT_PROTOCOL1036.json');assert f['status']=='FROZEN_BEFORE_PLANTS';models=f['admitted'];jobs=[];sources=[]
 context=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
 tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text());context['COPIES']=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets))
 definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],context)
 for bid in set(f['books']):shutil.copy2(OG/f'books/A27_{bid}.txt',G/f'books/A27_{bid}.txt')
 for j,(model,bid)in enumerate(zip(f['chosen_variants'],f['books'])):
  text,source=context['plant_text'](bid,27,1036210000+j);rng=random.Random(1036220000+j);q=list(range(83));rng.shuffle(q);w=[rng.randrange(27),rng.randrange(27),0,0];ct=physical(model,83,27,w,q,text=text)[1];cr=[b[:n]for b,n in zip(text,SHAPE)];assert sum(map(len,cr))==151
  answer=G/f'answers/pilot{j}.json';write(answer,dict(model=model,w=w,q=q,text=text,source=source,ct=ct));sources.append(dict(case=j,book=bid,source=source,answer=pin(answer),labels=len(set(sum(ct,[]))),adjacent_equalities=sum(x==y for row in ct for x,y in zip(row,row[1:]))))
  path=G/f'inputs/pilot{j}_plant.json';write(path,packet(ct,cr));jobs.append(dict(case=j,kind='plant',path=str(path),sha256=sha(path)))
  for i in range(4):
   child,cert=synthetic_null(ct,1036230000+4*j+i);cp=G/f'inputs/pilot{j}_null{i}_cert.json';write(cp,cert);path=G/f'inputs/pilot{j}_null{i}.json';write(path,packet(child,cr));jobs.append(dict(case=j,kind='null',null=i,path=str(path),sha256=sha(path),certificate=pin(cp)))
 write(R/'PILOT_INPUT_SEAL1036.json',dict(before_census=True,jobs=jobs,sources=sources))
 # The census receives only ct/cr and each candidate table, never chosen variant/key.
 ordered=[j for kind in['null','plant']for j in jobs if j['kind']==kind];packets=[read(j['path'])for j in ordered];outputs=[]
 for m in models:
  clock('stage2_pilot_variant',model=m);out,rec=batch('pilot_'+m,m,packets);assert all(o['status']=='ROOT_CENSUS'and o['words']==729 for o in out)
  outputs.append(dict(model=m,call=rec,results=out))
 write(R/'PILOT_OUTPUT_SEAL1036.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_answer_grading=True,outputs=[o['call']['output']for o in outputs]))
 cases=[]
 for j in range(4):
  ans=read(G/f'answers/pilot{j}.json');root=27*ans['w'][0]+ans['w'][1];at=next(i for i,v in enumerate(ordered)if v['case']==j and v['kind']=='plant');own=next(o for o in outputs if o['model']==ans['model'])['results'][at];other=[o for o in outputs if o['model']!=ans['model']];dead=sum(not o['results'][at]['survivor_ids']for o in other)
  cases.append(dict(case=j,true_variant=ans['model'],true_root=root,true_root_survives=root in own['survivor_ids'],other_variants=len(other),other_variants_killing_opening=dead,selectivity=dead/len(other),surviving_variants=[o['model']for o in outputs if o['results'][at]['survivor_ids']]))
 nulls=[]
 for o in outputs:
  ns=[r for job,r in zip(ordered,o['results'])if job['kind']=='null'];surv=sum(bool(r['survivor_ids'])for r in ns);nulls.append(dict(model=o['model'],surviving_entries=surv,total=16,rate=surv/16,LOW_POWER=surv/16>.25))
 survived=sum(c['true_root_survives']for c in cases);median=statistics.median(c['selectivity']for c in cases);passed=survived>=3 and median>=.8
 write(R/'PILOT1036.json',dict(status='PASS'if passed else'FAIL',true_variant_true_root_survival=survived,parents=4,median_other_variant_kill_fraction=median,cases=cases,null_rates=nulls,calls=[o['call']for o in outputs],eye_payload_read=False,naming_calls=0,owner_gate_credit=0,interpretation='Synthetic ability to distinguish this finite variant menu. If FAIL, no Eye census: a sweep unable to tell variants apart cannot identify one on the eyes. LOW_POWER is descriptive, never SIGNAL.'))
 clock('stage2_complete',status='PASS'if passed else'FAIL',true_roots=survived,median_selectivity=median)
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else run()

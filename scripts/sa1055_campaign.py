"""Frozen synthetic cohorts, output sealing and independent puzzle grading."""
from sa1055_common import *
from sa1055_sources import definitions
from sa1055_physical import encrypt,decode,maps
from sa1055_controls import canonical
from sa1055_run import call
from sa1055_nulls import make_null
from concurrent.futures import ThreadPoolExecutor

def freeze():
 clock('stage1_freeze_before');price=read(R/'PRICE1055.json');res=read(R/'RESERVATIONS1055.json')
 assert res['plant_count']==0 and read(R/'CONTROLS1055.json')['status']=='PASS'
 impl=[ROOT/'scripts'/n for n in ['sa1055_engine.cpp','sa1055_rules.cpp','sa1055_campaign.py','sa1055_run.py','sa1055_nulls.py','sa1055_physical.py','sa1055_sources.py']]+[G/'anneal',G/'models/A27_order4.bin']
 write(R/'FREEZE1055.json',dict(status='FROZEN_BEFORE_PLANTS',kept=price['kept'],implementation=[pin(p)for p in impl],source_pools=res['pool_roles'],alphabets=[27],body_lengths=L,shape_sanity=OPEN,shape_R0=[0]*9,shape_R48=[24,24,0,0,0,0,0,0,0],source_law='Unchanged corrected1040natural sentence/clause starts; all36forks; at most1disclosed word-boundary join perbody; no imposed copied34spans or randomletteredits; first4books pooled forsanity/R0, separate4forgate.',fitness='Whole9body order4 logprob +12*legalpositions +6*consecutivelegalprefixpositions perbody. Illegal reader sites project to nearest cyclic reader only for fitness; all illegal projections forbid emission. Cribs and shared openings force proposal letters and incur exact legality errors if incompatible. Full9body independent physical reencryption accepts.',moves='Unknown R0 mechanism:20percent random singlecanonicaldigit reassignment;80percent swaps of free naming destinations (including reassigning destinations via transposition). R151/R48: exact lazy compulsory-crib roots in randomized digit order, at most64roots; up to20percent nativecap and at most20seconds on root construction, then roundrobin mechanism roots every100000proposals; free naming permutations shuffled eachrestart. This is an annealing engine with crib binding, not exact suffix search.',temperature='8to0.4 geometric per20000proposals, restart every100000; first legal witness emitted, never score-only acceptance.',caps=dict(sanity_positive=120,R0_positive=600,R0_null=60,R48_positive=300,R48_null=60,gate_positive=600,gate_null=60,Eye_parent_null=600,Eye=600),workers=2,library_threads=1,seeds=dict(source='1055100000+10000*stage+100*ruleindex+case',key='1055200000+10000*stage+100*ruleindex+case',search='1055300000+10000*stage+100*ruleindex+case',null='1055400000+10000*stage+100*ruleindex+case'),canonical_domains={r:canonical(r)for r in price['kept']},success='Sanity:0of2exactstops rule asANNEAL_WEAK. R0:>=3of4ownerpasses and0nullkeys; ownerpass>=98percent characters plus explicit legalpair ciphertext-equivalence certificate and9exactreencryptions. R48same threshold on sameplants, independent300secondpositive and60secondnullcaps. Freshowner gate4newplants4nulls samefrozenarm andcaps afterpushedgatefreeze, >=3of4ownerpass0nullkeys. Alloutputs ofeachstage sealedbeforeanswerfilesread. Models withproved uniqueplaintext requireexact; no uniquenessclaimmade.',Eye_admission='OnlyGATE_PASS afterpushedEyefreeze; fourEyeparentnullsfirst then oneEyeonce,600seconds each, no retry. NoEyevaluesparsedthroughStage4.',R48_request='OnlyR48_PASS withoutR0PASS: writeunsubmittedREQUEST_DRAFT_1055.json for512A27[24,24,0,...]entries with4Eyeparentnulls capsandprice; noactualfit.',budget='200machine minutes with20reserve; everyelapsed wallsecond conservatively charged plus secondworker overlap; stop numerical work before180chargedminutes or210awake limit. Never exceedstage deadlines.'))
 clock('stage1_frozen')

def checkpins():
 f=read(R/'FREEZE1055.json')
 for p in f['implementation']:assert sha(p['path'])==p['sha256'],('changed frozenimplementation',p['path'])
 return f

def build(stage,rules):
 clock(f'{stage}_build_before');f=checkpins();stageindex={'sanity':2,'R0':3,'gate':4}[stage];count=2 if stage=='sanity'else 4;res=read(R/'RESERVATIONS1055.json');ids=f['source_pools']['gate'if stage=='gate'else'sanity'];books=[b for b in res['books']if b['book']in ids];choose=definitions()['choose_text'];cases=[]
 for rule in rules:
  ri=RULES.index(rule)
  for i in range(count):
   text,source=choose(books,27,1055100000+10000*stageindex+100*ri+i);assert text is not None,('no source skeleton',stage,rule,i,source)
   rng=random.Random(1055200000+10000*stageindex+100*ri+i);w=[rng.randrange(27)for _ in range(6)];q=list(range(83));rng.shuffle(q);ct=encrypt(text,w,q,rule,27)
   assert all(lcp(ct[j],ct[k])==target_lcp(j,k)for j,k in itertools.combinations(range(9),2));assert decode(ct,w,q,rule,27)==text
   shape=OPEN if stage=='sanity'else[0]*9;p=dict(rule=rule,ct=ct,cr=[row[:n]for row,n in zip(text,shape)],cap=120 if stage=='sanity'else 600,seed=1055300000+10000*stageindex+100*ri+i,domain=canonical(rule))
   name=f'{stage}_{rule}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';write(ip,p);write(ap,dict(w=w,q=q,text=text,source=source));row=dict(rule=rule,case=i,name=name,input=pin(ip),answer=pin(ap),source=source)
   if stage!='sanity':
    child,cert=make_null(ct,1055400000+10000*stageindex+100*ri+i);np=G/f'inputs/{name}_null.json';cp=G/f'inputs/{name}_null_certificate.json';write(np,dict(p,ct=child,cap=60));write(cp,cert);row.update(null=pin(np),null_certificate=pin(cp))
   cases.append(row)
 write(R/f'{stage.upper()}_INPUT_SEAL1055.json',dict(stage=stage,status='SEALED_BEFORE_SEARCH',cases=cases,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),procedural_separation='Evaluatoranswerfiles separate from solverinputs; sameexecutor, notOSenforced.'))
 res.update(status='PLANTED',used_ids=sorted(set(res['used_ids'])|set(ids)),plant_count=res['plant_count']+count*len(rules));write(R/'RESERVATIONS1055.json',res);clock(f'{stage}_build_complete',cases=len(cases))

def grade(case,r,ww,best,p):
 answer=read(case['answer']['path']);n=sum(map(len,answer['text']));selected=ww[0]if ww else None;equivalence=False;correct=0
 assert encrypt(answer['text'],answer['w'],answer['q'],p['rule'],27)==p['ct']
 if selected:
  got=decode(p['ct'],selected['w'],selected['q'],p['rule'],27);assert got==selected['text'];assert encrypt(got,selected['w'],selected['q'],p['rule'],27)==p['ct'];assert all(row[:len(cr)]==cr for row,cr in zip(got,p['cr']));correct=sum(x==y for a,b in zip(got,answer['text'])for x,y in zip(a,b));equivalence=True
 anatomy={}
 if best:
  trueacts=maps(p['rule'],27,answer['w']);bestacts=maps(p['rule'],27,best['w']);anatomy=dict(names_correct=sum(x==y for x,y in zip(best['q'],answer['q'])),names_total=83,mechanism_nominal_found=best['w']==answer['w'],mechanism_actions_found=bestacts==trueacts,best_projected_correct=sum(x==y for a,b in zip(best['text'],answer['text'])for x,y in zip(a,b)),best_logp=best['logp'],best_fitness=best['fitness'],best_legal=best['legal'],best_prefix=best['prefix'])
 truthp=dict(p,mode=2,q=answer['q'],domain=[v+1 for v in answer['w']],cap=10);truthr,truthww,truthbest=call(case['name']+'_truth_score_'+str(sum(map(len,p['cr']))),truthp);assert len(truthww)==1 and truthww[0]['text']==answer['text'];anatomy.update(truth_logp=truthww[0]['logp'],truth_fitness=truthww[0]['fitness'],truth_score_call=truthr)
 return dict(r,rule=case['rule'],case=case['case'],exact=correct==n,correct=correct,total=n,owner_pass=correct/n>=.98 and equivalence,certified_equivalence=equivalence,anatomy=anatomy)

def run(stage):
 clock(f'{stage}_run_before');checkpins();base='R0'if stage=='R48'else stage;seal=read(R/f'{base.upper()}_INPUT_SEAL1055.json');cases=seal['cases'];jobs=[]
 for c in cases:
  for kind in ['positive']if stage=='sanity'else['positive','null']:
   p=read(c['input'if kind=='positive'else'null']['path'])
   if stage=='R48':
    p=dict(p);answer=read(c['answer']['path']);p['cr']=[row[:n]for row,n in zip(answer['text'],[24,24,0,0,0,0,0,0,0])];p['cap']=300 if kind=='positive'else 60
   jobs.append((c,kind,p))
 def work(job):
  c,kind,p=job;return call(f'{stage}_{c["rule"]}_{c["case"]}_{kind}',p)
 before=time.monotonic()
 with ThreadPoolExecutor(max_workers=2)as pool:outputs=list(pool.map(work,jobs))
 write(R/f'{stage.upper()}_OUTPUT_SEAL1055.json',dict(outputs=[r[0]for r in outputs],before_evaluator_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 grades=[]
 for (c,kind,p),(r,ww,best)in zip(jobs,outputs):
  if kind=='positive':result=grade(c,r,ww,best,p)
  else:
   for z in ww:assert encrypt(z['text'],z['w'],z['q'],p['rule'],27)==p['ct']
   result=dict(r,rule=c['rule'],case=c['case'],null=True)
  grades.append(dict(result,kind=kind))
 summary={}
 for rule in sorted({c['rule']for c in cases}):
  rr=[r for r in grades if r['rule']==rule];pos=[r for r in rr if r['kind']=='positive'];neg=[r for r in rr if r['kind']=='null'];exact=sum(r['exact']for r in pos);owner=sum(r['owner_pass']for r in pos);emissions=sum(r['emissions']for r in neg);passed=owner>=3 and emissions==0
  verdict=('ANNEAL_WEAK'if exact==0 else'SANITY_SURVIVES')if stage=='sanity'else(stage+'_PASS'if passed else stage+'_FAIL')
  summary[rule]=dict(positives=len(pos),exact=exact,owner=owner,nulls=len(neg),null_emissions=emissions,verdict=verdict)
 target='SANITY1055.json'if stage=='sanity'else'PILOT1055.json'if stage=='R0'else stage.upper()+'1055.json';write(R/target,dict(stage=stage,summary=summary,rows=grades,sealed_before_reveal=True));charge(stage,sum(r[0]['wall_seconds']for r in outputs)+max(0,time.monotonic()-before-sum(r[0]['wall_seconds']for r in outputs)/2));clock(f'{stage}_complete',summary=summary)
 return summary
if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':freeze()
 elif action=='build':build(sys.argv[2],sys.argv[3:])
 elif action=='run':run(sys.argv[2])

"""Fresh, sealed paired ladder and gate. No Eye input access."""
from m103_1187_models import *
from m103_1187_source import source_packet
from m103_1187_certifier import certify
from concurrent.futures import ThreadPoolExecutor

def generate(stage,names):
 count=2 if stage=='ladder' else 4;base=1187100001 if stage=='ladder' else 1187400000;nb=1187150000 if stage=='ladder' else 1187450000;rows=[]
 for name in names:
  for i in range(count):
   seed=base+i;pt,prov=source_packet('EN',seed);key=key_draw(name,seed);ct=encode(name,key,pt);assert physical(name,key,pt)==ct
   ap=G/f'answers/{stage}_{name}_{i}.json';ip=G/f'inputs/{stage}_{name}_{i}.json';np=G/f'inputs/{stage}_{name}_{i}_null.json';ni=G/f'inputs/{stage}_{name}_{i}_nullspec.json'
   write(ap,dict(plaintext=pt,key=key,seed=seed,provenance=prov));write(ip,dict(ciphertext=ct,seed=seed));write(ni,dict(parent=ct,seed=nb+i))
   cr=child('scripts/m103_1187_null_c24.py',[ni,np],30,f'{stage}_null_{name}_{i}');assert cr['reason']=='EXIT';n=read(np);assert n['status']=='PASS',n
   rows.append(dict(name=name,case=i,seed=seed,null_seed=nb+i,answer=pin(ap),input=pin(ip),null=pin(np),null_changes=n['changes'],null_seed_replayed=n['seed_replayed']))
 write(R/f'{stage.upper()}_INPUT_SEAL1187.json',dict(rows=rows,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_solving=True,separation='Input/answer/outputdirectoriesseparate,outputssealedbeforegradingbysameexecutor;noindependentorOS-levelblindingclaim.'))
 return rows

def solvecohort(stage,names,rung,inputs):
 cap=900 if rung=='R' else 600;clen={'C24':24,'C12':12,'C8':8,'R':0}[rung];jobs=[]
 # Both plants/nulls are launched before any evaluation. A failure on plant0
 # never cancels plant1. No solver receives an answer key or unsupplied text.
 for r in inputs:
  name=r['name'];i=r['case'];answer=read(ROOT/r['answer']['path']);crib=[[a if t<clen else None for t,a in enumerate(row)] for row in answer['plaintext']] if clen else None
  for null in (False,True):
   obj=read(ROOT/r['null' if null else 'input']['path']);ct=obj['ciphertext'];tag=f'{stage}_{rung}_{name}_{i}_{int(null)}';ip=G/f'inputs/{tag}_solve.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,crib=crib,seconds=cap,tag=tag));jobs.append(dict(name=name,case=i,null=null,input=pin(ip),output_path=str(op),tag=tag))
 def worker(job):
  ip=ROOT/job['input']['path'];op=Path(job['output_path']);cr=child('scripts/m103_1187_engine.py',[ip,op],cap+10,job['tag']);rr=read(op) if op.exists() else dict(status='CAPPED',reason=cr['reason']);return {k:v for k,v in job.items() if k not in ('output_path','tag')}|dict(output=pin(op) if op.exists() else None,status=rr['status'])
 with ThreadPoolExecutor(max_workers=2) as pool:jobs=list(pool.map(worker,jobs))
 seal=R/f'{stage.upper()}_{rung}_OUTPUT_SEAL1187.json';write(seal,dict(rows=jobs,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_grading=True))
 grades=[]
 for r in jobs:
  name=r['name'];i=r['case'];rr=read(ROOT/r['output']['path']) if r['output'] else dict(status='CAPPED');spec=read(ROOT/r['input']['path']);cert=certify(name,spec['ct'],rr);correct=0;residuals=None
  if cert['keys'] and not r['null']:
   original=read(G/f'answers/{stage}_{name}_{i}.json')['plaintext'];w=rr['witnesses'][-1];correct=sum(a==b for a,b in zip(sum(original,[]),sum(w['plaintext'],[])));residuals=1027-correct
  grades.append(r|dict(correct=correct if not r['null'] else None,passed=correct>=1007 and bool(cert['keys']) if not r['null'] else not cert['readable'],certification=cert,residuals=residuals,equivalence_certificate='Completelegalkeyexactlyreencryptseveryninebodycharacter' if cert['keys'] else None))
 write(R/f'{stage.upper()}_{rung}_GRADES1187.json',dict(rows=grades,output_seal=pin(seal),same_cap=cap));return grades

def ladder(names,rungs):
 clock('stage3_ladder_before',names=names,rungs=rungs);inputs=generate('ladder',names);powered={name:[] for name in names};allrows=[]
 for rung in rungs:
  remaining=(START+dt.timedelta(seconds=9300)-dt.datetime.now(dt.timezone.utc)).total_seconds()
  paid_cohort=math.ceil(len(inputs)*2/2)*(900 if rung=='R' else 600)
  if remaining<paid_cohort+60:
   write(R/f'LADDER_OMISSION_{rung}1187.json',dict(reason='Stage3boundarydoesnotfitcompletepairedcohortfullcaps',remaining=remaining,paid_cohort_seconds=paid_cohort));break
  rows=solvecohort('ladder',names,rung,inputs);allrows+=rows
  for name in names:
   sub=[r for r in rows if r['name']==name]
   if all(r['passed'] for r in sub):powered[name].append(rung)
  write(R/'LADDER1187.json',dict(rows=allrows,powered=powered,Lstar={name:(v[-1] if v else None) for name,v in powered.items()},omitted_rungs='Rnotlisted:twoslotRladderceiling3600splusallconditionalRgateceilings7200sexceedsremainingStage3budget;noRpowerclaim'))
 clock('stage3_ladder_complete');checkpoint('stage3 fresh naming-hidden ladder sealed before grading')
 return {name:(v[-1] if v else None) for name,v in powered.items()}

def gate(names_to_rung):
 names=list(names_to_rung);clock('stage3_gate_freeze_before');write(R/'GATE_FREEZE1187.json',dict(names_to_rung=names_to_rung,controller=pin('scripts/m103_1187_gate.py'),framing=dict(lengths=L,alphabet=ABC,post49charts=True,resets=[0,28,36,'bodycopystart']),common=pin('scripts/m103_1187_common.py'),certifier=[pin('scripts/m103_1187_certifier.py'),pin('scripts/m103_1187_independent.py'),pin('scripts/m103_1187_readability.py')],model=pin('scripts/m103_1187_models.py'),solver=[pin('scripts/m103_1187_engine.py'),pin('scripts/m103_1187_solver.py'),pin('scripts/m103_1187_cp.py'),pin('scripts/m103_1187_native.cpp')],source=[pin('scripts/m103_1187_source.py'),pin(R/'SOURCES1187.json')],null=pin('scripts/m103_1187_null_c24.py'),null_crib_policy='First24ciphercellslockedineverybodyplusstrictpublic/detectedblocks,histogramsandparentdoublecount;alllistedC24/C12/C8cribsremaintrueunderoriginalkey.',plants=list(range(1187400000,1187400004)),nulls=list(range(1187450000,1187450004)),cap_seconds={name:900 if rung=='R' else 600 for name,rung in names_to_rung.items()},success='>=3of4at>=1007/1027;completelegalkeyreencryptseverymessageexactly;allresidualsjointlyciphertextequivalent;modelswithuniqueplaintextneed1027;nullsnoreadableA27v3;all8outputssealedbeforegrading',readability=pin(R/'READABILITY1187.json'),all_with_Lstar_included=True,score_guided=False))
 checkpoint('stage3 frozen owner gate for every powered design before generating cases')
 inputs=generate('gate',names);rows=[]
 for rung in sorted(set(names_to_rung.values())):
  ns=[n for n in names if names_to_rung[n]==rung];rows+=solvecohort('gate',ns,rung,[r for r in inputs if r['name'] in ns])
 summary=[]
 for name in names:
  sub=[r for r in rows if r['name']==name];p=[r for r in sub if not r['null']];n=[r for r in sub if r['null']];passing=sum(r['passed'] for r in p)>=3 and all(r['passed'] for r in n);summary.append(dict(name=name,Lstar=names_to_rung[name],plant_correct=[r['correct'] for r in p],null_readable=sum(r['certification']['readable'] for r in n),passed=passing))
 write(R/'GATE1187.json',dict(summary=summary,rows=rows));clock('stage3_gate_complete');checkpoint('stage3 sealed fresh four-plant gates and null controls');return summary
if __name__=='__main__':
 x=read(sys.argv[1]);l=ladder(x['names'],x['rungs']);gate({n:r for n,r in l.items() if r})

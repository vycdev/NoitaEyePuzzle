"""Naming-hidden NH24 admission, exact ambiguity witnesses, ladder and owner gate."""
from fs1182_common import *
from fs1182_solver import model_spec
from fs1182_readability import score
from concurrent.futures import ThreadPoolExecutor
END=START+dt.timedelta(seconds=9600)

def room(seconds):return (END-dt.datetime.now(dt.timezone.utc)).total_seconds()>seconds+12

def plant(name,seed,tag):
 answer=G/f'answers/{tag}.json';ip=G/f'inputs/{tag}_source.json';op=G/f'outputs/{tag}_source.json';write(ip,dict(name=name,seed=seed,seconds=40,output=str(answer)))
 if not room(45):return dict(status='UNRUN_TIME_LIMIT',reason='Stage3boundary cannot fit the fixed40secondsource cap.')
 m=child('scripts/fs1182_plants.py',[ip,op],45,tag+'_source');rr=read(op) if op.exists() else dict(verdict='CAP',reason=m['reason'])
 return dict(status='READY' if rr['verdict']=='WITNESS' else 'SOURCE_CAPPED',answer=pin(answer) if answer.exists() else None,result=rr)

def solve_case(name,ct,crib,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=ct,crib=crib,seconds=cap-.5,tag=tag));m=child('scripts/fs1182_engine.py',[ip,op],cap,tag)
 if not op.exists():write(op,dict(status='CAPPED',reason=m['reason'],witnesses=[]))
 return dict(input=pin(ip),output=pin(op),cap=cap,monitor=m['reason'])

def grade(call,answer,kind='plant'):
 rr=read(ROOT/call['output']['path']);pt=answer['plaintext'];ct=answer['ciphertext'] if kind=='plant' else answer['matched_null_ciphertext'];correct=0;eq=False;text=None;readability=None
 if rr['status']=='SAT':
  witness=next(x for x in rr['witnesses'] if x['horizon']==1027);text=witness['plaintext'];assert physical(answer['name'],witness['key'],text)==ct;correct=sum(a==b for a,b in zip(sum(pt,[]),sum(text,[])));eq=True;readability=score(text)
 return dict(status=rr['status'],correct=correct,total=1027,exact_reencryption=eq,all_residuals_certified=eq,success=correct>=1007 and eq,readable=readability['accepted_v3'] if readability else False,readability=readability,readability_note='Frozen A27v3 report plus retained complete texts for literal review; no language objective enters the solver.',text=[''.join(ABC[a] for a in row) for row in text] if text is not None else None,output=call['output'])

def ambiguity(name,ct,crib,call,tag):
 rr=read(ROOT/call['output']['path']);w=next(x for x in rr['witnesses'] if x['horizon']==1027);q=[w['key']['sigma'].index(g) for g in range(83)];sp=model_spec(name,ct,crib);sp['forbid_q']=q;ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(native_spec=sp,seconds=599.5,tag=tag))
 if not room(600):return dict(status='UNRUN_TIME_LIMIT',changed_cells=None)
 m=child('scripts/fs1182_engine.py',[ip,op],600,tag);out=read(op) if op.exists() else dict(status='CAPPED');changed=None
 if out['status']=='SAT':
  alt=[[0]*len(row) for row in ct]
  for loc,txt in zip(sp['locations'],out['segments']):
   for (b,t),a in zip(loc,txt):alt[b][t]=a
  sig=[out['q'].index(x) for x in range(83)];assert physical(name,dict(sigma=sig),alt)==ct;changed=sum(a!=b for a,b in zip(sum(w['plaintext'],[]),sum(alt,[])));assert changed>0
 return dict(status=out['status'],changed_cells=changed,output=pin(op) if op.exists() else None,proof='Blocking all observed inverse-naming values exactly blocks the selected plaintext: equal plaintext forces those emissions; every different legal plaintext changes at least one observed inverse name.',monitor=m['reason'])

def cohort(name,pairs,rung,tag,gate=False):
 cap=900 if rung=='R' else 600;k=0 if rung=='R' else int(rung[1:]);N=4 if gate else 2
 if not room(math.ceil(2*N/2)*cap):return dict(rung=rung,status='UNRUN_TIME_LIMIT',powered=False,reason='Stage3boundary cannot fit the equal frozen plant/null caps and output sealing.',results=[])
 tasks=[]
 for i,p in enumerate(pairs):
  if p['status']!='READY':continue
  aa=read(ROOT/p['answer']['path']);crib=None if not k else [row[:k] for row in aa['plaintext']]
  for kind in ('plant','null'):tasks.append((i,kind,aa,crib))
 def work(x):
  i,kind,aa,crib=x;ct=aa['ciphertext'] if kind=='plant' else aa['matched_null_ciphertext'];return dict(index=i,kind=kind,answer=pairs[i]['answer'],call=solve_case(name,ct,crib,cap,f'{tag}_{rung}_{i}_{kind}'))
 with ThreadPoolExecutor(max_workers=2) as pool:sealed=list(pool.map(work,tasks))
 seal=R/f'SEAL_{tag}_{rung}_1182.json';write(seal,dict(cases=[dict(index=x['index'],kind=x['kind'],output=x['call']['output'],input=x['call']['input']) for x in sealed],before_answer_grading=True))
 results=[dict(index=x['index'],kind=x['kind'],**grade(x['call'],read(ROOT/x['answer']['path']),x['kind'])) for x in sealed];plants=[x for x in results if x['kind']=='plant'];nulls=[x for x in results if x['kind']=='null'];success=sum(x['success'] for x in plants);powered=len(plants)==len(nulls)==N and success>=(3 if gate else 2) and not any(x['readable'] for x in nulls)
 return dict(rung=rung,status='PASS' if powered else 'FAIL',powered=powered,successes=success,results=results,cap=cap,seal=pin(seal))

def main():
 clock('stage3_start');ss=read(R/'CENSUS1182.json')['summary'];flex=sorted([x for x in ss if x['label']=='FLEXIBLE'],key=lambda x:-x['median_bracket'][0])[:3];dev=[]
 for x in flex:
  n=x['name'];tag='dev_'+n;p=plant(n,1182101000+NAMES.index(n),tag)
  if p['status']!='READY' or not room(600):dev.append(dict(name=n,status=p['status'] if p['status']!='READY' else 'UNRUN_TIME_LIMIT',admitted=False));continue
  aa=read(ROOT/p['answer']['path']);crib=[row[:24] for row in aa['plaintext']];cc=solve_case(n,aa['ciphertext'],crib,600,tag+'_NH24');rr=grade(cc,aa);amb=ambiguity(n,aa['ciphertext'],crib,cc,tag+'_ambiguity') if rr['status']=='SAT' else dict(status='NO_WITNESS',changed_cells=None);dev.append(dict(name=n,**rr,identifiability=amb,admitted=rr['success']))
 write(R/'A4_1182.json',dict(rows=dev,flexible_designs=[x['name'] for x in flex],status='NO_FLEXIBLE_DESIGN' if not flex else 'COMPLETE'))
 admitted=[x['name'] for x in dev if x['admitted']]
 protocol=dict(designs=admitted,sources=pin(R/'SOURCES1182.json'),readability=pin(R/'READABILITY1182.json'),chart_control=pin(R/'CHART_CONTROL1182.json'),source_recipe=pin(ROOT/'scripts/m102_1181_admission_v3.py'),table_pin=pin(G/'pinned/finite_tables.json'),rungs=['C24','C12','C8','R'],caps=dict(crib=600,R=900),plant_seeds={n:[1182110000+100*NAMES.index(n)+i for i in range(2)] for n in admitted},null_seeds={n:[1182150000+100*NAMES.index(n)+i for i in range(2)] for n in admitted},source='Unchanged1181 proper-root-coloring0.8uniform+0.2fresh-book prior and physical constraints; source searches cap40seconds, never choose by decoder/language/copy score.',success='Both plants>=1007/1027 with all residuals proven equivalent by full legal keys and exact re-encryption; no readable null. Every rung receives both plants and nulls unless the fixed Stage3time boundary forbids full equal caps.',files=[pin(ROOT/p) for p in ['scripts/fs1182_engine.py','scripts/fs1182_cp.py','scripts/fs1182_solver.py','scripts/fs1182_plants.py','scripts/fs1182_stage3.py']])
 write(R/'DECODER_FREEZE1182.json',protocol);checkpoint('stage3 NH24 admission and decoder freeze before fresh ladder')
 ladder={};gates=[]
 for n in admitted:
  with ThreadPoolExecutor(max_workers=2) as pool:pairs=list(pool.map(lambda i:plant(n,protocol['plant_seeds'][n][i],f'ladder_{n}_{i}'),range(2)))
  rungs=[cohort(n,pairs,r,f'ladder_{n}') for r in protocol['rungs']];Lstar=next((x['rung'] for x in reversed(rungs) if x['powered']),None);ladder[n]=dict(rungs=rungs,Lstar=Lstar)
  if Lstar:gates.append((n,Lstar))
 write(R/'LADDER1182.json',ladder)
 gp=dict(designs=[n for n,r in gates],rungs=dict(gates),plants={n:[1182400000+100*NAMES.index(n)+i for i in range(4)] for n,r in gates},nulls={n:[1182450000+100*NAMES.index(n)+i for i in range(4)] for n,r in gates},rule='At least3of4 fresh plants>=98%, every residual in legal ciphertext-equivalence class, exact all-body re-encryption, four matched nulls without readable text; all8 outputs sealed before grading.',source=protocol['source'],same_decoder=pin(R/'DECODER_FREEZE1182.json'))
 write(R/'GATE_FREEZE1182.json',gp);checkpoint('stage3 owner gate freeze for every powered Lstar')
 results=[]
 for n,r in gates:
  with ThreadPoolExecutor(max_workers=2) as pool:pairs=list(pool.map(lambda i:plant(n,gp['plants'][n][i],f'gate_{n}_{i}'),range(4)))
  results.append(dict(name=n,**cohort(n,pairs,r,f'gate_{n}',gate=True)))
 write(R/'OWNER_GATE1182.json',dict(rows=results,gated=[x['name'] for x in results if x['powered']],status='NO_FLEXIBLE_DESIGN' if not flex else 'NO_ADMITTED_DECODER' if not admitted else 'COMPLETE'));clock('stage3_complete',flexible=len(flex),admitted=len(admitted),gated=sum(x['powered'] for x in results));checkpoint('stage3 ladder and owner gate outcomes')
if __name__=='__main__':main()

"""Conditional fresh GROW2 power pilot; never invoked before exposed depth pass."""
from gr1029_runner import *
import resource,select,types,ast

def completion_context():
 # Execute only the pinned IO class/portfolio/encoder definitions. All writes
 # use1029 storage; the unchanged1019 native completion binary stays read-only.
 context=dict(G=G,PG=H13/'generated',resource=resource,time=time,subprocess=subprocess,select=select,os=os,json=json,sha=sha,canon=lambda z:json.dumps(z,sort_keys=True,separators=(',',':')))
 definitions(LANE3/'scripts/hy1019_common.py',['encode995'],context)
 definitions(LANE3/'scripts/hy1019_batch.py',['Batch'],context)
 definitions(LANE3/'scripts/hy1019_develop.py',['portfolio'],context)
 return context

def freeze():
 s=read(R/'ARM_SELECTION1029.json');assert s['power_pilot_admitted']
 engine=read(R/'ENGINE1029.json');reserved=read(R/'RESERVATIONS1029.json')['new_books'];books=[]
 for a in[27,30]:books += [b for b in reserved if b['A']==a][:2]
 assert len(books)==4
 protocol=dict(status='FROZEN_BEFORE_FRESH_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),selected_arm=s['selected_arm'],engine=engine['binary'],engine_source=engine['source'],B_width=read(R/'ARM_FREEZE1029.json')['B']['width'],depth=32,case_cap_seconds=600,growth_cap_seconds=600,completion='Only if the final grown frontier contains1..32 prefixes: frozen1019 P1 (ANNEAL1:LDS4), allA4pairs/free naming, prefixes in frozen score/code order, first complete witness selected. Each P1 call has min(300,remaining case seconds); case600seconds includes growth and completion. A capped grower with no affordable completed frontier is unresolved, never projected into a key.',pilot_books=books,seeds=dict(source='1029100000+i',key='1029200000+i',null='1029300000+i',search='1029500000+i'),source_law='Unchanged1023/1025 verbatim-window construction with36opening forks and18copied34letter passages; disclosed seams.',null_law='Unchanged1025 E1/W1-mask-preserving959/947/759 builder; same parent certificates; no redraw.',pass_rule='True opening retained in>=3of4plants at every completed wave through32letters/body (or earlier completed affordable frontier1..32); <=32 final prefixes per successful plant; every matched null frontier EMPTY; unchanged1019P1 completes full legal puzzle key in>=3of4and exact physical re-encryption. Outputs sealed before answer comparison. Capped/empty/incorrect positives fail power.',call_order='All4null/plant growth+completion pipelines, one serial numerical worker; all outputs sealed before comparison.',completion_assets=[pin(H19/'generated/batch_engine'),pin(LANE3/'scripts/hy1019_develop.py'),pin(LANE3/'scripts/hy1019_batch.py'),pin(LANE3/'scripts/hy1019_common.py')],runner=pin(Path(__file__)),grader=pin(ROOT/'scripts/rt1023_common.py'))
 write(R/'PILOT_PROTOCOL1029.json',protocol)

def generate():
 clock('stage3_before_plants');f=read(R/'PILOT_PROTOCOL1029.json');assert f['status']=='FROZEN_BEFORE_FRESH_PLANTS'
 jobs=[]
 for i,b in enumerate(f['pilot_books']):
  a=b['A'];source=OG/f"books/A{a}_{b['book']}.txt";assert sha(source)==b['normalized_sha256'];(G/f"books/A{a}_{b['book']}.txt").write_bytes(source.read_bytes())
  text,source_info=plant_text(b['book'],a,1029100000+i);rng=random.Random(1029200000+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q);ct=physical(83,a,w,q,text=text)[1]
  null,cert=make_null(ct,1029300000+i);base=dict(n=83,a=a,ct=ct,cr=[[]for _ in ct]);ans=dict(w=w,q=q,text=text,source=source_info)
  write(G/f'inputs/power_{i}_plant.json',base);write(G/f'inputs/power_{i}_null.json',{**base,'ct':null});write(G/f'answers/power_{i}.json',ans);write(G/f'power_{i}_null_certificate.json',cert)
  assert grade(83,a,ct,w,q,ans)['owner_pass'];jobs.append(dict(case=i,A=a,book=b['book'],input=pin(G/f'inputs/power_{i}_plant.json'),null=pin(G/f'inputs/power_{i}_null.json'),answer=pin(G/f'answers/power_{i}.json'),certificate=pin(G/f'power_{i}_null_certificate.json')))
 write(R/'POWER_INPUT_SEAL1029.json',dict(jobs=jobs,protocol=pin(R/'PILOT_PROTOCOL1029.json'),before_any_search=True,separation='One executor procedural; no answers passed to solver. Not independent-human or OS enforced.'))

def execute():
 f=read(R/'PILOT_PROTOCOL1029.json');jobs=read(R/'POWER_INPUT_SEAL1029.json')['jobs'];context=completion_context();records=[]
 for job in jobs:
  i=job['case']
  for variant in['null','plant']:
   clock('stage3_before_pipeline',case=i,variant=variant);start=time.monotonic();d=read(G/f'inputs/power_{i}_{variant}.json');rows,call=run(f'power_{i}_{variant}_grow',d,kind=0 if f['selected_arm']=='B'else 4,width=f['B_width'],depth=32,cap=600,binary=Path(f['engine']['path']))
   fronts=[r for r in rows if r['type']=='frontier'];leaf=[r for r in rows if r['type']=='leaf'];candidates=[]
   if f['selected_arm']=='B'and fronts:
    candidates=[dict(code=p[0],score=p[1])for p in fronts[-1]['prefixes']]
   elif f['selected_arm']=='D':candidates=[dict(code=p['code'],score=p['score'])for p in leaf]
   candidates.sort(key=lambda p:(-p['score'],p['code']));completion=[];selected=None
   if 0<len(candidates)<=32 and call['summary']['status']!='CAPPED':
    ev=events(d['ct'],32)
    with context['Batch'](d['a'],binary=H19/'generated/batch_engine')as worker:
     for index,c in enumerate(candidates):
      remaining=600-(time.monotonic()-start)
      if remaining<=.1:break
      crib=[[]for _ in d['ct']]
      for char,e in zip(c['code'],ev):
       for j in e['bodies']:crib[j].append(ord(char)-97)
      packet=dict(n=83,a=d['a'],ct=d['ct'],cr=crib,cap=min(300,remaining),limit=1,en=0,variant=2,seed=1029500000+i,profile=0,domains=[list(range(d['a'])),list(range(d['a'])),[0],[0]],q=[-1]*83)
      hs,stages,first=context['portfolio'](worker,f'power_{i}_{variant}_p1_{index}',packet,'P1',min(300,remaining));completion.append(dict(index=index,code=c['code'],stages=stages,first=first))
      if hs:selected=hs[0];break
   record=dict(case=i,variant=variant,growth=call,final_prefixes=len(candidates),completion=completion,selected=selected,pipeline_seconds=time.monotonic()-start);records.append(record);write(G/'POWER_PROGRESS1029.json',records)
 write(R/'POWER_OUTPUT_SEAL1029.json',dict(records=records,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_truth_comparison=True))

def evaluate():
 f=read(R/'PILOT_PROTOCOL1029.json');records=read(R/'POWER_OUTPUT_SEAL1029.json')['records'];grades=[]
 for i in range(4):
  plant=next(r for r in records if r['case']==i and r['variant']=='plant');null=next(r for r in records if r['case']==i and r['variant']=='null');answer=read(G/f'answers/power_{i}.json');d=read(G/f'inputs/power_{i}_plant.json');ev=events(d['ct'],32);truth=''.join(chr(97+answer['text'][e['bodies'][0]][e['position']])for e in ev)
  rows=[json.loads(s)for s in Path(plant['growth']['output']['path']).read_text().splitlines()];fronts=[r for r in rows if r['type']=='frontier'];retained=bool(fronts)and all(any(p[0]==truth[:r['step']+1]for p in r['prefixes'])for r in fronts)and fronts[-1]['complete_depth']==32
  if f['selected_arm']=='D':retained=any(r['type']=='leaf'and r['code']==truth for r in rows)
  key=plant['selected'];g=grade(83,d['a'],d['ct'],key['keyword'],key['q'],answer)if key else dict(owner_pass=False,reencrypts=False,correct=0,total=1027)
  success=retained and 0<plant['final_prefixes']<=32 and g['reencrypts']and plant['pipeline_seconds']<=600
  grades.append(dict(case=i,A=d['a'],retained=retained,final_prefixes=plant['final_prefixes'],grade=g,success=success,null_empty=null['growth']['summary']['status']=='EMPTY'and null['selected']is None))
 passed=sum(g['success']for g in grades)>=3 and all(g['null_empty']for g in grades)
 write(R/'POWER_PILOT1029.json',dict(status='PASS'if passed else'FAIL_POWER',grades=grades,passed_cases=sum(g['success']for g in grades),nulls_empty=all(g['null_empty']for g in grades),gate_admitted=passed,eye_calls=0))
 clock('stage3_complete',passed=passed,cases=sum(g['success']for g in grades))
if __name__=='__main__':
 {'freeze':freeze,'generate':generate,'run':lambda:(execute(),evaluate())}[sys.argv[1]]()

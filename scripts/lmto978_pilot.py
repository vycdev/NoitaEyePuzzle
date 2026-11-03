"""Budget-frozen serial language-order pilot; every output sealed before grading."""
from lmto978_controls import call
from lmto978_baseline import *
MODEL=G/'ordering.bin'

def main():
 assert read(D/'CONTROLS.json')['status']=='PASS';start=used();boundary('stage3_start')
 oldrows=read(OLD/'CRIB_INPUTS.json');hist=[r for r in oldrows if r['family']==0 and r['kind']=='plant' and r['rung'] in (1,2)]
 records=[]
 for j,r in enumerate(hist):
  p=read(ROOT/r['input']['path']);a=read(OLD/f"generated/answers/{r['answer_id']}.json")
  # Only input preparation sees answers; the native worker receives ciphertext,
  # explicit crib/equalities, and the already-frozen public-book model.
  bid=a['source']['book'];seed=978300000+100*j
  # The historical wrong packet may contain only its original known prefix;
  # generate a fresh complete wrong source for a consistent rung adaptation.
  sourcepath=ROOT/f"results/struct_actions_970_20261103/generated/books/text{bid}.txt"
  (G/'books'/f'text{bid}.txt').write_bytes(sourcepath.read_bytes())
  nk,nt,audit=make(f'H{j}K',bid,seed+50,True)
  wrong=prose(bid,seed+75)['pt']
  records.append(dict(name=f'H{j}',cohort='historical',plant=j,packet=p,text=a['source']['pt'],wrong=wrong,kernel=nk,kerneltext=nt,answer_path=str(OLD/f"generated/answers/{r['answer_id']}.json")))
 for ri,cohort in [(2,'fresh_1x'),(3,'fresh_half')]:
  for i in range(4):
   aid=f'B{ri}_{i}';a=read(G/'answers'/f'{aid}.json');k=read(G/'answers'/f'{aid}K.json')
   records.append(dict(name=aid,cohort=cohort,plant=i,packet=read(G/'inputs'/f'{aid}.json'),text=a['source']['pt'],wrong=prose(BOOK_IDS[(i+1)%4],978310000+ri*100+i)['pt'],kernel=read(G/'inputs'/f'{aid}K.json'),kerneltext=k['source']['pt'],answer_path=str(G/'answers'/f'{aid}.json')))
 # Historical normalized sources are checked against the model by hash too.
 training=read(D/'MODEL_FREEZE.json')['training']
 assert not {r['normalized']['sha256'] for r in training}&{pin(G/'books'/f"text{r['packet'].get('book',read(r['answer_path'])['source']['book'])}.txt")['sha256'] for r in records}
 plan=[]
 def add(cap,rung,cohort):
  for r in records:
   if r['cohort']!=cohort:continue
   for kind in ['plant','wrong','kernel']:plan.append(dict(cap=cap,rung=rung,name=r['name'],cohort=cohort,plant=r['plant'],kind=kind))
 for rung in [1,.5,0]:add(60,rung,'historical')
 add(300,1,'historical')
 for rung in [1,.5,0]:
  for cohort in ['fresh_1x','fresh_half']:add(60,rung,cohort)
 for rung in [.5,0]:add(300,rung,'historical')
 for rung in [1,.5,0]:
  for cohort in ['fresh_1x','fresh_half']:add(300,rung,cohort)
 assert len(plan)==216
 write(D/'PILOT_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),solver=pin(G/'solver'),model=pin(MODEL),caps=[60,300],rungs=[1,.5,0],cohorts=['historical','fresh_1x','fresh_half'],plan=plan,budget_seconds=4200,worst_case_full_grid_seconds=sum(c['cap'] for c in plan),budget_rule='Do not start a cell unless its full cap plus2 seconds fits70 machine minutes and the three-hour new-cell cutoff. Stop the remainder at first unaffordable cell. Stage6 still runs.',zero_crib_wrong='With no crib the wrong-crib constraint packet is identical to the plant; native inputs and seeds match, so reuse the sealed deterministic output, explicitly nonindependent.',seed_recipe='978320000+1000*cap_index+100*rung_index+plant_index (same for paired wrong/kernel)',no_gate_credit=True))
 write(G/'pilot_records.json',records);rows=[];lookup={r['name']:r for r in records};stopped=None;duplicates={}
 for ci,c in enumerate(plan):
  cap=c['cap'];r=lookup[c['name']];tag=f"P_{cap}_{str(c['rung']).replace('.','p')}_{c['name']}_{c['kind']}"
  clock=boundary('before_'+tag)
  required=0 if c['rung']==0 and c['kind']=='wrong' else cap
  if used()-start+required+2>4200 or clock['new_cell_seconds']>=10800 or clock['awake_seconds']+required+120>=14400:
   stopped=dict(cell=ci,tag=tag,reason='70-minute pilot machine budget' if used()-start+required+2>4200 else 'task time limit',remaining=len(plan)-ci);break
  q=crib(r['kernel'] if c['kind']=='kernel' else r['packet'],r['kerneltext'] if c['kind']=='kernel' else r['wrong'] if c['kind']=='wrong' else r['text'],c['rung'])
  seed=978320000+1000*(cap==300)+100*[1,.5,0].index(c['rung'])+records.index(r)
  if c['rung']==0 and c['kind']=='wrong':
   original=duplicates[(cap,r['name'])];x=read(G/'outputs'/f'{original}.json')
   # Check actual native bytes including seed before assigning duplicate credit.
   txt=G/'inputs'/f'{tag}.txt';native(txt,q,cap,seed)
   assert txt.read_bytes()==(G/'inputs'/f'{original}.txt').read_bytes()
   write(G/'inputs'/f'{tag}.json',q)
   output=pin(G/'outputs'/f'{original}.json');duplicate_of=original
  else:
   write(G/'ACTIVE.json',dict(tag=tag,started_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
   x=call(tag,q,cap,seed,G/'solver',MODEL)
   (G/'ACTIVE.json').unlink();output=pin(G/'outputs'/f'{tag}.json');duplicate_of=None
   if c['rung']==0 and c['kind']=='plant':duplicates[(cap,r['name'])]=tag
  rows.append(dict(**c,tag=tag,input=pin(G/'inputs'/f'{tag}.json'),output=output,duplicate_of=duplicate_of,answer_path=r['answer_path']))
  write(D/'PILOT_CHECKPOINT.json',dict(rows=rows,checkpoint=boundary('after_'+tag),pilot_seconds=used()-start))
  print(tag,x['status'],x['seconds'],'DUPLICATE' if duplicate_of else '',flush=True)
 # Seal all numerical outputs before the grading pass.
 for c in rows:
  op=ROOT/c['output']['path'];s=read(op.with_suffix('.SEAL.json'));assert pin(op)==s['output']
 for c in rows:
  ans=read(c['answer_path'])['source']['pt']
  c['grade']=grade(read(ROOT/c['input']['path']),read(ROOT/c['output']['path']),ans)
 summary=[]
 for cap in [60,300]:
  for rung in [1,.5,0]:
   for cohort in ['historical','fresh_1x','fresh_half']:
    rr=[r for r in rows if r['cap']==cap and r['rung']==rung and r['cohort']==cohort];pp=[r for r in rr if r['kind']=='plant']
    summary.append(dict(cap=cap,rung=rung,cohort=cohort,recovered=sum(r['grade']['recovered'] for r in pp),plants=len(pp),wrong_keys=sum(r['grade']['valid'] for r in rr if r['kind']=='wrong'),wrongs=sum(r['kind']=='wrong' for r in rr),kernel_keys=sum(r['grade']['valid'] for r in rr if r['kind']=='kernel'),kernels=sum(r['kind']=='kernel' for r in rr),complete=len(rr)==12))
 labels=[]
 if any(r['wrong_keys'] or r['kernel_keys'] for r in summary):labels=['LM_LOOSE']
 else:
  if any(r['rung']==1 and r['complete'] and r['recovered']>=3 for r in summary):labels.append('LM_1X')
  if any(r['rung']==0 and r['complete'] and r['recovered']>=3 for r in summary):labels.append('LM_0X')
  if not labels:labels=['LM_WEAK']
 write(D/'PILOT_RESULTS.json',dict(rows=rows,summary=summary,labels=labels,incomplete=stopped,all_sealed_before_grade=True,machine_seconds=used()-start))
 write(D/'STAGE3.json',boundary('stage3_complete'));print(labels,stopped,flush=True)
if __name__=='__main__':main()

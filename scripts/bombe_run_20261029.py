"""Bombe pilot/bench controller; at most six native workers, no actual-input engine run."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
from bombe_check_20261029 import Checker,true_menu
import statistics
BIN=GEN/'bombe'

def run_one(item,plants,repeat=1,check=True,suffix='out'):
 stem=item['stem'];p=plants[item['packet']];cases=read(GEN/(stem+'.cases.json'));output=GEN/(stem+'.'+suffix+'.jsonl');begin=time.monotonic()
 subprocess.run([str(BIN),str(GEN/(stem+'.in')),str(output),str(repeat)],check=True)
 wall=time.monotonic()-begin;rows=[json.loads(line) for line in output.read_text().splitlines()];assert len(rows)==len(cases)
 counts={};examples=[]
 for c,r in zip(cases,rows):
  if c['kind']=='true':
   true_menu(c['known'],p['ciphertext'],p['key'],p['A'],p['law']);assert r['status']=='NOT_REFUTED',('FALSE_REJECTION',stem,r)
  if check and r['status']=='REJECTED':
   proof=Checker(p['A'],p['law']).check(c['known'],p['ciphertext'],r['trace'])
   if len(examples)<2:examples.append(dict(stem=stem,known=c['known'],result=r,proof=proof))
  r['kind']=c['kind'];counts[c['kind']]=counts.get(c['kind'],0)+1
 return dict(stem=stem,level=item['level'],packet=item['packet'],rows=rows,wall_s=wall,verified=sum(r['status']=='REJECTED' for r in rows) if check else 0,examples=examples)

def stats(values):
 v=sorted(values);return dict(n=len(v),median=statistics.median(v),p95=v[math.ceil(.95*len(v))-1],mean=statistics.mean(v),min=min(v),max=max(v))

def run(suite):
 clock('stage2/3 before '+suite+' native single-worker run');inputs=read(OUT/f'B_{suite.upper()}_INPUTS.json');plants=read(GEN/f'{suite}_plants.json');results=[]
 # Sequential production: each latency distribution is measured with one computational worker.
 for i,item in enumerate(inputs['rows']):
  rr=run_one(item,plants);results.append(rr)
  if i%16==0:print(suite,i,len(inputs['rows']),sum(r['verified'] for r in results),flush=True);clock(suite+' checkpoint '+str(i))
 summary=[]
 for level in inputs['levels']:
  rows=[r for block in results if block['level']==level for r in block['rows']]
  for kind in ['true','natural','mutated','random']:
   cc=[r for r in rows if r['kind']==kind];rejected=sum(r['status']=='REJECTED' for r in cc)
   summary.append(dict(level=level,kind=kind,n=len(cc),rejected=rejected,rejection_rate=rejected/len(cc),undecided_fraction=1-rejected/len(cc),latency_us=stats([r['us'] for r in cc]),engine_guesses_per_s=1e6/statistics.mean(r['us'] for r in cc),forced_equalities=stats([r['unions'] for r in cc]),relative_phi=stats([r['phi_relative_to_0'] for r in cc]),phi_max_component=stats([r['phi_max_component'] for r in cc]),phi_equalities=stats([r['phi_equalities'] for r in cc]),phi_information_lower_bound_bits=stats([(math.lgamma(83)-math.lgamma(84-r['phi_max_component']))/math.log(2) for r in cc]),trace_length=stats([len(r['trace']) for r in cc])))
 put(OUT/f'B_{suite.upper()}_SINGLE.json',dict(summary=summary,true_false_rejections=sum(r['rejected'] for r in summary if r['kind']=='true'),all_rejections_independently_verified=sum(r['verified'] for r in results),examples=[x for r in results for x in r['examples']][:12],clock=clock(suite+' single-worker and independent trace checks complete')))
 put(GEN/f'{suite}_single_blocks.json',[{k:v for k,v in r.items() if k!='rows'} for r in results]);print(json.dumps([dict(level=r['level'],kind=r['kind'],n=r['n'],rejected=r['rejected'],per_s=round(r['engine_guesses_per_s'])) for r in summary]),flush=True)

def throughput(suite,repeat=20):
 from bombe_data_20261029 import write_bank
 inputs=read(OUT/f'B_{suite.upper()}_INPUTS.json');plants=read(GEN/f'{suite}_plants.json');summary=[]
 for level in inputs['levels']:
  items=[i for i in inputs['rows'] if i['level']==level]
  for kind in ['natural','mutated','random','all']:
   clock('stage3 six-worker '+suite+' '+level+' '+kind);jobs=[]
   for item in items:
    stem=item['stem'];p=plants[item['packet']];cases=[c for c in read(GEN/(stem+'.cases.json')) if c['kind']!='true' and (kind=='all' or c['kind']==kind)]
    inp=GEN/(stem+'.six_'+kind+'.in');write_bank(inp,p,cases);jobs.append((inp,GEN/(stem+'.six_'+kind+'.jsonl'),len(cases)))
   begin=time.monotonic()
   for at in range(0,len(jobs),6):
    children=[subprocess.Popen([str(BIN),str(inp),str(out),str(repeat)]) for inp,out,n in jobs[at:at+6]]
    try:
     for child in children:assert child.wait()==0
    finally:
     for child in children:
      if child.poll() is None:child.terminate();child.wait()
   wall=time.monotonic()-begin;n=sum(j[2] for j in jobs)*repeat
   row=dict(level=level,kind=kind,workers=6,repeat=repeat,guesses=n,wall_s=wall,guesses_per_s=n/wall,per_worker=n/wall/6,includes='six direct single-thread native children at a time; process launch, input parse, repeated native runs, output writes and waiting; no wrapper worker processes/threads')
   summary.append(row);print(row,flush=True)
 put(OUT/f'B_{suite.upper()}_SIX.json',dict(rows=summary,clock=clock(suite+' six-worker checkpoint')))

def oldcheck():
 from anchor_site_crib_exact_20261028 import solve
 clock('stage2 before step56 fixed-true-key comparison');ps=read(GEN/'pilot_plants.json');rows=[]
 for i in range(208):
  p=ps[i%16];n=[2,3,5,7,9,12,16,20,24,26,28,30,32][i//16];known=[r[:n] for r in p['plaintext']];q=dict(A=p['A'],ciphertext=p['ciphertext'],known=known)
  old=solve(q,8,key=p['key'],fixed_key=True)
  assert old['status'] in ['OPTIMAL','FEASIBLE'],('old solver not feasible',i,old['status'])
  item=dict(stem=f'old_{i}',packet=i%16,level=n)
  from bombe_data_20261029 import write_bank
  write_bank(GEN/(item['stem']+'.in'),p,[dict(known=known)]);subprocess.run([str(BIN),str(GEN/(item['stem']+'.in')),str(GEN/(item['stem']+'.jsonl'))],check=True)
  new=json.loads((GEN/(item['stem']+'.jsonl')).read_text());assert new['status']=='NOT_REFUTED'
  rows.append(dict(case=i,plant=i%16,per_body=n,old_status=old['status'],old_seconds=old['seconds'],new_status=new['status']))
  if i%32==0:print('old',i,flush=True);clock('step56 comparison '+str(i))
 put(OUT/'B_OLD_SOLVER_AGREEMENT.json',dict(cases=len(rows),feasible_true_key=len(rows),false_rejections=0,rows=rows,clock=clock('stage2 old solver comparison checkpoint')))
if __name__=='__main__':
 if sys.argv[1]=='run':run(sys.argv[2])
 elif sys.argv[1]=='six':throughput(sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 20)
 elif sys.argv[1]=='old':oldcheck()

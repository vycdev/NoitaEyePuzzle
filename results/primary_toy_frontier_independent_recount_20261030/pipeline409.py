import csv, hashlib, itertools, json, math, os, pathlib, statistics, subprocess, sys, time
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import numpy as np
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'; G.mkdir(exist_ok=True)
SOURCE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/support_lateness_tradeoff_20261030')
IDS=[(381,'main',f'TC{i}') for i in range(4,8)]+[(386,'pilot',x) for x in ('AS8','LC8','EQ8','CW8')]
CELLS=list(itertools.product(range(6,10),range(2,5),range(3)))
def dump(path,obj): path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def stamp(name):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':name,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def cell(c):
 n=c['draws']; assert n==c['keys']*c['words'] and sum(c['pmf'])==n and sum(i*x for i,x in enumerate(c['pmf']))==c['support_sum']; assert 0<=c['early']<=c['total']<=8*n and c['aligned']<=n
 return dict(support=c['support_sum']/n,delta=c['support_sum']/n/5,rho2=c['repeat_sum']/n/4,E2of8=c['early']/c['total'] if c['total'] else None,aligned_probability=c['aligned']/n,aligned_support=c['aligned_support_sum']/c['aligned'] if c['aligned'] else None,aligned_rho2=c['aligned_repeat_sum']/c['aligned']/4 if c['aligned'] else None,support_pmf=[x/n for x in c['pmf']])
def B(n,l):return (n-(n-1)*((n-2)/(n-1))**(l-1))/l
def fit(rows):
 assert sorted((c['N'],c['A'],c['arm']) for c in rows)==CELLS
 d=[cell(c) for c in rows]; assert all(x['E2of8'] is not None for x in d)
 X=np.array([[1,x['E2of8'],x['rho2']] for x in d]); y=np.array([x['delta']/B(c['N'],5) for x,c in zip(d,rows)])
 return np.linalg.lstsq(X,y,rcond=None)[0].tolist()
def transfer(groups,coef):
 result=[]
 for study,stage,arm in IDS:
  rr=[r for r in groups if int(r['study'])==study and r['stage']==stage and r['arm']==arm and r['control']=='False']; pos=[r for r in rr if int(r['support'])>0]; assert rr and pos
  obs=statistics.median(float(r['delta']) for r in pos); pred=[]
  for mode in range(3):
   vals=[]
   for r in pos:
    base=B(83,int(r['L'])); e=float(r['E8']); rho=float(r['rho8']); vals.append(base*([coef[0]+coef[1]*e+coef[2]*rho,1,coef[0]+coef[2]*rho][mode]))
   p=statistics.median(vals); err=abs(obs/p-1);pred.append(dict(prediction=p,error=err,hit=err<=.15))
  result.append(dict(study=study,stage=stage,arm=arm,groups=len(rr),positive=len(pos),absent=len(rr)-len(pos),observed=obs,rules=pred))
 return result
def compare(a,b,tol=1e-12):
 if type(a)!=type(b):return False
 if isinstance(a,dict):return a.keys()==b.keys() and all(compare(a[k],b[k],tol) for k in a)
 if isinstance(a,list):return len(a)==len(b) and all(compare(x,y,tol) for x,y in zip(a,b))
 if isinstance(a,float):return math.isclose(a,b,rel_tol=0,abs_tol=tol)
 return a==b
def run(c):return json.loads(subprocess.check_output([str(G/'recount409'),*map(str,c)],text=True))
def readrows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def write_rows(p,rows):p.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows))
def prep():
 stamp('preparation_start'); pre=json.loads(subprocess.check_output([str(G/'precheck409')],text=True));dump(P/'PHYSICAL_PRECHECK.json',pre)
 # Complete artificial pipeline and corruption tests; hash each changed serialization afresh.
 rows=[]
 for i,(n,a,arm) in enumerate(CELLS):
  z={'N':n,'A':a,'arm':arm,'keys':1,'words':100,'draws':100,'support_sum':300+(i%3)*10,'repeat_sum':50+(i%7),'early':10+(i%5),'total':40+(i%7),'aligned':50,'aligned_support_sum':150,'aligned_repeat_sum':25,'pmf':[0,0,0,100-(i%3)*10,(i%3)*10,0]};rows.append(z)
 fresh=G/'artificial_empty';fresh.mkdir(exist_ok=False);write_rows(fresh/'cells.jsonl',rows); restored=readrows(fresh/'cells.jsonl'); co=fit(restored);dump(fresh/'fit.json',co)
 sample=[dict(study=str(s),stage=st,arm=a,control='False',support='4',L='5',delta='0.8',E8='0.2',rho8='0.1') for s,st,a in IDS];tr=transfer(sample,co);dump(fresh/'transfer.json',tr)
 assert compare(rows,restored) and compare(co,json.loads((fresh/'fit.json').read_text())) and compare(tr,json.loads((fresh/'transfer.json').read_text()))
 tests={};
 for kind in ('missing','duplicate','arm','pmf','fit','transfer'):
  x=json.loads(json.dumps(rows)); cc=co[:];tt=json.loads(json.dumps(tr))
  if kind=='missing':x.pop()
  if kind=='duplicate':x.append(x[0])
  if kind=='arm':x[0]['arm']=1
  if kind=='pmf':x[0]['pmf'][3]-=1;x[0]['pmf'][4]+=1
  if kind=='fit':cc[0]+=.01
  if kind=='transfer':tt[0]['observed']+=.01
  path=fresh/(kind+'.json');dump(path,{'cells':x,'fit':cc,'transfer':tt}); _=sha(path)
  try:
   fit(x); valid=compare(x,rows) and compare(cc,co) and compare(tt,tr)
  except (AssertionError,ValueError):valid=False
  tests[kind]=not valid
 assert all(tests.values()); assert abs(1.149999/1-1)<=.15 and abs(1.150001/1-1)>.15
 # Explicit null denominators and serialization of all final status alternatives.
 z=rows[0].copy();z['total']=z['early']=z['aligned']=0;assert cell(z)['E2of8'] is None and cell(z)['aligned_support'] is None
 prose={'MATCH':'MATCH: all declared cell, coefficient and transfer comparisons agree within frozen tolerances.', 'DISCREPANCY':'DISCREPANCY: one or more declared comparisons disagree; preserve the independent result.', 'INCOMPLETE':'INCOMPLETE: required comparisons were not completed; no agreement verdict is warranted.'}; dump(fresh/'prose.json',prose);assert json.loads((fresh/'prose.json').read_text())==prose
 dump(P/'PREPARATION.json',{'physical':pre,'rehash_corruption_tests':tests,'artificial_pipeline':'PASS','zero_denominators':'PASS','boundary':'PASS','status_serialization':'PASS'})
 stamp('preparation_checkpoint')
def pilot():
 stamp('pilot_start');t=time.monotonic();rows=[run(c) for c in CELLS[:3]]
 for c in rows:cell(c)
 write_rows(P/'PILOT.jsonl',rows);elapsed=time.monotonic()-t
 per=sum(c['draws'] for c in rows);all_draws=sum(n*(1<<a)*a**8 for n,a,arm in CELLS);forecast=2*elapsed*(all_draws-per)/per
 dump(P/'PILOT.json',{'cells':3,'draws':per,'seconds':elapsed,'remaining_two_pass_forecast_seconds':forecast,'time_remaining':max(0,10800-(time.time()-1793323443)),'note':'Simple draw-proportional forecast; each draw runs both engines.'});stamp('pilot_checkpoint')
 if forecast+1200>10800-(time.time()-1793323443):raise SystemExit('INCOMPLETE: forecast exceeds reserve')
def census():
 stamp('census_start');rows=readrows(P/'PILOT.jsonl')
 for c in CELLS[3:]:
  rows.append(run(c));cell(rows[-1]);write_rows(G/'census_checkpoint.jsonl',rows)
 co=fit(rows);write_rows(P/'CELLS.jsonl',rows);dump(P/'FIT.json',{'coefficients':co,'cells_sha256':sha(P/'CELLS.jsonl')});dump(P/'CELL_SEAL.json',{'cells':sha(P/'CELLS.jsonl'),'fit':sha(P/'FIT.json')});stamp('census_checkpoint')
def transfer_stage():
 stamp('transfer_start');a=SOURCE/'GROUPS.csv';local=P.parent/'support_lateness_tradeoff_20261030/GROUPS.csv';assert sha(a)==sha(local)
 commit=subprocess.check_output(['git','show','HEAD:results/support_lateness_tradeoff_20261030/GROUPS.csv']);assert hashlib.sha256(commit).hexdigest()==sha(a)
 with a.open(newline='') as f:groups=list(csv.DictReader(f))
 rows=transfer(groups,json.loads((P/'FIT.json').read_text())['coefficients']);dump(P/'TRANSFER.json',rows);dump(P/'TRANSFER_SEAL.json',{'input_sha256':sha(a),'input_authenticated':'identical to committed local GROUPS.csv','transfer_sha256':sha(P/'TRANSFER.json')});stamp('transfer_checkpoint')
def reconstruct():
 stamp('reconstruction_start');fresh=G/'reconstruction';fresh.mkdir(exist_ok=False);rows=[run(c) for c in CELLS];write_rows(fresh/'cells.jsonl',rows);co=fit(rows);dump(fresh/'fit.json',co)
 with (SOURCE/'GROUPS.csv').open(newline='') as f:groups=list(csv.DictReader(f))
 tr=transfer(groups,co);dump(fresh/'transfer.json',tr)
 status=compare(rows,readrows(P/'CELLS.jsonl')) and compare(co,json.loads((P/'FIT.json').read_text())['coefficients'],1e-9) and compare(tr,json.loads((P/'TRANSFER.json').read_text()))
 dump(P/'RECONSTRUCTION.json',{'matches':status,'cells':len(rows),'draws':sum(x['draws'] for x in rows),'cells_sha256':sha(fresh/'cells.jsonl'),'fit_sha256':sha(fresh/'fit.json'),'transfer_sha256':sha(fresh/'transfer.json')});stamp('reconstruction_checkpoint')
 if not status:raise SystemExit('DISCREPANCY')
def producer_compare():
 stamp('producer_comparison_start');own=readrows(P/'CELLS.jsonl');producer=readrows(SOURCE/'TOY_CELLS.jsonl');lookup={(r['N'],r['A'],r['arm']):r for r in producer}; dif=[]
 for c in own:
  key=(c['N'],c['A'],[0,1,3][c['arm']]);p=lookup[key];d=cell(c)
  for field in ('support','delta','rho2','E2of8','aligned_probability','aligned_support','aligned_rho2'):
   if abs(d[field]-p[field])>1e-12:dif.append([key,field,d[field],p[field]])
  for i,v in enumerate(d['support_pmf']):
   if abs(v-p['support_pmf'][i])>1e-12:dif.append([key,'pmf',i,v,p['support_pmf'][i]])
  if c['keys']!=p['keys'] or c['draws']!=p['exact_draws']:dif.append([key,'denominator'])
 co=json.loads((P/'FIT.json').read_text())['coefficients'];pc=json.loads((SOURCE/'FRONTIER_SEALED.json').read_text())['coefficients'];
 if not all(abs(x-y)<=1e-9 for x,y in zip(co,pc)):dif.append(['coefficients',co,pc])
 # Producer does not publish raw integer totals; exact integer comparison reconstructs
 # published PMF integers by scaling, with a precision check against each float.
 for c in own:
  p=lookup[(c['N'],c['A'],[0,1,3][c['arm']])]; scaled=[round(v*c['draws']) for v in p['support_pmf'][:6]]
  if scaled!=c['pmf']:dif.append(['integer_pmf',c['N'],c['A'],c['arm'],scaled,c['pmf']])
 dump(P/'PRODUCER_COMPARE.json',{'status':'MATCH' if not dif else 'DISCREPANCY','differences':dif,'source_hashes':{x:sha(SOURCE/x) for x in ('TOY_CELLS.jsonl','FRONTIER_SEALED.json','HELDOUT.json','PREDICTIONS.csv')},'limitation':'Producer supplies normalized PMFs and derived means, not raw integer reducers; only PMF counts recoverable by scaling.'})
 stamp('producer_comparison_checkpoint')
if __name__=='__main__':
 {'prep':prep,'pilot':pilot,'census':census,'transfer':transfer_stage,'reconstruct':reconstruct,'compare':producer_compare}[sys.argv[1]]()

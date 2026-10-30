"""Step 409 continuation: exercised comparison and serialization paths, frozen before replay."""
import csv, hashlib, itertools, json, math, os, pathlib, subprocess, sys, time
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import pipeline409 as base
P=base.P; G=base.G; S=base.SOURCE
W=P/'continuation_final'; W.mkdir(exist_ok=True)
IDS=base.IDS; CELLS=base.CELLS

def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(p.read_text())
def stamp(label):
 with (W/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def producer_cells(rows):
 out=[]
 for c in rows:
  d=base.cell(c);out.append(dict(N=c['N'],A=c['A'],arm=[0,1,3][c['arm']],keys=c['keys'],exact_draws=c['draws'],**d))
 return out
def producer_held(tr):
 return [dict(study=str(r['study']),stage=r['stage'],arm=r['arm'],n=r['groups'],triangles=r['positive'],no_triangle=r['absent'],median_observed=r['observed'],median_predicted=r['rules'][0]['prediction'],relative_error=r['rules'][0]['error'],hit=r['rules'][0]['hit']) for r in tr]
def producer_pred(groups,co):
 out=[]
 for r in groups:
  if (int(r['study']),r['stage'],r['arm']) not in IDS or r['control']!='False' or int(r['support'])<=0:continue
  out.append(dict(study=r['study'],stage=r['stage'],trial=r['trial'],arm=r['arm'],observed=r['delta'],predicted=base.B(83,int(r['L']))*(co[0]+co[1]*float(r['E8'])+co[2]*float(r['rho8']))))
 return out
def check(own,coef,tr,groups,pc,pcoef,held,pred):
 dif=[]
 def index(seq,key,label):
  out={}
  for r in seq:
   k=key(r)
   if k in out:dif.append([label,'duplicate',str(k)])
   out[k]=r
  return out
 cellkey=lambda r:(int(r['N']),int(r['A']),int(r['arm']))
 ownkeys=[cellkey(c) for c in own]
 if sorted(ownkeys)!=CELLS:dif.append(['own','missing/duplicate/unexpected cells'])
 pd=index(pc,cellkey,'producer cell')
 for c in own:
  key=(c['N'],c['A'],[0,1,3][c['arm']]); p=pd.get(key)
  if p is None:dif.append(['missing producer cell',str(key)]);continue
  try:d=base.cell(c)
  except (AssertionError,ZeroDivisionError):dif.append(['invalid own integer cell',str(key)]);continue
  if c['keys']!=p['keys'] or c['draws']!=p['exact_draws']:dif.append(['cell denominators',str(key)])
  for field in ('support','delta','rho2','E2of8','aligned_probability','aligned_support','aligned_rho2'):
   if d[field] is None or p[field] is None:
    if d[field]!=p[field]:dif.append(['cell',str(key),field])
   elif abs(d[field]-p[field])>1e-12:dif.append(['cell',str(key),field])
  if len(p['support_pmf'])<6 or [round(v*c['draws']) for v in p['support_pmf'][:6]]!=c['pmf'] or any(abs(x-y)>1e-12 for x,y in zip(d['support_pmf'],p['support_pmf'])) or any(p['support_pmf'][6:]):dif.append(['pmf',str(key)])
 if len(coef)!=3 or len(pcoef)!=3 or any(abs(x-y)>1e-9 for x,y in zip(coef,pcoef)):dif.append(['coefficients'])
 armkey=lambda r:(int(r['study']),r['stage'],r['arm'])
 hd=index([x for x in held if armkey(x) in IDS],armkey,'held');td=index(tr,armkey,'own transfer')
 if set(td)!=set(IDS) or set(hd)!=set(IDS):dif.append(['held or transfer missing/unexpected arms'])
 for k,r in td.items():
  if k not in hd:continue
  p=hd[k]
  for x,y in [('groups','n'),('positive','triangles'),('absent','no_triangle'),('observed','median_observed')]:
   if abs(r[x]-p[y])>1e-12:dif.append(['held',str(k),x])
  for x,y in [('prediction','median_predicted'),('error','relative_error'),('hit','hit')]:
   if abs(r['rules'][0][x]-p[y])>1e-12:dif.append(['held',str(k),x])
 pk=lambda r:(int(r['study']),r['stage'],str(r['trial']),r['arm'])
 exp=index(producer_pred(groups,coef),pk,'expected prediction');actual=index([p for p in pred if (int(p['study']),p['stage'],p['arm']) in IDS],pk,'producer prediction')
 if set(exp)!=set(actual):dif.append(['prediction key sets',len(exp),len(actual)])
 for k in exp.keys()&actual.keys():
  for field in ('observed','predicted'):
   if abs(float(exp[k][field])-float(actual[k][field]))>1e-12:dif.append(['prediction',str(k),field])
 return {'status':'MATCH' if not dif else 'DISCREPANCY','differences':dif,'cell_count':len(own),'positive_prediction_count':len(exp),'held_count':len(td),'hits':[sum(int(r['rules'][i]['hit']) for r in tr) for i in range(3)]}
def final(result):
 if result is None:return 'INCOMPLETE: Required sealed comparison is absent; no agreement verdict is warranted.'
 if result['status']=='DISCREPANCY':return 'DISCREPANCY: At least one predeclared comparison differs; preserve the independent values and differences.'
 return 'MATCH: The declared cells, fitted coefficients, saved-arm medians and individual predictions agree within their predeclared tolerances.'
def fixture():
 root=G/'continuation_final_artificial';root.mkdir(exist_ok=False);rows=base.readrows(G/'artificial_empty'/'cells.jsonl'); correct=base.run((4,2,0)); wrong=json.loads(subprocess.check_output([str(G/'wrong_order409'),'4','2','0'],text=True)); assert base.cell(correct)!=base.cell(wrong); correct.update(N=6,A=2,arm=0); wrong.update(N=6,A=2,arm=0); rows[0]=correct; co=base.fit(rows)
 groups=[]
 for idx,(study,stage,arm) in enumerate(IDS):
  groups.extend([dict(study=str(study),stage=stage,trial=str(409000000+idx*2),arm=arm,control='False',support='4',L='5',delta='0.8',E8='0.2',rho8='0.1'),dict(study=str(study),stage=stage,trial=str(409000001+idx*2),arm=arm,control='False',support='0',L='',delta='',E8='0.2',rho8='0.1')])
 tr=base.transfer(groups,co);pc=producer_cells(rows);held=producer_held(tr);pred=producer_pred(groups,co)
 objects={'cells':rows,'coefficients':co,'transfer':tr,'groups':groups,'producer_cells':pc,'producer_coefficients':co,'held':held,'predictions':pred}
 for k,v in objects.items():write(root/(k+'.json'),v)
 def load():return {k:read(root/(k+'.json')) for k in objects}
 def evaluate(o):return check(o['cells'],o['coefficients'],o['transfer'],o['groups'],o['producer_cells'],o['producer_coefficients'],o['held'],o['predictions'])
 o=load(); assert base.compare(base.fit(o['cells']),o['coefficients'],1e-9); assert base.compare(base.transfer(o['groups'],o['coefficients']),o['transfer']); good=evaluate(o);assert good['status']=='MATCH';assert final(good).startswith('MATCH') and final(None).startswith('INCOMPLETE')
 tests={}
 for mutation in ('wrong_order','swapped_arm','missing_cell','duplicate_cell','pmf','fit','transfer','missing_prediction','duplicate_prediction'):
  x=load()
  if mutation=='wrong_order':x['producer_cells'][0]=producer_cells([wrong])[0]
  if mutation=='swapped_arm':x['producer_cells'][0]['arm']=1
  if mutation=='missing_cell':x['producer_cells'].pop(0)
  if mutation=='duplicate_cell':x['producer_cells'].append(x['producer_cells'][0])
  if mutation=='pmf':x['producer_cells'][0]['support_pmf'][3]-=.01;x['producer_cells'][0]['support_pmf'][4]+=.01
  if mutation=='fit':x['producer_coefficients'][0]+=.01
  if mutation=='transfer':x['held'][0]['median_predicted']+=.01
  if mutation=='missing_prediction':x['predictions'].pop(0)
  if mutation=='duplicate_prediction':x['predictions'].append(x['predictions'][0])
  path=root/('mutation_'+mutation+'.json');write(path,x);digest=base.sha(path);r=evaluate(read(path));tests[mutation]={'rehashed_sha256':digest,'rejected':r['status']=='DISCREPANCY'};assert tests[mutation]['rejected'] and final(r).startswith('DISCREPANCY')
 # Exercise actual transfer computation at both sides of the threshold, not a surrogate.
 unitcoef=[1,0,0];b=base.B(83,5);boundary=[]
 for factor in (1.149999,1.150001):
  g=[dict(r) for r in groups]
  for r in g:
   if r['support']!='0':r['delta']=str(b*factor)
  boundary.append([q['rules'][0]['hit'] for q in base.transfer(g,unitcoef)])
 assert all(boundary[0]) and not any(boundary[1])
 # Empty destinations; serialized full artificial input and result are read back and compared.
 write(root/'result.json',good);(root/'prose.txt').write_text(final(read(root/'result.json'))+'\n');assert (root/'prose.txt').read_text().strip()==final(good)
 for status,result in [('match',good),('discrepancy',{'status':'DISCREPANCY'}),('incomplete',None)]:
  (root/(status+'.txt')).write_text(final(result)+'\n');assert (root/(status+'.txt')).read_text().strip()==final(result)
 zero=dict(rows[0],early=0,total=0,aligned=0);assert base.cell(zero)['E2of8'] is None and base.cell(zero)['aligned_support'] is None
 write(W/'PRECHECK.json',{'artificial_namespace_start':409000000,'empty_rebuild':'PASS','physical_precheck':read(P/'PHYSICAL_PRECHECK.json'),'comparison_mutations':tests,'transfer_boundary_inside_outside':boundary,'all_prose_statuses':'PASS','zero_denominators':'PASS','scope':'Wrong-order control is physically generated on N4/A2 and its altered producer-shaped cell is rejected by the actual comparator after rehashing.'})
def pilot():
 start=time.monotonic();rows=[base.run(c) for c in CELLS[:3]]
 for c in rows:base.cell(c)
 base.write_rows(W/'PILOT.jsonl',rows);elapsed=time.monotonic()-start;draws=sum(r['draws'] for r in rows);alln=sum(n*(1<<a)*a**8 for n,a,arm in CELLS);forecast=2*elapsed*(alln-draws)/draws;remaining=1793334243-time.time();write(W/'PILOT.json',{'cells':len(rows),'draws':draws,'seconds':elapsed,'forecast_two_pass_seconds':forecast,'remaining_seconds':remaining,'reserve_seconds':1200})
 if forecast+1200>remaining:raise SystemExit('INCOMPLETE: forecast exceeds deadline')
def census():
 rows=base.readrows(W/'PILOT.jsonl')+[base.run(c) for c in CELLS[3:]]
 for c in rows:base.cell(c)
 co=base.fit(rows);base.write_rows(W/'CELLS.jsonl',rows);write(W/'FIT.json',co);write(W/'CELL_SEAL.json',{'cells_sha256':base.sha(W/'CELLS.jsonl'),'fit_sha256':base.sha(W/'FIT.json')})
def transfer():
 a=S/'GROUPS.csv';local=P.parent/'support_lateness_tradeoff_20261030/GROUPS.csv'; assert base.sha(a)==base.sha(local)==hashlib.sha256(subprocess.check_output(['git','show','HEAD:results/support_lateness_tradeoff_20261030/GROUPS.csv'])).hexdigest()
 groups=list(csv.DictReader(a.open()));tr=base.transfer(groups,read(W/'FIT.json'));write(W/'TRANSFER.json',tr);write(W/'TRANSFER_SEAL.json',{'groups_sha256':base.sha(a),'transfer_sha256':base.sha(W/'TRANSFER.json')})
def replay():
 fresh=G/'continuation_final_reconstruction';fresh.mkdir(exist_ok=False);rows=[base.run(c) for c in CELLS];base.write_rows(fresh/'cells.jsonl',rows);co=base.fit(rows);write(fresh/'fit.json',co);groups=list(csv.DictReader((S/'GROUPS.csv').open()));tr=base.transfer(groups,co);write(fresh/'transfer.json',tr)
 assert base.compare(rows,base.readrows(W/'CELLS.jsonl')) and base.compare(co,read(W/'FIT.json'),1e-9) and base.compare(tr,read(W/'TRANSFER.json'))
 write(W/'REPLAY.json',{'status':'MATCH','cells':len(rows),'draws':sum(x['draws'] for x in rows),'cells_sha256':base.sha(fresh/'cells.jsonl'),'transfer_sha256':base.sha(fresh/'transfer.json')})
def compare():
 rows=base.readrows(W/'CELLS.jsonl');co=read(W/'FIT.json');tr=read(W/'TRANSFER.json');groups=list(csv.DictReader((S/'GROUPS.csv').open()));pc=base.readrows(S/'TOY_CELLS.jsonl');pcoef=read(S/'FRONTIER_SEALED.json')['coefficients'];held=read(S/'HELDOUT.json')['results'];pred=list(csv.DictReader((S/'PREDICTIONS.csv').open()));r=check(rows,co,tr,groups,pc,pcoef,held,pred);write(W/'COMPARISON.json',r);(W/'VERDICT.txt').write_text(final(read(W/'COMPARISON.json'))+'\n')
if __name__=='__main__':
 action=sys.argv[1];stamp(action+'_start');{'fixture':fixture,'pilot':pilot,'census':census,'transfer':transfer,'replay':replay,'compare':compare}[action]();stamp(action+'_checkpoint')

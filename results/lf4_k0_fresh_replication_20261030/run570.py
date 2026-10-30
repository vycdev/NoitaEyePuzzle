import collections, datetime, hashlib, itertools, json, math, os, pathlib, statistics, subprocess, sys, time
import counters570 as F
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; freeze=json.loads((P/'FREEZE.json').read_text())
def save(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def loadlines(p):return [json.loads(x) for x in p.open()]
def lag(b):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(b,2):
  n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]:d+=1
  if d==0 or d==n:continue
  for j in range(64):
   i=d+j+1
   if i<n:o[j]+=1;h[j]+=a[i]==b[i]
 s=sum(h[:32]);assert s and sum(o[:4]) and sum(o[4:8]); early=sum(h[:4])/sum(o[:4]);late=sum(h[4:8])/sum(o[4:8])
 return {'S2':s,'E8':sum(h[:8])/s,'early':early,'late':late,'delta':late-early,'lag_counts':h,'opportunities':o}
def row(x):
 g=F.count(x['S'],x['H']); d=F.decide(g)
 return {k:x[k] for k in ('trial','language','book')}|lag(x['S'])|{'graph':g,**d}
def controls():
 eye=pathlib.Path('results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json');digest=hashlib.sha256(eye.read_bytes()).hexdigest();assert digest=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'; e=lag(json.loads(eye.read_text()));assert [e['S2'],e['E8'],e['early'],e['late']]==[66,15/66,4/144,11/144]
 paths={'lf':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated/main_scores.jsonl'),'k0':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/scores.jsonl')}
 out=[]
 for fam in paths:
  saved={x['trial']:x for x in loadlines(paths[fam]) if fam=='k0' or x.get('id')=='TC6'}
  for x in loadlines(G/(fam+'_control.jsonl')):
   r=row(x);s=saved[x['trial']]; fields=['S2','E8','lag_counts','opportunities','hits','joint'];checks={k:r[k]==s[k] for k in fields};assert all(checks.values()),(fam,x['trial'],checks);out.append({'family':fam,'trial':x['trial'],'fields':checks})
 truth=F.truth();save(P/'CONTROLS.json',{'status':'PASS','eye_sha256':digest,'eye_expected':[66,15/66,4/144,11/144],'eye_observed':[e['S2'],e['E8'],e['early'],e['late']],'regeneration':out,'truth_cases':len(truth['rows']),'threshold_swaps_detected':sum(x['actual'] for x in truth['mutations']),'fixes':[]});clock('controls_pass')
def jobs():
 quotas=[11,11,10,6,6,5,5,5,5]; available=[[] for _ in quotas]
 for t in range(570000000,570001000):
  a=t%9
  if len(available[a])<quotas[a]:available[a].append(t)
 # Cycle books within language, alternate language for balanced contiguous cohorts.
 en=[available[r].pop(0) for i in range(32) for r in [i%3] if available[r]]
 # EN residue 2 has one fewer; append any remainder deterministically
 en += [t for a in available[:3] for t in a]
 fi=[]
 while any(available[3:]):
  for a in available[3:]:
   if a:fi.append(a.pop(0))
 assert len(en)==len(fi)==32
 seq=[x for pair in zip(en,fi) for x in pair];assert len(set(seq))==64
 save(G/'jobs.json',[{'trial':t,'cohort':i//8} for i,t in enumerate(seq)])
def gen(name,arr,tag):
 path=G/(tag+'_jobs.json');save(path,arr);dest=G/(name+'_'+tag+'.jsonl');cmd=['node',str(P/('lf_generate.cjs' if name=='lf' else 'k0_generate.cjs')),str(path),str(dest)];env=os.environ.copy();env.update({k:'1' for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE']});start=time.monotonic();subprocess.run(cmd,check=True,env=env);return time.monotonic()-start
def quant(a):
 a=sorted(a);return [a[math.ceil(len(a)*p)-1] for p in (.025,.5,.975)]
def table(rows):
 stats=['S2','E8','early','late','delta'];out={}
 for fam,rs in rows.items():
  z={'n':len(rs),'individual_accuracy':sum((r['E8']<=freeze['thresholds']['individual'])==(fam=='LF4-TC6') for r in rs),'floors':{k:sum(r['hits'][k] is True for r in rs) for k in F.T},'joint':sum(r['joint'] is True for r in rs),'leave_one_out':{k:sum(all(r['hits'][j] is True for j in F.T if j!=k) for r in rs) for k in F.T},'language':{},'cohorts':{}}
  for lang in ('en','fi'):
   ls=[r for r in rs if r['language']==lang];z['language'][lang]={'n':len(ls),'joint':sum(r['joint'] is True for r in ls),'floors':{k:sum(r['hits'][k] is True for r in ls) for k in F.T},'individual_correct':sum((r['E8']<=freeze['thresholds']['individual'])==(fam=='LF4-TC6') for r in ls)}
  for n in [8,16,32]:
   chunks=[rs[i:i+n] for i in range(0,len(rs)-n+1,n)]; med=[{k:statistics.median(x[k] for x in a) for k in stats} for a in chunks];band={k:quant([m[k] for m in med]) for k in stats};z['cohorts'][str(n)]={'n':len(chunks),'medians':med,'correct':sum((m['E8']<=freeze['thresholds'][str(n)])==(fam=='LF4-TC6') for m in med),'bands':band,'eye_inside':{k:v[0]<=freeze['eye_placement'][k]<=v[2] for k,v in band.items()}}
  out[fam]=z
 lf=out['LF4-TC6'];inside=lf['cohorts']['32']['eye_inside'];out['verdict']='FLOORS_COLLAPSE' if lf['joint']==0 else 'FRESH_SHIFTS' if not inside['S2'] or not inside['E8'] else 'FRESH_CONFIRMS' if inside['late'] and lf['joint']>=4 else 'INDETERMINATE'
 return out
if __name__=='__main__':
 mode=sys.argv[1];clock('before_'+mode)
 if mode=='controls':controls()
 elif mode=='pilot':
  jobs();a=json.loads((G/'jobs.json').read_text())[:8];times={f:gen(f,a,'pilot') for f in ['lf','k0']};rs={f:[row(x) for x in loadlines(G/(f+'_pilot.jsonl'))] for f in ['lf','k0']};correct={f:sum((r['E8']<=freeze['thresholds']['individual'])==(f=='lf') for r in v) for f,v in rs.items()};save(P/'PILOT.json',{'seconds':times,'correct':correct,'n':8,'threshold_requirement_met':all(v>=7 for v in correct.values()),'generation_projection_seconds':sum(times.values())*8,'n_main':64});clock('pilot_complete')
 elif mode=='main':
  a=json.loads((G/'jobs.json').read_text())[8:];times={f:gen(f,a,'main') for f in ['lf','k0']};rs={family:[row(x) for tag in ['pilot','main'] for x in loadlines(G/(f+'_'+tag+'.jsonl'))] for f,family in [('lf','LF4-TC6'),('k0','K0')]};save(G/'rows.json',rs);save(P/'TABLES.json',table(rs));save(P/'MAIN.json',{'generation_seconds':times,'groups':{k:len(v) for k,v in rs.items()}});clock('main_complete')
 elif mode=='rebuild':
  target=G/'rebuild';target.mkdir();rs=json.loads((P/'ROWS.json').read_text());z=table(rs);save(target/'TABLES.json',z);assert z==json.loads((P/'TABLES.json').read_text());save(P/'REBUILD.json',{'status':'PASS','comparison':'canonical parsed JSON','input':'ROWS.json, fresh group rows only','outputs':['TABLES.json']});clock('rebuild_pass')

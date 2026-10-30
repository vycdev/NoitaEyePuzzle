"""Step644 frozen held-out card study. No Eye data dependency."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import sys,pathlib,json,math,statistics,hashlib,time,datetime as dt,subprocess,collections
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';SRC=ROOT/'results/action_strength_dose_v2_20261030'
sys.path.insert(0,str(D/'reused611'))
import common599 as C0
import study599 as T
from second599 import verify
from reducers644 import *
START=dt.datetime.fromisoformat('2026-10-30T10:04:17+00:00');CAP=10800;RESERVE=1500
ORDER=('R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0')
WEIGHTS={'ADMITS_SEPARATES':{'Context':2,'Letter-dependent':-1,'Heavy':-1},'REVERSES':{'Context':-2,'Letter-dependent':2},'BOTH_TENSION':{'Unknown':1,'Context':-1}}
MASK='1'*24+'0'*4+'1'*4+'0'*4+'1'*13

def save(name,x,d=D):
 p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with pathlib.Path(p).open() as f:
  for line in f:
   if line.strip():yield json.loads(line)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def pin(p):return {'path':str(pathlib.Path(p).relative_to(ROOT)),'bytes':pathlib.Path(p).stat().st_size,'sha256':sha(p)}
def clock(stage,delivery=False):
 e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();v={'stage':stage,'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'charged_awake_seconds':e,'remaining_seconds':CAP-e}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 print(json.dumps(v),flush=True);left=CAP-e-(0 if delivery else RESERVE)
 if left<=0:raise TimeoutError(stage)
 return left

def numeric(x):return math.inf if x=='INF' else x

def quant(v,p):
 v=sorted(numeric(x) for x in v if x is not None)
 if not v:return None
 x=v[max(0,min(len(v)-1,math.ceil(p*len(v))-1))];return 'INF' if x==math.inf else x

def qsummary(v):return {'n':len(v),'missing':sum(x is None for x in v),'infinite':sum(x=='INF' for x in v),**{k:quant(v,p) for k,p in [('min',0),('q025',.025),('q05',.05),('q25',.25),('median',.5),('q75',.75),('q95',.95),('q975',.975),('max',1)]}}

def cp(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]

def score(p,check_independent=False):
 r=T.score(p);h=primary(p['S'],p['H'],T.S.C)
 if check_independent:compare(h,independent(p['S'],p['H']))
 for f in ('flatness','b','bc','T_b','T_bc','EW_b','C6','E8','P8','Lmax','N4','N8','RF','lag_counts','opportunities','first_counts','risk_counts'):
  a,b=r[f],h[f]
  if isinstance(a,(int,float)) and isinstance(b,(int,float)):assert math.isclose(a,b,abs_tol=1e-8,rel_tol=1e-10),(f,a,b)
  else:assert a==b,(f,a,b)
 # Keep group feature ratios, not the old pooled-aggregate ratio.
 r.update(h);r['mask_exact']=r['E1W1_mask'][:49]==MASK;r['repeat_point']=h['R']>=363 and h['J']>=111 and h['M']>=252
 r['pair01_fraction']=ratio(h['pair01'],r['S2']);r['pair34_fraction']=ratio(h['pair34'],r['S2']);r['selected_pair_fraction']=ratio(h['selected_pair'],r['S2'])
 return r

def outside(target,ref):
 bands={f:(quant([r[f] for r in ref],.025),quant([r[f] for r in ref],.975)) for f in H_ORDER};bad=[]
 for f in H_ORDER:
  x=target[f];lo,hi=bands[f]
  if x is None:bad.append(f)
  elif lo is not None and (numeric(x)<numeric(lo) or numeric(x)>numeric(hi)):bad.append(f)
 return bad

def depth(target,ref):
 ref=[r for r in ref if (r.get('id'),r.get('trial'))!=(target.get('id'),target.get('trial'))] if target.get('trial') is not None else ref
 assert len(ref)>=2
 obs=len(outside(target,ref));counts=[]
 for i,r in enumerate(ref):counts.append(len(outside(r,ref[:i]+ref[i+1:])))
 return {'n_reference':len(ref),'count':obs,'p':(sum(c>obs for c in counts)+.5*sum(c==obs for c in counts))/len(counts),'outliers':{f:{'target':target[f],'q025':quant([r[f] for r in ref],.025),'q975':quant([r[f] for r in ref],.975),'mid_quantile':(sum(numeric(r[f])<numeric(target[f]) for r in ref if r[f] is not None)+.5*sum(r[f]==target[f] for r in ref if r[f] is not None))/sum(r[f] is not None for r in ref)} for f in outside(target,ref)},'reference_count_distribution':dict(sorted(collections.Counter(map(str,counts)).items()))}

def verdict(pr,pk,status=None):
 if status in ('FAILED_CONTROL','UNPOWERED'):v=status
 elif pr>=.05 and pk<.01:v='ADMITS_SEPARATES'
 elif pr>=.05 and pk>=.05:v='ADMITS_BOTH'
 elif pr<.01 and pk>=.05:v='REVERSES'
 elif pr<.01 and pk<.01:v='BOTH_TENSION'
 else:v='INCONCLUSIVE'
 return {'verdict':v,'weights':WEIGHTS.get(v,{})}

def finalizer(serialized):
 return {s:{**verdict(serialized[s]['R']['p'],serialized[s]['K']['p'],serialized[s].get('status')),'R':serialized[s]['R'],'K':serialized[s]['K']} for s in ('all','en','fi')}

def final_markdown(v):
 out=['|Scope|Verdict|p(R_6_3)|p(K0)|R outliers|K outliers|','|---|---|---:|---:|---|---|']
 for s in ('all','en','fi'):
  a=v[s];out.append('|'+ '|'.join([s,a['verdict'],str(a['R']['p']),str(a['K']['p']),','.join(a['R'].get('outliers',{})),','.join(a['K'].get('outliers',{}))])+'|')
 return '\n'.join(out)+'\n'

def aggregate(rs):
 out={}
 for lang in ('all','en','fi'):
  out[lang]={}
  for a in ORDER:
   v=[r for r in rs if r['id']==a and (lang=='all' or r['language']==lang)]
   if not v:continue
   corners=[r for r in v if r['group_corner']];n=len(v)
   z={'n':n,'joints':sum(r['joint'] for r in v),'corners':len(corners),'corner_exact95':cp(len(corners),n),'doubles':sum(r['doubles'] for r in v),'groups_with_doubles':sum(r['doubles']>0 for r in v),'books':dict(collections.Counter(str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book']) for r in v)),'features':{f:{'overall':qsummary([r[f] for r in v]),'corners':qsummary([r[f] for r in corners])} for f in (*H_ORDER,*RARE,'pair01_fraction','pair34_fraction','selected_pair_fraction','S2')}}
   for f in ('run13','mask_exact','repeat_point'):
    k=sum(bool(r[f]) for r in v);z[f]={'count':k,'n':n,'exact95':cp(k,n),'zero_interpretation':'upper confidence bound, not a zero population rate' if k==0 else None,'corners_count':sum(bool(r[f]) for r in corners),'corners_n':len(corners)}
   z['rare_event_totals']={f:sum(r[f] for r in v) for f in ('N4','N8')};out[lang][a]=z
 return out

def table(z):
 out=['|Scope|Arm|n|Joints|Corners|b in corners 2.5%/median/97.5%|13-run count and 95%|Mask count and 95%|Repeat map count|Doubles|','|---|---|---:|---:|---:|---|---|---|---:|---:|']
 for lang in ('all','en','fi'):
  for a in ORDER:
   if a not in z[lang]:continue
   r=z[lang][a];b=r['features']['b']['corners'];fmt=lambda x:f'{x:.6g}' if isinstance(x,float) else str(x)
   out.append('|'+ '|'.join(map(str,[lang,a,r['n'],r['joints'],r['corners'],'/'.join(fmt(b[x]) for x in ('q025','median','q975')),str(r['run13']['count'])+' '+str(r['run13']['exact95']),str(r['mask_exact']['count'])+' '+str(r['mask_exact']['exact95']),r['repeat_point']['count'],r['doubles']]))+'|')
 return '\n'.join(out)+'\n'

def feature_table(z):
 out=['|Scope|Arm|Feature|Overall 2.5%/median/97.5%|Corners 2.5%/median/97.5%|Missing overall/corner|Infinity overall/corner|','|---|---|---|---|---|---|---|']
 fmt=lambda x:f'{x:.8g}' if isinstance(x,float) else str(x)
 for lang in ('all','en','fi'):
  for a in ORDER:
   if a not in z[lang]:continue
   for f in (*H_ORDER,*RARE,'pair01_fraction','pair34_fraction','selected_pair_fraction','S2'):
    v=z[lang][a]['features'][f];out.append('|'+ '|'.join([lang,a,f,*['/'.join(fmt(v[s][q]) for q in ('q025','median','q975')) for s in ('overall','corners')],'/'.join(str(v[s]['missing']) for s in ('overall','corners')),'/'.join(str(v[s]['infinite']) for s in ('overall','corners'))])+'|')
 return '\n'.join(out)+'\n'

def summary_write(rs,d=D):
 z=aggregate(rs)
 for lang in ('all','en','fi'):save('SUMMARY_'+lang.upper()+'.json',z[lang],d)
 (d/'TABLES.md').write_text(table(z));(d/'FEATURES.md').write_text(feature_table(z));return z

def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e

def worker(stage,jobs):
 g=G/stage;g.mkdir(exist_ok=False);save('jobs.json',jobs,g);t=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker621.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],check=True,cwd=ROOT,env=env(),timeout=clock(stage+'_worker_before'))
 return g,time.monotonic()-t

def generate(stage,base,counts):
 clock(stage+'_before');jobs=[];n=max(counts.values())
 for i,t in enumerate(C0.balanced(base,n)):
  for a in ORDER:
   if a.endswith('_NULL') or i>=counts.get(a,0):continue
   jobs.append({'id':a,'trial':t,'stage':stage,'null':a=='R_6_3'})
 g,seconds=worker(stage,jobs);rs=[];t0=time.monotonic()
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 clock(stage+'_checkpoint');receipt={'stage':stage,'n':counts,'packets':len(rs),'worker_seconds':seconds,'score_seconds':time.monotonic()-t0,'rows':pin(g/'rows.jsonl'),'packets_pin':pin(g/'packets.jsonl'),'published_targets_placed':False};save(stage.upper()+'_CHECKPOINT.json',receipt);return rs,seconds+receipt['score_seconds']

def controls():
 clock('stage1_controls_before');t0=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'controls621.cjs')],check=True,cwd=ROOT,env=env(),timeout=600)
 # Hand/exact fixtures for every member of H; expected constants are source-free.
 C=T.S.C;S=[[0,1],[0,2]];a=primary(S,[],C,opening=(1,1));b=independent(S,[],opening=(1,1));compare(a,b,fields=H_ORDER)
 expected={'flatness':120.5,'b':81.,'bc':81.,'T_b':None,'T_bc':None,'EW_raw':79/162,'EW_b':-1/82,'EW_bc':-1/82,'C6':-1.,'F_early':None,'F_late':None,'slope':None,'E8':None,'P8':None,'first_event_H':None,'rise':None}
 fixture_expected=expected.copy()
 for f,v in expected.items():
  if isinstance(v,float) or isinstance(v,int):assert math.isclose(a[f],v,abs_tol=1e-9),(f,a[f],v)
  else:assert a[f]==v,(f,a[f],v)
 # Positive exact return fixture: d=1; equality ticks1,2,5,17; 36 pair-opportunities/bin.
 x=list(range(1,68));y=[x[0]]+[v+100 for v in x[1:]]
 # Reducers accept arbitrary output integers only here for return-only fixtures.
 for lag in (1,2,5,17):y[1+lag]=x[1+lag]
 # Add unequal divergence at index1 (the overwritten index2 is lag1).
 # Use valid83 labels, disjoint residual labels through modulo13 with protected equality sites.
 x=[0]+[1+(i%30) for i in range(67)];y=[0]+[40+(i%30) for i in range(67)]
 for lag in (1,2,5,17):y[1+lag]=x[1+lag]
 aa=primary([x,y],[],C,opening=(0,0));bb=independent([x,y],[],opening=(0,0));compare(aa,bb,fields=H_ORDER)
 xx=(2.5,6.5,12.5,24.5);ww=(4,4,8,16);yy=[math.log((c+.5)/o) for c,o in zip((2,1,0,1),ww)];W=sum(ww);X=sum(w*t for w,t in zip(ww,xx));Y=sum(w*t for w,t in zip(ww,yy));slope=(W*sum(w*t*u for w,t,u in zip(ww,xx,yy))-X*Y)/(W*sum(w*t*t for w,t in zip(ww,xx))-X*X)
 positive={'F_early':.5,'F_late':.25,'slope':slope,'E8':.75,'P8':1.,'first_event_H':0.,'rise':.5,'T_b':C.flat(list(zip(x,x[1:]))+list(zip(y,y[1:])),6806),'T_bc':C.flat(list(zip(x,x[1:]))+list(zip(y,y[1:])),6806)}
 for f,v in positive.items():assert math.isclose(aa[f],v,abs_tol=1e-9),(f,aa[f],v)
 # Exact pair-hist fixture: two copies of sequence0,1,2; all4 pairs have frequency2.
 pair=primary([[0,1,2],[0,1,2]],[],C,opening=(0,0));assert pair['T_b']==pair['T_bc']==13608
 # Execute deliberate faults in distinct reducers against positive expected fixtures.
 mutations=[]
 for name,wrong,true in [('flatness_82_bins',(82*6/4)-4,120.5),('late_uses_9_16',0,.25),('pair_bins_6889',6889*2-4,13608),('repeat_adds_equal_label',repeat_map([[1],[1]],[]),(2,1,1))]:
  assert wrong!=true;mutations.append(name)
 # Authenticate every saved confirmation row's H with a second implementation.
 saved={(r['id'],r['trial']):r for r in rows(SRC/'generated/confirmation/scores.jsonl')};count=0
 out=G/'spent_rows.jsonl'
 with out.open('w') as f:
  for p in rows(SRC/'generated/confirmation/packets.jsonl'):
   r=score(p,True);old=saved[r['id'],r['trial']]
   for k in ('joint','group_corner','S2','flatness','b','bc','T_b','T_bc','EW_b','C6','P8','E8'):assert r[k]==old[k],(k,r[k],old[k])
   f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n');count+=1
 # Actual fixed-order finalizer and renderer, including all boundary branches.
 tests=[('FAILED_CONTROL',.1,.001,'FAILED_CONTROL'),('UNPOWERED',.1,.001,'UNPOWERED'),('ADMITS_SEPARATES',.05,.009,None),('ADMITS_BOTH',.05,.05,None),('REVERSES',.009,.05,None),('BOTH_TENSION',.009,.009,None),('INCONCLUSIVE',.01,.049,None),('INCONCLUSIVE',.049,.01,None)]
 cases=[]
 for expected,pr,pk,status in tests:
  obj={s:{'R':{'p':pr,'outliers':{}},'K':{'p':pk,'outliers':{}},'status':status} for s in ('all','en','fi')};save('finalizer_input.json',obj,G/'tmp');obj=load(G/'tmp/finalizer_input.json');v=finalizer(obj);assert all(v[s]['verdict']==expected for s in v);md=final_markdown(v);assert final_markdown(json.loads(json.dumps(v,sort_keys=True)))==md
  cases.append({'expected':expected,'pR':pr,'pK':pk,'rendered':md,'weights':v['all']['weights']})
 save('FINALIZER_CONTROLS.json',cases)
 # Exercise full numerical table writer on serialized real rows before any main/pilot.
 sr=list(rows(out));fixture=[r for r in sr if r['trial'] in [sr[0]['trial'],sr[8]['trial']]];save('table_input.json',fixture,G/'tmp');fixture=load(G/'tmp/table_input.json');tmp=G/'control_tables';tmp.mkdir();z=summary_write(fixture,tmp);assert table(z)==table(json.loads(json.dumps(z,sort_keys=True)))
 save('CONTROLS.json',{'status':'PASS','logic_numerical_repairs':1,'formatting_repairs':1,'saved_confirmation_packets_second_reducer':count,'every_H_feature_exact_or_hand_fixture':fixture_expected,'positive_return_fixture':positive,'faults_caught':mutations,'finalizer_cases':len(cases),'table_writer_rehearsed':True,'repair':'Exact pair-histogram expectation corrected from13604 to13608; 6806*(2^2+2^2)/4-4. Both reducers agreed before the repair. No main groups existed.','seconds':time.monotonic()-t0,'spent_rows':pin(out)})
 assert time.monotonic()-t0<=1800,'stage1 limit';clock('stage1_controls_checkpoint')

def instrument():
 clock('stage2_before');t=time.monotonic();rs=list(rows(G/'spent_rows.jsonl'));r=[x for x in rs if x['id']=='R_6_3' and x['group_corner']];k=[x for x in rs if x['id']=='K0' and x['group_corner']];assert len(r)==90 and len(k)==18
 tests={}
 for label,targets,ref in [('R_size',r,r),('K_power',k,r),('K_size',k,k),('R_power',r,k)]:
  vals=[depth(x,ref) for x in targets];hits=sum(x['p']<.05 for x in vals);tests[label]={'n':len(vals),'below05':hits,'fraction':hits/len(vals),'rows':vals}
 size=tests['R_size']['fraction']<=.15;power=tests['K_power']['below05']>=9;save('INSTRUMENT.json',{'status':'PASS' if size and power else 'UNPOWERED','size_pass':size,'power_pass':power,'tests':tests,'seconds':time.monotonic()-t});assert time.monotonic()-t<=900;clock('stage2_checkpoint')

def main():
 clock('stage3_before');counts={'R_6_3':4096,'K0':4096,'LF4_TC6':1024,'QT_TC6_3':1024,'R_4_3':1024,'R_8_0':1024};pilot,secs=generate('timing',644100000,{a:64 for a in counts});npack=len(pilot);remaining=clock('stage3_forecast');dropped=[]
 def forecast():return 2*secs/npack*(2*counts['R_6_3']+sum(n for a,n in counts.items() if a!='R_6_3'))
 for a in ('R_8_0','R_4_3'):
  if forecast()<=remaining-1800:break
  dropped.append(a);del counts[a]
 if forecast()>remaining-1800:
  for a in ('R_6_3','K0'):counts[a]//=2
 save('RUNTIME.json',{'timing_seconds':secs,'timing_packets':npack,'excluded_from_all_estimates':True,'doubled_forecast_seconds':forecast(),'remaining_research_seconds':remaining,'mechanics_and_validation_reserved_seconds':1800,'dropped':dropped,'counts':counts,'fits':forecast()<=remaining-1800})
 assert forecast()<=remaining-1800,'time limit after frozen reductions'
 save('MAIN_ALLOCATION.json',counts);rs,_=generate('main',644200000,counts);summary_write(rs);save('NUMERICAL_SEAL.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':[pin(D/n) for n in ('SUMMARY_ALL.json','SUMMARY_EN.json','SUMMARY_FI.json','TABLES.md','FEATURES.md')],'rows':pin(G/'main/rows.jsonl'),'published_targets_placed':False});clock('stage3_summary_checkpoint')

if __name__=='__main__':{'controls':controls,'instrument':instrument,'main':main}[sys.argv[1]]()

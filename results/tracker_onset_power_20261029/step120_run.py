import os,sys,json,time,hashlib,datetime,statistics,subprocess,importlib.util
from pathlib import Path
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
from scipy.stats import mannwhitneyu, beta
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14'); OUT=ROOT/'results/tracker_onset_power_20261029'; GEN=OUT/'generated'; BASE=Path('/Users/vycdev/code/NoitaEyePuzzle'); START=datetime.datetime.fromisoformat('2026-10-29T13:58:29+00:00'); MON=time.monotonic(); INITIAL=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def clock(stage):
 n=datetime.datetime.now(datetime.timezone.utc); t=max((n-START).total_seconds(),INITIAL+time.monotonic()-MON)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':n.isoformat(),'charged_seconds':t})+'\n')
 if t>7800: raise RuntimeError('delivery reserve reached')
 return t
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def pin(p):
 p=Path(p); b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def direct(S):
 counts=[0]*64; opp=[0]*64
 for i,a in enumerate(S):
  for b in S[i+1:]:
   n=min(len(a),len(b)); s=next((j for j in range(n) if a[j]!=b[j]),n)
   if s==0 or s==n:continue
   for k in range(1,min(64,n-1-s)+1):
    opp[k-1]+=1;counts[k-1]+=a[s+k]==b[s+k]
 den=sum(counts[:32]);return {'counts':counts,'opportunities':opp,'S2':den,'E8':sum(counts[:8])/den if den else None}
def balanced(base,n):
 en=[];fi=[];i=base
 while len(en)<n//2 or len(fi)<n//2:
  a=en if i%9<3 else fi
  if len(a)<n//2:a.append(i)
  i+=1
 return [x for pair in zip(en,fi) for x in pair]
def freeze():
 clock('stage 0 before freeze')
 old=json.loads((BASE/'results/return_onset_20261029/PROTOCOL.json').read_text());pins=[]
 for e in old['inherited_pins']:
  s=e['path']; p=Path(s) if s.startswith('/') else BASE/s
  if 'NoitaEyePuzzle-lane2' in s:continue
  a=pin(p)
  if (a['bytes'],a['sha256'])!=(e['bytes'],e['sha256']):raise RuntimeError('inherited pin mismatch '+str(p))
  pins.append(a)
 for p in [BASE/'results/return_onset_20261029/worker.cjs',BASE/'results/return_onset_20261029/onset.py',BASE/'results/return_onset_20261029/PROTOCOL.json', BASE/'results/s2_full_rejection_20261029/GENERATED_MANIFEST.json',BASE/'results/marathon11_20261029/SAVED_RESCREEN.json',OUT/'step120_worker.cjs',OUT/'step120_run.py'] :pins.append(pin(p))
 # exact saved synthetic file authenticated by step107
 saved=BASE/'results/s2_full_rejection_20261029/generated/reference_T_v2_A_packets.jsonl';sp=pin(saved)
 if sp['sha256']!='71d3ca99c6be5b78fd8f30057e129a38c290f429e1c2822e5a1a7c95905b39b1':raise RuntimeError('saved packet authentication')
 pins.append(sp)
 p={'task':'step120 tracker/deck return onset','start_utc':START.isoformat(),'freeze_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cap_seconds':9000,'delivery_reserve_seconds':1200,'namespace':120000000,'pilot_trials':balanced(120000000,32),'validation_trials':balanced(120100000,128),'source_laws':'paired unchanged totalEye(trial,.6), and unchanged step106 BE L=3, including its m8-conditioned opening/no-double rejection and RNG 106000000+197*trial; no source replacement','keys':'trial seeds unchanged per encoder; T_v2 and m8/m16 factories','statistic':'all 36 pairs with 0<s<min length; compare s+k for k=1..32 without bridging; E8=sum k1..8 / S2. S2=0 abstains','pilot':'32/cell, 16 EN/FI, t=min four deck cells second-smallest nonmissing E8, require >=31 valid each. Flag E8<t. Every deck <=1/32, tracker >=26/32 each, and tracker-low one-sided Mann Whitney AUC>=.80 p<.01 vs each matching deck. Abstentions fail tracker count; MW uses nonmissing and reports denominator. Any fail TOO WEAK; incomplete controls INCOMPLETE.','validation':'only on pilot PASS: 128/cell, 64 EN/FI, disjoint trials, fixed t; tracker >=103 both, deck <=6 each, abstentions <=6 each; else NOT CONFIRMED. Exact binomial intervals and language strata.','controls':'direct scorer vs onset.py on 32 authenticated saved packets; hand mismatch/censor/zero; all fresh roundtrips, exact tree, no doubles; independent forward reencryption and direct E8 first 16/cell; no resampling failed packets','scope':'synthetic only; conditional discrimination, not tracker identification or family exclusion; no Eye read/hash/statistic, unknown-key fit or gate','pins':pins}
 save('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n');save('PROVENANCE.json',{'allowlist':pins,'shared_code':'exact historical source/key/encoder/RNG and BE wrapper; same packet source across laws','other_clone_writes':False});clock('stage 0 freeze checkpoint')
def controls():
 clock('stage 0 controls before'); spec=importlib.util.spec_from_file_location('onset',BASE/'results/return_onset_20261029/onset.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 cases=[([[0,1,2,3,4],[0,9,2,8,4]],2,2),([[0,1],[0,2]],0,0),([[1,2],[2,2]],0,0),([[1,2],[1,2]],0,0)]
 for S,den,early in cases:
  d=direct(S);assert d['S2']==den and sum(d['counts'][:8])==early
  assert d['counts']==m.recount(S)['lag_counts']
 rows=[]
 with (BASE/'results/s2_full_rejection_20261029/generated/reference_T_v2_A_packets.jsonl').open() as f:
  for i,line in enumerate(f):
   if i==32:break
   z=json.loads(line);a=direct(z['S']);b=m.recount(z['S']);assert a['counts']==b['lag_counts'] and a['opportunities']==b['opportunities'] and a['S2']==b['S2'] and (a['E8']==b['E8'] or abs(a['E8']-b['E8'])<=1e-12);rows.append(z['trial'])
 save('SCORER_CONTROLS.json',{'status':'PASS','hand_cases':len(cases),'authenticated_saved_packets':len(rows),'trials':rows,'exact_lag_counts_and_opportunities':True,'tolerance':1e-12});clock('stage 0 controls checkpoint')
def run(stage,base,n):
 clock(stage+' before');jobs=[{'trial':t,'source':s} for t in balanced(base,n) for s in ['A','BE3']];(GEN/(stage+'_jobs.json')).write_text(json.dumps(jobs))
 env=dict(os.environ,NOITA_DATA_ROOT=str(BASE),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
 start=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'step120_worker.cjs'),str(GEN/(stage+'_jobs.json')),str(GEN/(stage+'_packets.jsonl'))],cwd=ROOT,env=env,timeout=6000,check=True)
 rows=[json.loads(x) for x in (GEN/(stage+'_packets.jsonl')).read_text().splitlines()]; assert len(rows)==6*n
 for z in rows:z.update(direct(z['S']))
 clock(stage+' checkpoint');return rows,time.monotonic()-start
def summary(rows,t):
 cells={}
 for s in ['A','BE3']:
  for law in ['T_v2','m8','m16']:
   x=[z for z in rows if z['source']==s and z['law']==law];valid=[z['E8'] for z in x if z['E8'] is not None];flags=[z for z in x if z['E8'] is not None and z['E8']<t]
   def ci(k,n):return [0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
   cells[s+'/'+law]={'n':len(x),'valid':len(valid),'abstentions':len(x)-len(valid),'flags':len(flags),'flag_ci95':ci(len(flags),len(x)),'language':{l:{'n':sum(z['language']==l for z in x),'flags':sum(z['language']==l for z in flags),'abstentions':sum(z['language']==l and z['E8'] is None for z in x)} for l in ['EN','FI']},'E8_sorted':sorted(valid),'S2_sorted':sorted(z['S2'] for z in x)}
 return cells
def verify(rows):
 clock('independent verification before'); chosen=[]
 for s in ['A','BE3']:
  for law in ['T_v2','m8','m16']:chosen += [z for z in rows if z['source']==s and z['law']==law][:16]
 # independent forward implementation in a separate JS executable
 path=GEN/'verify_input.json';path.write_text(json.dumps(chosen))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'step120_verify.cjs'),str(path)],check=True,env=dict(os.environ,UV_THREADPOOL_SIZE='1'))
 spec=importlib.util.spec_from_file_location('onset',BASE/'results/return_onset_20261029/onset.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 for z in chosen:
  a=direct(z['S']);b=m.recount(z['S']);assert a['counts']==b['lag_counts'] and a['opportunities']==b['opportunities'] and a['S2']==b['S2'] and a['E8']==b['E8']
 save('INDEPENDENT_CHECKS.json',{'status':'PASS','packets':len(chosen),'per_cell':16,'physical_forward_reencryption':'exact','direct_E8':'exact lag counts and opportunities','failed_packet_regeneration':False});clock('independent verification checkpoint')
def main():
 freeze();controls();rows,elapsed=run('pilot',120000000,32)
 decks=[[z['E8'] for z in rows if z['source']==s and z['law']==l and z['E8'] is not None] for s in ['A','BE3'] for l in ['m8','m16']]
 if any(len(x)<31 for x in decks):save('PILOT.json',{'status':'INCOMPLETE','reason':'deck cell fewer than 31 valid','valid_counts':[len(x) for x in decks]});verify(rows);return
 t=min(sorted(x)[1] for x in decks); cells=summary(rows,t); tests={}
 for s in ['A','BE3']:
  tr=[z['E8'] for z in rows if z['source']==s and z['law']=='T_v2' and z['E8'] is not None]
  for l in ['m8','m16']:
   d=[z['E8'] for z in rows if z['source']==s and z['law']==l and z['E8'] is not None]; res=mannwhitneyu(tr,d,alternative='less',method='asymptotic');tests[s+'/'+l]={'n_tracker':len(tr),'n_deck':len(d),'U':res.statistic,'auc_tracker_low':1-res.statistic/(len(tr)*len(d)),'p_one_sided':res.pvalue}
 passed=all(cells[s+'/'+l]['flags']<=1 for s in ['A','BE3'] for l in ['m8','m16']) and all(cells[s+'/T_v2']['flags']>=26 for s in ['A','BE3']) and all(v['auc_tracker_low']>=.8 and v['p_one_sided']<.01 for v in tests.values())
 save('PILOT.json',{'status':'PASS' if passed else 'TOO WEAK','threshold':t,'cells':cells,'mann_whitney':tests,'elapsed_seconds':elapsed,'forecast_validation_seconds':4*elapsed,'threshold_rule':'strict E8<t; minimum second-smallest deck E8'})
 clock('pilot decision sealed checkpoint')
 if not passed:save('VALIDATION.json',{'status':'NOT_RUN','reason':'binding pilot TOO WEAK'});verify(rows);return
 if 4*elapsed+180>7800-clock('validation forecast before'):save('VALIDATION.json',{'status':'INCOMPLETE','reason':'forecast exceeds delivery reserve'});verify(rows);return
 val,secs=run('validation',120100000,128);v=summary(val,t);success=all(v[s+'/T_v2']['flags']>=103 for s in ['A','BE3']) and all(v[s+'/'+l]['flags']<=6 for s in ['A','BE3'] for l in ['m8','m16']) and all(x['abstentions']<=6 for x in v.values());save('VALIDATION.json',{'status':'POWER-CONFIRMED' if success else 'NOT CONFIRMED','threshold':t,'cells':v,'elapsed_seconds':secs});verify(val)
if __name__=='__main__':main()

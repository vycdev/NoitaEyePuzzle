import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import pathlib,json,hashlib,datetime,time,subprocess,sys,statistics,math,collections,shutil
import correction498b as frozen
P=pathlib.Path(__file__).resolve().parent;R=P.parents[1];G=P/'generated';M=G/'mirror'
START=1793340903;END=START+14400;OPEN=frozen.OPEN;LENGTHS=[98,102,117,101,136,123,118,119,113];Q=[0,48]
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(enc(x))
def get(p):return json.loads(p.read_text())
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(stage):
 now=time.time();z={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'charged_seconds':round(now-START,3),'remaining_seconds':round(END-now,3)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if now>END-1200:raise TimeoutError('delivery reserve reached')
def verify():
 for x in get(P/'INSTRUMENT_FREEZE.json')['files']:assert pin(R/x['path'])=={k:x[k] for k in ['bytes','sha256']},x['path']
def node(mode,src,dst):
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),mode,str(src),str(dst),str(END-1200)],env=env,check=True,timeout=max(1,END-time.time()-1200))
def ids(base,n):
 out=[];t=base
 for lang in ['en','fi']:
  count=0
  while count<n//2:
   if (t%9<3)==(lang=='en'):out.append(t);count+=1
   t+=1
 return out
def jobs(base,n,levels=[0],erased=False):return [dict(id=f'{law}-{trial}-{level}',law=law,trial=trial,level=level,erased=erased) for trial in ids(base,n) for level in levels for law in ['K0','LF4-TC6']]
def generate(name,j):
 d=G/name;d.mkdir(exist_ok=False);put(d/'jobs.json',j);node('generate',d/'jobs.json',d/'packets.jsonl')
 return [json.loads(l) for l in (d/'packets.jsonl').read_text().splitlines()]
def measure(p,d):
 assert p['id']==d['id'];m,false,ep=frozen.intervals(p.get('pt',p['S']),d['H']);assert m==frozen.counter2(p['S'],d['H']);raw=frozen.counts(m)
 r={'id':p['id'],'raw':raw,'corrected':[max(0,raw[i]-Q[i]) for i in range(2)],'accepted_windows':sum(h['length']*h['strength']>=97 for h in d['H']),'detector_windows':len(d['H'])}
 if 'pt' in p:
  truth,_=frozen.oracle(p['pt']);total=frozen.counts(truth)
  if 'true_repeat' in p:assert total==[p['true_repeat']['all'],p['true_repeat']['post']]
  planted=[set() for s in p['S']]
  for e in p.get('events',[]):
   assert p['pt'][e['body']][e['at']:e['at']+e['length']]==e['tokens'];planted[e['body']].update(range(e['at'],e['at']+e['length']))
  r.update(total=total,false_aligned=false,false_endpoints=ep,planted=frozen.counts(planted),valid=[r['corrected'][i]<=total[i] for i in range(2)])
 for k in ['trial','law','level','book','language','physical']: 
  if k in p:r[k]=p[k]
 return r
def percentile(xs,q):
 # Frozen nearest rank; empirical prediction band, not a confidence interval.
 a=sorted(xs);return a[max(0,math.ceil(q*len(a))-1)]
def stats(rs):
 return {law:{field:[{'median':statistics.median(r[field][i] for r in rs if r.get('law')==law),'central95':[percentile([r[field][i] for r in rs if r.get('law')==law],.025),percentile([r[field][i] for r in rs if r.get('law')==law],.975)]} for i in range(2)] for field in ['corrected','total']} for law in ['K0','LF4-TC6']}
def classify(x,band):return 'BELOW_NATURAL' if x<band[0] else 'EXCEEDS_NATURAL' if x>band[1] else 'WITHIN_NATURAL'
def pilot(rs):
 out={}
 for law in ['K0','LF4-TC6']:
  z=[r for r in rs if r['law']==law and r['level']==0];a=[r for r in rs if r['law']==law and r['level']==10];assert len(z)==len(a)==8
  q=[percentile([r['corrected'][d] for r in z],.95) for d in range(2)];counts=[sum(r['corrected'][d]>q[d] for r in a) for d in range(2)]
  out[law]={'n_unplanted':8,'n_planted':8,'zero_q95':q,'separation_counts':counts,'pass':counts[1]>=6,'domain':'post; all is descriptive','planted_endpoints':[104,104]}
 return out
def route(ps,d):
 d.mkdir(exist_ok=False);put(d/'exporter_input.json',ps);node('detect',d/'exporter_input.json',d/'detected.json');ds=get(d/'detected.json');rs=[measure(p,z) for p,z in zip(ps,ds)];assert len(rs)==len(ps)==len(ds)
 put(d/'rows.json',rs);doc={'verdict':'UNPOWERED','fixture_rows':rs};put(d/'report_input.json',doc);(d/'report.md').write_text(render(doc));return rs
def rebuild_route(src,dst):
 ps=get(src/'exporter_input.json');rs=route(ps,dst)
 for f in ['detected.json','rows.json','report_input.json','report.md']:assert (src/f).read_bytes()==(dst/f).read_bytes(),f
 return rs

BRANCHES={
 'FAILED_CONTROL':'The actual end-to-end rehearsal failed; no Eye application is authorized.',
 'ESTIMATOR_INSENSITIVE':'The exact empirical whole-group prediction gives pilot power below one half; the downstream stages are gated off.',
 'UNPOWERED':'The binding K0 natural-source pilot separates fewer than six of eight planted packets; the Eye is not measured.',
 'EXCEEDS_NATURAL':'The post-domain Eye statistic exceeds the K0 natural 97.5th percentile.',
 'WITHIN_NATURAL':'The post-domain Eye statistic lies within the K0 natural central 95% band, including its boundaries.',
 'BELOW_NATURAL':'The post-domain Eye statistic is below the K0 natural 2.5th percentile.'}
SENSITIVITY_TEXT='KEYLAW_SENSITIVE: the informative LF4-TC6 arm gives a different verdict; the lead halves every pre-registered scoreboard change.'
def render(doc):
 v=doc['verdict']; lines=['# Forced repeat coverage: Eye versus natural prose V2 — step 532','',f'**{v}. No readable unknown text appeared or was sought.**','',BRANCHES[v],'']
 if doc.get('keylaw_sensitive'):lines += [SENSITIVITY_TEXT,'']
 lines += ['This is a coverage statistic, not a decoder. No key, plaintext or cipher class is recovered. The unchanged detector uses score ≥97, corrections 0/48 and all/post domains 1,027/867. Only post coverage decides.','']
 for label in ['detectability','fixture_rows','reference','pilot','eye','dose','null']:
  if label in doc:lines += [label.capitalize()+':','','```json',json.dumps(doc[label],sort_keys=True,indent=2),'```','']
 lines += ['Natural reference packets preserve the pinned 489 TB3 A+BE3 source, tree, fork and inherited sharing, without erasure. The band is a conditional empirical range from 32 whole packets per law, not a confidence guarantee for all prose. The correction was calibrated under repeat-erased K0 and is not a universal logical lower bound. True total repeated-four-gram coverage includes overlapping same-body occurrences.','', 'No recovery-gate credit, family exclusion or readable-text claim is made. Historical receipts and the 98% plus certified-equivalence owner gate are preserved. The solver and coset lines are not reopened.','']
 return '\n'.join(lines)

def exact_power(pairs,draws=(4,4),needed=6):
 # Exact stratified empirical bootstrap of MATCHED WHOLE PACKETS.
 # The unplanted 95th percentile of eight is their maximum. Partition
 # bootstrap samples by this maximum t, then count successes against t.
 cohorts=[[p for p in pairs if p['language']==lang] for lang in ['en','fi']]
 assert all(cohorts)
 thresholds=sorted({p['zero'] for p in pairs}); answer=0.; terms=[]
 def probability(t,strict):
  poly=[1.]
  for cohort,n in zip(cohorts,draws):
   eligible=[p for p in cohort if p['zero']<t or (not strict and p['zero']==t)]
   u=sum(p['positive']>t for p in eligible)/len(cohort)
   v=sum(p['positive']<=t for p in eligible)/len(cohort)
   coeff=[math.comb(n,k)*u**k*v**(n-k) for k in range(n+1)]
   out=[0.]*(len(poly)+n)
   for i,a in enumerate(poly):
    for j,b in enumerate(coeff):out[i+j]+=a*b
   poly=out
  return sum(poly[needed:])
 for t in thresholds:
  term=probability(t,False)-probability(t,True);answer+=term
  terms.append({'maximum_unplanted':t,'pass_probability_mass':term})
 assert -1e-12<=answer<=1+1e-12
 return {'probability':min(1.,max(0.,answer)),'terms':terms,'language_cohort_sizes':list(map(len,cohorts)),'draws':list(draws),'needed':needed,'method':'Exact stratified empirical paired bootstrap, four EN and four FI whole groups with replacement; each draw retains its matched unplanted and +10% values. Threshold is max of eight unplanted. Summation partitions by that maximum; no asymptotic or packet-independence substitution.'}

def power_oracle_check():
 import itertools
 pairs=[{'language':lang,'zero':z,'positive':a} for lang in ['en','fi'] for z,a in [(1,3),(2,2)]]
 cohorts=[[p for p in pairs if p['language']==lang] for lang in ['en','fi']]
 passes=0
 for index in itertools.product(range(2),repeat=8):
  sample=[cohorts[int(i>=4)][j] for i,j in enumerate(index)];t=max(p['zero'] for p in sample)
  passes+=sum(p['positive']>t for p in sample)>=6
 assert abs(exact_power(pairs)['probability']-passes/256)<1e-12
 return {'enumerated_samples':256,'passes':passes,'probability':passes/256,'agreement':True}

def detectability():
 verify();clock('stage1_single_packet_before');check=power_oracle_check()
 # Consecutive seed IDs: no language selection, retries, or outcome selection.
 js=[dict(id=f'K0-{t}-{level}',law='K0',trial=t,level=level,erased=False) for t in range(532900000,532900032) for level in [0,5,10,20]]
 ps=generate('detectability',js);rs=route(ps,G/'detectability_route')
 summary={}
 for level in [0,5,10,20]:
  a=[r for r in rs if r['level']==level];assert len(a)==32
  summary[str(level)]={'n':32,'accepted_packet_count':sum(r['accepted_windows']>0 for r in a),'detection_fraction':sum(r['accepted_windows']>0 for r in a)/32,'corrected_median':[statistics.median(r['corrected'][d] for r in a) for d in range(2)],'true_total_median':[statistics.median(r['total'][d] for r in a) for d in range(2)],'corrected_valid':[sum(r['valid'][d] for r in a) for d in range(2)],'false_endpoint_max':[max(r['false_endpoints'][d] for r in a) for d in range(2)],'false_endpoint_median':[statistics.median(r['false_endpoints'][d] for r in a) for d in range(2)]}
 grouped={t:{r['level']:r for r in rs if r['trial']==t} for t in range(532900000,532900032)}
 pairs=[dict(language=z[0]['language'],zero=z[0]['corrected'][1],positive=z[10]['corrected'][1]) for z in grouped.values()]
 prediction=exact_power(pairs)
 half=next((level for level in [5,10,20] if summary[str(level)]['detection_fraction']>=.5),None)
 data={'rows':rs,'summary':summary,'predicted_pilot_power':prediction,'oracle_check':check,'half_detected_minimum_tested_dose':half,'packets':pin(G/'detectability/packets.jsonl'),'source':'UnERASED 489 pinned prose, matching the binding natural-source pilot; 32 consecutive uniform trial seeds, no outcomes selected. Matched unplanted packets are additional baseline controls for exact whole-group power prediction.','verdict':'ESTIMATOR_INSENSITIVE' if prediction['probability']<.5 else 'STAGE1_PASS'}
 put(P/'DETECTABILITY.json',data);clock('stage1_checkpoint');print(json.dumps({'verdict':data['verdict'],'summary':summary,'power':prediction['probability']}),flush=True)

if __name__=='__main__':
 {'detectability':detectability}[sys.argv[1]]()


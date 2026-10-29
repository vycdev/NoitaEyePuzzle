import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']: os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime as dt,hashlib,json,math,random,sys,subprocess,importlib.util,time
from pathlib import Path
from scipy.stats import beta
D=Path(__file__).resolve().parent; G=D/'generated'; ROOT=D.parents[1]; START=dt.datetime.fromisoformat('2026-10-29T13:52:11+00:00'); CAP=9000
L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/corner_localisation_20261029'); L2=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/finite_m_refine_20261029'); PFILE=L2/'generated/main_packets.jsonl'; CF=L3/'generated/cohort_cuts.jsonl'
def load(p):return json.loads(Path(p).read_text())
def save(name,x): (D/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds(); z={'stage':stage,'utc':now.isoformat(),'awake_seconds':elapsed,'remaining_seconds':CAP-elapsed}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(z,flush=True); assert 0<=elapsed<CAP,'CAP INCOMPLETE'
def rows(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def p():return load(D/'PROTOCOL.json')
def indep():
 spec=importlib.util.spec_from_file_location('independent',D/'step115_independent.py'); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def inp():
 mf=load(L2/'GENERATED_MANIFEST.json'); entry=next(x for x in mf['files'] if x['path'].endswith('/generated/main_packets.jsonl')); assert sha(PFILE)==entry['sha256'] and PFILE.stat().st_size==entry['bytes']
 assert sha(CF)==load(L3/'COHORTS.json')['bulk']['sha256']
 pk={k:[] for k in ['m12','m16']}; cs={k:[] for k in pk}
 for x in rows(PFILE):
  if x.get('law') in pk:pk[x['law']].append(x)
 for x in rows(CF):
  if x['cohort'] in ['s94-m12','s94-m16']:cs[x['cohort'][4:]].append(x)
 for k in pk:
  assert len(pk[k])==len(cs[k])==256
  assert [x['trial'] for x in pk[k]]==[x['trial'] for x in cs[k]]
 return pk,cs
def worker(packets,label):
 spec=p();spec['packets']=packets; src=G/(label+'_spec.json');dst=G/(label+'_score.json');src.write_text(json.dumps(spec));env=dict(os.environ,TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle')
 subprocess.run(['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1',str(D/'step115_worker.cjs'),'edited',str(src),str(dst)],cwd=ROOT,env=env,check=True,timeout=300)
 return load(dst)
def freeze():
 clock('before freeze'); old=load(L3/'PROTOCOL.json'); cuts=[x for x in old['cuts'] if x['id']!='LC-E3']; assert len(cuts)==13
 obj={'task':'step115 synthetic localisation calibration','start_utc':START.isoformat(),'cap_awake_seconds':CAP,'seed_namespace':115000000,'open':old['open'],'lengths':old['lengths'],'names':old['names'],'opening_pair_matrix':old['opening_pair_matrix'],'clusters':old['clusters'],'cuts':cuts,'inputs':{'packets':str(PFILE),'packet_manifest':str(L2/'GENERATED_MANIFEST.json'),'saved_cut_scores':str(CF),'saved_cut_receipt':str(L3/'COHORTS.json'),'step102_protocol':str(L3/'PROTOCOL.json')},'source_hashes':{str(x):sha(x) for x in [PFILE,L2/'GENERATED_MANIFEST.json',CF,L3/'COHORTS.json',L3/'PROTOCOL.json',L3/'PROTOCOL.sha256',L3/'ORACLES.json',L3/'PILOT.json',L3/'REPRODUCE.md',L3/'worker.cjs',L3/'independent.py',D/'step115_worker.cjs',D/'step115_independent.py',D/'step115_run.py']},'allocation':'Within each law preserve packet file order: first 128 references, remaining candidates. Rank inclusive empirical b-rank minus S2-rank descending, ties trial ascending. Top48 shuffled with Random(115000001+law_index), first16 calibration null, remaining32 validation null. Remaining candidates sorted midpoint distance |rb-.5|+|rs-.5|, ties trial; first8 calibration positives, next8 validation positives, next4 pilot. Disjoint packets; target is seeded separately for each packet.','edit':'Step102 edit exactly: Random(115000010+law_index*100+partition_index), target uniform 0..8; donor uniform among other same cluster, or maximal LCP partners for singleton. Preserve through fork, shuffle donor tail, truncate/cyclic pad, repair repeats by increment modulo83. No resampling. Verify opening matrix, lengths and zero doubles.','score':'Each cut reference corner compares reference cut b >= candidate cut b and reference cut S2 <= candidate cut S2. Subtract reference uncut corner proportion evaluated against candidate uncut b,S2. Z=max of 12 differences; ties by frozen cut order. Inclusive comparisons; separately by law.','pilot':'8 disjoint positive bases, 4/law; require 6/8 top cuts equal exact singleton or exact cluster. Failure stops.','calibration':'tau=max Z of 32 calibration nulls; threshold strict Z>tau; positives informational. Seal tau and SHA before validation.','validation':'64 selected nulls, 16 edited positives; pass <=3 false flags and >=12 flagged positives with correctly named singleton/cluster. Independent arithmetic audit 16 validation cases. Clopper Pearson equal-tail 95%. No Eye inputs.'}
 assert sha(L3/'PROTOCOL.json')==(L3/'PROTOCOL.sha256').read_text().strip();save('PROTOCOL.json',obj);(D/'PROTOCOL.sha256').write_text(sha(D/'PROTOCOL.json')+'\n');clock('freeze checkpoint')
def verify():
 assert sha(D/'PROTOCOL.json')==(D/'PROTOCOL.sha256').read_text().strip()
 for path,h in p()['source_hashes'].items():assert sha(path)==h,path
def allocation():
 clock('before allocation and identity');verify();pk,cs=inp(); out={};checks=[];m=indep(); P=p()
 for li,k in enumerate(pk):
  ref=cs[k][:128];cand=cs[k][128:]; v=[]
  for z in cand:
   u=z['cuts']['UNCUT'];rb=sum(q['cuts']['UNCUT']['b']<=u['b'] for q in ref)/128;rs=sum(q['cuts']['UNCUT']['S2']<=u['S2'] for q in ref)/128;v.append((z['trial'],rb,rs))
  top=sorted(v,key=lambda x:(-(x[1]-x[2]),x[0]))[:48]; random.Random(115000001+li).shuffle(top);rem=sorted([x for x in v if x not in top],key=lambda x:(abs(x[1]-.5)+abs(x[2]-.5),x[0]));out[k]={'reference':[z['trial'] for z in ref],'cal_null':[x[0] for x in top[:16]],'val_null':[x[0] for x in top[16:]],'cal_pos':[x[0] for x in rem[:8]],'val_pos':[x[0] for x in rem[8:16]],'pilot':[x[0] for x in rem[16:20]],'candidate_ranks':v}
  assert len(set(sum([out[k][n] for n in ['reference','cal_null','val_null','cal_pos','val_pos','pilot']],[])))==196
  for i in range(16):
   a=m.measure(pk[k][i]['S'],P)['cuts'];b=cs[k][i]['cuts'];err=max(abs(a[c['id']]['b']-b[c['id']]['b']) for c in P['cuts']);ok=all(a[c['id']]['S2']==b[c['id']]['S2'] and a[c['id']]['N']==b[c['id']]['N'] and a[c['id']]['opportunities']==b[c['id']]['opportunities'] for c in P['cuts']);assert err<=1e-9 and ok;checks.append({'law':k,'trial':pk[k][i]['trial'],'max_b_error':err,'integers_exact':ok})
 save('ALLOCATIONS.json',out);save('IDENTITIES.json',{'n':len(checks),'checks':checks,'max_error':max(x['max_b_error'] for x in checks),'pass':True});clock('allocation identity checkpoint PASS')
def edit(base,r,P):
 S=[s[:] for s in base['S']];target=r.randrange(9); cluster=next(c for c in P['clusters'] if target in c);donors=[i for i in cluster if i!=target]
 if not donors:donors=[i for i in range(9) if i!=target and P['opening_pair_matrix'][target][i]==max(P['opening_pair_matrix'][target])]
 donor=r.choice(donors);a=S[donor][P['open'][donor]+1:];r.shuffle(a);length=len(S[target])-P['open'][target]-1;tail=(a*math.ceil(length/len(a)))[:length];prev=S[target][P['open'][target]];repairs=0
 for i,v in enumerate(tail):
  if v==prev:v=(v+1)%83;repairs+=1
  tail[i]=v;prev=v
 S[target][P['open'][target]+1:]=tail
 assert [len(s) for s in S]==P['lengths'] and all(s[i]!=s[i-1] for s in S for i in range(1,len(s)))
 for i in range(9):
  for j in range(i+1,9):
   d=next((t for t in range(min(len(S[i]),len(S[j]))) if S[i][t]!=S[j][t]),min(len(S[i]),len(S[j])));assert d==P['opening_pair_matrix'][i][j]
 return {'trial':base['trial'],'target':target,'donor':donor,'cluster':cluster,'repairs':repairs,'S':S}
def score(z,ref,P):
 u=z['cuts']['UNCUT'];base=sum(q['cuts']['UNCUT']['b']>=u['b'] and q['cuts']['UNCUT']['S2']<=u['S2'] for q in ref); vals=[]
 for c in P['cuts'][1:]:
  v=z['cuts'][c['id']];n=sum(q['cuts'][c['id']]['b']>=v['b'] and q['cuts'][c['id']]['S2']<=v['S2'] for q in ref);vals.append(n-base)
 i=max(range(len(vals)),key=lambda i:vals[i]);return {'Z_numerator':vals[i],'Z':vals[i]/128,'top':P['cuts'][i+1]['id'],'remove':P['cuts'][i+1]['remove'],'cut_numerators':vals,'uncut_count':base}
def runpos(part,pk,cs,A,P):
 out=[]
 for li,k in enumerate(['m12','m16']):
  r=random.Random(115000010+li*100+{'pilot':0,'cal_pos':1,'val_pos':2}[part]); lookup={x['trial']:x for x in pk[k]};edits=[edit(lookup[t],r,P) for t in A[k][part]]; scored=worker(edits,part+'_'+k);ref=cs[k][:128]
  for z in scored:
   zscore=score(z['values'],ref,P);out.append({'law':k,'trial':z['trial'],'target':z['target'],'donor':z['donor'],'cluster':z['cluster'],'repairs':z['repairs'],**zscore,'correct':zscore['remove']==[z['target']] or zscore['remove']==z['cluster']})
 return out
def stage(which):
 clock('before '+which);verify();P=p(); A=load(D/'ALLOCATIONS.json');pk,cs=inp()
 if which=='pilot':
  pos=runpos('pilot',pk,cs,A,P);n=sum(x['correct'] for x in pos);save('PILOT.json',{'cases':pos,'correct':n,'total':8,'pass':n>=6});clock('pilot checkpoint');return
 assert load(D/'PILOT.json')['pass']
 if which=='calibration':
  null=[]
  for k in pk:
   lookup={x['trial']:x for x in cs[k]};null += [{'law':k,'trial':t,**score(lookup[t],cs[k][:128],P)} for t in A[k]['cal_null']]
  tau=max(x['Z_numerator'] for x in null);pos=runpos('cal_pos',pk,cs,A,P);save('CALIBRATION.json',{'nulls':null,'positives':pos,'positive_flags':sum(x['Z_numerator']>tau for x in pos),'tau_numerator':tau,'denominator':128,'tau':tau/128});save('SEALED_THRESHOLD.json',{'tau_numerator':tau,'denominator':128,'tau':tau/128,'rule':'strict >','calibration_sha256':sha(D/'CALIBRATION.json')});(D/'SEALED_THRESHOLD.sha256').write_text(sha(D/'SEALED_THRESHOLD.json')+'\n');clock('calibration sealed checkpoint');return
 assert sha(D/'SEALED_THRESHOLD.json')==(D/'SEALED_THRESHOLD.sha256').read_text().strip();seal=load(D/'SEALED_THRESHOLD.json');assert sha(D/'CALIBRATION.json')==seal['calibration_sha256'];tau=seal['tau_numerator'];null=[]
 for k in pk:
  lookup={x['trial']:x for x in cs[k]};null += [{'law':k,'trial':t,**score(lookup[t],cs[k][:128],P)} for t in A[k]['val_null']]
 pos=runpos('val_pos',pk,cs,A,P); f=sum(x['Z_numerator']>tau for x in null); h=sum(x['Z_numerator']>tau and x['correct'] for x in pos)
 def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
 audits=[];m=indep()
 for k in pk:
  lookup={x['trial']:x for x in pk[k]}; stored={x['trial']:x for x in cs[k]}
  for t in A[k]['val_null'][:8]:
   a=m.measure(lookup[t]['S'],P)['cuts'];b=stored[t]['cuts'];err=max(abs(a[c['id']]['b']-b[c['id']]['b']) for c in P['cuts']);exact=all(a[c['id']]['S2']==b[c['id']]['S2'] and a[c['id']]['N']==b[c['id']]['N'] and a[c['id']]['opportunities']==b[c['id']]['opportunities'] for c in P['cuts']);assert err<=1e-9 and exact;audits.append({'law':k,'trial':t,'max_b_error':err,'integers_exact':exact})
 per={k:{'null_flags':sum(x['law']==k and x['Z_numerator']>tau for x in null),'null_n':32,'correct_positive_flags':sum(x['law']==k and x['Z_numerator']>tau and x['correct'] for x in pos),'positive_n':8} for k in pk}
 save('VALIDATION.json',{'nulls':null,'positives':pos,'false_flags':f,'null_n':64,'false_interval_95':ci(f,64),'correct_positive_flags':h,'positive_n':16,'positive_interval_95':ci(h,16),'per_law':per,'pass':f<=3 and h>=12,'independent_audit':audits});clock('validation checkpoint')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='freeze':freeze()
 elif cmd=='allocation':allocation()
 else:stage(cmd)

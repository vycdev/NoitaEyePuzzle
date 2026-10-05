"""Independent hold-frame and clipped pairwise-bound verifier."""
import hashlib, itertools, json, random, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; HERE=Path(__file__).resolve().parent
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'; SCREEN=ROOT/'results/hold_assignment_first_eight_screen_v1'; COMPLETE=SCREEN/'completion.json'
INPUT_SHA='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
RUNNER=ROOT/'scripts/hold_assignment_first_eight_screen.py'; MODEL=ROOT/'scripts/general_orbit_probe.py'; OPT=ROOT/'results/hold_assignment_bound_optimized_v1/optimized_calibrate.py'; BOUND=ROOT/'results/hold_assignment_bound_design_v1/bound_design.py'
CPP=HERE/'pair_audit.cpp'; EXE=HERE/'pair_audit.exe'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_frozen():
 m=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8-sig'))
 for k,p in [('runner',RUNNER),('model',MODEL),('optimized_bound',OPT),('four_heavy_reference',BOUND),('cpp',CPP),('verifier',HERE/'verify.py')]:
  if sha(p)!=m['sources'][k]:raise RuntimeError('frozen source mismatch '+k)
 if sha(EXE)!=m['binary_sha256']:raise RuntimeError('compiled binary hash mismatch')
 return m
def frame_times(bodies,hold):
 times={};frames={};first=None
 for name,seq in bodies.items():
  deck=list(range(83)); out=[]
  for t,card in enumerate(seq):
   q=deck.index(card);out.append(q)
   if q==hold and first is None:first={'type':'forbidden_hold_selection','message':name,'step':t}
   deck[q],deck[hold]=deck[hold],deck[q]
  frames[name]=out
  if first is None:
   for t,x in enumerate(out):times.setdefault(x,set()).add(t)
 return (None if first else times),first,frames
def exact_small(labels,times):
 labels=tuple(labels);n=len(labels); cache={}
 def cost(mask):
  if mask in cache:return cache[mask]
  xs=[labels[i] for i in range(n) if mask>>i&1];L=len(xs);best=L+1
  for tail in itertools.permutations(range(1,L),L-1):
   union=set()
   for x,a in zip(xs,(0,)+tail):union.update((t-a)%L for t in times[x])
   best=min(best,len(union))
  cache[mask]=best;return best
 dp=[0]*(1<<n)
 for mask in range(1,1<<n):
  anchor=mask&-mask;sub=mask;best=n+1
  while sub:
   if sub&anchor:best=min(best,cost(sub)+dp[mask^sub])
   sub=(sub-1)&mask
  dp[mask]=best
 return dp[-1]
def items_input(items):
 lines=[str(len(items))]
 for hold,labels,times,target in items:
  lines.append(f'{hold} {len(labels)} {target}')
  for x in labels:lines.append(str(x)+' '+str(len(times[x]))+' '+ ' '.join(map(str,sorted(times[x]))))
 return '\n'.join(lines)+'\n'
def cpp(items):
 p=subprocess.run([str(EXE)],input=items_input(items),text=True,capture_output=True,check=True,timeout=40)
 out=[]
 for line in p.stdout.splitlines():
  a=list(map(int,line.split()));h,v,k=a[:3];out.append((h,v,a[3:3+k]))
 if len(out)!=len(items):raise RuntimeError('incomplete C++ records')
 return out
def synthetic():
 rng=random.Random(20261005);items=[];exacts=[]
 for ci in range(24):
  n=rng.randrange(2,6);labels=list(range(n));times={}
  for x in labels:
   s={t for t in range(8) if rng.randrange(2)};times[x]=s or {rng.randrange(8)}
  exact=exact_small(labels,times);items.append((ci,labels,times,n+1));exacts.append(exact)
 values=cpp(items)
 for (hold,value,des),exact in zip(values,exacts):
  if value>exact:raise AssertionError(('cpp pair bound exceeds exact optimum',hold,value,exact))
 return {'status':'PASS','scope':'synthetic only','seed':20261005,'cases':len(items),'exact_oracle':'24 brute-force cyclic-address / cycle-partition cases n=2..5','cpp_bound_never_exceeds_exact':True}
def actual():
 verify_frozen()
 done=json.loads(COMPLETE.read_text(encoding='utf-8-sig'))
 if done.get('status')!='COMPLETE' or done.get('terminal_hold_count')!=83 or done.get('input_sha256')!=INPUT_SHA or done.get('hold_menu')!=list(range(83)) or done.get('status_counts')!={'VALID_BOUND':82,'FORBIDDEN_HOLD':1,'UNKNOWN':0} or done.get('global_minimum_bound')!=20:raise RuntimeError('screen completion metadata mismatch')
 blob=INPUT.read_bytes()
 if hashlib.sha256(blob).hexdigest()!=INPUT_SHA:raise RuntimeError('isolated input SHA mismatch')
 data=json.loads(blob.decode('utf-8-sig'));bodies={name:vals for name,vals in data['body_rows']}
 if len(bodies)!=8 or sum(map(len,bodies.values()))!=914:raise RuntimeError('body inventory mismatch')
 records=[];items=[];expected_designated={}
 for h in range(83):
  rec=json.loads((SCREEN/f'hold_{h:02d}.json').read_text(encoding='utf-8-sig'))
  times,forbidden,frames=frame_times(bodies,h)
  if forbidden:
   cert=rec.get('literal_certificate',{})
   if rec.get('hold')!=h or rec.get('input_sha256')!=INPUT_SHA or rec.get('status')!='FORBIDDEN_HOLD' or any(cert.get(k)!=v for k,v in forbidden.items()):raise AssertionError(('forbidden frame mismatch',h,forbidden,cert))
   records.append({'hold':h,'status':'FORBIDDEN_HOLD','literal_frame_certificate':forbidden});continue
  if rec.get('hold')!=h or rec.get('input_sha256')!=INPUT_SHA or rec.get('status')!='VALID_BOUND':raise AssertionError(('unexpected identity/status',h,rec.get('status')))
  expected_times={str(x):sorted(v) for x,v in sorted(times.items())}
  if rec.get('observed_times')!=expected_times:raise AssertionError(('T_x mismatch',h))
  if set(times)!=set(range(83))-{h}:raise AssertionError(('label coverage premise',h))
  block=rec['eight_designated_pairwise'];des=block['selected_labels'];
  # Exact published top-eight selection with numeric-label tie break.
  chosen=sorted(times,key=lambda x:(-len(times[x]),x))[:8]
  if des!=chosen:raise AssertionError(('designated selection mismatch',h,des,chosen))
  expected_designated[h]=des
  items.append((h,sorted(times),times,20))
  records.append({'hold':h,'status':'VALID_BOUND','reported_pair_bound':block['necessary_support_bound'],'reported_four_heavy':rec['four_heavy']['necessary_support_bound'],'reported_combined':rec['combined_necessary_support_bound']})
 if len(items)!=82:raise AssertionError(('valid holds',len(items)))
 # One native run verifies all 82 threshold certificates. Value 20 means no DP partition below 20.
 out=cpp(items); proven=[]
 for h,value,des in out:
  if value<20:raise AssertionError(('pairwise DP found a partition below global threshold',h,value))
  row=records[h]  # hold-order indexing is stable
  if des!=expected_designated[h]:raise AssertionError(('native designated mismatch',h))
  if row['reported_pair_bound']<20 or row['reported_combined']<20:raise AssertionError(('producer claim below cutoff',h))
  if row['reported_combined']!=max(row['reported_four_heavy'],row['reported_pair_bound']):raise AssertionError(('combined arithmetic mismatch',h))
  proven.append({'hold':h,'clipped_pairwise_floor':value,'reported_pairwise_bound':row['reported_pair_bound'],'reported_four_heavy_receipt':row['reported_four_heavy'],'reported_combined':row['reported_combined']})
 return {'status':'PASS','scope':'all-hold threshold certification; no actual plaintext/model claim','input_sha256':INPUT_SHA,'input_bodies':len(bodies),'body_events':914,'hold_count':83,'forbidden_holds':[x['hold'] for x in records if x['status']=='FORBIDDEN_HOLD'],'valid_holds':len(items),'per_hold_Tx_extraction_matches':True,'all_valid_holds_cover_82_nonhold_labels':True,'independent_pairwise_DP':'all 82 return clipped value 20, certifying no relaxed partition below 20','per_hold':proven,'four_heavy_limit':'four-heavy numeric values are reported from producer records and combined-max arithmetic is checked; this audit does not independently recompute the four-heavy optimizer or certify exact value 21 at hold64.'}
if __name__=='__main__':
 if sys.flags.optimize:raise RuntimeError('optimized mode forbidden')
 if len(sys.argv)==2 and sys.argv[1]=='--synthetic':print(json.dumps(synthetic(),indent=2))
 elif len(sys.argv)==2 and sys.argv[1]=='--actual':print(json.dumps(actual(),indent=2))
 else:raise SystemExit('use --synthetic or --actual after source/menu freeze')





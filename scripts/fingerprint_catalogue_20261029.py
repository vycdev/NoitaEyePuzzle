"""Protocol, measured clock, and independent held-out power gate. No Eye reads."""
import os,sys,json,time,hashlib,datetime as dt,subprocess,math,itertools,asyncio
from pathlib import Path
os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',MKL_NUM_THREADS='1',UV_THREADPOOL_SIZE='1',PYTHONDONTWRITEBYTECODE='1')
ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get('NOITA_DATA_ROOT','/Users/vycdev/code/NoitaEyePuzzle'))
OUT=ROOT/'results/fingerprint_catalogue_20261029';GEN=OUT/'generated'
START='2026-10-28T23:14:20+00:00';SEED=202610292314
def read(p):return json.loads(Path(p).read_text())
def put(p,x):
 with Path(p).open('x') as f:json.dump(x,f,indent=2,ensure_ascii=False);f.write('\n')
def pin(p,base=ROOT):
 b=Path(p).read_bytes();return dict(path=str(Path(p).relative_to(base)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 b=read(OUT/'CLOCK_BASE.json');e=b['charged_before_anchor_s']+(time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9
 row=dict(stage=stage,utc=dt.datetime.now(dt.timezone.utc).isoformat(),elapsed_awake_s=e,remaining_s=14400-e)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if e>=14400:raise TimeoutError('four-hour measured awake cap')
 return row
def freeze():
 OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(exist_ok=True)
 now=dt.datetime.now(dt.timezone.utc)
 if not (OUT/'CLOCK_BASE.json').exists():put(OUT/'CLOCK_BASE.json',dict(start_utc=START,anchor_monotonic_ns=time.monotonic_ns(),charged_before_anchor_s=(now-dt.datetime.fromisoformat(START)).total_seconds(),cap_s=14400,method='Python monotonic_ns; initial elapsed UTC charged conservatively; owner says Mac never sleeps.'))
 clock('stage0 before source capacity and timing check')
 books=read(ROOT/'results/isomorph_selection_matched_20261028/SOURCE_AVAILABILITY.json')['books']
 counts=[]
 for b in books:
  q=pin(DATA/b['path'],DATA);assert q['sha256']==b['sha256'];counts.append(dict(book=b['book'],bytes=q['bytes'],available=True))
 # Artificial deterministic fixture only, no random plant/key or catalogue draw.
 js="const D=require('./scripts/isomorph_selection_matched_20261028.cjs'),R=require('./scripts/related_text_models_20261025.cjs');const S=R.LENGTHS.map((n,i)=>Array.from({length:n},(_,t)=>(31*t+i*7)%83));const t=performance.now();for(let k=0;k<128;k++)D.detect(S);console.log(JSON.stringify({fixtures:128,seconds:(performance.now()-t)/1000}));"
 t=read_result(['node','--v8-pool-size=1','-e',js])
 capacity=dict(pre_freeze_allocation_correction='Initial8192/cell detector-only projection exceeded7200s with2workers; no PROTOCOL or catalogue data existed. Reduced prospectively to1024/cell; joint primary resolution1/769, grid Bonferroni floor51/769 disclosed.',source=counts,excerpt_reuse_authorized=True,source_capacity='Unlimited with-replacement 400-character windows from exactly nine pinned books; no disjointness claim.',timing=t,timing_scope='Detector-only deterministic arithmetic fixture, not a plant, not a worst-case closure/affine benchmark.',planned_cells=51,plants_per_cell=1024,projected_detector_worker_s=t['seconds']/128*51*1024,full_stage_cap_s=7200,workers=2,controller=1,decision='Source capacity passes; detector-only capacity passes iff estimate/2<7200; full-stage hard deadline still applies, missing secondaries never set to zero.')
 assert capacity['projected_detector_worker_s']/2<7200
 put(OUT/'CAPACITY.json',capacity)
 laws=read(ROOT/'results/selection_matched_families_20261028/PROTOCOL.json')['laws']
 mechanics=[dict(kind='menu',law=x,param=None,name=x) for x in laws]
 mechanics += [dict(kind='U1',param=x,name=f'U1_register{x}') for x in [1,2]]
 mechanics += [dict(kind='U2',param=x,name=f'U2_{x[0]}x{x[1]}') for x in [[3,5],[5,7]]]
 mechanics += [dict(kind='U4',param=x,name=f'U4_packet{x}') for x in [24,36]]
 cells=[]
 for i,m in enumerate(mechanics):
  # Descriptive dimension weight, not a count of equiprobable legal keys.
  tables=4 if m['kind']=='U1' else 3 if m['kind']=='U2' else 4 if m['kind']=='U4' else 31 if m['law']=='nonabelian_letter_permutations' else 2 if m['law']=='pure_rotation' else 32
  for dose in range(3):cells.append(dict(id=f'{m["name"]}_D{dose}',mechanical_index=i,dose=dose,mechanical_weight=83*tables+(2 if m['kind']=='U2' else 1),**m))
 pilot=['pure_rotation_D0','pure_rotation_D2','cycle83_anchor_site_D0','cycle83_anchor_site_D2','U1_register1_D0','U2_3x5_D2','U4_packet36_D0','U4_packet36_D2']
 protocol=dict(created_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_utc=START,cap_awake_s=14400,seed=SEED,tier=1,
  stage_caps_s=dict(freeze=1200,pilot=2400,full=7200,validation=1200,eye=900),delivery_reserve_s=900,
  source=dict(books=books,rule='Only these nine pinned books, no cross-book window; book=trial mod9; normalization imported unchanged from step59. Source draws reused across mechanisms/doses; independent main/pilot/validation RNG trial ranges. No source resampling on detector output.',D0='Step60 P2 algorithm exactly: copy one natural book prefix to all nine bodies, manufacture exact opening tree, independent 12% different-character substitutions after each OPEN+1.',D1='After D0, overwrite one30-character motif from positions210:240 of same book window per body, at30+7*(body index mod4).',D2='After D0, overwrite two30-character copies of that motif per body, at26+3*(i mod4) and62+3*((3i) mod4); all insertions fit and leave required fork character untouched. The two distinct spacing patterns permit four cross-pair offsets; no guarantee they survive encryption/detection.'),
  framing=dict(lengths=[98,102,117,101,136,123,118,119,113],c0='excluded opaque metadata',tree='R.PREFIX exact all36pair LCPs, common deterministic reset, every encoder injective in current token; no adjacent output doubles'),
  cells=cells,context_encoder_specs=dict(
   common='Three83-entry base charts. One common uniform83-label permutation per key. For every token, phase=t-word_count; traverse chart at indices(j+phase) mod83, apply common labels, remove previous output, emit the a-th remaining label (0-based). A<=30 so pool82 is injective, decodable and universally avoids doubles. Reset t,word_count,history,hash,prev per body. At a space increment word_count and store sum(nonspace token+1) mod3. Same prefix shares every state; distinct fork token has distinct output.',
   U1='Three independent uniform random permutations; chart index is sum of last L completed-word hashes mod3, L in{1,2}; empty history0.',
   U2='Three base charts I,S,T with independent uniform83-cycles S,T. At word count w use T^(floor(w/p) modq) composed with S^(w modp), periods(3,5) or(5,7).',
   U4='Three independent charts, each identity followed by three independent prefix reversals of uniform length2..83. At character t use chart floor(t/packet_size) mod3, packet size24 or36. No word boundary assumption.'),
  fingerprint=dict(F1='D.detect canonical passage count, frozen step58 detector.',F2='M.stage1stats extra: excludes only five exact historical A-E coordinates in every synthetic packet too.',F3='M.stage1stats maximum number of distinct offsets for any pair.',F4='M.groupoid timed_closures over all elementary composable zero-offset cycles; positional identities.',F5='M.rapid R4 defined noncommuting failures, excluding pairs of two exact A-E maps.',F6='M.groupoid off_time_agreements, failures recorded separately.',F7='Step61 union graph on all83labels; descending component sizes, including isolated vertices.',F8='Existence of defined two-map noncommutation in largest distinct-offset pair; tie lexicographic(i,j); implies common-powers obstruction, lack is unresolved.',F9='Maximum subset without affine fixed2/moved1 certificates among freely reduced map/inverse words through length4 (step62 algorithm). Maximum certificate-free, not affine-feasible. Exact secondary pass only after pilot passes; capped enumeration/maximum is UNKNOWN, never zero or compatible.',F10='Unique repeated-label physical position links within any selected passage, counted once per(body,t,u), bins gap1,2..4,5..8,9..16,17..32,33+; summary of step59 selected repeat-link enumeration.'),
  primary=dict(features=['F1','F2','F3','F4','F5'],reference_rule='For each feature q_j=min(1,2*min((1+#reference<=x)/(nref+1),(1+#reference>=x)/(nref+1))). Joint T=-sum(log(q_j)); inclusive ties.',calibration='Joint p=(1+#calibration T>=T_test)/(ncal+1). Same fixed reference for calibration and test. Contains iff p>=.05. This split-conformal rank-product alternative replaces separate marginal regions; joint calibration handles five-feature multiplicity.',grid_correction='Also report Bonferroni51 p=min(1,51*p). Survival uses unadjusted per-cell95% predictive regions: simultaneous rejection of composite union is max(cell p), an intersection-union test, so it needs no51-way correction. Individual significant cell claims would require the reported51-way correction.',full_reference=256,full_calibration=768,plants_per_cell=1024,min_joint_p=1/769,min_primary_multiplicity_corrected_p=1/769,min_grid_bonferroni_p=51/769,nearest='Smallest sum of absolute log1p deviations of F1-F5 from per-cell medians, standardized by max(1,IQR(log1p(feature))); fixed before Eye lookup.'),
  pilot=dict(cells=pilot,plants_per_cell=96,reference=[0,32],calibration=[32,64],heldout=[64,96],reason='32 fresh held-out plants per cell; additional32reference+32calibration avoid optimistic leave-one-out fitting.',coverage_gate='At least95% pooled held-out plants retain their true cell; also report every cell separately.',separation_gate='At least one ordered pair differing mechanism or dose excludes>=80% of32held-out plants from generating cell. Report entire matrix, per-feature exclusion and own coverage.',stop='If either gate fails STOP: no full catalogue, fresh null, validation or Eye fingerprint/lookup; record unavailable outputs and bits as null, not zero. Do not tune or replace failed cells.'),
  full=dict(plants_per_cell=1024,workers=2,reference_row='Reuse certified step60 block-null cohort only if retained generated packets/features are present; re-score frozen endpoints. If missing, record unavailable, do not silently draw uncertified replacements. Any new cohort must re-certify ESS>=400,Rhat<=1.02; missing reference blocks confirmatory claims.',summary='Per-feature medians,2.5/97.5%quantiles for numeric scalars and each padded F7/F10 coordinate. F8 Bernoulli rate; F9 unknown count. Fractions reaching F1>=18,F3>=4,F4>=30. Hard7200s stage cap; incomplete stays unavailable.'),
  validation=dict(heldout_per_cell=32,trial_start=200000,gate='>=95% pooled own-cell containment, per-cell rates and false exclusions reported. Failure makes Stage4 descriptive only; no retuning.'),
  eye=dict(single_lookup=True,stage4_only=True,input='Already-computed fingerprints/maps in exact committed step59/61/62 receipts; no raw Eye file read/hash/redetection. For F10 only, existing saved packet if necessary and present; otherwise F10 unavailable. No key/plaintext fit. Pilot failure prevents even this lookup.',prior_exposure='18/13/4/69/119 and historical algebra conclusions already supplied in task; not a new holdout.',bits='log2(51/surviving cells); weighted log2(sum all mechanical_weight / sum surviving mechanical_weight). Weights count declared scalar mechanical table entries, NOT equiprobable keyspace or recovered key bits. For0survivors report out-of-grid and undefined bits, not infinity.'),
  seeds='source=SEED+300000000+trial*107; key=SEED+400000000+mechanical_index*900001+trial*109, shared across dose. pilot trial0..95,main100000..101023,validation200000..200031. Every key includes fresh random common label permutation or shuffled initial deck.',
  scope='Synthetic only until gated Stage4. One executor, no subagents; at most2Node workers plus asynchronous blocked controller, V8pool1 with single-threaded V8 execution/concurrent GC off, UVpool1, BLAS1. All task files/temp/caches/bulk in isolated checkout and task generated. Never private fixture/historical answers/scratch broad searches/game/login/contact/external posts/other processes/settings/power logs. AGENTS unchanged. Active98%+equivalence recovery gate unchanged, zero credit.')
 assert protocol['primary']['min_primary_multiplicity_corrected_p']<.005
 put(OUT/'PROTOCOL.json',protocol)
 code=['scripts/fingerprint_catalogue_20261029.cjs','scripts/fingerprint_catalogue_20261029.py','scripts/isomorph_selection_matched_20261028.cjs','scripts/idea_marathon_5_20261028.cjs','scripts/selection_matched_families_plants_20261028.cjs','scripts/family_discrimination_20261027.cjs','scripts/near_class_hybrid_20261025.cjs','scripts/related_text_models_20261025.cjs','scripts/passage_map_group_structure_20261029.cpp','scripts/affine_certificates_20261029.cpp']
 put(OUT/'FREEZE.json',dict(protocol=pin(OUT/'PROTOCOL.json'),code=[pin(ROOT/p) for p in code],historical_preservation=[pin(ROOT/'AGENTS.md')],utc=dt.datetime.now(dt.timezone.utc).isoformat(),clock=clock('stage0 freeze checkpoint; no catalogue plants generated')))
 print(json.dumps(dict(protocol=pin(OUT/'PROTOCOL.json'),capacity=capacity)),flush=True)
def read_result(cmd):return json.loads(subprocess.check_output(cmd,cwd=ROOT,text=True))

class Region:
 """Same reference for calibration and test; inclusive exact finite ranks."""
 def __init__(self,ref,cal):
  self.ref=ref;self.cal=cal;self.scores=[self.score(x) for x in cal]
 def q(self,x):
  n=len(self.ref)+1
  return [min(1,2*min((1+sum(r[k]<=x[k] for r in self.ref))/n,(1+sum(r[k]>=x[k] for r in self.ref))/n)) for k in range(5)]
 def score(self,x):return -sum(math.log(q) for q in self.q(x))
 def p(self,x):
  v=self.score(x);return (1+sum(t>=v-1e-12 for t in self.scores))/(len(self.cal)+1)
 def feature_ps(self,x):
  q=self.q(x);cq=[self.q(r) for r in self.cal]
  return [(1+sum(z[k]<=q[k]+1e-12 for z in cq))/(len(cq)+1) for k in range(5)]

def quant(a):
 a=sorted(a);n=len(a)
 return dict(n=n,min=a[0],q025=a[math.floor(.025*(n-1))],median=a[math.floor(.5*(n-1))],q975=a[math.ceil(.975*(n-1))],max=a[-1],mean=sum(a)/n)

async def workers(cells,split,n,seconds):
 # Async orchestration creates no Python executor threads. Only our children can
 # be terminated by this stage deadline; no other process inspection or action.
 start=time.monotonic();sem=asyncio.Semaphore(2)
 async def one(cell):
  async with sem:
   remaining=seconds-(time.monotonic()-start)
   if remaining<=0:return dict(cell=cell,status='NOT_RUN_STAGE_CAP')
   clock(f'{split} before cell {cell}')
   log=(GEN/f'{split}_{cell}.log').open('x')
   proc=await asyncio.create_subprocess_exec('nice','-n','10','node','--single-threaded','--v8-pool-size=1','--no-concurrent-marking','--no-concurrent-sweeping','scripts/fingerprint_catalogue_20261029.cjs',cell,split,str(n),cwd=ROOT,stdout=log,stderr=log,env=os.environ.copy())
   try:
    code=await asyncio.wait_for(proc.wait(),timeout=remaining)
    row=dict(cell=cell,status='COMPLETE' if code==0 else 'ERROR',exit_code=code)
   except asyncio.TimeoutError:
    proc.terminate();await proc.wait();row=dict(cell=cell,status='CAPPED')
   finally:log.close()
   row['clock']=clock(f'{split} cell {cell} checkpoint');return row
 return await asyncio.gather(*(one(c) for c in cells))

def pilot():
 c=clock('stage1 before power pilot');assert c['elapsed_awake_s']<1200
 P=read(OUT/'PROTOCOL.json');spec=P['pilot'];cells=spec['cells']
 completions=asyncio.run(workers(cells,'pilot',96,2400));put(OUT/'PILOT_COMPLETION.json',completions)
 if any(r['status']!='COMPLETE' for r in completions):
  put(OUT/'PILOT.json',dict(passed=False,status='INCOMPLETE',coverage=None,separation=None,reason='Runtime/input/implementation prerequisite failed; no replacement/tuning; see logs.',clock=clock('stage1 incomplete pilot; STOP')));return
 rows={c:[json.loads(s) for s in (GEN/f'pilot_{c}.jsonl').read_text().splitlines()] for c in cells}
 vals={c:[[r['v'][k] for k in P['primary']['features']] for r in a] for c,a in rows.items()}
 models={c:Region(v[:32],v[32:64]) for c,v in vals.items()}
 checks=[];matrix=[];success=0;own=[];perfeature=[]
 for true in cells:
  for target in cells:
   ps=[models[target].p(x) for x in vals[true][64:]]
   exclusions=sum(p<.05 for p in ps)
   f_ps=[models[target].feature_ps(x) for x in vals[true][64:]]
   rate=exclusions/32
   matrix.append(dict(generating_cell=true,region=target,excluded=exclusions,N=32,rate=rate,per_feature_excluded={k:sum(z[i]<.05 for z in f_ps) for i,k in enumerate(P['primary']['features'])}))
   if true==target:
    success+=32-exclusions;own.append(dict(cell=true,covered=32-exclusions,N=32,coverage=1-rate))
  for j,x in enumerate(vals[true][64:]):
   checks.append(dict(true_cell=true,trial=64+j,p={target:models[target].p(x) for target in cells}))
  for i,k in enumerate(P['primary']['features']):
   v=[x[i] for x in vals[true]];perfeature.append(dict(cell=true,feature=k,summary=quant(v),zero_fraction=sum(x==0 for x in v)/len(v),distinct=len(set(v))))
 best=max((r for r in matrix if r['generating_cell']!=r['region']),key=lambda r:(r['rate'],r['generating_cell'],r['region']))
 coverage=success/(32*len(cells));passed=coverage>=.95 and best['rate']>=.8
 put(OUT/'PILOT_CASES.json',checks)
 put(OUT/'PILOT.json',dict(passed=passed,status='COMPLETE',heldout_N=32*len(cells),covered=success,coverage=coverage,coverage_gate=coverage>=.95,separation_gate=best['rate']>=.8,best_separation=best,own_cells=own,separation_matrix=matrix,per_feature_power=perfeature,interpretation='Finite prospective power gate, not model exclusion. No tuning after results. Coverage is pooled with every cell separately disclosed.',next_stages='AUTHORIZED' if passed else 'STOPPED_BY_FROZEN_POWER_GATE',clock=clock('stage1 power pilot checkpoint')))
 print(json.dumps(dict(passed=passed,coverage=coverage,covered=success,N=32*len(cells),best_separation=best)),flush=True)

if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='clock':print(json.dumps(clock(' '.join(sys.argv[2:]))))

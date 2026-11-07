"""One authenticated Eye import, after pushed freeze; frozen route only."""
from sd1151_consumer import *
from sd1151_nulls import strict_null
from sd1151_reference import reference
from sd1151_power import SOLVER_CAP
import sd1151_readability as lm
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PACKET_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'

def random_packet(seed,conditioned):
 rng=random.Random(seed)
 if not conditioned:return [[rng.randrange(83) for _ in range(n)] for n in L]
 cc,neq=union_geometry(copies=[]);neighbors=collections.defaultdict(set)
 for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
 for row in cc:
  for a,b in zip(row,row[1:]):
   assert a!=b;neighbors[a].add(b);neighbors[b].add(a)
 values={}
 for row in cc:
  for r in row:
   if r not in values:
    banned={values[q] for q in neighbors[r] if q in values};values[r]=rng.choice([v for v in range(83) if v not in banned])
 return [[values[r] for r in row] for row in cc]

def compact(o):
 return {k:v for k,v in o.items() if k not in ('key','plaintext','domains','selection','search')}

def freeze():
 clock('stage5_before');names=read(R/'ADMISSION1151.json')['selected'];gates=read(R/'OWNER_GATE1151.json')['rows'];passed=[r['id'] for r in gates if r['status']=='GATE_PASS'];lm.prepare()
 doc=dict(status='FROZEN_BEFORE_SINGLE_IMPORT',models=names,gated=passed,framing=dict(names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],drop_c0=True,lengths=L,packet_sha256=PACKET_SHA),grammar=GRAMMAR,physical_legality='Full horizon1027, any A27source under the unchanged encoder/key space. Plant-copy/source-window geometry is not imposed by the legality solver. A complete UNSAT is narrow physical-model exclusion; a WALL is UNKNOWN. Gated design uses the identical15sparent consumer as its owner gate.',solver_caps=dict(parent=SOLVER_CAP,random_per_packet=1,random_polynomial_packet=3,random_generic_watchdog=4,stage5_total=1500),nulls='Unchanged1084strict block-null law, seeds1151300000..3. Exact histograms, opening tree/mask, original detected spans/borders and no doubles are fixed. Correlated controls, not independent significance tests.',random=dict(iid=64,opening_conditioned=64,seeds='1151200000+1000*scopeindex+case',conditioned='Sequential uniform allowed-label coloring of opening/mask union classes and adjacency inequalities. Preserves36forks,49mask and no doubles; not uniform conditional sampling; no copy spans or histogram conditioning.'),first_death='Deterministic exact monotone prefix certificate within the same parent/random call budget; unresolved auxiliary death intervals stay censored. No budget cap is a rejection.',success_rule='Gated recovery alone can earn an Eye decode claim; ungated SAT is a lead. Every returned key literally re-encrypts all messages. Score every complete output with the unchanged report-onlyA27v3rule. If credible readable Eye text appears, record localALERT and exact artifacts immediately; no external post/contact.',prior_all_nine_knowledge='The already published opener-stripped framing, all83labels, no doubles, fork tree, E1/W1mask and synthetic copied-span/source conditioning were used. No reserved independent holdout is claimed. The unexamined prediction is full physical legality/readability for these frozen named models; no numeric Eye packet was imported in stages0-4.',code=[pin(p) for p in (ROOT/'scripts').glob('sd1151_*') if p.suffix in ('.py','.cpp')],source_solver_null_freeze=pin(R/'POWER_FREEZE1151.json'),Eye_imports=0)
 write(R/'FREEZE1151.json',doc);checkpoint('stage5 freeze routes full horizon caps nulls and success rule before Eye import')
 actual=subprocess.check_output(['git','show','origin/main:results/srcdec_1151_20261106/FREEZE1151.json']);assert actual==(R/'FREEZE1151.json').read_bytes()
 return doc

_CALL=0
def run_call(name,ct,seconds):
 global _CALL
 fast=name in ('T_LINEAR','T_POLY','CA_LINEAR') or name[:2] in ('C_','E_') or (name.startswith('CK_') and name not in ('CK_PT_LAST','CK_PT_TAIL4','CK_PT_SUM'))
 if fast:out=consumer(name,ct,seconds)
 else:
  _CALL+=1;inp=G/f'eye/worker/input{_CALL}.json';dst=G/f'eye/worker/output{_CALL}.json';write(inp,dict(name=name,ciphertext=ct));tick=time.monotonic()
  try:
   proc=subprocess.run([PY,str(ROOT/'scripts/sd1151_power.py'),'consume',str(inp),str(dst),str(seconds)],cwd=ROOT,timeout=seconds+3,capture_output=True,text=True)
   out=read(dst) if proc.returncode==0 else dict(status='WALL',complete=False,error=proc.stderr[-1000:])
  except subprocess.TimeoutExpired:out=dict(status='WALL',complete=False,where='OWN_CHILD_WATCHDOG',seconds=time.monotonic()-tick)
 if out['status']=='SAT':
  assert reference(name,out['key'],out['plaintext'])==ct
  assert encode(name,out['key'],out['plaintext'])==ct
  pt=out['plaintext']
  if name.startswith('N_'):pt=[[ABC.index(c) for a in row for c in M97['lexicon'](name)[a]] for row in pt]
  out['A27_v3']=lm.score(pt)
 return out

def death_summary(rows,kind):
 values=sorted(r['first_death']['death'] for r in rows if r['kind']==kind and r.get('first_death',{}).get('status')=='EXACT_DEATH')
 return dict(settled=len(values),censored=64-len(values),minimum=min(values) if values else None,maximum=max(values) if values else None,band95=[values[round((len(values)-1)*p)] for p in (.025,.975)] if values else None)

def main():
 doc=freeze();started=time.monotonic();os.environ['SD1151_EYE_STAGE']='1';rows=[];scope=read(R/'SOURCESAT_SPEC1151.json')['scope_order'];all_pins=[]
 # Calibrate the frozen full horizon before importing the Eye packet.
 calibration=[]
 for name in doc['models']:
  clock('stage5_random_before',id=name);rr=[]
  for kind in ('iid','opening_conditioned'):
   for case in range(64):
    assert time.monotonic()-started<1500,'STAGE5_25_MINUTE_CAP'
    seed=1151200000+1000*scope.index(name)+case;ct=random_packet(seed,kind!='iid');o=run_call(name,ct,3 if name=='T_POLY' else 1);p=G/f'eye/random/{name}_{kind}_{case}.json';write(p,dict(seed=seed,ciphertext=ct,output=o));all_pins.append(pin(p));rr.append(dict(kind=kind,case=case,seed=seed,input_sha256=hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest(),**compact(o)))
  counts={kind:{s:sum(r['kind']==kind and r['status']==s for r in rr) for s in ('SAT','UNSAT','WALL')} for kind in ('iid','opening_conditioned')}
  for kind in counts:counts[kind]['SAT_truth_bounds']=[counts[kind]['SAT']/64,(counts[kind]['SAT']+counts[kind]['WALL'])/64]
  calibration.append(dict(id=name,rates=counts,deaths={kind:death_summary(rr,kind) for kind in counts},rows=rr));write(R/'RANDOM_BANDS1151.json',dict(rows=calibration,Eye_imports=0))
 assert not (R/'EYE_IMPORT_STARTED1151.json').exists(),'NO_SECOND_IMPORT'
 clock('stage5_single_import_before');write(R/'EYE_IMPORT_STARTED1151.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),reads=1,source='data/derived/messages.json',freeze_pushed=True))
 rawpath=ROOT/'data/derived/messages.json'
 raw=rawpath.read_bytes() if rawpath.exists() else subprocess.check_output(['git','show',PIN+':data/derived/messages.json'])
 assert hashlib.sha256(raw).hexdigest()==RAW_SHA
 source=json.loads(raw)['messages'];names=doc['framing']['names'];ct=[source[name]['values'][1:] for name in names];assert list(map(len,ct))==L;assert all(type(g) is int and 0<=g<83 for row in ct for g in row);assert len(set(sum(ct,[])))==83;packet=(json.dumps(dict(ciphertext=ct),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(packet).hexdigest()==PACKET_SHA
 p=G/'eye/EYE_INPUT.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(packet);all_pins.append(pin(p));write(R/'EYE_INPUT_SEAL1151.json',dict(raw_sha256=RAW_SHA,packet=pin(p),reads=1,lengths=L))
 nulls=[]
 for case in range(4):
  child,cert=strict_null(ct,1151300000+case);replay,replay_cert=strict_null(ct,1151300000+case);assert replay==child and replay_cert==cert;p=G/f'eye/null{case}.json';write(p,dict(ciphertext=child,certificate=cert));all_pins.append(pin(p));nulls.append(child)
 for name in doc['models']:
  clock('stage5_parent_before',id=name);null_results=[]
  for case,child in enumerate(nulls):
   o=run_call(name,child,SOLVER_CAP);p=G/f'eye/outputs/{name}_null{case}.json';write(p,o);all_pins.append(pin(p));null_results.append(compact(o))
  assert time.monotonic()-started<1500,'STAGE5_25_MINUTE_CAP'
  o=run_call(name,ct,SOLVER_CAP);p=G/f'eye/outputs/{name}_parent.json';write(p,o);all_pins.append(pin(p));r=dict(id=name,route='GATED_FULL_DECODE' if name in doc['gated'] else 'EXACT_FULL_HORIZON_LEGALITY',horizon=1027,parent=compact(o),nulls=null_results,random_rates=next(x['rates'] for x in calibration if x['id']==name),random_first_death_bands=next(x['deaths'] for x in calibration if x['id']==name));rows.append(r)
  if o['status']=='SAT':print('EYE_SAT_TEXT',name,json.dumps([''.join(ABC[a] for a in row) for row in o['plaintext']]),flush=True)
  if o['status']=='SAT' and o['A27_v3']['accepted_v3']:
   write(R/'ALERT1151.json',dict(id=name,status='READABLE_SCORER_LEAD_REQUIRES_REVIEW',output=pin(p),physical_reencryption=True,external_post=False));print('ALERT: Complete Eye output passes the frozenA27v3screen.',flush=True)
  write(R/'EYE_VERDICTS1151.json',dict(rows=rows,Eye_imports=1,readable_scorer_leads=sum(r['parent'].get('A27_v3',{}).get('accepted_v3',False) for r in rows)))
 # Include any generic consumer witness emitted in the owned Eye directory.
 recorded={z['path'] for z in all_pins}
 for p in (G/'eye').rglob('*'):
  if p.is_file() and str(p.relative_to(ROOT)) not in recorded:all_pins.append(pin(p))
 write(R/'EYE_NULL_SEED_REPLAY1151.json',dict(status='PASS',seeds=list(range(1151300000,1151300004)),replays=4,inside_stage5=True))
 write(R/'EYE_STAGE5_ARTIFACTS1151.json',dict(files=all_pins,hashes_taken_inside_stage5=True,reuse_for_closeout_without_reopening=True));write(R/'STAGE5_TIMING1151.json',dict(seconds=time.monotonic()-started,cap=1500));clock('stage5_complete',routes=len(rows),Eye_imports=1);checkpoint('stage5 single Eye import exact frozen routes and random bands')
if __name__=='__main__':main()

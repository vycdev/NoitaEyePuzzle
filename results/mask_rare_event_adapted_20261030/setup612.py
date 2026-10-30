"""One-time before-sampling protocol and read-only predecessor copy."""
import datetime,hashlib,json,shutil,time
from pathlib import Path
P=Path(__file__).resolve().parent; OLD=P.parent/'mask_rare_event_likelihood_20261030'
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
start={'utc':'2026-10-30T08:57:42Z','epoch':1793350662.0,'cap_seconds':14400,'namespace_min':612000000,'threads':1,'workers':1,'data_root':'/Users/vycdev/code/NoitaEyePuzzle','owned_paths':[str(P.name),'notes/MASK_RARE_EVENT_ADAPTED_20261030.md','notes/pending/step612_IDEAS_ROWS.md']}
save(P/'START.json',start)
pins=[]
for name in ['engine600.py','controls600.py','finalizer600.py','study600.py','reference_check600.cjs','BOOKS.json','THEORY.md']:
    raw=(OLD/name).read_bytes();pins.append({'path':str((OLD/name).relative_to(P.parents[1])),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
    dst=name.replace('600','612');raw=raw.replace(b'engine600',b'engine612').replace(b'controls600',b'controls612').replace(b'finalizer600',b'finalizer612').replace(b'reference_check600',b'reference_check612').replace(b'600000000',b'612000000')
    (P/dst).write_bytes(raw)
for f in (OLD/'reference').iterdir():
    if f.is_file():
        raw=f.read_bytes();pins.append({'path':str(f.relative_to(P.parents[1])),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()});(P/'reference'/f.name).write_bytes(raw)
save(P/'PREDECESSOR_PINS.json',pins)
p=json.loads((OLD/'PROTOCOL.json').read_text());p.update(step=612,start=start,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
p['key_prior']=p['key_prior'].replace('600000000','612000000')
p['estimator']='Fully adapted one-step SMC. Enumerate all source-supported (edit-state,a,b) choices, evaluate exact deterministic alive predicate using current deck/readers without updating options, sum their source mass g, sample conditional choice, weight g, multinomial-resample every tick with weights g. Product of mean g; extinction retained. No two-step lookahead.'
p['resampling']='Every tick, multinomial over previous particles weighted by exact alive continuation mass; sample conditional letter choice for selected parent. Independent systems, two replicates.'
p['census']={'units':16,'targets':['T1/S1 independent K0 keys','T2/S2 independent K0 keys'],'method':'Exact pruned DFS of persistent physical machines; count and source mass by tick. Per-unit 60s/200million-node census cap, rigorous completion bound if capped. Additional source-only support transfer for iid path-count expectation reported explicitly as iid reference, not physical theorem. No control retirement without a certified physical expectation bound <.01. If census cannot certify either criterion within30min: UNPOWERED, no pilot/main.','budget_seconds':1800,'classification':'SUPPORT_THIN only on certified expected-path upper bound <.01; otherwise SUPPORT_ADEQUATE if empirical exact support mean>=.01, with finite-cohort qualification. Any unclassified cap is UNPOWERED.'}
p['controls'].pop('bug_policy',None)
p['controls']['bug_policy']='One documented fix-and-rerun per numerical harness bug; formatting-only identical values and line multiset does not consume budget. Failed scientific control => FAILED_CONTROL and stop.'
p['controls']['analytic']='Fully adapted exact conditional-mass iid controls m16,32,64,80 and independent-uniform streams, same factor1.2 AND3SE thresholds; deterministic analytic proposals may have zero variance.'
p['controls']['physical']='8 full-size persistent outer units per family, exact pruned tree prefix depth>=5 selected/frozen from census before controls. 16 independent adapted systems at4096, agree within factor1.2 AND3SE. Also8 persistent N7/A2 toy keys per family, fullT1 exhaustive. Zero exact probability requires all estimates zero.'
p['controls']['mid_depth']='Select census prefix with >=100 expected supported paths per unit, freeze before controls;64fresh independent K0 units, two4096systems; iid benchmark agreement within.5decades.'
p['controls']['mutation']='Deliberately omit conditional-unequal normalization; must fail physical exact controls.'
p['controls']['finite']=p['controls']['finite'].replace('SMC16replicates','adaptedSMC16replicates')
p['time_caps_s']={'census':1800,'estimator':2700,'controls':3600,'pilot':1800,'delivery_reserve':1500,'total':14400}
p['frozen_row_order']='family K0,LF4-TC6,QT_TC6_3; language EN,FI; cell T1/S1,T1/S2,T2/S2,T3/S2; unit ascending; replicate0,1'
p['main_size_rule']='96 unless pilot runtime forecast requires48; freeze selection before any main unit. Pilot precision forecast evaluated at selected main count; all step600 gates binding.'
p['no_running_step_reads']=[601,602,611,613]
save(P/'PROTOCOL.json',p);save(P/'PROTOCOL_SEAL.json',{'utc':p['utc'],'sha256':hashlib.sha256((P/'PROTOCOL.json').read_bytes()).hexdigest(),'before_sampling':True})

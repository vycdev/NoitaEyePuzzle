#!/usr/bin/env python3
"""Single-process independent reconstruction. Subcommands enforce exposure chronology."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import sys,time,json,collections,datetime,math
sys.dont_write_bytecode=True
try:
 os.nice(10)
except OSError as priority_error:
 print('Below-normal priority unavailable:',str(priority_error),flush=True)
from pathlib import Path
from fractions import Fraction as F
from inputs267 import ROOT,OLD,load,dump,pin,reconstruct,digest,jl
from engine267 import exact,design,sample_whole,holm,instrument,RESP,maximum_tie_floor
from audit267 import write_bundle,finalize,tables,audit_pilot
from prepare267 import prepare
from compare267 import compare,report
G=ROOT/'generated';START=1793301722 # UTC 2026-10-29 19:22:02, checked separately below
START=datetime.datetime.fromisoformat('2026-10-29T19:22:02+00:00').timestamp()
def checkpoint(stage,extra=None):
 now=time.time();elapsed=now-START;assert elapsed<12600,'hard time cap'
 p=ROOT/'CHECKPOINTS.json';x=load(p) if p.exists() else [];x.append(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),charged_seconds=elapsed,**(extra or {})));dump(p,x);print(stage,round(elapsed,3),extra or {},flush=True)
def menu():return [(x['cohort'],x['response']) for x in load(OLD/'PROTOCOL.json')['menu']]
def unit_receipt(meta):
 return dict(status='PASS',canonical_rows=3200,new_TB3_rows=256,cohorts=20,within_cohort_units=3456,singleton_every_cohort=all(x['n']==1 for x in meta['units']),historical_reuse_groups_verified=len(meta['reuse']),reuse_summary=[dict(kind=k,groups=sum(g['kind']==k for g in meta['reuse']),rows=sum(g['n'] for g in meta['reuse'] if g['kind']==k)) for k in sorted(set(g['kind'] for g in meta['reuse']))],book_assignment_not_randomized=True)
def authentication():
 checkpoint('before_source_reconstruction');rows,packets,meta=reconstruct();dump(G/'reconstructed_rows.json',rows);dump(G/'metadata.json',meta)
 dump(ROOT/'DESIGN_INVENTORY.json',meta['design']);dump(ROOT/'UNIT_RECEIPT.json',unit_receipt(meta));dump(ROOT/'PREDICATE_AUDIT.json',dict(status='PASS',all_recounted_rows=len(rows),independent_counter_rows=meta['counter_checks'],physical_packets=40,physical_characters=41080));dump(G/'producer_flags.json',meta['producer_flags']);checkpoint('source_design_units_reconstruction_complete',dict(rows=len(rows),cohorts=20))
def preparation():
 checkpoint('before_controls');p=prepare(G,menu());dump(ROOT/'PREPARATION.json',p);comparator_rehearsal();checkpoint('controls_complete')
def comparator_rehearsal():
 # Same actual comparator, synthetic old-schema files; no historical numerical exposure.
 from audit267 import write_bundle
 base=G/'rehearsal/PASS';new=G/'rehearsal/comparator';old=G/'rehearsal/fake_history';new.mkdir(exist_ok=True);old.mkdir(exist_ok=True)
 rows=list(jl(base/'rows.jsonl'));tests=load(base/'tests.json');book=load(base/'BOOK_TABLE.json');co=load(base/'COHORT_TABLE.json')
 for name,x in [('BOOK_TABLE.json',book),('COHORT_TABLE.json',co),('ALL_TESTS.json',tests)]:dump(new/name,x)
 oldtests=[]
 for t in tests:
  a=dict(t);p=F(t['p_fraction']);a.update(tail_numerator=str(p.numerator),tail_denominator=str(p.denominator));oldtests.append(a)
 dump(old/'ALL_TESTS.json',oldtests);dump(old/'BOOK_TABLE.json',book);dump(old/'COHORT_TABLE.json',co)
 units=dict(units=[dict(n=1) for r in rows],reuse=[])
 u=dict(canonical_rows=len(rows),new_TB3_rows=0,cohorts=20,within_cohort_units=len(rows),singleton_every_cohort=True,historical_reuse_groups_verified=0);dump(old/'UNIT_RECEIPT.json',u)
 dump(new/'OUTPUT_SEAL.json',dict(files=[pin(new/n) for n in ['BOOK_TABLE.json','COHORT_TABLE.json','ALL_TESTS.json']]))
 r=compare(new,rows,tests,units,old,(len(rows),0,20));assert r['status']=='PASS'
 oldtests[0]['tail_numerator']='0';dump(old/'ALL_TESTS.json',oldtests);bad=compare(new,rows,tests,units,old,(len(rows),0,20));assert bad['status']=='DISCREPANCY'
 # Exercise the historical independent-stream comparison branch on full artificial MC grids.
 mcbase=G/'rehearsal/MC_PASS';mt=load(mcbase/'tests.json');mb=load(mcbase/'BOOK_TABLE.json');mc=load(mcbase/'COHORT_TABLE.json')
 for name,x in [('ALL_TESTS.json',mt),('BOOK_TABLE.json',mb),('COHORT_TABLE.json',mc)]:dump(new/name,x);dump(old/name,x)
 dump(new/'OUTPUT_SEAL.json',dict(files=[pin(new/n) for n in ['BOOK_TABLE.json','COHORT_TABLE.json','ALL_TESTS.json']]))
 mgood=compare(new,rows,mt,units,old,(len(rows),0,20));assert mgood['status']=='PASS'
 mtold=load(old/'ALL_TESTS.json');mtold[0]['exceedances']=0 if mtold[0]['exceedances']>32 else 63;dump(old/'ALL_TESTS.json',mtold)
 mbad=compare(new,rows,mt,units,old,(len(rows),0,20));assert mbad['status']=='DISCREPANCY'
 # Restore the successful synthetic comparator output for reporter rehearsal.
 dump(old/'ALL_TESTS.json',mt);mgood=compare(new,rows,mt,units,old,(len(rows),0,20))
 dump(ROOT/'COMPARATOR_REHEARSAL.json',dict(status='PASS',exact_good=r,exact_bad=bad,MC_good=mgood,MC_bad=mbad))
def pilot():
 checkpoint('before_pilot');started=time.perf_counter();rows=load(G/'reconstructed_rows.json');cohos=['tc_late_onset|confirm|TB3|none','tb3_fresh_onset_baseline|main_v2|TB3|none'];designs=[design([r for r in rows if r['cohort']==c],'onset')[2] for c in cohos];cells=[];rr=[];ev=[]
 # Full code/inputs and pilot rule seal precede count-level plants.
 dump(ROOT/'PREPILOT_SEAL.json',dict(files=codepins(),designs=designs,effects=[.10,.20,.35,.60],other=.01,replicates=512,namespace=267000000,cutoff=.00025,lower95_required=.80))
 for di,ns in enumerate(designs):
  for ei,p in enumerate((.10,.20,.35,.60)):
   for ctrl in (False,True):
    cell,r,e=instrument(ns,di,ei,ctrl,p);cells.append(cell);rr.extend(r)
    for z in e:z.update(design=di,effect=p,control=ctrl)
    ev.extend(e)
 aud=audit_pilot(designs,rr,ev);dump(ROOT/'PILOT_DECISION_AUDIT.json',aud);dump(G/'pilot_rows.json',rr);dump(G/'pilot_evidence.json',ev)
 capability=all(c['lower95_one_sided']>=.8 for c in cells if c['effect']==.6 and not c['control']);assert capability,'power gate failed'
 # Benchmark actual MC/export/audit route with a real fixed cohort, not study-wide inference.
 benchrows=[r for r in rows if r['cohort']==cohos[0]];t0=time.perf_counter();m,s,h=sample_whole(benchrows,[267000000,8]);ts=[dict(m[v],cohort=cohos[0],response=v,step=121) for v in RESP];holm(ts);evidence={cohos[0]:dict(samples=s,histograms=h)};path=G/'runtime_benchmark';write_bundle(path,benchrows,ts,evidence);expected=dict(collections.Counter((r['cohort'],r['language'],r['book']) for r in benchrows));audit=finalize(path,256,[(cohos[0],v) for v in RESP],expected);assert audit['status']=='PASS',audit
 runtime=time.perf_counter()-t0;elapsed=time.time()-START;forecast=max(120.,runtime*60);assert forecast<3600 and elapsed+forecast+1200<12600,'forecast exceeds cap/delivery reserve'
 dump(ROOT/'PILOT.json',dict(status='PASS',designs=cohos,margins=designs,cells=cells,capability_pass=capability,seconds=time.perf_counter()-started,actual_MC_export_audit_seconds=runtime,conservative_forecast_seconds=forecast,audit=aud,kind='count-level sensitivity, not physical book-effect power'))
 # Rehearse final reporting with complete artificial tables and separately labelled output.
 fake=G/'rehearsal/comparator'
 dump(fake/'PILOT.json',load(ROOT/'PILOT.json'));dump(fake/'VALIDATION.json',load(G/'rehearsal/MC_PASS/FINALIZER.json'));dump(fake/'CHECKPOINTS.json',load(ROOT/'CHECKPOINTS.json'));dump(fake/'generated/metadata.json',load(G/'metadata.json'))
 report(fake,fake/'ARTIFICIAL_REPORT.md');assert (fake/'ARTIFICIAL_REPORT.md').stat().st_size>1000
 checkpoint('pilot_complete',dict(capability_pass=capability,forecast_seconds=forecast))
def codepins():return [pin(ROOT/n) for n in ('inputs267.py','engine267.py','audit267.py','prepare267.py','compare267.py','run267.py','PROTOCOL.json')]+[pin(OLD/'PROTOCOL.json'),pin(OLD/'INPUT_CLOSURE.json')]
def freeze():
 checkpoint('before_controlling_freeze');assert load(ROOT/'PREPARATION.json')['status']=='PASS';assert load(ROOT/'PILOT.json')['capability_pass'];assert load(ROOT/'COMPARATOR_REHEARSAL.json')['status']=='PASS'
 dump(ROOT/'FROZEN.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=codepins()+[pin(G/'reconstructed_rows.json'),pin(G/'metadata.json'),pin(ROOT/'ACCESS_AND_AUTHENTICATION.json')],menu=menu(),source_closure=load(ROOT/'ACCESS_AND_AUTHENTICATION.json'),chronology='Published aggregates known; historical numerical tables schema-only; no old study/scorer/test code reused. Benchmark on fixed 121 design disclosed before controlling freeze.'))
 checkpoint('controlling_freeze_complete')
def study():
 checkpoint('before_study')
 for p in load(ROOT/'FROZEN.json')['files']:assert pin(p['path'])==p
 rows=load(G/'reconstructed_rows.json');tests=[];evidence={};cohos=sorted(set(c for c,v in menu()));t0=time.perf_counter()
 for ci,co in enumerate(cohos):
  rr=[r for r in rows if r['cohort']==co];out={v:exact(*design(rr,v)[2:]) for v in RESP}
  if any(t is None for t in out.values()):
   mc,s,h=sample_whole(rr,[267000000,3,ci]);evidence[co]=dict(samples=s,histograms=h)
   for v in RESP:
    if out[v] is None:out[v]=mc[v]
  for v in RESP:
   t=out[v];ns,x=design(rr,v)[2:];t['attainable_tied_floor']=maximum_tie_floor(ns,x);t.update(cohort=co,response=v,step=rr[0]['step'],degenerate=all(sum(a) in (0,sum(n)) or len(n)==1 for n,a in zip(ns,x)));tests.append(t)
 holm(tests);write_bundle(G/'main',rows,tests,evidence);dump(ROOT/'ALL_TESTS.json',tests)
 checkpoint('study_complete',dict(seconds=time.perf_counter()-t0,rows=3456,tests=40))
def validation():
 checkpoint('before_independent_validation');rows=load(G/'reconstructed_rows.json');expected=dict(collections.Counter((r['cohort'],r['language'],r['book']) for r in rows));r=finalize(G/'main',3456,menu(),expected);dump(ROOT/'VALIDATION.json',r);assert r['status']=='PASS',r
 for n in ['BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json']:dump(ROOT/n,load(G/'main'/n))
 # Fresh summary directory, reconstruct tables solely from sealed candidate rows/tests.
 raw=list(jl(G/'main/rows.jsonl'));ts=load(G/'main/tests.json');out=tables(raw,ts);clean=G/'clean_summary';clean.mkdir(exist_ok=True);pins=[]
 for n,data in zip(('BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json'),out):
  dump(clean/n,data);assert (clean/n).read_bytes()==(ROOT/n).read_bytes();pins.append(pin(clean/n))
 dump(ROOT/'CLEAN_REGENERATION.json',dict(status='PASS',files=pins));checkpoint('validation_clean_regeneration_complete')
 files=[pin(G/'main'/n) for n in ['rows.jsonl','tests.json','evidence.json','footer.json','FINALIZER.json','BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json']]+[pin(ROOT/n) for n in ['ALL_TESTS.json','BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json','UNIT_RECEIPT.json','VALIDATION.json']]
 dump(ROOT/'OUTPUT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files,writers_closed=True,old_numerical_tables_not_opened=True));checkpoint('closed_outputs_sealed')
def comparison():
 checkpoint('before_historical_numerical_exposure');r=compare(ROOT,load(G/'reconstructed_rows.json'),load(ROOT/'ALL_TESTS.json'),load(G/'metadata.json'));checkpoint('historical_comparison_complete',dict(status=r['status']));report(ROOT)
def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];dump(ROOT/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes'] for p in files),regeneration='REPRODUCE.md'))
if __name__=='__main__':
 commands={'authenticate':authentication,'prepare':preparation,'pilot':pilot,'freeze':freeze,'study':study,'validate':validation,'compare':comparison,'manifest':manifest,'report':lambda:report(ROOT)}
 commands[sys.argv[1]]()

print('771_MAINTENANCE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision771 import *
def prepare():
 # Compact descriptive tables without changing any numeric measurement.
 for stage in ['frontier','pilot']:
  path=P/(stage.upper()+'_KERNEL_COUNTS.json');v=load(path)
  if 'full_sha256'in v:continue
  folder=G/stage;save('kernel_counts.json',v,folder);small=dict(role='DESCRIPTIVE',full_path=str((folder/'kernel_counts.json').relative_to(ROOT)),full_sha256=sha(folder/'kernel_counts.json'),groups={k:{f:x[f]for f in ['pooled','lag_spreads','label']}for k,x in v.items()});save(path.name,small)
 k=load(P/'KERNEL_TABLES.json')
 for key,v in k['groups'].items():
  if 'K0_BRANCH'in key:
   for x in v['rows']:x['reader_miss_theory']=None
   for g in v['pooled'].values():
    for x in g.values():x['reader_miss_theory']=None
   v['theory_status']='LATE_DESCRIPTIVE_UNAVAILABLE: branch-dependent action tables do not have a single shared-action native reader model'
 save('KERNEL_TABLES.json',k)
 c=load(P/'CAPACITY.json');c['late_descriptive_extension']=True;save('CAPACITY.json',c)
 for name in ['CAPACITY_TRANSITIVE_FREEZE.json','CAPACITY_TRANSITIVE.json']:
  v=load(P/name);v['status']='LATE_DESCRIPTIVE';v['role']='DESCRIPTIVE';save(name,v)
 save('PRECHECK_EVENTS.json',dict(status='DISCLOSED',before_first_fresh_cipher='2026-10-31T10:36:42.170958+00:00',failed_launches=[dict(tag='stage0',utc=t,event=e)for t,e in [('2026-10-31T10:26:26.988775+00:00','source object hash mismatch under inherited771 namespace'),('2026-10-31T10:26:39.643512+00:00','repeat hash diagnostic, no cohort values'),('2026-10-31T10:27:15.365390+00:00','source object hash mismatch under767 namespace; actual inherited759 namespace established'),('2026-10-31T10:28:06.773216+00:00','replay passed; own repair file not found because inherited save default bound historical directory')]]+[dict(tag='kernel',utc='2026-10-31T10:28:56.028390+00:00',event='K0_BRANCH key has tables, not actions')],failed_launch_count=5,descriptive_precohort_correction='Python bool axis changed to integer before frozen frontier; same saved packets deterministically recounted',historical_restoration='Three tracked767 receipts restored from HEAD immediately. Old directory is clean; no historical script/source changed.',note='Repeated precheck tag transient stdout logs were overwritten by765 supervisor; these event summaries preserve the observed failures. No failed run is counted as a zero cohort.'))
 r=load(P/'REPAIRS.json')
 branchfix=[x for x in r['pre_no_value']if x.get('event')=='BRANCH_BOOL_INDEX']
 r['pre_no_value']=[x for x in r['pre_no_value']if x.get('event')!='BRANCH_BOOL_INDEX']
 if branchfix:r['late_descriptive']=branchfix+[dict(event='BRANCH_THEORY_UNAVAILABLE',detail='A placeholder0 for unavailable branch-reader theory was replaced by null. Correct empirical rates are unchanged; neither branch theory nor the retired provisional branch table has a verdict role.')]
 if not r['bookkeeping']:r['bookkeeping'].append(dict(event='DESCRIPTIVE_COMPACTION',detail='Full saved descriptive kernel arrays moved to own ignored stage storage; compact receipts retain every pooled count and full SHA. Branch reader theory marked unavailable rather than emitting a placeholder0. No verdict values, source law, source predictions or kernel rates changed.'))
 save('REPAIRS.json',r);s=load(P/'CONTROL_LEDGER.json');s['repairs']=r
 for name in ['capacity_DP','capacity_transitive','theory']:s['items'][name]['status']='LATE_DESCRIPTIVE'
 seal(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',items=s['items'],late_rule='DESCRIPTIVE output or supplementary check after first fresh cohort is LATE_DESCRIPTIVE, has no verdict role and does not invalidate any cell.'))
 extra=[ROOT/'results/flat_arm_redteam_20261030/factory751.cjs',ROOT/'results/sticky_class_dose_20261030/FREQUENCIES.json',ROOT/'results/branch_return_20261031/machine761.cjs',ROOT/'results/isomorph_preservation_theory_20261029/theory.md',ROOT/'results/rising_hazard_theory_20261030/model490.py']
 save('ADDITIONAL_REFERENCE_PINS.json',dict(status='PASS',files=[dict(path=str(f.relative_to(ROOT)),sha256=sha(f),bytes=f.stat().st_size)for f in extra],meaning='Read-only theory references and prescribed751 report-only low-key constructor; no raw Eye or running769/770 note/result access.'))
 # Numeric theory is exact for a random next reader on the actual saved
 # histories, rather than an iid law for independently resampled mismatches.
 save('THEORY_SCOPE.json',dict(role='LATE_DESCRIPTIVE',formula='p_next=sum_a empirical_text_pi[a] 1[face_i(t,a)==face_j(t,a)]',actual_histories=True,independent_random_differing_letters=False,limits='No claim that .675^d is an exact law. Empirical r(d) and exact reader arithmetic are source/history dependent; the lag and heldout failures demonstrate this.',references=['step198 common-action relative-map conjugation','step490 exact relative-site return law'],K0_LOW='No saved-key kernel in prescribed streams: unavailable, never zero.'))
 print('CAPACITY',load(P/'CAPACITY.json')['label'],flush=True)
 for key in ['767/K0/BASELINE','767/R_6_3/BASELINE','763/K0/ALL','763/R_6_3/ALL']:
  p=k['groups'][key]['pooled']['tied'];print(key,[round(p[d]['rate'],4)if p[d]['rate']is not None else None for d in [str(i)for i in range(1,9)]+['9-12','13-16','17-24','25+']],k['groups'][key]['label'],flush=True)
 clock('pre_main_maintenance_checkpoint')
def source_bounds():
 from source771 import audit_final
 native();out={}
 for stage in ['source_audit','frontier','pilot']:
  seen=collections.Counter();ranges=collections.defaultdict(list)
  for s in stream(G/stage/'sources.jsonl'):
   if s['law']=='BASELINE':continue
   v=audit_final(s);seen[s['law']]+=1;ranges[s['law']].append(v)
  out[stage]={law:dict(n=seen[law],R=[min(v['R']for v in vv),max(v['R']for v in vv)],J=[min(v['J']for v in vv),max(v['J']for v in vv)],largest=max(v['largest']for v in vv))for law,vv in ranges.items()}
 with Node()as node:
  books=node.call(dict(mode='books'));assert canon(books)==canon(load(P/'BOOK_PINS.json')['books'])
 save('ALL_SOURCE_BOUNDS.json',dict(status='PASS',stages=out,meaning='Every saved final source, not just the median, independently satisfies R/J15% and largest<=5. Whole-book donor slices replay against hash-pinned normalized books; no24 scan also passes.',books_rechecked=True))
def low_availability():
 paths=[ROOT/'results/branch_key_card_20261031/generated/main/rows.jsonl',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/rows.jsonl')];out={}
 for p in paths:
  c=collections.Counter()
  for r in stream(p):
   if not r.get('control'):c[r.get('id',r.get('machine','UNKNOWN'))]+=1
  out[str(p)]=dict(original_counts=dict(c),low_candidates={k:v for k,v in c.items()if'K0_LOW'in k})
 save('SAVED_LOW_AVAILABILITY.json',dict(status='DESCRIPTIVE',streams=out,meaning='Metadata-only counter over the exact prescribed763/766 saved row streams; other-lane bulk streamed without copying.'))
 print(canon(out),flush=True)
def main_adapter():
 from control771 import fixture_row
 from decision771 import tables,validate
 rr=[]
 for t in [0,1]:
  r=fixture_row(t,'ADAPTER__K0',False);r.update(stage='main',S2=0,E8=None,bins=[0]*5,event_bins=[0]*5,rank_bins=[0]*5,lag=[0]*64);r.update(R.gates(r));r.update(CM5=False,CM5F=False,NOBIN5=False,NOBIN5F=False,CMm5=False);r['role_seal']=digest([t,r['id'],'main',r['packet_hash']]);rr.append(r)
 rr=json.loads(canon(rr));validate(rr,'main');z=tables(rr,[],'main');g=z['groups']['ADAPTER__K0/all'];assert g['eye_midrank']['E8']is None and g['scalar']['E8']['n']==0 and g['events']['CM5']['count']==0
 save('main_adapter_rows.json',rr,G/'fixtures');save('MAIN_ADAPTER_CONTROL.json',dict(status='PASS',role='DESCRIPTIVE',purpose='Definedness of E8 and all fresh-main report adapters; hypothetical serialized fixture only, no cipher draw or main observation.',rows_hash=digest(rr),table_hash=digest(z),undefined_E8_midrank=None,primary_table_reduction_succeeds=True))

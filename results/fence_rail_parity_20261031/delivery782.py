print('782_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *

def exports():
 import finalextras782 as E
 clock('delivery_export_rebuild_before',delivery=True);empty=G/'export_rebuild';empty.mkdir(exist_ok=False);checks=[]
 for stage in ['pilot','main']:
  expected=E.planned_counts(stage);actual=dict(collections.Counter(r['id']for r in rows(G/stage/'rows.jsonl')));assert actual==expected
  name=stage.upper()+'_TABLES';full=G/(name+'_FULL.json');z=read(full);zz=copy.deepcopy(z);parts=[]
  # The in-memory production decision points at the same all-language groups.
  # JSON roundtripping removes those aliases; restore them before replaying export.
  for a,g in zz['decision']['groups'].items():assert canon(g)==canon(zz['groups'][a+'/all'])
  zz['decision']['groups']={a:zz['groups'][a+'/all']for a in zz['decision']['groups']}
  for k,g in zz['groups'].items():
   h=g.pop('whole_histograms');g['whole_histograms_bulk']=dict(path=str(full.relative_to(ROOT)),sha256=sha(full),hash=digest(h));fn=name+'_'+k.replace('/','_')+'.json';save(fn,g,empty);assert canon(g)==canon(read(D/fn));parts.append(fn)
  meta={k:v for k,v in zz.items()if k!='groups'};meta['group_parts']=parts;save(name+'.json',meta,empty);assert canon(meta)==canon(read(D/(name+'.json')))
  checks.append(dict(stage=stage,row_counts=actual,group_parts=len(parts),meta_hash=digest(meta),groups_hash=digest(zz['groups'])))
 save('COMPACT_EXPORT_REBUILD.json',dict(passed=True,counts_asserted_first=True,tables=checks,all_numeric_values_canonically_identical=True));checkpoint('validation_compact_exports',passed=True)

def append_report():
 clock('delivery_append_before',delivery=True);p=ROOT/'notes/FENCE_RAIL_PARITY_20261031.md';text=p.read_text();tim=read(D/'STAGE_TIMING.json');scope=read(D/'SCOPE_DEVIATION.json');supp=read(D/'779_EXPOSED_COUNT_SUPPLEMENT.json')
 cl=list(rows(D/'CLOCK.jsonl'));vstart=next(x['awake_seconds']for x in cl if x['stage']=='validation_planned_counts_before');vend=next(x['awake_seconds']for x in reversed(cl)if x['stage']=='validation_compact_exports_checkpoint');tim['validation_core_seconds']=tim['validation_seconds'];tim['validation_seconds']=vend-vstart;save('STAGE_TIMING.json',tim)
 text+='\n## Closeout supplements\n\nStage timing and any nominal overrun funded from unused earlier stages: '+canon(tim)+'. No cell was cut short.\n\nThe b/B15 Eye comparison is the sole unavailable descriptive item: its masked Pearson target cannot be recovered from the four allowed receipts without forbidden raw-input access. Synthetic b distributions are in FLAT_B_TABLES; this does not affect either verdict. COMMON_BAND_LANGUAGE and779_EXPOSED_COUNT_SUPPLEMENT are explicitly LATE_DESCRIPTIVE, with zero weight. The latter completes all-block M≥12 shares and caller corner counts: '+canon(supp)+'.\n\nFilename-discovery scope deviation, disclosed when recognized: '+canon(scope)+'. No private fixture or historical answer content was read or hashed, and no blindness claim is made. The sealed repair ledger includes this bookkeeping entry.\n\nCOMPACT_EXPORT_REBUILD compares every compact group/meta table canonically in empty storage after independently asserting the planned input row counts. VALIDATION and the manifest remain the authoritative receipts.\n'
 labs=read(D/'FINAL_LABELS.json')['pooled']
 if labs=={'K0':'K0_BOUNDED','rails':'RAILS_KEEP'}:
  text+='\nThe frozen lead-only recommendation is Context+1 and Letter-dependent−1 from RAILS_KEEP, with IRREG_R6_3 replacing R_6_3 as the family map-text reference under these settings. K0_BOUNDED contributes no move. This lane applied no shared score or reference change.\n'
  pp=ROOT/'notes/pending/step782_IDEAS_ROWS.md';summary=pp.read_text().split('\n\n')[0]
  body='|Step|Tier|Result|Lead-only frozen recommendation|Receipt|\n|---|---|---|---|---|\n|782 K0|Tier1|K0_BOUNDED; CMm5 R/F2/F3/FSL=136/22/36/53 of4096; FSL27.57% discordances but own-null11:2,p=.0112305|No move|notes/FENCE_RAIL_PARITY_20261031.md|\n|782 rails|Tier1|RAILS_KEEP; IRREG102/4096; IRREG:R100:134 discordances; own-null37:0,p=7.276e-12; Eye Omega placements all/corners=.5956/.6990|For lead review: Context+1,Letter-dependent−1; IRREG_R6_3 replaces R_6_3 map-text reference. Not applied here.|notes/FENCE_RAIL_PARITY_20261031.md|\n'
  pp.write_text(summary+'\n\n'+body)
 p.write_text(text);checkpoint('delivery_append',passed=True)

def manifest():
 clock('delivery_final_manifest_before',delivery=True);files=[];excluded=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or p.is_symlink():continue
  rel=p.relative_to(G)
  if rel.parts[0]in ['tmp','cache']or p.name.endswith(('.log','.cpu','.watch.json','.tmp'))or p.name=='STATE782.txt':excluded.append(str(rel));continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,bulk_ignored=True,scope='All fixed generated datasets, packets, sources, keys, control fixtures, full tables, independent rebuild outputs and compiled helpers. Transient launcher logs, CPU/watch heartbeats, tmp/cache and local continuation state are excluded so the manifest remains stable after this watched launcher exits.',transient_exclusions=excluded,regeneration='See README.txt and launch782.sh: prepare782.run; pipeline782.run; close782.validate; delivery782.exports; close782.report; delivery782.append_report; delivery782.manifest. Input759/752/779 bulk and public books are streamed read-only from their original pinned clones.',start=START.isoformat(),clock=clock('delivery_final_manifest',delivery=True)))
 checkpoint('delivery_manifest_final',passed=True)

def reference_replay():
 import cohort782 as H
 clock('validation_779_packet_replay_before',delivery=True);qs={};trials=[]
 for q in rows(P779/'generated/main/packets.jsonl'):
  if q['control']or q['id']not in ['R63_SB3L','K0_F1L']:continue
  if q['trial']not in trials:
   if len(trials)==8:break
   trials.append(q['trial'])
  qs[q['trial'],q['id']]=q
 assert len(qs)==16 and len(trials)==8
 jobs=[]
 for t in trials:
  q=qs[t,'R63_SB3L'];jobs.append(dict(trial=t,index=q['index'],A=len(q['key']['read']),language=q['language'],low=False))
 kk=H.keys(jobs,G/'reference779_replay/keys');checks=[]
 for t,a in qs:
  old=qs[t,a];k=kk[t]['keys'][SPECS[a][0]];assert digest(k)==old['key_hash'];s=source782(t,old['index'],a);q=packet782(s,k,a,'main');q['ordinal']=old['ordinal'];assert digest(q)==digest(old),(t,a);checks.append(dict(trial=t,id=a,key_hash=digest(k),source_hash=s['source_hash'],packet_hash=digest(q)))
 save('779_FULL_PACKET_REPLAY.json',dict(passed=True,n=16,trials=8,balanced=True,precohort_scope='779_OBJECT_REPLAY covers16 full source objects; this validation companion adds constructor seed and complete packet object replay, without pooling any779 row into main.',objects=checks));checkpoint('validation_779_packet_replay',passed=True)

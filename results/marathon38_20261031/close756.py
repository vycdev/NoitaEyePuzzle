import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from finalize756 import *
clock('closeout_before',True)
assert finalizer(list(stream(G/'menu/rows.jsonl')),None,expected=load(G/'menu/expected.json'))['label']=='NO_ELIGIBLE_ARM'
assert load(P/'J_GAP_OPENING_AWARE_REBUILD.json')['rows']==2048
assert load(P/'PRIME_INDEPENDENT_REPLAY.json')['words']==16896
assert load(G/'standalone_reproduction/REPRODUCTION.json')['packets_sha256']==load(P/'MENU_RUN.json')['packets_sha256']
assert load(G/'standalone_reproduction/REPRODUCTION.json')['rows_sha256']==load(P/'MENU_RUN.json')['rows_sha256']
# Validate the generated Markdown table structure and mandatory independent receipts.
note=(ROOT/'notes/MARATHON38_20261031.md').read_text();active=None;tables0=0
for line in note.splitlines():
 if line.startswith('|'):
  count=line.count('|')
  if active is None:active=count;tables0+=1
  assert count==active,(line,count,active)
 else:active=None
for s in('NO_ELIGIBLE_ARM','WHY_MIXED','CLUSTER_POWER_OK','NOT_APPLICABLE','0.378416','31,872'):assert s in note,s
summary=(ROOT/'notes/IDEAS.md').read_text().split('\n\n',1)[0];assert len([x for x in summary.splitlines()if x.strip()])==5
assert not(ROOT/'notes/pending/step755_IDEAS_ROWS.md').exists()
manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),read_scope='task-owned generated only'))
save('CODE_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(P.iterdir())if p.is_file()and p.suffix in('.py','.cjs','.md')]))
save('DELIVERY_CHECKS.json',dict(status='PASS',map_build='PASS:231 nodes,7 routes,67 scoped exclusions',research_map_tests=11,markdown_tables=tables0,physical_and_slow_seed_and_resamples='VALIDATION.json',all_source_equality_gap_rebuild='J_GAP_OPENING_AWARE_REBUILD.json',full_seed_reproduction='generated/standalone_reproduction/REPRODUCTION.json',folded_pending=1,daily_summary_sentences=5,actual_study_verdict='NO_ELIGIBLE_ARM',readable_unknown_text=False,raw_Eye_read=False,AGENTS_changed=False,post_Stage5_repairs=dict(no_value=0,wrong_value_logic=0,formatting=0),charged_awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),cap_seconds=14400,delivery_reserve_seconds=1500,artifact_budget='Run on the final staged snapshot; stdout receipt supplied by delivery tool.'))
clock('closeout_checkpoint',True)

"""Final artifact consistency and scope checks; never opens Eye input or runs search."""
from dnam961_common import *
import ast,collections

def main():
 clock('stage6_delivery_checks_before'); started=time.monotonic()
 f=read(R/'FINAL_CELLS.json');c=read(R/'CLOSE.json');a=read(R/'AUTHORITY_AUDIT.json');q=read(R/'RECOUNT.json')
 assert c['overall']==f['overall']=='FAILED_CONTROL'
 assert len(f['cells'])==84 and c['already_searched']==0
 assert collections.Counter(x['final_label']for x in f['cells'])=={'EYE_EMPTY':50,'FAILED_CONTROL':8,'DEFERRED_TO_SLOT':26}
 assert len(f['second_tier_cells'])==18 and c['second_tier_counts']=={'GATE_PASSES':12,'DEFERRED_TO_SLOT':6}
 assert a['no_repeated_eye_cells']and a['qualified_main_eye_cells']==50 and len(a['second_tier_eye_cells'])==12
 assert q['label']=='PASS'and q['source_pins_unchanged']and q['rank_counts_independent']
 ds=sorted(R.glob('REQUEST_DRAFT_*.json'));assert len(ds)==32
 for p in ds:assert read(p)['submitted']is False and read(p)['live_REQUEST_written']is False
 assert not(R/'REQUEST.json').exists()
 assert used()<12000 and(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<12600
 scripts=list((ROOT/'scripts').glob('dnam961_*.py'))
 for p in scripts:ast.parse(p.read_text(),filename=str(p))
 # Copy-edit only task-owned prose, keeping exact cell IDs and frozen receipts.
 edits={
  "outcomes{'":"outcomes {'", "observations,50":"observations, 50", "}. Of":"}. Of", "}and Eye":"} and Eye",
  'grading.72':'grading. 72','eligible;11':'eligible; 11','literalqaliases':'literal q aliases','L1_CPcohort':'L1_CP cohort',
  'plusT1_CT':'plus T1_CT','H2_CEwas':'H2_CE was','builders,951 CTmaps':'builders, 951 CT maps','946 v 3':'946 v3','forB2':'for B2',
  'overlap5797':'overlap 5797','overlap6293':'overlap 6293','overlap0':'overlap 0','overlap244':'overlap 244',
  'overlap369':'overlap 369','overlap23':'overlap 23','overlap19':'overlap 19','EyeEYE':'Eye EYE',
  'named950/951backlog':'named 950/951 backlog'
 }
 for rel in ['notes/DECK_NAMING_CELLS_20261103.md','notes/pending/step961_IDEAS_ROWS.md']:
  p=ROOT/rel;s=p.read_text()
  for old,new in edits.items():s=s.replace(old,new)
  p.write_text(s)
 report=ROOT/'notes/DECK_NAMING_CELLS_20261103.md'
 s=report.read_text();s=s.replace('Conservative summed-machine use before final closeout charge: 180.191 minutes of 200;',f'Conservative summed-machine use through closeout: {c["conservative_machine_seconds"]/60:.3f} minutes of 200 (including delivery allowance);')
 # At final admission every outstanding complete gate+Eye reservation exceeds
 # the remaining machine budget; no shortened or unfrozen extra search is run.
 reservations=[]
 for p in ds:
  d=read(p)
  if 'forecast_13_search_machine_seconds'in d:sec=d['forecast_13_search_machine_seconds']
  else:
   t=d['settings'];sec=13*t.get('cap_seconds',t.get('gate_search_forecast_seconds',0))
  if sec:reservations.append((p.name,sec))
 report.write_text(s)
 write(R/'FINAL_CHECKS.json',dict(label='PASS_WITH_DECLARED_SOURCE_FAILURE',ast_scripts=len(scripts),main_cells=84,second_tier_cells=18,qualified_empty_eye_cells=62,uncredited_empty_eye_observations=8,request_drafts=32,remaining_machine_seconds=12000-used(),known_reservations=reservations,source_pins=q['source_pins_unchanged'],independent_recount_calls=q['total_production_calls'],no_eye_cell_repeated=True,all_release_commits_pushed=a['all_release_commits_pushed'],report_sha256=sha(report),pending_sha256=sha(ROOT/'notes/pending/step961_IDEAS_ROWS.md'),staged_artifact_and_whitespace_checks='run by dnam961_release.py immediately before final commit'))
 charge('stage6_delivery_consistency',time.monotonic()-started);clock('stage6_delivery_checks_checkpoint')
if __name__=='__main__':main()

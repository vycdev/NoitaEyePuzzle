"""Post-run receipt compaction and delivery metadata; never executes a search."""
import os,sys
sys.dont_write_bytecode=True
from short_rule_crib_common import *
import shutil
NEXT='Build and gate H3 with a row-major affine initial deck on fresh synthetic full-known-plaintext plants, keeping the delayed3 reader interface fixed.'
def run():
 t=time.monotonic();checkpoint('delivery_before');p=R/'EYE_RESULTS.json';q=read(p)
 if any('zero_indices'in a for r in q.values()for a in r.get('alphabets',{}).values()):
  assert not(G/'EYE_RESULTS_FULL.json').exists();shutil.copyfile(p,G/'EYE_RESULTS_FULL.json')
  for r in q.values():
   for a in r.get('alphabets',{}).values():
    ids=a.pop('zero_indices');a.update(zero_count=len(ids),zero_indices_sha256=digest(ids))
  write(p,q)
  write(R/'ARTIFACT_COMPACTION.json',dict(original_eye_results_sha256=sha(G/'EYE_RESULTS_FULL.json'),compact_eye_results_sha256=sha(p),rule='Only repeated zero-index arrays replaced by exact counts and SHA; full original retained under generated/EYE_RESULTS_FULL.json; all search output files unchanged.'))
 frozen=read(R/'EYE_FREEZE923.json')
 for p,h in frozen['files'].items():assert sha(ROOT/p)==h,('FROZEN_FILE_CHANGED',p)
 check=read(R/'RECHECK.json');words=sum(r['tested_words']for r in check['rows']);nonempty=sum(r['independent_label_count']>0 for r in check['rows']);assert len(check['rows'])==640
 p=ROOT/'notes/SHORT_RULE_CRIB_20261102.md';txt=p.read_text();txt=txt.replace('NEXT: Test a substantively different initial-deck/reader construction on fresh synthetic plants, beginning with a full-known-text exact key control before any opening-menu proposal.','NEXT: '+NEXT)
 para=f'The640 fixed-seed random zero-entry checks all had empty independent warmup survivor sets ({words} keyword completions needed; {nonempty} sampled entries reached the word counter). This is an exact zero certificate. The80 production Eye entries with nonempty warmup sets were not in that random sample; their saved exhaustive completion counts match the stable-order formula. The independent full word counter was validated separately on3,840 reduced tuples; no independent re-exhaustion of those80 actual-input word lists is claimed.\n\n'
 txt=txt.replace('No game/Steam/login,',para+'No game/Steam/login,');p.write_text(txt)
 p=ROOT/'README.md';txt=p.read_text();txt=txt[:txt.index('NEXT: ')]+'NEXT: '+NEXT+'\n';p.write_text(txt)
 p=ROOT/'notes/IDEAS.md';txt=p.read_text();marker='<!-- /step923 short-rule-crib -->';txt=txt.replace(marker,'|923-U1 / unstarted|'+NEXT+'|UNSTARTED.|Single next agent-only task; new1245 remains separately queued and untaken.|\n'+marker,1);p.write_text(txt)
 q=read(ROOT/'data/research-map.json');node=next(n for n in q['nodes']if n['id']=='short-rule-opening-crib');node['next']=NEXT;node['limits']+=' All640 random independent Eye checks were warmup-empty; the80 nonempty-warmup production word lists were not independently re-enumerated.';(ROOT/'data/research-map.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
 q=read(R/'SUMMARY.json');q.update(next=NEXT,independent_sample_full_word_entries=nonempty,independent_sample_tested_words=words,production_nonempty_warmup_entries=80);write(R/'SUMMARY.json',q)
 charge('delivery_metadata_and_final_checks_push_allowance',time.monotonic()-t+30,final_checks_git_allowance_seconds=30)
 write(R/'DELIVERY.json',dict(complete=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),conservative_machine_seconds=used(),machine_cap_seconds=6000,original_freeze_commit=read(R/'EYE_ACCESS.json')['committed_freeze_commit'],all_frozen_files_unchanged=True,all_helpers_finished=True,checks='Research map rebuild/tests, diff checks and staged artifact budget run after this metadata; results recorded by delivery commit.',next=NEXT))
 rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()and p.suffix!='.log'];write(R/'GENERATED_MANIFEST.json',dict(files=rows,total_bytes=sum(r['bytes']for r in rows),logs_excluded_as_volatile=True,regenerate='REPRODUCE.md, including short_rule_crib_delivery.py after close.'));checkpoint('delivery_complete',machine_minutes=used()/60)
if __name__=='__main__':run()

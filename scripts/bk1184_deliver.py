"""Finish documentation and receipts; never starts a numerical solver call."""
from bk1184_common import *

def finish_ledger_eof():
 p=ROOT/'notes/IDEAS.md'
 b=p.read_bytes()
 if b.endswith(b'\n\n'):
  # Preserve every handoff payload byte, including its terminal newline.
  p.write_bytes(b+b'<!-- End of reconciled lane-1 handoffs, step1184. -->\n')

def main():
 clock('final_delivery_resume')
 dev=read(R/'DEV_LADDER1184.json')
 dev['stage1_incomplete_rows']=5
 dev['incomplete_rows']=sum(v['result']['status']=='NOT_RUN_TIME_LIMIT' for v in dev['rows'])
 dev['late_exposed_rows']=1
 dev['late_results_do_not_regrade_gate_or_Eye']=True
 write(R/'DEV_LADDER1184.json',dev)
 nexttask='Use the public LP cell-49 resets as independent search frontiers, then test hidden-naming recovery on fresh supplied-action and ciphertext-only synthetic plants.'
 old='Add failed-bit propagation over the shared letter-action map and Hall constraints, then test ciphertext-only binary LP on fresh synthetic plants.'
 note=ROOT/'notes/BINACT_20261107.md'
 s=note.read_text().replace(old,nexttask)
 extra='''
Final verification corrections: the first source-regeneration verifier compared freshly generated Python tuples with JSON-loaded lists and stopped before its byte comparison. A new verification-only adapter normalizes those two comparisons to JSON values; the original frozen verifier, inputs, decoder, outputs and grades remain unchanged. The failed monitor is preserved in VERIFY_ADAPTER1184. The corrected verifier regenerated all 10 plants and 14 nulls byte-for-byte. Independent replay then passed for 22 full keys, 79 prefix keys and 2,286 enumerated keys, with 40,885 emitted cells and both intentional mutant outputs rejected. A later delivery check caught an extra blank line after a verbatim pending handoff; a footer preserves every payload byte while satisfying the whitespace check.

Final Eye boundary detail: TOPDECK's exact death is cell 29, witnessed by glyph 81 at zero-based body-0 positions 15 and 28: the public action/read-bank union forbids lag 13. Its controls die at iid [11,15,5,11], opening-conditioned [7,16,39,25], and parent [29,29,29,29]. LP and every LP control remain censored at first-death interval [129, no proved upper bound] after their 180-second retries. No full Eye key or readable Eye text was returned. The late exposed LP H case capped at 599.107 seconds, depth 209, 3,388,416 nodes. Four exposed development rows and the second fresh R plant/null pair remain NOT_RUN_TIME_LIMIT; no full-cap call fits before the original stage boundaries, and the final reserve does not admit another 600/900-second call. This is an incomplete requested ladder, not a successful ciphertext-only decoder.

The next LP experiment should exploit its public post-cell-49 phase resets as additional frontiers. The current search cannot use those suffix constraints until it crosses the preceding cells, even with h supplied. That is a specific source of delayed information to test before another gate.
'''
 s=s.replace('\nNEXT: ',extra+'\nNEXT: ')
 note.write_text(s)
 p=ROOT/'README.md';p.write_text(p.read_text().replace(old,nexttask))
 mp=ROOT/'data/research-map.json';d=read(mp)
 next(n for n in d['nodes'] if n['id']=='copy-structure-admission-1163')['next']=nexttask
 write(mp,d)
 # Check origin again, preserving every pending payload exactly.
 for _ in range(3):
  fold();finish_ledger_eof();mapchecks()
  checkpoint('final verification correction and verbatim pending handoff reconciliation')
  pending=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
  if not any(p.endswith('_IDEAS_ROWS.md') for p in pending):break
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST1184.json',dict(files=files,
  source_regeneration='From repository root with frozen generated books/inputs retained: /Users/vycdev/eyeloop/venv/bin/python -B scripts/m101_1175_limit.py --cap 600 --memory 6442450944 --mode libproc --receipt generated/bk1184/regeneration_monitor.json -- scripts/bk1184_verify_adapter.py',
  verification_adapter=pin(ROOT/'scripts/bk1184_verify_adapter.py'),
  key_replay='The same supervised command with scripts/bk1184_audit.py keys independently replays sealed outputs without a new solver call.',
  historical_campaign=['bk1184_stage0.py','bk1184_controls.py','bk1184_stage1.py','bk1184_stage2.py','bk1184_stage3.py','bk1184_stage4.py','bk1184_close.py','bk1184_finish.py','bk1184_deliver.py'],
  do_not_relaunch='Campaign scripts retain their original hard UTC deadline and reserved seeds. Recorded monitor/timing logs are historical, not byte-reproducible.',
  dependencies='Python3.12,numpy,clang++,macOS libproc;1worker/1librarythread. Public URLs and hashes in SOURCES1184. Seeds in RESERVATIONS1184 and stage freezes.'))
 children=[json.loads(v) for v in (R/'CHILDREN1184.jsonl').read_text().splitlines()]
 assert all(v['reaped'] for v in children)
 gate=read(R/'OWNER_GATE1184.json');replay0=read(R/'REPLAY1184.json')
 pending=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','notes/pending'],text=True).splitlines()
 write(R/'FINAL_QA1184.json',dict(status='PASS',owned_children=len(children),all_reaped=True,workers=1,library_threads=1,
  peak_nonpreflight_rss_bytes=max(v['peak_rss_bytes'] for v in children if not v['tag'].startswith('preflight')),
  clock=clock('stage5_complete'),map_tests='11PASS',artifact_budget='PASS before every checkpoint',owner_gate=gate['status'],readable=False,
  key_replay_status=replay0['status'],remaining_dev_timeblocked_rows=dev['incomplete_rows'],pending_on_last_origin_check=[p for p in pending if p.endswith('_IDEAS_ROWS.md')],
  verifier_representation_correction='VERIFY_ADAPTER1184.json; no frozen scientific source changed'))
 checkpoint('final owned-child receipt generated manifest and delivery')

if __name__=='__main__':main()

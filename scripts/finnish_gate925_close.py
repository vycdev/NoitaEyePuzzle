"""Task-owned closeout after the frozen reachability stop."""
from finnish_gate925_common import *
def run():
 checkpoint('stage2_H_validation_gate_boundary');cal=read(R/'CALIBRATION.json');assert cal['label']=='READABILITY_FAILS' and cal['reachable_grid_points']==0
 assert read(R/'RECOUNT.json')['label']=='PASS';replay=read(R/'REPLAY.json');assert replay['label']=='PASS'
 held=dict(label='READABILITY_FAILS',performed=False,reason='DESIGN_V32.md explicitly stops before H when no calibration grid point meets every mandatory limit.',counts=None,rows_per_class=0,planned_rows_per_class=512,limits=dict(natural_rejected_max=10,salad_accepted_max=1,Gibbs_accepted=0,dictionary_accepted_max=1,refrain_accepted_max=1,numbers_accepted_max=1),natural_by_book={str(b):dict(rows=0,rejected=None) for b in [10927,13850,13919]},word_Markov='not scored; report-only if reached')
 write(R/'HELDOUT.json',held);write(R/'VALIDATION.json',dict(label='NOT_RUN',performed=False,rows=0,retained=None,planned=64,required_retention=63,reason=held['reason'],unchanged918_extension=True))
 checkpoint('stage2_and_stage4_skipped_by_frozen_rule',H_rows=0,validation_rows=0,pilot_run=False,resume_run=False,gate_frozen=False,request_draft_written=False)
 # Frozen input hashes remain exact. Hash only this task's generated allowlist.
 pins=read(R/'PINS.json');bad=[]
 for name,h in pins['files'].items():
  p=Path(name) if name.startswith('/') else ROOT/name
  if sha(p)!=h:bad.append(name)
 assert not bad,bad
 write(R/'PRESERVATION.json',dict(label='PASS',pins_checked=len(pins['files']),all_unchanged=True,eye_reads=0,other_clone_writes=0,shared_ledger_edits=0,live_request_written=False))
 write(R/'BUILD_REPAIRS.json',dict(repairs=[dict(stage='stage0 replay harness',cause='The first feature-vector comparison zipped dictionary values with different insertion orders, producing a harness assertion. Decisions had agreed; corrected comparison aligns keys recursively. No production scorer, stored input, threshold, or decision was changed.',fresh_seeds='not applicable: required frozen-row replay',final='64/64 exact decisions; maximum true feature difference0')],scientific_control_mismatches=0))
 paths=[G/'old_heldout31.jsonl',G/'calibration.jsonl',G/'OPENINGS.json']+list((G/'books').glob('*'))+[G/'source759.dylib']
 manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in paths if p.is_file()]
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,regenerate=['/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_setup.py','/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_replay.py','/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_books.py','/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_calibrate.py','/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_recount.py','/Users/vycdev/eyeloop/venv/bin/python scripts/finnish_gate925_close.py'],dependencies='Python3.12,numpy,clang++; one numerical worker; copied read-only lane3 public inputs with exact hashes. Raw new books from BOOKS_V32.json public URLs.',source_text_can_be_regenerated=True,stored_918_replay_requires_named_source_clone_file=True))
 c=cal['closest'];r=c['rule'];fixed=cal['pool_fixed_term_failures'];old=read(ROOT/'results/small_key_longjob2_20261102/CAUSES_V31_A30.json');machine=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines());rows=[]
 for b,v in fixed.items():rows.append(f"| {b} | {v['rejected']}/256 | {', '.join(f'{term}: {n}' for term,n in v['term_counts'].items()) or 'none'} | {c['lobo_rejected'][b]}/256 |")
 report=f'''# Finnish A30 readability v3.2 and gate-package boundary — step925

**READABILITY_FAILS** at the frozen calibration reachability pilot. No Eye input or raw ciphertext was read, no cipher search ran, and no readable recovery appeared. The gate package, supplied-key pilot, kill/resume test, cost benchmark and REQUEST_DRAFT.json were not produced because DESIGN_V32.md requires stopping before H if no grid point meets the calibration limits. This is a completed negative reachability result, not a missing build or an external-data blocker.

Start:2026-11-02T17:57:20Z. Limits:3.5awake hours,50numerical machine minutes,at most2workers. Actual numerical work before closeout:{machine/60:.3f}machine minutes, one worker. CLOCK.jsonl records stage boundaries and final closeout. All writes are in lane2; lane3 inputs were read-only. Shared ledgers/maps/AGENTS and the running longjob were untouched. No live or draft longjob request was written.

The v3.1 cause is confirmed by64/64 stored H decisions and exact feature replay, including all17 rejected Juha packets:12 word-cost failures,6 order-floor failures,1 overlap. Both64-A30 validation failures were in PG13173 at word costs1875.232562219338 and1926.3793724062318, above1860.125972130717. These historical diagnostics motivated the test; they were not regraded under v3.2. The broader experiment shows that replacing only those two terms cannot meet the stricter per-book natural limit while the904 four-gram floor stays fixed.

The ten-book pool spans rural/dialogue fiction,19th-century literary prose,journalism/memoir,essays and translation. T remains PG13662/13691 exactly. The preselected fresh H books10927,13850,13919 were downloaded and hash-pinned after design freeze but never scored. The design SHA256 is `{sha(R/'DESIGN_V32.md')}`. Exact book URLs,raw/normalized hashes and the historical Finnish exclusion list are in BOOKS_V32.json and PINS.json.

The frozen32-point grid uses shared q in{{0,.001,.005,.01}} and margin in{{0,.05,.1,.25,.5,1,2,4}}, with per-book extrema of empirical quantiles; add100*margin to cost and subtract margin from order. Thresholds for each left-out book use only the other nine. Eligibility requires<=2/256 natural rejections in EACH book. C has2560 natural packets and512 each of five adversaries, all unchanged918 framing/generators with fresh925 seeds. **0/32 points are LOBO-eligible;0/32 meet all mandatory limits. No thresholds were selected for deployment.**

| Pool book | Rejected by fixed terms alone | Fixed reasons | Closest grid LOBO rejects |
|---|---:|---|---:|
{chr(10).join(rows)}

The fixed four-gram floor -1987.1203090223626 alone rejects3/256 Helsinkiin,4/256 Seitsemän veljestä and4/256 Sanomalehtimiesajoiltani packets. These lower bounds exceed the2/256 allowance independently of both adjustable thresholds; even unlimited word-cost and order relaxation cannot make this pool eligible. Minimum scores by those books are{fixed['13580']['score_min']:.9f},{fixed['11940']['score_min']:.9f},{fixed['11967']['score_min']:.9f}. Lehtisiä mietekirjastani adds1/256 fixed rejection.

Closest diagnostic grid point (NOT eligible):q={c['q']},margin={c['margin']};word ceiling={r['word_ceiling']:.12f},order floor={r['order_floor']:.12f}. Other terms are fixed:repetition<={r['repeat_ceiling']},ascending<={r['ascending_ceiling']},numeric<={r['numeric_cap']};word alpha1,H3 morphology alpha100,beta4. Its C accepted counts are `{json.dumps(c['C_accepted'],sort_keys=True)}` against Gibbs0/512 and at most1/512 for each other class. CALIBRATION.json stores all32 points,term failures and natural/null feature ranges. The closest null class is WORD_SALAD:473/512 pass this diagnostic rule. Across C,natural order scores range from {min(v['order_min'] for v in fixed.values()):.6f} to {max(v['order_max'] for v in fixed.values()):.6f} and salad scores from -7.147874 to -3.818792; their ranges overlap. Salad word costs1028.192–1211.474 lie below the natural maximum{max(v['word_cost_max'] for v in fixed.values()):.3f},so relaxing an upper word-cost ceiling cannot remove this overlap by itself. These range summaries are descriptive C diagnostics,not a universal identifiability claim. These calibration numbers are not H estimates. The diagnostic rule file and FREEZE.json explicitly say `ready:false`.

H class counts against limits:NOT RUN for natural(<=10/512 rejected),salad(<=1/512 accepted),Gibbs(0/512 accepted),dictionary/refrain/numbers(each<=1/512 accepted),and report-only Markov. H natural rejections per book10927/13850/13919:unmeasured,0packets each. Validation retention:unmeasured/64;required63. HELDOUT.json and VALIDATION.json preserve these distinctions. No invented zero counts or gate credit.

The separately written scorer imports no production feature or acceptance function. It recounts all5120 C packets under the diagnostic rule and all32 grid-point LOBO/null counts from raw packet text and pinned T data. RECOUNT.json reports exact decisions and maximum floating feature difference{read(R/'RECOUNT.json')['maximum_feature_difference']:.3g}. H/validation recounts contain0rows because the earlier frozen stop rule applies. The grid evaluator initially repeated the same per-book threshold sort for each packet; it was interrupted through its own exec session and optimized to compute each threshold once. The complete5120 scored rows were reused without regenerating or rescoring packets; GRID_OPTIMIZATION.json records the unchanged source hash and conservative time charge. The initial replay harness had an insertion-order comparison bug; BUILD_REPAIRS.json records its correction,after which the actual feature difference is0. No scientific control mismatch occurred.

Loosening cost pruning leaves stable-order key counts unchanged and can only increase native decoding work. Stored904 A30 pilots cover11,473,868–19,039,723 keyword checks per plant; historical full-count forecast baseline is748,788.0767910157checks/s. The stored full-null probe's1word prune among472,977,408checks is A27 and cannot quantify A30 inflation. CALIBRATION.json states that limitation. Two-worker A30 runtime forecast:NOT MEASURED, because gate construction/timing is prohibited after this failure. Pilot2plants/2nulls and kill/resume:NOT RUN. No GATE_A30 or REQUEST_DRAFT.json exists, and no job is requested.

This supplies no B2 exclusion,unknown-key recovery credit,cipher SIGNAL or Eye authorization. The finite source-window samples overlap within books and do not estimate an unrestricted Finnish language population. Historical sources and receipts remain byte-identical; PRESERVATION.json records the check. An initial filename-only discovery over results/scripts/notes was broader than the exact-path preference; no private fixture,raw Eye input or historical-answer content was opened,hashed or inspected. Subsequent reads used exact named paths.

NEXT: Test a frozen multi-book calibration of the Finnish four-gram floor,with fresh synthetic nulls and held-out books,before rebuilding the A30 gate.
'''
 (ROOT/'notes/FINNISH_GATE_A30_20261102.md').write_text(report)
 pending=f'''| Step | Tier | Idea | Result | Evidence | Next |
|---|---|---|---|---|---|
|925|1|Finnish A30 B2 readability v3.2:multi-book LOBO cost/order thresholds|READABILITY_FAILS;0/32eligible points;fixed four-gram rejects3/256 PG13580 and4/256 each PG11940/11967;all5120C rows independently recounted|notes/FINNISH_GATE_A30_20261102.md;results/finnish_gate_a30_20261102/CALIBRATION.json;RECOUNT.json|Calibrate the Finnish four-gram floor across books before any A30 gate job.|

The broader Finnish calibration cannot pass by changing only word cost and order, because the frozen four-gram floor alone rejects too much natural prose in three books. The prescribed stop rule prevented H, validation and gate tests; no readable recovery appeared and no longjob request was written.
'''
 (ROOT/'notes/pending/step925_IDEAS_ROWS.md').write_text(pending)
 checkpoint('closeout_complete',label='READABILITY_FAILS',numerical_machine_seconds=machine)
if __name__=='__main__':run()

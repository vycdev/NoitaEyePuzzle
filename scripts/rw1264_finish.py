"""Compact RETWIDTH research receipt and lane hand-off, without decoder work."""
from rw1264_common import *
def fmt(x):return '1' if x==1 else f'{x:.6f}'
def finish():
 clock('stage4_before');checks=read(R/'CORRECTNESS.json');assert checks['all_passed'];pilot=read(R/'PILOT.json');replay=read(R/'REPLAY.json');assert replay['all_passed']
 if pilot['passed']:
  assert read(R/'VALIDATION.json')['all_passed']
  assert read(R/'TAIL_REPLAY.json')['all_passed']
 if pilot['passed']:
  main=read(R/'MAIN.json');verdicts=main['rejected_both_languages'];smallest=main['smallest_tested_width_not_rejected']
  rejected=[k for k in KINDS if verdicts[k]]
  answer=("No width floor is confirmed: none of the seven laws is rejected in both languages under the frozen prose/key priors. W4 is the smallest tested width not rejected." if not rejected else f"The fresh-book test rejects {', '.join(rejected)} in both languages under the frozen prose/key priors. The smallest tested width not rejected is W{smallest}.")
  table=[]
  for kind in KINDS:
   cc={c['lang']:c['primary'] for c in main['cells'] if c['kind']==kind}
   cells=[]
   for lang in ('en','fi'):
    p=cc[lang];cells+=['–'.join(map(str,p['central95'])),f"{p['at_or_above']}/8192 ({p['share_at_or_above']:.6f})",fmt(p['p_upper']),fmt(p['p_bonferroni14'])]
   table.append('|'+kind+'|'+'|'.join(cells)+'|'+('reject' if verdicts[kind] else 'retain')+'|')
  table='''|Law|EN95%|EN ≥13|EN p|EN14p|FI95%|FI ≥13|FI p|FI14p|Both-language verdict|
|---|---|---|---|---|---|---|---|---|---|
'''+ '\n'.join(table)
  follow=(f'moves of at most {max(s for s in (4,6,8,12,16) if s < smallest and verdicts[f"W{s}"])} cards are disfavoured under prose priors; aim the solver at width >= {smallest}' if smallest is not None and smallest>4 else 'no width floor; drop the 1263 hint')
  if any(k.startswith('W') for k in rejected) and smallest is None:follow='all tested widths through16 are disfavoured under prose priors; test width24 next without assuming an untested width boundary'
  detail='''**Main:** 4,096 independent packets per law/book, equally pooled to 8,192 per language/law; 114,688 total. One-sided upper p=(1+#controls≥13)/8193, ties included; Bonferroni 14 over 7 laws×2 languages. Reject only when corrected p<.01 in both languages. Central 95% uses inverted-CDF order statistics; “retain” means not rejected, not support for the law. Corrected Monte Carlo floor 14/8193=.00170877. Per-book and descriptive G2/G3/backbone/U placements are in [MAIN](../results/retwidth_1264_20261110/MAIN.json); none change the verdict. L1249 and W4 cross the 0.01 threshold in Finnish only.'''
  nexttask='Repeat the width test using the closure-compatible 12-window backbone for both source projection and counting.'
 else:
  answer='The fresh-book pilot does not resolve W4 from C0nd at the frozen80% holdout criterion. The confirmatory main did not run; no width floor is established.'
  table='No main placements or law rejections.';detail='The pilot power failure requires stopping before main; it is not a cipher-law rejection.';follow='no width floor; drop the 1263 hint';nexttask='Test closure-compatible backbone-only source projection for a powered gap4 width contrast.'
 books=fresh_sources();sources='; '.join(f"{b['language'].upper()} [{b['title']}]({b['url']})" for b in books)
 power='; '.join(f"{p['lang'].upper()} threshold {p['threshold']}, W4 {p['correct']['W4']}/256, C0nd {p['correct']['C0nd']}/256" for p in pilot['power'])
 refs='; '.join(f"{r['kind']} {r['central95']} (observed min/max {r['min']}/{r['max']})" for r in checks['historical256'])
 text=f'''# RETWIDTH — step1264, lane3

**{answer}** Eye S3-deduplicated G4=**13**; G2/G3=5/5 and U G4=12. **No readable Eye text appeared; no key was fitted and no decoder ran on the eyes.**

{table}

{detail}

**Frozen before controls:** [PROTOCOL](../results/retwidth_1264_20261110/PROTOCOL.json). Exact 1263 whole-interval event components, including common openings and 18 S3 maps; no endpoint-only merging or absent-event bridges. Secondary backbone uses 12 maps{{0–8,13,16,17}}, U uses 29; both recount the same S3-projected controls, without changing their sources. Exact 1262 L1249/W(s)/C0nd key generators retain N83/A27, readers 3a, all 729 reader-pair no-double conditioning, pre-move emission and reset deck. Width refers to the perturbation T after common +1, not support of the full move U.

**Fresh prose:** {sources}. The source/novelty audit checked 1,585 committed metadata files, normalized whole-title substrings, exact PG IDs and retained provider aliases before reservation. No prior-book figures enter the decision; the fresh natural-prose works, not authors, are the unit of source novelty. Finnish text retains long prose paragraphs (>160 characters and >25 words); English uses the Gutenberg body. Exact 1248 A27 accent-folded natural windows and opening/fork source law are followed by 1263 simultaneous S3 projection; the earliest physical cell supplies each class. Projection overwrites some natural prose and imposes additional copies.

**Pilot and gate:** 7,168 pilot packets, 256 per law/book. First 128/book train one language-specific W4/C0nd threshold; last 128/book are untouched, requiring ≥205/256 correct for each law/language. {power}. [Pilot](../results/retwidth_1264_20261110/PILOT.json). The historical PG1400 replay at 256 original 1263 main seeds agrees count by count with retained outputs: {refs}. All 280 fresh known-key packets/287,560 characters/5,040 relabelled windows pass, including W6/W12; independent physical replay and occurrence-pair/BFS counters agree. Every generated count is independently recounted; {replay['packets']} main seed replays add {replay['physical_characters']:,} physical characters and primary p-value replay. [Correctness](../results/retwidth_1264_20261110/CORRECTNESS.json), [replay](../results/retwidth_1264_20261110/REPLAY.json). Fourteen existing maximum-G4 packets also pass full physical replay, including L1249 EN 33 and W4 EN 37; see [tail audit](../results/retwidth_1264_20261110/TAIL_REPLAY.json).

**Solver hand-off:** {follow}. This is a source/key-prior placement, **not a hard exclusion of the family** or a proved monotonic bound across untested widths. The 18 candidate S3 windows were selected from the eyes, are not authenticated copies, and 1251 forbids their full literal conjunction. These controls project their coordinates rather than conditioning on the full selected Eye patterns; fresh books do not remove that selection limitation. Recovery-gate credit 0.

Start 2026-11-10T16:55:44Z; 2.5-hour cap, every elapsed UTC second charged. [Clock](../results/retwidth_1264_20261110/CLOCK.jsonl); free disk ≥6 GiB before each stage and cell. One single-thread worker, no helpers retained; bulk/caches in ignored `generated/rw1264`, pinned by [manifest](../results/retwidth_1264_20261110/MANIFEST.json). No protected lane 1/2 paths or shared ledgers edited; EYE_FACTS receives only this task's requested fact and constraint.

NEXT: {nexttask}
'''
 (ROOT/'notes/RETWIDTH_20261110.md').write_text(text)
 pending_lead='No law meets the both-language rejection rule, so no width floor is established; W4 is the smallest tested width not rejected.' if pilot['passed'] and not any(verdicts.values()) else answer
 pending=f'''# Step1264 Tier1 rows

{pending_lead} These are source/key-prior placements only; no readable Eye text, fitted key, decoder or recovery-gate credit.

|Step|Tier|Idea/frozen settings|Outcome|Receipts|
|---|---|---|---|---|
|1264|1|RETWIDTH: single primary S3 whole-interval deduplicated G4=13;7 exact1262 no-double laws;2fresh books/language;4096packets/law/book;one-sided upper plus-one p;Bonferroni 14;both-language<.01|{answer}|[Report](../RETWIDTH_20261110.md);[main](../../results/retwidth_1264_20261110/MAIN.json)|
|1264|1|Correctness and heldout power gate;256pilot packets/law/book;128train/128holdout|{power}.280known-key packets/5040windows,512 historical1263 replay packets, every independent count and{replay['packets']} seed replays pass.|[Correctness](../../results/retwidth_1264_20261110/CORRECTNESS.json);[pilot](../../results/retwidth_1264_20261110/PILOT.json)|

NEXT: {nexttask}
'''
 (ROOT/'notes/pending/step1264_IDEAS_ROWS.md').write_text(pending)
 dump('SUMMARY',dict(answer=answer,follow=follow,next_task=nexttask,pilot_passed=pilot['passed'],main_packets=114688 if pilot['passed'] else 0,readable_eye_text=False,eye_key_fits=0,eye_decoders=0,recovery_gate_credit=0))
 files=[pin(p) for p in sorted((G/'frozen').iterdir())]+[pin(p) for p in sorted(G.glob('*.json'))]+[pin(p) for p in sorted((G/'books').iterdir())]
 dump('MANIFEST',dict(files=files,script_pins=[pin(ROOT/'scripts'/n) for n in ('rw1264_common.py','rw1264_sources.py','rw1264_run.py','rw1264_finish.py','rw1264_rebuild.py','rw1264_handoff.py','rw1264_validate.py','rw1264_replay.py','rw1264_tail_replay.py')],commands=['python scripts/rw1264_rebuild.py (exact pinned inputs; no new source reservation)', 'python scripts/rw1264_run.py check', 'python scripts/rw1264_run.py pilot', 'if PILOT.passed: python scripts/rw1264_run.py main', 'python scripts/rw1264_validate.py', 'python scripts/rw1264_replay.py', 'python scripts/rw1264_tail_replay.py', 'python scripts/rw1264_finish.py'],later_reproduction='Use an isolated task-owned replay copy so original compact receipts remain untouched; copy SOURCES1264/PROTOCOL into its result directory. Reset only START to new execution UTC; keep sources/seeds/rules and preserve original compact receipts. Source reservations must use frozen book IDs; do not substitute later unused works.',dependencies='Python3.12,numpy,scipy; no installation',workers=1,threads=1,helper_processes_left=0))
 clock('stage4_checkpoint',report_words=len(text.split()),pilot_passed=pilot['passed'])
if __name__=='__main__':finish()

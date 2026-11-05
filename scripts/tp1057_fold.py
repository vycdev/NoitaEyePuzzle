"""Lane1 delivery fold; preserve original hashes and historical snapshots."""
from tp1057_common import *
def relinks(s):
 def rewrite(m):
  link=m.group(1)
  if link.startswith(('http:','https:','#','/')):return m.group(0)
  if not link.startswith('../'):return m.group(0)
  absolute=(ROOT/'notes/pending'/link).resolve();return ']('+os.path.relpath(absolute,ROOT/'notes')+')'
 return re.sub(r'\]\(([^)]+)\)',rewrite,s)
def main():
 clock('ledger_fold_before');p=ROOT/'notes/IDEAS.md';text=p.read_text();rows=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();body=raw.decode('utf-8-sig');marker=f'<!-- FOLD1057 {h} -->'
  if marker not in text:text+='\n\n'+marker+'\n## Delivered final handoff — '+q.stem+'\n\n'+relinks(body).strip()+'\n'
  rows.append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),action='Folded complete delivered text; links resolved relative to notes; original progress snapshots retained; pending file removed.'));q.unlink()
 # Preserve historical NEXT wording while clearly recording its later verdict.
 old='NEXT: Build and power-test a synthetic-only48-letter constraint solver for source-context arithmetic with unknown glyph coordinates.'
 review='\n\nStep 1057 review of this NEXT: **REFUTED for the QROW/TRIROW common-coordinate translation extension**, conditional on the eighteen passages being genuine copied spans. There are 128 unequal endpoints in 182 defined commutation squares, including the historical 119/173 extra-map count; changing glyph coordinates cannot make translations noncommute. See [the structural receipt](../results/tied_faithful_1057_20261105/NEXT1054_VERDICT1057.json). This is a known-map obstruction, not a new cipher signal or a rejection of every context machine.\n'
 assert old in text;text=text.replace(old,old+review,1)
 daily='''<!-- BEGIN_DAILY_STEP1057 -->
## Daily summary — November 5, 2026, step 1057

We tested whether repeated passages help solve invented puzzle messages with little or no supplied opening text.
Two development messages exposed enough repeated windows without extending the copies, although only three of four fresh messages kept that visibility.
The comparison searches emitted no text, but the deadline left the planted pilot incomplete, with two candidate keys still ungraded.
No readable puzzle text appeared, and a separate check ruled out the proposed arithmetic extension under its copied-passage assumption.
The next task is to seal the remaining frozen pilot outputs before opening its answers.
<!-- END_DAILY_STEP1057 -->

<!-- BEGIN_STEP1057 -->
## Step 1057 — Passage ties on Eye-shaped synthetic messages

|Date / tier / ID|Hypothesis and frozen test|Result and limits|
|---|---|---|
|2026-11-05 / Tier 1 /1057-VISIBILITY|Copies extended by 0, 6 or 12 letters per side may expose at least 16/18 geometry windows, 239 trimmed positions and 98% true ties on both development draws; choose the smallest margin without decoder feedback.|UNCLEAR / margin 0 qualifies: 18/17 windows, 273/265 positions, both 100% purity. Margin 6: one valid draw has 18 windows/389 positions/97.49% purity; one opening-fork failure. Both margin-12 draws conflict with sampled fixed openings. Fresh margin-0 cohort qualifies 3/4; no redraw or A4-family exclusion.|
|2026-11-05 / Tier 1 /1057-P1-TIES|At equal 300-second caps compare untied P1 at 48 letters, tied P1 at 48, and tied P1 at zero; freeze all inputs and seal all 24 streams before answer-derived grading.|UNCLEAR / TIES_NO_GAIN by upper bound: Stage 2 stops at 118.290 minutes with 20/24 streams. Untied/tied48 each emit one candidate in 3 completed plants; tied0 emits none in 2. Every arm can reach at most 2/4 even granting all candidates and unrun plants success. All 12 matched null trials emit 0. Accuracy and name anatomy remain ungraded; no false 0/4 claim. Gate/Eye/request 0. Both emitted keys independently re-encrypt all nine bodies.|
|2026-11-05 / Tier 1 /1057-QROW-COORDINATES|A common unknown glyph labelling might rescue QROW/TRIROW, whose genuine copied spans must be translations in the 83-element additive group.|NOTHING / REFUTED for this extension: 128/182 jointly defined squares fail commutation, including historical extras 119/173. Independent direct recount and arbitrary relabelling agree; four planted translation controls have 0 failures. No decoding, new statistical signal or general context-cipher exclusion.|

[Report](TIED_FAITHFUL_20261105.md); [pilot/time stop](../results/tied_faithful_1057_20261105/PILOT1057.json); [decision bound](../results/tied_faithful_1057_20261105/DECISION1057.json); [independent calls](../results/tied_faithful_1057_20261105/INDEPENDENT_CALL_RECOUNT1057.json); [fold receipts](../results/tied_faithful_1057_20261105/LEDGER_FOLD1057.json).

NEXT: Complete the four unrun frozen pilot trials and seal all 24 outputs before accuracy or name-anatomy grading; preserve all existing outputs and budgets.
<!-- END_STEP1057 -->

'''
 assert '<!-- BEGIN_STEP1057 -->'not in text;p.write_text(daily+text)
 write(R/'LEDGER_FOLD1057.json',dict(status='PASS',files=rows,original_bytes_and_hashes_preserved=True,historical_progress_snapshots_retained=True,all_delivered_pending_removed=True,head_before_fold=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()))
 clock('ledger_fold_checkpoint',files=len(rows),names=[z['path']for z in rows])
if __name__=='__main__':main()

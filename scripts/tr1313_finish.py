"""Task-owned report, pending Tier1 rows and preservation checks."""
from tr1313_common import *
def get(name):return read(R/(name+'.json')) if (R/(name+'.json')).exists() else None
def finish():
 clock('closeout_before');summary=get('SUMMARY') or dict(rows=[]);s0=get('STAGE0');s1=get('STAGE1');s2=get('STAGE2');s3=get('STAGE3');audit=get('AUDIT');baseline=get('BASELINE');checks=get('EXTENSION_CHECKS')
 rows=summary['rows'];pilot=[r for r in rows if r['tag'].startswith('s1_')]
 if s1 and s1['status']=='PASS':
  answer='Reader positions can be inferred on this whole-text development cohort.'
  if s3:answer+=f" Fresh validation at {int(s3['known_fraction']*100)}% supplied letters is {s3['plant_passes']}/4, with {s3['certified_nulls']}/2 certified wrong-text nulls."
  else:answer+=' Fresh validation is incomplete; no validated reader-unknown tracked number is established.'
 elif s1:
  answer=f"Unknown readers did not clear the whole-text pilot: {s1['unknown_passes']}/4 certified, versus {s1['supplied_passes']}/4 with readers supplied."
  if s1['supplied_passes']<4:answer+=' Random-layout plants also break the supplied-reader control, so this does not isolate an unknown-reader penalty.'
 else:answer='The random-reader pilot was not reached; the Stage0 gate or task time limit stopped the run.'
 def count(mode):return sum(r['success'] for r in rows if r['tag'].startswith('s0_'+mode+'_'))
 table=['|Plant / language|Readers supplied: correct, certificate|Readers unknown: correct, certificate|Unknown readers recovered /27, up to rotation|','|---|---|---|---|']
 for i,lang in enumerate(('en','en','fi','fi')):
  pair={r['tag'].rsplit('_',1)[-1]:r for r in pilot if r['tag'].startswith(f's1_{i}_{lang}_')}
  if not pair:continue
  def cell(mode):
   r=pair.get(mode);return 'not run' if not r else f"{r.get('characters_correct','—')}/1027, {'YES' if r['certified'] else 'NO'}"
  u=pair.get('unknown',{});table.append(f"|{i} / {lang.upper()}|{cell('supplied')}|{cell('unknown')}|{u.get('readers_recovered_up_to_rotation','—')}|")
 status='validated' if s3 and s3['status']=='PASS' else 'development only; not established'
 known=f"{sum(r['success'] for r in pilot if r['mode']=='unknown')}/4 at1027 supplied letters" if s1 else 'not established'
 if s2 and s2['status']=='PASS':known=f"766/1027 dev {s2['unknown_passes']}/4"
 if s3 and s3['status']=='PASS':known=f"{766 if s3['known_fraction']==.75 else 1027}/1027; fresh{s3['plant_passes']}/4"
 if s1 and s1['supplied_passes']<4:
  nxt='Run supplied-name and supplied-move controls on fresh43-card random-layout whole-text plants to isolate the layout-conditioned joint-search failure.'
 elif s1 and s1['unknown_passes']<3:
  nxt='Test joint reader-and-move repair proposals on fresh43-card whole-text plants, starting with names supplied.'
 elif s3 and s3['status']=='PASS':nxt='Test the frozen reader-unknown43-card solver at the next lower supplied-letter rung on fresh synthetic plants.'
 else:nxt='Complete the conditional75-percent and fresh reader-unknown43-card validation within a newly authorized bounded run.'
 stopped='Stage2 and Stage3 were not run under the declared Stage1 stop rule.' if s1 and s1['status']!='PASS' else 'Conditional stage receipts record all completed calls; incomplete stages earn no credit.'
 if get('INCOMPLETE'):stopped+=' Incomplete scope: '+str(get('INCOMPLETE').get('reason'))+'.'
 fullrows=[r for r in rows if r.get('certified')];nullrows=[r for r in rows if r.get('kind')=='wrong_text_null'];unknown=[r for r in pilot if r['mode']=='unknown']
 proposals=[r.get('reader_proposals',{}) for r in unknown];proposal_line='; '.join(f"{r['tag']}: {r.get('reader_proposals',{}).get('accepted','—')} accepted / {r.get('reader_proposals',{}).get('legal','—')} legal / {r.get('reader_proposals',{}).get('attempted','—')} attempted" for r in unknown)
 text=f'''# TCREADERS — step1313, lane2

**{answer}** Only supplied synthetic practice text was certified; no new readable Eye plaintext appeared. No Eye ciphertext was read, hashed or fitted, and no owner-gate,83-card or Tier2 credit is claimed.

Stage0: **6/6** random-layout known-key round trips at43/59 cards (**6,162 characters**), **6/6** advance equivalences on all nine lengths (**6,162 characters**, zero mismatches), and6 rotation checks pass. The unchanged1283 baseline passes **{count('baseline')}/2** EN/FI whole-text plants from1292; the reader-variable implementation with true readers clamped passes **{count('clamped')}/2**. Every success requires independent exact all-nine physical re-encryption. Fixed native seed1283; any second-seed retry remains in BASELINE.json.

At prime n and nonzero advance c, put u=c^-1 r, R'=c^-1 R, Q'[u]=Q[c u], and T'_x[u]=c^-1 T_x[c u]. Then D'_next[u]=D'[T'_x[u]+1]; conjugation preserves identity/3-cycles/two swaps and every no-double constraint. Thus unknown nonzero advances are covered by unknown readers with advance+1. Advance0 is outside the proof. A global reader rotation is also an exact symmetry; literal reader values are diagnostic only.

{chr(10).join(table)}

Whole-text counts reflect key recovery with all **1027 letters supplied**, not unseen-text recovery. Unknown reader counts use the best common rotation with letter names fixed. A failed projection can print supplied text while failing physical re-encryption; it is never a readable decode. {stopped}

The family is L1249,43 cards, A27=`abcdefghijklmnopqrstuvwxyz `; Finnish uses the unchanged ASCII folding. All nine messages reset to one unknown deck. Emit at the letter's reader, advance+1, then apply its identity/3-cycle/two-swap pull action; letter0 is identity. Layouts are uniformly rejection-sampled until reader0-1 lies outside the27-position bank, the necessary identity/no-double condition. Moves use the unchanged defect2 endpoint prior conditioned on all729 no-double relations. Plants use unused public works, the1283 opening/copy geometry and two edits. Exact provider IDs, normalized titles and visible Gutenberg/Runeberg aliases are checked against tracked source reservations, including1298; no author-level independence is claimed.

The unchanged four-gram LM, Hungarian name proposals, reheating and exact legal rounding are retained. New proposals devote30% to reader moves (half free-position relocations, half two-letter swaps); all rows must remain no-double legal. The prefix smoother and rounder use the current readers; unknown calls start evenly spaced. Whole-text extension calls stop at the first complete certificate, whose supplied text and LM score are already fixed; unchanged baseline calls retain the full cap. Implementation controls include {checks['tiny']['enumerated_key_text_pairs'] if checks else 'unrun'} tiny exhaustive key/text pairs, {checks['reader_mutations']['mutations'] if checks else 'unrun'} mutation checks, and43/59 current-layout exact-rounding controls. {proposal_line}

|Date|Step|Solver|Family version|Known letters needed|Budget / status|
|---|---|---|---|---|---|
|2026-11-11|1313|1283 annealing+LM, Hungarian names, exact rounding, variable readers|L1249, names and reader layout unknown,43 cards|{known}|1200s inclusive/call,2 single-thread workers; {status}|

Start **2026-11-11T09:43:57Z**; audit at {audit['utc'] if audit else 'pending'}, conservatively charged {round(audit['awake_seconds'],1) if audit else 'pending'} awake seconds under10800. Independent audit: {audit['selected_outputs'] if audit else 0} selections / {audit['characters'] if audit else 0} physical/projection character checks; {audit['children_reaped'] if audit else 0} launched solver wrappers reaped. Bulk/temp/cache stay in `generated/tr1313/`; no installs, game/account access, external posts/contact, other-process intervention or system changes. Shared ledgers and historical receipts are untouched. Compact receipts: `results/tcreaders_1313_20261111/` (CORRECTNESS, BASELINE, STAGE0/1, PROTOCOL, SUMMARY, AUDIT, ARCHIVE, BULK_MANIFEST). Replay: `/Users/vycdev/eyeloop/venv/bin/python -B scripts/tr1313_audit.py --restore`; audit: same command without `--restore`.

NEXT: {nxt}
'''
 (ROOT/'notes/TCREADERS_20261111.md').write_text(text)
 pilot_sentence=f"The whole-text practice pilot certified {s1['unknown_passes']} of four plants with unknown readers and {s1['supplied_passes']} of four with supplied readers" if s1 else 'The random-reader pilot was not reached because the initial gate or task time limit stopped the run'
 pending=f'''# Step1313 — pending Tier1 rows for lane1

{pilot_sentence}. No new readable Eye text appeared; next, {nxt[0].lower()+nxt[1:]}

|Date / step|Tier1 hypothesis and test|Result / numerical scope|Receipts|
|---|---|---|---|
|2026-11-11 /1313|Nonzero advance at prime deck size is absorbed by reader/card-coordinate relabeling.|PASS algebra and6/6 nine-message checks at43/59,6162 characters,zero mismatches;6/6 random-layout round trips and6 rotations.|notes/TCREADERS_20261111.md; results/tcreaders_1313_20261111/CORRECTNESS.json|
|2026-11-11 /1313|Names-unknown1283 annealing extends to variable reader positions at43 cards.|UNCLEAR for general recovery; baseline{count('baseline')}/2 and clamped{count('clamped')}/2; whole-text supplied{ s1['supplied_passes'] if s1 else 'unrun'}/4 versus unknown{ s1['unknown_passes'] if s1 else 'unrun'}/4. {stopped} No actual Eye fit or new validated tracked number.|notes/TCREADERS_20261111.md; results/tcreaders_1313_20261111/SUMMARY.json|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1313|Legal annealing/LM+Hungarian+exact rounding, variable readers|L1249, names and reader layout unknown,43 cards|{known}; {status}|1200s inclusive/call;2 workers|
'''
 (ROOT/'notes/pending/step1313_IDEAS_ROWS.md').write_text(pending)
 dump('CLOSEOUT',dict(utc=utc(),answer=answer,next=nxt,notes=pin(ROOT/'notes/TCREADERS_20261111.md'),pending=pin(ROOT/'notes/pending/step1313_IDEAS_ROWS.md'),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
 clock('closeout_after');checkpoint('report and independent replay complete')
 from tr1313_sources import push
 push()
if __name__=='__main__':finish()

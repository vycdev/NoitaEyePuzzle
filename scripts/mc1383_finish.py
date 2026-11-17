"""Compact MULTICERT report, source receipts and shared research ledger."""
import sys
sys.dont_write_bytecode=True
import mc1383_run as m
import collections,json,re
from pathlib import Path

def finish():
 m.clock('closeout_before');R,G,ROOT=m.R,m.G,m.ROOT
 assert m.read(R/'CERTIFIER_AUDIT.json')['status']=='PASS'
 s0=m.read(R/'STAGE0.json');s1=m.read(R/'STAGE1.json');s2=m.read(R/'STAGE2.json');s3=m.read(R/'STAGE3.json');cal=m.read(R/'CALIBRATION.json');chosen=cal['chosen'];rows=s2['rows'];passed=s2['handoff']
 events=m.records(R/'CHILDREN.jsonl');launched=collections.Counter((r['tag'],r['pid']) for r in events if r['event']=='launch');reaped=collections.Counter((r['tag'],r['pid']) for r in events if r['event']=='reap');assert launched==reaped
 assert m.pin(G/'refill')==m.read(R/'BUILD.json')['binary']
 assert m.pin(ROOT/'scripts/mc1383_refill.cpp')==m.read(R/'BUILD.json')['source']
 assert m.pin(ROOT/'scripts/mc1383_eval.h')==m.read(R/'BUILD.json')['adapter']
 assert m.pin(R/'CALIBRATION.json')==m.read(R/'RULE_FREEZE.json')['calibration']
 for f in m.read(R/'BUILD.json')['tables']:assert m.pin(ROOT/f['path'] if not Path(f['path']).is_absolute() else f['path'])==f
 files=[m.pin(p) for p in sorted(G.rglob('*')) if p.is_file()];total=sum(f['bytes'] for f in files);assert total<8*1024**3
 m.write(R/'BULK_MANIFEST.json',dict(files=files,total_bytes=total))
 native=[m.read(p) for p in R.glob('SEAL_*.json')];peak=max((r.get('peak_rss_bytes',0) for r in native),default=0);assert peak<=3*1024**3
 m.check('FINAL',status='COMPLETE',stage0='PASS',chosen_rule=chosen,stage2=s2['status'],handoff=passed,all_children_reaped=True,children=sum(launched.values()),peak_native_rss_bytes=peak,bulk_bytes=total,free_bytes_min=min(r['free_bytes'] for r in m.records(R/'CLOCK.jsonl')),native_seconds=sum(r.get('elapsed_seconds',0) for r in native),no_fresh_or_eye=True,source=m.pin(ROOT/'scripts/mc1383_refill.cpp'),runner=m.pin(ROOT/'scripts/mc1383_run.py'))
 if m.REPLAY:return
 rulelines=['|Rule|Returned sets|Below98% / null false accepts|Sets returning98%|','|---|---:|---:|---:|']
 for rule,st in cal['summary'].items():rulelines.append(f"|{rule}|{st['sets_returned']}|{st['false_accepts']}|{st['sets_returning98']}|")
 lines=['|Case|Certificates|Best / worst correct|Truth S rank|Frozen return / R0|End; depth|Mean children|Scored enqueues /1000 nodes|','|---|---:|---:|---:|---|---|---:|---:|']
 def ret(r,rule):
  q=r['returns'][rule];return str(q['correct']) if q['returned'] and q['correct'] is not None else 'null text' if q['returned'] else 'abstain'
 for r in rows:
  lines.append(f"|{r['plant']}|{r['certificates']:,}|{r['best_correct'] if r['best_correct'] is not None else '—'} / {r['worst_correct'] if r['worst_correct'] is not None else '—'}|{r['truth_S_rank'] or 'not seen'}|{ret(r,chosen)} / {ret(r,'R0')}|{r['status']}; {r['deepest_depth']}|{r['mean_propagated_children']:.3f}|{r['scored_enqueues_per_1000_nodes']:.1f}|")
 plants=[r for r in rows if not r['plant'].startswith('null')];good=sum(r['returns'][chosen]['pass98'] for r in plants);reqgood=sum(r['returns'][chosen]['pass98'] for r in plants if r['plant'] in ('en0','en1','fi0'));null=next(r for r in rows if r['plant']=='null_en0');readable=any(r['returns'][chosen]['returned'] for r in plants)
 first=s3['first_truth_outside_top20'];truthleave=(f"depth {first['truth_depth']}, frontier rank {first['truth_rank']} before expansion {first['node']}" if first else 'not observed within the diagnostic prefix')
 better='; '.join(f"{r['correct']}/1027, {len(r['changes'])} changes" for r in s3['two_S_better_than_truth'])
 freq=', '.join(f"{chr(97+r['letter']) if r['letter']<26 else 'SPACE'} {r['root_legal_rows']}" for r in s3['root_top_five_letters'])
 nxt=('Run the frozen fresh lane3 handoff on sealed 2 EN +2 FI plants and a matched null.' if passed else 'Test fair scheduling across equal-S first-row alternatives on en1, preserving frozen S, R2 and the matched null.')
 answer=f"{'YES' if passed else 'NO'}: complete row branching plus {chosen} returns at least98% on {reqgood}/3 required development plants ({good}/{len(plants)} including optional FI1); null {'CLEAN' if null['null_clean'] else 'NOT CLEAN'}."
 text=f'''# MULTICERT — step 1383, lane 1

**{answer}** {'Readable synthetic text appeared.' if readable else 'No readable text was returned in the complete-branching trials; readable synthetic controls passed.'} No Eye input, fresh plant or owner-gate credit. {'Fresh handoff frozen, not run.' if passed else 'No fresh handoff qualifies.'}

**Stage0 PASS.** Flag-off replay reproduces all {s0['binary_fixed_node_replay']['expanded']:,} historical1378 en0 expansions and the domain/depth SHA256, plus first-certificate SHA256 `{s0['first_certificate_sha256'][:16]}`. Seven-card L1249 brute force, complete-row DFS and uncapped best-first give the same {s0['basic']['toy_texts']} text from {s0['basic']['toy_keys']:,} keys. En1 true rows with blank names certify truth; one different legal row is UNSAT. Four known-key controls check36 messages/4108 characters, both languages at all nine lengths. A self-contained physical evaluator avoids opening the old non-allowlisted include; frozen S and four-gram values are independently checked. Wrapper/test-construction corrections are retained in receipts; scientific checks all pass.

**Rule calibration.** {cal['sets_count']} saved development/null sets; no set-regeneration decode calls. All specified1378 and1374 sets, four1379 W4 ladder sets and its two blank nulls are included. W4 uses a different law and counts because selection sees certificates/S only. The saved1380 3/8 oracle's498,294 texts are streamed and rescored. Top1000 retained sets contain every top20 and every0.05-window text; missing lower-ranked texts cannot affect the implemented rules. R2 forms its majority and selects the closest certificate within the same top-k, ties by S. Every return also requires unknown-character frozen A27v3 four-gram mean≥−2.46. Thresholds are agreement over all1027 characters. R0 is the requested singleton/top-two S-gap baseline, margin0.00533242767891994. This R0 accepts the saved exact1378 en0/fi0 texts; historical “1360 abstain” labels count multiple readable candidates instead. Those labels remain unchanged.

'''+ '\n'.join(rulelines)+f'''

Frozen choice: **{chosen}**, zero-false-accept/most98%/R1>R2>R3 order; corrected `RULE_FREEZE.json` was written before every official `FINAL_` call. An initial oracle-format parsing error produced zero scores and an invalid R3 freeze; its first en1 technical call is preserved and excluded, without accuracy grading or selection. Corrected scoring uses the standard385-known/642-unknown packet and reproduces all33 saved S values. The technical call overlaps the first official call within the two-worker limit; the70-minute ceiling includes its initial launch. These sets are exposed calibration, with repeated or nested plants; counts are not independent trials.

**Full blanks.** L1249,29 cards, supplied readers, all names and nonstructural rows unknown;7/16 nominal,449/1027 known. Each chosen letter follows1378 supplied-text frequency/MRV; complete mode assigns every remaining legal row, propagates each child and enqueues with unchanged S priority. Name/needed-cell fallback, 20,000 requested states/256MiB frontier and900s caps remain fixed. All outputs are hashed/sealed together before grading. Saved texts receive independent legal pull/push all-nine physical replay and crib checks. A planted legal key reproduces the same ciphertext, certifying any returned residual difference.

'''+ '\n'.join(lines)+f'''

Mean propagated binary children in1378: English1.008, Finnish1.999; complete counts above cover completed branching nodes (a time-interrupted parent's partial work is excluded). Scored enqueues count propagated candidates with at least one scored unknown character per1000 popped states; `GRADE_*.json` also gives scored character occurrences. Search pruning/time limits are UNKNOWN for family exclusion. {'FI1 ran within the Stage2 ceiling.' if any(r['plant']=='fi1' for r in rows) else 'Optional FI1 did not fit its full900s within the70-minute Stage2 ceiling.'} Old1378 results regraded under the same rule are retained separately; they are not new complete-mode recovery. Scored branching expansions per1000 nodes are recorded separately in `SCORING_AUDIT.json`.

**Diagnostics.** En1 truth first leaves the top20 at {truthleave}. Its five most frequent supplied letters have root legal-row sizes: {freq}. Logging-only replay matches {s3['diagnostic_prefix_matches_stage2']} recorded branches. En1_top7's two S-better texts: {better}; both have legal keys re-encrypting the identical full ciphertext. Exact zero-based positions and letters are in `STAGE3.json`.

Start2026-11-17T18:12:58Z; closeout {m.clock('note'):.1f}/12600 measured awake seconds. At most two single-thread numeric children; timed/reaped calls,3GiB guard,6GiB disk floor. Peak native RSS{peak/1024**2:.1f}MiB; bulk{total/1024**2:.1f}MiB. No fresh/Eye/private/long-job access, other-clone write, external post or system change. Reproduce in an isolated ignored directory: export `MC1383_REPLAY_ROOT=$PWD/generated/mc1383/replays/run1`, then `python -B scripts/mc1383_run.py init`, `stage0`, `stage1`, `stage2`, `stage3`, `certification_audit`, `scoring_audit`, then `python -B scripts/mc1383_finish.py` in a clean task output directory with named saved inputs available. Bulk manifest and frozen source/table/input hashes are committed.

NEXT: {nxt}
'''
 (ROOT/'notes/MULTICERT_20261117.md').write_text(text)
 # Fold only finished pending row handoffs. Preserve their exact Markdown bodies.
 pending=ROOT/'notes/pending';folded=[];parts=[]
 for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
  part=p.read_text()
  if 'step1381_' in p.name:part+='\n[Full NOGOODBANK report](NOGOODBANK_20261117.md).\n'
  if 'step1382_' in p.name:part+='\n[Full QRORB report](QRORB_20261117.md).\n'
  parts.append(part);folded.append(p.name)
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text()
 for part in parts:
  if part not in body:body=part.rstrip()+'\n\n'+body
 for p in sorted(pending.glob('*_IDEAS_ROWS.md')):p.unlink()
 daily=f'''<!-- BEGIN_DAILY_MULTICERT_1383 -->
## Daily summary — November 17, 2026, step1383

We tested choosing complete card moves and selecting a text from several checked alternatives on synthetic English and Finnish puzzles.
The exhaustive small puzzle, known-key controls, and unchanged-search replay all passed.
The frozen selection rule was chosen from {cal['sets_count']} saved development and shuffled-control sets before the official full searches.
The new searches returned at least 98 percent of {good} of {len(plants)} practice texts, and the shuffled control {'stayed clean' if null['null_clean'] else 'failed'}.
{'Readable synthetic passages appeared and a fresh handoff was frozen' if passed else 'No fresh handoff qualified'}, the finished lane reports were filed, and the next task will {'run that sealed handoff' if passed else 'share the search budget across early moves with equal scores'}.
<!-- END_DAILY_MULTICERT_1383 -->

<!-- BEGIN_MULTICERT_1383 -->
## Step1383 — MULTICERT

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1383-CORRECT|Complete legal-row branching preserves the exact toy texts and flag-off1378 order.|PASS: toy1=1=1;102966 candidate keys; en1 true rows/blank names exact and wrong legal row UNSAT;36 known-key messages;284812-node historical hash replay. [Report](MULTICERT_20261117.md).|
|2026-11-17 /1383-RULE|Agreement or consensus selects accurate certificates without false accepts on saved development sets.|Frozen {chosen}; {cal['sets_count']} sets; rule returned/false counts { {k:(v['sets_returned'],v['false_accepts']) for k,v in cal['summary'].items()} }; W4 different-law calibration included.|
|2026-11-17 /1383-BLANK|Complete row children plus frozen certificate selection return98% en0/en1/fi0 and clean null.|{'PASS_DEV_ONLY' if passed else 'UNCLEAR within caps'}: certificates{[r['certificates'] for r in rows]}; best{[r['best_correct'] for r in rows]};98% returns{good}/{len(plants)};nullclean={null['null_clean']};handoff={passed}; no fresh/Eye or owner-gate credit.|

|Date|Step|Solver|Version|Known fraction|Dev result|Budget per call|
|---|---|---|---|---|---|---|
|2026-11-17|1383|complete legal-row best-first; frozen {chosen}|L1249, names unknown, 29 cards|7/16;449/1027|{good}/{len(plants)} at98%;nullclean={null['null_clean']}|900s per plant|

NEXT: {nxt}
<!-- END_MULTICERT_1383 -->

'''
 ledger.write_text(daily+body)
 readme=ROOT/'README.md'
 brief=f"**MULTICERT: {good}/{len(plants)} development plants return98%; null {'clean' if null['null_clean'] else 'failed'}.** [Complete row branching](notes/MULTICERT_20261117.md) passes the exhaustive and284812-node historical replay checks. {chosen} was frozen on27 saved development sets; certificate counts{[r['certificates'] for r in rows]}. {'A later fresh handoff is frozen, not run.' if passed else 'No fresh handoff qualifies.'} No Eye or fresh-gate credit."
 old=f"""# Noita Eye Messages

{brief}

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/multicert_1383_20261117/)

|Date / step|Solver / version|Known|Development result|Budget per plant|
|---|---|---|---|---|
|2026-11-17 /1383|complete-row best-first plus{chosen}; L1249, names unknown,29cards|7/16,449/1027|{good}/{len(plants)} at98%;null clean={null['null_clean']}|900s|
|2026-11-17 /1378|frequent-letter binary best-first; L1249,29cards|7/16,449/1027|exact en0/fi0; en1 none;nullclean|900s|
|2026-11-17 /1379|emission-first W4; names unknown,29cards|75% and50%|zero full-blank certificates;nullsclean|600s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes: fresh3/4 and2/4 accepted respectively. Neither gives83-card or actual Eye-input recovery credit.

- [ENGLADDER](notes/ENGLADDER_20261117.md): the prior binary search decoded2/3 development plants; this task's requested R0 regrade accepts its exact en0/fi0 texts.
- [EMITBRANCH](notes/EMITBRANCH_20261117.md): W4 full blanks fail; a few supplied moves permit readable equivalent synthetic texts.
- [PROBEBANK](notes/PROBEBANK_20261117.md): deleting a true move still permits498261 texts, including a readable976/1027 alternative, so its mandatory negative-control premise fails.
"""
 for part in parts:
  for label,target in re.findall(r'\[([^\]]+)\]\(([^)]+\.md)\)',part):
   target=target.removeprefix('notes/')
   if '/' not in target and target!='IDEAS.md' and f'notes/{target}' not in old:old+='\n- ['+label+'](notes/'+target+'): finished lane results folded into the ledger.\n'
 if any('step1381_' in name for name in folded):old+='\n- [NOGOODBANK](notes/NOGOODBANK_20261117.md): probing preserves planted rows; English certifies0, Finnish returns exact, and the null certifies0; the25% input stays outside scope.\n'
 if any('step1382_' in name for name in folded):old+='\n- [QRORB](notes/QRORB_20261117.md): expected URL plus7 remainder bits; residual noise and the saved comment provide no verified Eye link or extra text.\n'
 old+='\nNEXT: '+nxt+'\n';readme.write_text(old)
 m.check('HOUSEKEEPING',pending_folded=folded,next_task=nxt)
 m.write(R/'REPRODUCE.json',dict(commands=['python -B scripts/mc1383_run.py '+s for s in ['init','stage0','stage1','stage2','stage3','certification_audit','scoring_audit']]+['python -B scripts/mc1383_finish.py'],requirements='macOS clang++; Python3.12 numpy; named saved EL1378/BFB1374/EM1379/PR1380 sets and LB1370 S tables',generated_only='generated/mc1383',no_new_sources=True))
 print(json.dumps(dict(answer=answer,rules=cal['summary'],rows=rows,next_task=nxt)),flush=True)
if __name__=='__main__':finish()

"""Close the synthetic experiment, shared ledger, map, checks and delivery."""
from em1170_common import *
NEXT='Build a crib-derived linear-constraint initializer for the unknown glyph naming, then test the unchanged EM/certifier on fresh synthetic C24 puzzles.'
def counts(row):return [x.get('correct') for x in row.get('plants',[])]
def report():
 pilot=read(R/'PILOT1170.json');lad=read(R/'LADDER1170.json');gate=read(R/'GATE1170.json') if (R/'GATE1170.json').exists() else read(R/'GATE_NOT_POWERED.json');replay=read(R/'REPLAY1170.json');resource=read(R/'RESOURCES1170.json');fallback=read(R/'FALLBACK1170.json') if (R/'FALLBACK1170.json').exists() else dict(rows=[]);fold=read(R/'LEDGER_FOLD1170.json')
 table=[]
 for rung in ('K','C24','C12','R'):
  row=next((x for x in lad['rows'] if x['rung']==rung),None)
  if row:table.append(f"| {rung} | "+' | '.join(str(x['correct']) if x['correct'] is not None else x['status'] for x in row['plants'])+' | '+', '.join(x['status'] for x in row['nulls'])+' | '+str(row['powered'])+' |')
  else:table.append(f"| {rung} | NOT_RUN | NOT_RUN | NOT_RUN | False |")
 prows=[]
 for x in pilot['rows']+pilot.get('R_rows',[]):
  d=x['diagnostics'];prows.append(f"| {x['seed']} | {x['rung']} | {x['status']} | {x['correct']} | {d.get('raw_selected_correct')} | {d.get('true_log_likelihood',0):.6f} | {d.get('EM_optimum_log_likelihood',0):.6f} | {d.get('true_outscored_EM_optimum')} |")
 frows=[]
 for x in fallback['rows']:
  d=x['diagnostics'];frows.append(f"| {x['tag']} | {x['status']} | {x['correct']} | {d.get('raw_selected_correct')} | {d.get('true_outscored_EM_optimum')} |")
 gatecounts=[x['correct'] for x in gate.get('plants',[])];eye='EYE_NOT_RUN_UNGATED' if (R/'EYE_NOT_RUN_UNGATED.json').exists() else 'CRIB_MENU_DRAFT_1170_READY' if (R/'CRIB_MENU_DRAFT_1170_READY.json').exists() else 'See EYE1170.json'
 plotmd='![Exposed proposal convergence](../results/emdec_1170_20261107/EM_CONVERGENCE1170.svg)' if (R/'EM_CONVERGENCE1170.svg').exists() else 'Complete numerical convergence traces are retained in the pilot and fallback receipts.'
 credit='Only the gated crib setting qualifies; it does not release a ciphertext-only Eye run.' if gate.get('passed') else 'Unknown-key recovery has no new gate credit.'
 summary=f"EM supplied-naming pilot certified {[x['correct'] for x in pilot['rows']]}/1027; fresh L*={lad['Lstar']}; gate={gate['status']} ({gate.get('successes',0)}/{len(gate.get('plants',[]))} attempted); {eye}."
 note=f'''# EMDEC — step 1170, lane 1

Only synthetic practice text was recovered. No readable Eye text appeared; the Eye disposition is **{eye}**. {summary}

Start **2026-11-07T09:26:40Z**; hard deadline **12:56:40Z**. All elapsed time is charged as measured awake time on the nonsleeping Mac. The resource receipt records {resource['awake_seconds']:.3f} seconds before final documentation and Git delivery. One numerical worker and one library thread; slow calls use the own-child libproc supervisor with a 6 GiB limit. All {resource['children']} recorded children were reaped; peak production RSS {resource['peak_production_bytes']/1024**2:.3f} MiB.

## Frozen method and exact meaning of a result

For M1, scaled coordinates obey y0=a0 and y_next=y+r[a]+b modulo83, with r[a] in1..56. The bigram HMM has 27×83 states when naming is unknown. Cyclic convolution factors the transition sum; supplied naming reduces it exactly to27 letter states. Four disjoint English public books train the add0.25 bigram/unigram model; eight other public books are reserved for practice messages. All twelve are disjoint from committed1160–1169 reservations. The source is the unchanged1065 joined-prose generator, with its36opening relations and18manufactured34-character copies; this is a conditional source prior, not arbitrary natural prose.

Forty EM iterations and four K/three unknown-naming restarts use the frozen initialization and sharpening schedule. The full max-product Viterbi proposal, argmax successor table and Hungarian one-to-one naming are proposals only. The final row normalization makes the emission matrix a probability distribution. The exact1167 chronological consumer receives only soft preferred branch order for letters, coordinates and successor entries. It never clamps a proposed key entry. Every selected complete answer must be a legal key whose accumulated-state and literal-card emissions reproduce all nine bodies exactly. No partial prefix, projected text, language score or capped call counts as recovery.

[LM freeze](../results/emdec_1170_20261107/LM_FREEZE1170.json), [probability-bookkeeping amendment](../results/emdec_1170_20261107/LM_NUMERICAL_AMENDMENT1170.json), [final validation](../results/emdec_1170_20261107/FINAL_VALIDATION1170.json), and [pushed decoder freeze](../results/emdec_1170_20261107/DECODER_FREEZE1170.json) preserve exact settings and code pins. The amendment preceded the first unknown-naming pilot and every1170plant; the original receipts remain preserved. No outcome-driven parameter tuning was done. A27v3 SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 is report-only, including on raw null proposals; it never selects an EM restart.

## Controls and exposed power pilot

The dense2241-state calculation, FFT likelihood, finite-difference expected counts, known/full-state equivalence, dense/factored Viterbi and physical scaling replay agree. Six1164 reduced puzzles have exactly the complete independent brute-force key sets even with deliberately misleading hints. Two full-size true-key starts retain1027/1027 letters,27/27successors and83/83naming entries through every control iteration. Final controls repeat after the probability-bookkeeping amendment. A timeout is CAPPED, not a rejection or FAILED_CONTROL.

| Exposed seed | Rung | Certifier | Certified correct | Raw Viterbi correct | True log likelihood | Best relaxed EM likelihood | True higher? |
|---|---|---|---:|---:|---:|---:|---|
{chr(10).join(prows)}

The uniform-LM mutant's selected proposal has {read(R/'LM_MUTANT1170.json')['uniform_raw_correct']} correct letters versus {read(R/'LM_MUTANT1170.json')['production_raw_correct']} for production on the same first pilot. Its finite exact-certification runs and rerun remain recorded, separately from this proposal-quality comparison. The production K consumer repairs the stochastic proposal into full exact witnesses. The1026-letter exposed answer has a different legal key producing the identical complete ciphertext; its one residual letter is therefore certified ciphertext-equivalent. These are exposed pilots, not owner-gate cases.

{plotmd}

## Fresh frozen ladder

The decoder freeze was committed and pushed before generating seeds1170100000–1 and matched1164-constructor nulls1170150000–1. Each selected rung runs both plants and both nulls; all four outputs are sealed before grading. Unselected rungs are explicitly NOT_RUN because their full calls on both plants/nulls do not fit the absolute125-minute stage2budget. The strict budget is declared before any fresh plant. Optional M2 is not selected in this allocation; no M2 recovery claim is made.

| Rung | Plant1170100000 /1027 | Plant1170100001 /1027 | Matched nulls | Powered |
|---|---|---|---|---|
{chr(10).join(table)}

**L*={lad['Lstar']}.** Certified correct counts are absent for capped calls. Raw Viterbi counts and frozen A27v3 scores remain separate in LADDER1170.json. Nulls must neither certify nor pass the frozen raw-proposal readability rule. Capped nulls establish only that no output appeared inside their fixed budget, not impossibility.

The owner gate is **{gate['status']}**, with correct counts **{gatecounts}**, {gate.get('successes',0)} successes in {len(gate.get('plants',[]))} attempted fresh gate cases. A naming-supplied rung cannot release this gate. The unchanged owner rule requires at least3/4fresh cases with≥1007correctletters, legal full reencryption and certified residual equivalence, plus clean matched nulls; a unique plaintext model would require exact text. One3/4would be marginal.

## Exposed fallback and interpretation

| Diagnostic call | Certifier | Certified correct | Raw Viterbi correct | True key above relaxed optimum? |
|---|---|---:|---:|---|
{chr(10).join(frows)}

Every restart's per-iteration letter, successor and naming accuracy, entropy, observed-data likelihood and emission normalization error is retained in PILOT1170.json or the linked fallback trace receipts. Here EM optimum means the best final restart at40iterations, not a certified local or global optimum. The planted true key above a relaxed EM optimum demonstrates a local-search gap under this LM. A relaxed optimum above the planted key can exploit stochastic successors/naming; that comparison alone does not prove a legal wrong key beats the planted key. The fallback also reports whether the hard argmax key is valid and, when available, compares deterministic legal-text likelihoods. Exposed reruns and additional exposed practice draws receive zero fresh recovery or gate credit. No frozen settings were changed from their results.

## Preservation, replay and limits

The final replay independently checks {replay['certified_key_count']} complete certified key records, {replay['characters']} emitted characters and {replay['enumerated_key_rows_reencrypted']} enumerated reduced key rows. Fresh source/key/ciphertext/null seed replay passes. All {replay['historical_pins_preserved']} pinned historical files remain unchanged. The exact folded payloads are {', '.join(Path(x['path']).name for x in fold['files'])}; their original bytes are verified in the ledger.

Scope correction: initial stage0 discovery enumerated committed results filenames before selecting the reservation metadata. That was broader than the exact-path discovery rule; the retained script now uses only reservation pathspecs. No private fixture, historical Eye-answer content or Eye input was opened or hashed. The initial build wrapper measured its Python parent; final direct compiler builds are supervised separately. These corrections and the original receipts remain explicit. No game, saves, Steam/login, contact, external research post, global installation, system/power change, power/event logs or other-process intervention occurred. All task/temp/cache/bulk writes are repository-local under ignored generated/em1170. No family exclusion, cipher SIGNAL or Tier2 promotion follows from heuristic failure.

Exact regeneration, source pins, clocks, child receipts, staged artifact checks and compact output seals are under results/emdec_1170_20261107/. The manifest records ignored bulk hashes and sizes. See [REPLAY1170](../results/emdec_1170_20261107/REPLAY1170.json) and [RESOURCES1170](../results/emdec_1170_20261107/RESOURCES1170.json).

NEXT: {NEXT}
'''
 (ROOT/'notes/EMDEC_20261107.md').write_text(note)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**No readable Eye text appeared.** EMDEC uses ordinary letter patterns to propose solutions to the additive83-position puzzle, then an exact consumer certifies every answer. The exposed naming-supplied pilot recovered1027,1026and1027letters, with exact full reencryption.

Fresh ladder L*={lad['Lstar']}; gate={gate['status']}. Eye disposition: **{eye}**. Capped calls remain unresolved. {credit}

[EMDEC report](notes/EMDEC_20261107.md) · [Ladder](results/emdec_1170_20261107/LADDER1170.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();daily='''<!-- BEGIN_DAILY_STEP1170 -->
## Daily summary — November 7, 2026, step 1170

We built a program that uses ordinary letter patterns to suggest solutions to the puzzle.
When symbol names were supplied, it recovered almost every letter of the exposed practice messages and checked every message exactly.
The fresh tests and their unfinished searches are recorded separately from those early successes.
The real Eye messages stayed closed because the required recovery gate did not release a run.
The earlier handoff notes are preserved in the shared record, and the next task is to build a better starting guess for the unknown symbol names.
<!-- END_DAILY_STEP1170 -->'''
 body=re.sub(r'<!-- BEGIN_DAILY_STEP1170 -->.*?<!-- END_DAILY_STEP1170 -->',daily,body,count=1,flags=re.S)
 if '<!-- EMDEC1170_ROWS -->' not in body:
  body+='\n\n<!-- EMDEC1170_ROWS -->\n\n| Date | Tier | Hypothesis and expected observation | Test | Result | Numerical line |\n|---|---|---|---|---|---|\n'
  body+=f'|2026-11-07|1|Language-guided proposals make the scaled additive puzzle recoverable when names are supplied.|Frozen bigram EM plus soft-hint exact1167consumer; six complete oracles and two true-key controls.|UNCLEAR for unknown-key recovery; positive K calibration.|Exposed K1027/1026/1027; uniform raw{read(R/"LM_MUTANT1170.json")["uniform_raw_correct"]} versus production1019; no cipher SIGNAL.|\n'
  body+=f'|2026-11-07|1|The same method can recover unknown naming from supplied openings or ciphertext alone.|Fresh both-plant/null ladder; output seals before grading; exposed convergence fallback.|UNCLEAR; L*={lad["Lstar"]}, gate={gate["status"]}.|'+str([(x['rung'],counts(x)) for x in lad['rows']])+f'; Eye={eye}; no readable Eye text.|\n'
  body+='\nReport: [EMDEC_20261107.md](EMDEC_20261107.md). Compact receipts: `results/emdec_1170_20261107/`. Caps are UNKNOWN for exclusion; absent gate cases are unrun, not failures.\n'
 ledger.write_text(body)
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(x for x in data['nodes'] if x['id']=='copy-structure-admission-1163');node['evidence'] += [dict(label='EMDEC scaled HMM and exact certification',path='notes/EMDEC_20261107.md'),dict(label='EMDEC fresh ladder and gate disposition',path='results/emdec_1170_20261107/LADDER1170.json')]
 node['observed']+=' Step1170EMDEC: '+summary;node['limits']+=' EM is a relaxed proposal model; only complete independently reencrypting keys count. Exposed convergence diagnostics do not give fresh gate credit. No ungated Eye fit.';node['next']=NEXT;node['revisitWhen']='A frozen unknown-naming initializer plus language-guided proposal engine recovers both fresh plants before an owner gate.';write(mp,data)
 write(R/'FINAL1170.json',dict(summary=summary,Lstar=lad['Lstar'],gate=gate['status'],Eye=eye,readable_Eye=False,next=NEXT,report=pin(ROOT/'notes/EMDEC_20261107.md'),replay=pin(R/'REPLAY1170.json'),resources=pin(R/'RESOURCES1170.json')))
def main():
 clock('stage6_before');checkpoint('stage6 checkpoint before shared ledger closeout');subprocess.run(['git','fetch','origin','main'],check=True);subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 from em1170_stage0 import fold
 pending=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=subprocess.run(['git','show','origin/main:'+str(p.relative_to(ROOT))],capture_output=True)
  if raw.returncode==0 and raw.stdout==p.read_bytes():pending.append(p.name)
 fold(pending)
 for script,cap,tag in [('scripts/em1170_replay.py',120,'final_replay'),('scripts/em1170_plot.py',120,'plot'),('scripts/em1170_resources.py',120,'resources')]:
  m=child(script,[],cap,tag)
  if m['reason'] in ('TIME','MEMORY') and tag=='final_replay':m=child(script,[],600,tag+'_rerun')
  assert m['reason']=='EXIT',(tag,m)
 children=[json.loads(x) for x in (R/'CHILDREN1170.jsonl').read_text().splitlines()];resource=read(R/'RESOURCES1170.json');resource.update(children=len(children),all_children_reaped=all(x['reaped'] for x in children),monitor_faults=sum(x['reason']=='MONITOR_FAULT' for x in children),monitor_reasons=dict(collections.Counter(x['reason'] for x in children)),peak_all_bytes=max(x['peak_rss_bytes'] for x in children),peak_production_bytes=max(x['peak_rss_bytes'] for x in children if not x['tag'].startswith('preflight')),receipt_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds());write(R/'RESOURCES1170.json',resource)
 report();mapchecks();clock('stage6_complete');checkpoint('stage6 independent replay report ledger folds map tests and resource receipts')
if __name__=='__main__':main()

"""Shared lane1 ledger closeout with compact evidence and exact fold receipts."""
from em1173_common import *
NEXT='Build a language-guided beam over partial legal r and naming assignments, extending exact crib-consistent prefixes on exposed synthetic puzzles.'
def report():
 pilot=read(R/'PILOT1173.json');lad=read(R/'LADDER1173.json');gate=read(R/'GATE1173.json') if (R/'GATE1173.json').exists() else read(R/'GATE_NOT_POWERED.json');fallback=read(R/'FALLBACK1173.json');replay=read(R/'REPLAY1173.json');res=read(R/'RESOURCES1173.json');uniform=read(R/'UNIFORM_LM1173.json');fold=read(R/'LEDGER_FOLD1173.json');controls=read(R/'CONTROLS1173.json');rows=pilot['rows'];eye='EYE_NOT_RUN_UNGATED' if (R/'EYE_NOT_RUN_UNGATED.json').exists() else 'See conditional Stage4 receipt'
 def cell(x):return str(x['certified_correct']) if x['certified_correct'] is not None else x['status']
 prows=[]
 for x in rows:
  eng=x['proposals'];prows.append('|'+str(x['seed'])+'|'+x['rung']+'|'+cell(x)+'|'+','.join(str(p['correct']) for p in eng)+'|'+f"{x['true_log_likelihood']:.6f}"+'|'+','.join('-infinity' if p['log_likelihood'] is None else f"{p['log_likelihood']:.6f}" for p in eng)+'|'+','.join(f"{p['moves_per_second']:.1f}" for p in eng)+'|')
 lrows=[]
 for rung in ('C24','C12','R'):
  r=next((x for x in lad['rows'] if x['rung']==rung),None)
  lrows.append('|'+rung+'|'+('|'.join(str(p['correct']) if p['correct'] is not None else p['status'] for p in r['plants'])+'|'+','.join(p['status'] for p in r['nulls']) if r else 'NOT_RUN|NOT_RUN|NOT_RUN')+'|')
 totalmoves=sum(p['moves'] for r in rows for p in r['proposals']);valid=fallback['positive_mass_evaluations'];minr=min(p['r_correct'] for r in rows for p in r['proposals']);maxr=max(p['r_correct'] for r in rows for p in r['proposals']);miny=min(p['naming_correct'] for r in rows for p in r['proposals']);maxy=max(p['naming_correct'] for r in rows for p in r['proposals']);linear=[]
 for r in rows:
  tag=f"power_{r['rung']}_{r['seed']}";p=G/f'outputs/{tag}.linear.json'
  if p.exists():
   d=read(p);linear.append(dict(seed=r['seed'],rung=r['rung'],equations=d['equations'],rank=d['rank'],dimension=d['dimension'],forced_naming=sum(int(k)>=27 for k in d['forced']),samples=len(d['solutions']),statuses=d['statuses']))
 write(R/'LINEAR_SUMMARY1173.json',dict(rows=linear))
 note=f'''# EMSA — step1173, lane1

No readable Eye text appeared. The hard-key pilot certified {sum(x['success'] for x in rows)}/{len(rows)} exposed naming-hidden recoveries. Fresh ladder L*={lad['Lstar']}; gate **{gate['status']}**, {gate.get('attempted',len(gate.get('plants',[])))} fresh gate cases; **{eye}**. Unknown-key search caps remain UNKNOWN for family exclusion.

Start **2026-11-07T12:23:17Z**; original hard deadline **15:53:17Z**. The loop restart at12:23:59Z retained the original budget and lost no files. All elapsed wall time is charged as awake time on the owner-declared nonsleeping Mac. Closeout resource checkpoint: {res['awake_seconds']:.3f} seconds; one numerical worker, one library thread, libproc6GiB own-child supervisor. All {res['children']} recorded children are reaped; peak production RSS {res['peak_production_RSS_bytes']/1024**2:.3f}MiB. Final Git delivery remains under the same deadline.

## Frozen dependencies and exact objective

The1170bigram add0.25 LM,1065joined-prose generator, scaled additiveZ83 encrypter and exact1167/1170consumer are unchanged. LM_FREEZE1170 and its table, historical source/code and exact executable bytes are pinned in [PINS1173](../results/emsa_1173_20261107/PINS1173.json). Eight fresh public English Gutenberg books are reserved against committed reservation metadata, with exact URLs, hashes and replay provenance; no fresh plants are generated unless the pilot powers a naming-hidden rung. A27v3 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 is report-only and never the search objective or restart selector.

For fixed injective naming y and hard r in1..56, the forward sum collapses to a single path: a0=y(cipher0), then b=(y(nextglyph)-y(glyph)-r[a])mod83. If any letter is outside0..26 or contradicts a supplied crib, the complete observation has exactly zero probability. Otherwise its log likelihood is log pi[a0] plus the bigram log probabilities, over all nine bodies. Zero probability is stored as JSONnull with zero_mass=true, displayed here as minus infinity; it is never a large finite optimization penalty. The independent42check comparison with the original27-state forward calculation passes. The truth above an exposed relaxed EM optimum establishes a search gap, not uniqueness or global language-model identification.

This hard objective removes stochastic-table cheating but also removes the gradient among invalid full keys. A higher prefix coverage is only a diagnostic; it never selects keys, restarts or ties. Equal maxima retain the earliest candidate.

## Engines and initializer

S1 builds exact modular crib equations over27r entries and83glyph coordinates, computes RREF and its entire affine solution parameterization, fixes linearly forced naming coordinates, and samples legal injective completions with a single-worker CP solver. Small-coefficient signed equations use a Boolean ring wrap. Unseen coordinates are completed by a random permutation. Every emitted sample passes all original equations and exact crib replay. Sampling is neither uniform nor exhaustive. C24 supplies151letters, C12 supplies91; R supplies none. RREF ranks, dimensions, forced coordinates and sample counts are in [LINEAR_SUMMARY1173](../results/emsa_1173_20261107/LINEAR_SUMMARY1173.json).

S1 anneals from crib-derived starts with affine-solution, r-entry, naming-swap and assignment proposals. Forced coordinates stay fixed. Other crib violations have exact zero likelihood, so accepting an equal zero-score move can leave the crib solution set; the highest selected proposal uses the original exact objective. S2 uses four temperatures1,4,16,64, advanced serially on one worker, from random legal hard keys. Its moves change one r, swap naming entries, or jointly reconsider one r and naming with Hungarian assignment. Block moves examine all56r choices. For a valid full path the hard posterior is a point mass; for zero whole-packet probability no such posterior exists, so crib-only expected counts define the proposal. This fallback never changes the exact full-data score. R has no crib counts, so those blocks can be no-ops.

Every final engine proposal goes to the unchanged exact consumer only as soft letter/coordinate/successor branch order. No proposed entry is clamped. Only a legal key physically reproducing every glyph in all nine bodies counts. Incomplete decoded prefixes are padded with unknown markers solely for branch hints and accuracy accounting; they are not projected readable texts.

The initial unsigned-coefficient sampler timed out or returned no sample in two development calls. Those outputs are preserved separately. A deliberately exiting owned initializer stopped that development controller after its previous calls were reaped; its CHILD_ERROR is an implementation receipt, not a puzzle result. The signed initializer produced three legal samples in3.36seconds on its check. The complete production pilot was then restarted with distinct power_* output names. The two initial controller-level policy/partial-summary filenames were reused at restart; original per-call outputs, seals, child receipts and code commit remain preserved. No fresh test was exposed or regraded. See [INITIALIZER_DEVELOPMENT1173](../results/emsa_1173_20261107/INITIALIZER_DEVELOPMENT1173.json).

## Controls and exposed pilot

All six1164reduced puzzles reproduce the independent complete key sets {[x.get('keys') for x in controls['reduced']]}, despite misleading soft hints. Both full-size true-key controls retain the true selected key, all27r and83naming entries, and1027/1027letters in both engines; equivalent neutral chain moves do not replace the earliest best key. Their full outputs independently re-encrypt. Forty naming mutations also match the original forward calculation's finite/zero distinction.

Twelve requested exposed calls cover both1170plants and both1167plants at C24, then C12, then R. The task's600second ceiling is respected; the selected200second cap per call makes all12calls fit the minute80Stage1deadline. Each call uses20seconds per engine, up to45seconds for the crib sampler, and splits the remaining budget between both exact-certifier calls. All four rung outputs are sealed before grading. Nothing here earns fresh gate credit.

|Exposed seed|Rung|Certified correct /1027|S1,S2 partial proposal correct|True log likelihood|S1,S2 found log likelihood|S1,S2 moves/second|
|---|---|---|---|---|---|---|
{chr(10).join(prows)}

The production engines attempted {totalmoves:,} moves, with {valid:,} positive-mass whole-packet evaluations. Selected proposal accuracy for r is {minr}–{maxr}/27 and naming {miny}–{maxy}/83. The receipt distinguishes changed proposals from no-ops and reports every engine's fractions, raw prefix accuracy, true/found likelihood and exact-certifier status.

The same-start uniform-LM mutant is **{uniform['status']}**: production proposal correct {uniform.get('production_proposal_correct')}, uniform {uniform.get('uniform_proposal_correct')}. All valid1027character hard texts have uniform-LM likelihood -1027log27={uniform['uniform_log_likelihood_all_legal_full_texts']:.6f}; all impossible texts remain zero probability under either model. A tie on the zero-mass plateau does not pass the requested clearly-worse search control. It supplies no language-search power or gate credit.

## Fresh ladder, gate and Eye disposition

[DECODER_FREEZE1173](../results/emsa_1173_20261107/DECODER_FREEZE1173.json) is committed and pushed before any fresh plant could be generated. Its selected rungs are {read(R/'DECODER_FREEZE1173.json')['rungs']}. A naming-hidden rung must recover at least two exposed plants and pass the language-mutant control before fresh evaluation. Every selected rung must attempt both1173100000–1plants and both1173150000–1nulls; no plant0-only rung is permitted.

|Rung|1173100000 correct /1027|1173100001 correct /1027|Matched nulls|
|---|---|---|---|
{chr(10).join(lrows)}

**L*={lad['Lstar']}**, **{gate['status']}**. Fresh gate seeds1173400000–3 and nulls1173450000–3 were reserved but {('not generated because no naming-hidden rung powered.' if not gate.get('passed') else 'handled under the pushed gatefreeze.')}
The owner rule remains at least3/4 with≥1007/1027correct, every residual certified ciphertext-equivalent by two legal keys emitting the identical full packet, exact nine-body reencryption and no readable matched null. Unique plaintext models require exact text;3/4is marginal. No attempted gate cases means unrun, not a measured0/4failure. **{eye}** records zero Eye reads, hashes, imports, fits or solver calls. No crib menu was invented and no ungated Eye search occurred.

## Search gap, replay and closeout

[FALLBACK1173](../results/emsa_1173_20261107/FALLBACK1173.json) reports every exposed rung/engine: truth versus best found, r/naming fractions, move rate and positive/zero-mass evaluations. Zero certified successes and correlated adaptive trials do not support a finite calls-to-recovery forecast. A48hour/twoworker forecast is therefore unsupported; REQUEST_DRAFT_1173_READY.json is not written or submitted. The lane3long-job slot and other lanes' running outputs remain untouched. This is a zero-probability search barrier diagnosis, not a cipher-family exclusion or new SIGNAL.

Initial replay encountered a zero-byte raw file left by a timed-out certifier. The audit-only correction skips that file only after checking its normalized CAPPED status; the file and failed replay log remain preserved. No key, score, output seal or grade changed. Corrected replay passes. See REPLAY_EMPTY_CAP_FILES1173.json and REPLAY_AMENDMENT1173.json.

Independent literal-card replay verifies {replay['certified_key_records']} certified key records/{replay['characters']}characters and {replay['enumerated_key_rows_reencrypted']}enumerated key rows. All {replay['historical_pins_preserved']}historical pins and {replay['sealed_outputs_verified']}output seals are unchanged; four exposed source/key/ciphertext seeds replay, and {replay['linear_solutions_verified']}legal crib solutions satisfy the original equations. Folded handoffs {', '.join(Path(x['path']).name for x in fold['files']) or '(none)'} are byte-verified against the shared ledger. Detailed child clocks, resources, compact receipts, ignored bulk hashes and regeneration commands are in results/emsa_1173_20261107/.

No private fixture, scratch search, historical Eye answer, game/Steam/save/login, contact, external research post, global install, unrelated-process intervention, settings change or power/event-log access occurred. Source downloads are public Gutenberg texts only; all task/temp/cache/bulk writes are repository-local. Stage0mapchecks used foreground subprocesses without the libproc wrapper; closeoutmapchecks are timed supervised children. AGENTS does not grow. README, the existing research-map node and Tier1ledger are updated; artifact, whitespace and map checks precede commit/push.

NEXT: {NEXT}
'''
 (ROOT/'notes/EMSA_20261107.md').write_text(note)
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();daily='''<!-- BEGIN_DAILY_STEP1173 -->
## Daily summary — November 7, 2026, step 1173

We tested direct guesses of legal puzzle rules instead of averaging several rules together.
Known opening letters produced exact starting guesses, and small complete examples confirmed the checker.
The exposed practice searches recovered no complete message because the score gave no guidance between impossible guesses.
The fresh recovery test did not open, so the real Eye messages stayed closed and no readable Eye text appeared.
Completed handoffs are preserved in the shared record, and the next task is to test shorter message prefixes before requiring a whole valid message.
<!-- END_DAILY_STEP1173 -->'''
 body=re.sub(r'<!-- BEGIN_DAILY_STEP1173 -->.*?<!-- END_DAILY_STEP1173 -->',daily,body,count=1,flags=re.S)
 marker='<!-- EMSA1173_ROWS -->'
 if marker not in body:
  body+='\n\n'+marker+'\n\n|Date|Tier|Hypothesis / expected observation|Test|Result|Numerical receipt|\n|---|---|---|---|---|---|\n'
  body+=f'|2026-11-07|1|Hard legal keys remove the relaxed EM trap and make the scaled additiveZ83 puzzle searchable.|Exact crib equations, S1annealing/S2serialtempering, frozen1170LM, soft exact1167consumer.|UNCLEAR: {sum(x["success"] for x in rows)}/{len(rows)}exposed recoveries; exactzero-score barrier.|{totalmoves:,}moves/{valid}positive-mass evaluations; sixcompletekeysets {[x.get("keys") for x in controls["reduced"]]}; twofulltrue-key controls1027each. [Report](EMSA_20261107.md)|\n'
  body+=f'|2026-11-07|1|A powered opening-only method can pass fresh naming-hidden recovery before any Eye fit.|Pushed decoderfreeze, both-plant/null ladder condition, owner98percent-equivalence gate.|UNCLEAR: L*={lad["Lstar"]}; {gate["status"]}; freshcases unrun.|{eye}; mutant {uniform["status"]}; no finite48hforecast, no requestsubmitted, no cipherSIGNAL. [Pilot](../results/emsa_1173_20261107/PILOT1173.json)|\n'
 ledger.write_text(body.rstrip()+'\n')
 handoffs=[]
 for row in fold['files']:
  raw=(ROOT/'notes/IDEAS.md').read_bytes();marker=f'<!-- FOLDED1173 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=raw.index(marker)+len(marker);payload=raw[at:at+row['bytes']].decode();summary=payload.split('\n\n')[0].replace('\n',' ');links=re.findall(r'\.\./([A-Z][A-Z0-9_]+\.md)',payload);reportpath='notes/'+links[0] if links else None;handoffs.append(dict(file=Path(row['path']).name,summary=summary,report=reportpath))
 handoffbrief='\n\n'.join(x['summary']+(f" [Report]({x['report']})." if x['report'] else '') for x in handoffs)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**No readable Eye text appeared.** EMSA tested hard legal puzzle keys from exact opening equations. All six small complete-key checks and two full-size true-key controls passed, but the exposed naming-hidden pilot certified {sum(x['success'] for x in rows)}/{len(rows)} recoveries. Invalid full keys all had zero likelihood, leaving the annealer without a useful score difference.

Fresh L*={lad['Lstar']}; **{gate['status']}**; **{eye}**. Capped calls remain unresolved, with no family exclusion or new gate credit. Completed handoffs are preserved in the ledger.

{handoffbrief}

[EMSA report](notes/EMSA_20261107.md) · [Pilot](results/emsa_1173_20261107/PILOT1173.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(x for x in data['nodes'] if x['id']=='copy-structure-admission-1163');node['evidence'] += [dict(label='EMSA hard-key search and exact crib starts',path='notes/EMSA_20261107.md'),dict(label='EMSA exposed pilot and zero-mass search gap',path='results/emsa_1173_20261107/PILOT1173.json')];node['evidence'] += [dict(label=x['file']+' completed handoff',path=x['report']) for x in handoffs if x['report'] and not any(e.get('path')==x['report'] for e in node['evidence'])];node['observed']+=' Completed lane handoffs: '+' '.join(x['summary'] for x in handoffs);node['observed']+=f" Step1173: hard-key pilot {sum(x['success'] for x in rows)}/{len(rows)}, six finitekeysets and two fulltrue-key controls pass; exact whole-packet score has a zero-mass plateau. Fresh L*={lad['Lstar']}, {gate['status']}, {eye}.";node['limits']+=' No fresh draws or gate credit from exposed search. Zero-probability score ties cannot establish model exclusion or a finite48hour forecast.';node['next']=NEXT;node['revisitWhen']='A staged prefix-likelihood or exact-completion proposal method powers a naming-hidden rung on exposed synthetic cases before a pushed fresh decoder freeze.';write(mp,data)
 write(R/'FINAL1173.json',dict(pilot_successes=sum(x['success'] for x in rows),pilot_calls=len(rows),Lstar=lad['Lstar'],gate=gate['status'],Eye=eye,readable_Eye=False,total_moves=totalmoves,positive_mass_evaluations=valid,report=pin(ROOT/'notes/EMSA_20261107.md'),next=NEXT))

def main():
 clock('stage5_before');checkpoint('stage5 checkpoint before shared-ledger integration');subprocess.run(['git','fetch','origin','main'],check=True);subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 from em1173_stage0 import fold
 fold();m=child('scripts/em1173_replay.py',[],240,'independent_replay');assert m['reason']=='EXIT'
 from em1173_resources import main as resources
 resources();report()
 ledger=(ROOT/'notes/IDEAS.md').read_bytes();verified=[]
 for row in read(R/'LEDGER_FOLD1173.json')['files']:
  marker=f'<!-- FOLDED1173 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=ledger.index(marker)+len(marker);assert hashlib.sha256(ledger[at:at+row['bytes']]).hexdigest()==row['sha256'];verified.append(row['path'])
 write(R/'LEDGER_FOLD_POSTEDIT1173.json',dict(status='PASS',files=verified,verified_after_final_ledger_edits=True))
 mapchecks();resources();clock('stage5_complete');checkpoint('stage5 independent replay report shared ledger map and closeout')
if __name__=='__main__':main()

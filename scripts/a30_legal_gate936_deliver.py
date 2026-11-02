"""Lane1 final ledger folds and concise research records; no numerical search."""
from a30_legal_gate936_common import *
def deliver():
 clock('ledger_and_report_before');pilot=read(R/'PILOT.json');fc=read(R/'FORECAST.json')['forecasts'];recount=read(R/'RECOUNT.json');resume=read(R/'RESUME_TEST.json');packages=read(R/'PACKAGES.json');rows=pilot['rows'];pkey=lambda rule:[r for r in rows if r['rule']==rule and r['kind']=='PLANT'];nullkey=lambda rule,kind:next(r for r in rows if r['rule']==rule and r['kind']==kind)
 table='|Rule|Label|Slowest rate; speed over932|Eight-case two-worker forecast|Plants: accepted keys / distinct texts|Structural null|Wrong-rule null|Draft|\n|---|---|---|---|---|---|---|---|\n'
 for rule in ['B2','H3']:
  plants=pkey(rule);f=fc[rule];table+=f'|{rule}|{pilot["labels"][rule]}|{f["rate_min"]:,.0f}/s; {f["speedup_over932_minrate"]:.3f}x|{f["gate8_two_worker_hours"]:.6f}h|'+', '.join(f'{r["accepted_keys"]}/{r["distinct_texts"]}'for r in plants)+f'|{nullkey(rule,"STRUCTURAL")["accepted_keys"]}/0texts|{nullkey(rule,"WRONG_RULE")["accepted_keys"]}/0texts|'+('Yes'if rule in packages['request_drafts']else'No')+'|\n'
 # Fold only the final-commit snapshot; stage0 snapshot was empty.
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();fold=read(R/'LEDGER_FOLD.json');pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[]
 for path in pending:
  raw=path.read_text();name=path.stem;marker=f'## Folded lane handoff — {name}'
  assert marker not in body,('ALREADY_FOLDED',name)
  # Keep all original wording/numbers/limits; relocate only Markdown link targets.
  def link(match):
   target=match.group(2)
   if target.startswith(('#','/'))or '://'in target:return match.group(0)
   part,sep,anchor=target.partition('#');absolute=(path.parent/part).resolve();relative=os.path.relpath(absolute,ledger.parent)
   return '['+match.group(1)+']('+relative+(sep+anchor if sep else '')+')'
  relocated=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,raw)
  body+='\n\n'+marker+'\n\n'+relocated;folded.append(dict(file=path.name,original_sha256=sha(path),bytes=path.stat().st_size,original_limits_preserved=True));path.unlink()
 fold['final_snapshot']=[p['file']for p in folded];fold['folded']=folded;write(R/'LEDGER_FOLD.json',fold)
 lead='''<!-- step936 a30-legal-gate -->
## Daily summary — November 2, 2026 (UTC), step936

We tested whether the Finnish versions of two card rules can be decoded by accepting only complete legal keys.
All four fresh practice messages were recovered exactly, while all four controls yielded no key.
Removing repeated setup work made the slowest timing samples 4.53 times faster for B2 and 5.75 times faster for H3 than the earlier engine.
Both full recovery tests now have frozen drafts, and each must still pass before that rule can be tried on the Eye messages.
No Eye text was read, and reports from the other two lanes were folded with their original limits.

## Step936 — Finnish B2/H3 legality-only gates

|Date / Tier / ID|Hypothesis and test|Result|Scope|
|---|---|---|---|
|2026-11-02 / Tier1 /936-engine|All legal A30 completions can be enumerated faster without a language score or EQ bookkeeping; exhaustive384-key catalogues/rule, stored932 replays and three injected faults.|PASS:32distinct random expansions,768finite tuples per control pass, three control passes across speed revisions; exact rank partitions; stored B2 one-key and H3 62-key sets identical.|Exact full domain retained; illegal readers alone reject. [Report](A30_LEGAL_GATE_20261102.md).|
|2026-11-02 / Tier1 /936-B2|One supplied keyword symbol;2fresh MAP-FRAMED Finnish plants plus structural and L1 wrong-rule nulls; seal all8before grading.|LEGAL_GATE_READY engineering:plants1/1keys,one exact text each; nulls0/0keys. Full8case forecast21.872082h;4.527xslowest-rate speedup over932.|Not a full-width owner gate; draft only, no submission or Eye read.|
|2026-11-02 / Tier1 /936-H3|Same frozen pilot, T1 wrong-rule null; accept every complete legal key and group entire texts.|LEGAL_GATE_READY engineering:plants129/60keys,one exact text each; nulls0/0keys. Full8case forecast13.272396h;5.749xslowest-rate speedup over932.|Paired two-symbol restrictions86/12 grow1.5x/5xtoone supplied symbol, without extra text. Full-width behavior unproved.|
|2026-11-02 / Tier1 /936-checks|Independent physical decoder, exact re-encryption, finite-domain own-child SIGTERM/resume and904/759 stand-ins.|All254accepted stage0/3keys re-encrypt260858characters; resume preserves completed chunks and matches uninterrupted sets;8null certificates, failed gate blocks parent read.|No second full-domain absence enumeration; that claim relies on controlled pinned engine. No owner-gate credit, weights or Tier2 promotion.|
|936-U1 / unstarted|Lane3 runs the frozen H3 A30 legality gate after the existing long-job queue.|UNSTARTED; earned draft only.|Single next agent-only task; do not start here.|

<!-- /step936 a30-legal-gate -->

'''
 ledger.write_text(lead+body)
 note=f'''# Finnish A30 legality-only B2/H3 gates — step936

**All four fresh synthetic Finnish texts recovered exactly. Both rules are LEGAL_GATE_READY for a future full-width owner gate; no Eye ciphertext was read, hashed or fitted. No readable Eye text appeared.**

Start2026-11-02T20:08:23+00:00, initial commit`{read(R/'START.json')['commit']}`; lane1. Hard caps3.5hours measured awake and90numerical machine minutes, one numerical worker. The Mac never sleeps; UTC elapsed is charged as awake. CLOCK.jsonl checkpoints every stage; MACHINE.jsonl includes all builds, abandoned speed timings, controls, complete pilots and independent verification. CLOSE.json is the final accounting. Python was available at`/Users/vycdev/eyeloop/venv/bin/python`; the login shell did not have a`python` alias, so every executed Python command used that explicit venv interpreter.

{table}

The forecasts include maximum observed workloads from932, the timing packets and the new pilot. They use the frozen formula `(4 max plant+4 max null)/(slowest measured rate/1.5)/7200+0.5h`, ideal future two-worker scaling. They are extrapolations, not runtime bounds; packet warmup labels and future machine rates can differ. The rate ratios compare slowest samples on different framed packet sets, not paired end-to-end runs. [FORECAST.json](../results/a30_legal_gate_20261102/FORECAST.json) and [SHARDS.json](../results/a30_legal_gate_20261102/SHARDS.json) contain the raw denominators and rejection-depth histograms.

## Pins, exact controls and speed revisions

PINS.json pins both A30 encoder sources,932 EQ.md/FORECAST.json and the plant/null builder. The stored first A30 plant/rule replays its complete canonical key/text set byte-exactly: B2 one key, H3 62aliases, each one exact text. Both the old932 native implementation and the new implementation match the stored sets. Independent physical decoding/re-encryption verifies every one of those63keys over all1027characters. No historical answer file beyond the specifically authorized stored932 engineering plants/outputs was accessed.

Each rule's exhaustive reduced catalogue has384nominal tuples (binary six-symbol words, two multipliers, three offsets). New enumeration, brute-force physical reference and separately implemented926 physical counter agree, as do three disjoint rank ranges. Wrong-reader, dropped-completion and off-by-one naming faults are caught. Sixteen random A30 key expansions/rule match native, reference and independent physical action tables. All these controls were repeated after both speed changes;768tuples per pass,2304across three passes, with32distinct sampled expansions replayed on each version.

The owned code copies918/926/932 exact B2/H3 actions and counted stable keyword ordering. It removes scoring and EQ comparisons, decodes bodies4,0,1,2,3,5,6,7,8, and precomputes affine initial card locations. Only an illegal reader rejects. All six keyword symbols and all affine labels remain in the full model, including tied keywords: nominal domain30^6*82*83=4,961,574,000,000tuples. First-four-output bank pruning is exact, not a source or language guess.

Two setup costs initially hid decoder speed. Python `sum(labels,[])` repeatedly copied the growing list; a linear flatten fixes it. The native counter then recomputed identical stable-route completion counts for each affine label; a per-route memo reuses them without changing order or completeness. SPEED_REPAIR.json and SPEED_REPAIR2.json preserve the earlier timings. The first unsearched pilot preparation is retained under ignored`generated/pilot_pre_final_speed`; fresh replacement seeds938310000/938350000 and the same declared rule/plant offsets were frozen before any replacement solve. No scientific output was regraded. LEGAL.md itself remained unchanged; PILOT_FREEZE.json records the explicit replacement seeds and cost rule.

The final32full-width shards test16ranges/rule,131072words/range, on one plant and one null of each type. There are4194304tested final-shard words. All96shards across the three speed attempts are charged. Before the fresh pilot workload update, forecasts were20.623125h B2 and9.627825h H3; final maxima raise them to21.872082h and13.272396h. No rule is LEGAL_GATE_TOO_BIG under the frozen forecasting rule.

## Frozen language-free pilot

[LEGAL.md](../results/a30_legal_gate_20261102/LEGAL.md) defines acceptance before the new numerical runs. Every complete legal key is accepted; accepted keys are grouped by entire decrypted text. A plant requires a nonempty accepted set, EVERY accepted text at least1007/1027correct characters, and exact independent re-encryption certifying every residual. All four plants happen to be exact. Every null must have zero keys; a gibberish key would fail. No Finnish or A27 language score is used even as a pruning aid; no EQ requirement is used.

Source is public [PG10481, Rautatie](https://www.gutenberg.org/ebooks/10481), disjoint from918/923/926/932 sources. All eight packets pass18discovered target overlaps,36opening/fork facts, six MAPW clauses and zero doubles before solving. Framing copies three context letters with the passage, using932's builder. These are edited book windows, not a claim that full synthetic documents are untouched natural prose or that this source law is common.

STRUCTURAL nulls preserve body histograms, protected blocks, maximal charts and their boundary pairs, while changing at least30unprotected positions. WRONG_RULE nulls are fresh framed prose encrypted by L1 for B2 and T1 for H3. Null construction and geometry checks precede every unknown-key solve. No null is redrawn based on the search outcome.

The measured worst observed serial rates predict2358.106seconds for all eight one-symbol cases, within the approximately40-minute pilot allowance, so exactly ONE keyword symbol is supplied. Actual eight-case solve time is{sum(r['seconds']for r in rows):.3f}seconds over{sum(r['tested_words']for r in rows):,}candidate words. All eight outputs are hash-sealed in PILOT_SEAL.json before the collector opens answers. This is same-executor procedural separation, not OS-enforced blinding. [PILOT.json](../results/a30_legal_gate_20261102/PILOT.json) gives each complete case and every denominator.

B2 has one legal key and one exact text per plant; both null types have zero keys. H3 has129and60legal keys but exactly one text per plant, both1027/1027correct; both null types have zero keys. On these SAME plants, the subset satisfying the second supplied keyword symbol has86and12H3keys, so relaxing to one symbol grows counts1.5x and5x. B2 remains1to1in both. This exact subset tally requires no second search. Historical932's two-symbol H3 counts62/15came from different plants and are not a paired growth estimate. The observed alias growth preserves plaintext here; it proves neither full-width uniqueness nor absence of other texts/null keys without the future full enumeration.

## Independent verification and earned packages

A separately written physical face-location decoder/encoder imports neither the production engine nor its expander. It re-verifies every accepted stage0and3key, including all planted keys, and recounts key/text groups and coverage arithmetic. RECOUNT.json records{recount['total_accepted']}keys and{recount['characters_reencrypted']}characters re-encrypted, zero disagreement. Missing planted keys and duplicate keys would be control failures. Null absence relies on the pinned exhaustively controlled engine, not a second full-domain absence search.

The single future long-job program is`scripts/a30_legal_gate936_longjob.py`, with frozen`--rule B2`or`--rule H3`; independent collector is`a30_legal_gate936_jobcollect.py`. Rank chunks are hashed/atomic, their coverage independently recounted, and the compiled engine is pinned in each future manifest. Two final one-worker384-chunk tests terminate only the executor's own child, preserve completed chunks byte-for-byte and resume to the exact uninterrupted key/text set. They preserve{resume['rows'][0]['durable_before_resume']}B2 and{resume['rows'][1]['durable_before_resume']}H3completed chunks. Reduced test outputs are TEST_ONLY and confer no gate credit.

Both earned protocols are GATE_A30_LEGAL_B2.md and GATE_A30_LEGAL_H3.md, each four fresh plants and four nulls (two structural, two wrong-rule), no supplied symbols,44hour total awake cap, all eight outputs sealed before reveal. Future sources PG13976/8494/13564, seeds, order and hashes are frozen; those books are disjoint from the pilot and918/923/926/932. No gate cases were generated. REQUEST_DRAFT_B2.json and REQUEST_DRAFT_H3.json exist only under this result directory and are NOT submitted. Lane3 submits after small_key_gate, b2_eye_a27 if earned, then h3_key_gate. No live REQUEST.json or long-job clone was written.

EYE_RUN_A30_LEGAL.md and the explicit-input future runner freeze the single conditional Eye run per independently passing rule. An independent passing full gate is required before any parent read. Four certified904/759 Eye-parent nulls run FIRST; any legal null key stops release, any cap stays INCOMPLETE. Only four exhaustive empty nulls release the parent to the same full-domain engine. Every accepted key and full decryption is retained and goes directly to Tier2 checks; a complete zero settles only this rule/A30 naming/frame.

Eight synthetic904/759 stand-ins certify all protected charts/boundaries, histograms, openings/forks and no doubles, changing at least440positions. All18target overlaps survive. Full MAPW is report-only for this unchanged928/930 Eye-null contract: B2 has4/4 and H3 has1/4, because new accidental charts can appear. This is explicitly separate from the synthetic gate nulls, which must pass all six MAPW clauses. No kernel modification or selected-seed redraw was made. A failed-gate test confirms the future runner rejects before opening a parent path. No full-width Eye stand-in search or Eye access occurred.

## Ledger, limits and preservation

Stage0pending snapshot was empty. Final normal Git sync brought step934 and935; both pending rows were folded with original wording, numbers and limits, then deleted. The934E1 gate4/4exact/0null-readable and ready later Eye package remain a separate handed-off result;935ACTIONS_NOT_ENOUGH and its capped reader probes remain UNKNOWN, with the B2 checkpoint merely historical. Folding supplies no independent replay or promotion. README and existing research-map nodes record the distinctions; AGENTS.md receives no new section.

No Eye/raw/private fixture input was read, searched or hashed; no game/save/login, installation, contact, external research post, other-process intervention, system/power setting or event-log access occurred. All task bulk/temp/cache writes are repository-local. Only normal Git synchronization brought the other lanes' committed files; their scripts/results were not inspected or modified. Original pins remain unchanged. This step earns no owner-gate pass, actual-input authorization, new cipher SIGNAL, family weights or Tier2 promotion. Future caps are INCOMPLETE, never rejection.

NEXT: Lane3 runs the frozen H3 A30 legality gate after the existing long-job queue.
'''
 (ROOT/'notes/A30_LEGAL_GATE_20261102.md').write_text(note)
 (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** Step936 earns **LEGAL_GATE_READY** engineering packages for Finnish A30 B2 and H3 using complete key legality alone.

With one keyword symbol supplied, all four fresh synthetic Finnish texts recover exactly. B2 has1/1keys and H3 has129/60aliases, with one text per plant; structural and wrong-rule nulls each have zero keys. Slowest shard rates improve4.53x/5.75x over932. Updated eight-case two-worker forecasts are21.87h/13.27h, extrapolations below44h.

Both frozen full-key gate drafts and the conditional Eye-run package are ready, with independent re-encryption and interruption/resume checks. No full gate or Eye run occurred; drafts are not submitted. [Step936 report](notes/A30_LEGAL_GATE_20261102.md), [ledger](notes/IDEAS.md), [research map](research-map.html).

Folded934 separately reports an E1 synthetic gate pass and a later Eye package;935 retains ACTIONS_NOT_ENOUGH with capped probes. Their original limits are preserved.

NEXT: Lane3 runs the frozen H3 A30 legality gate after the existing long-job queue.
''')
 # Update existing nodes; keep prior tests/scopes historical and distinct.
 mp=ROOT/'data/research-map.json';data=read(mp);by={n['id']:n for n in data['nodes']}
 n=by['short-rule-map-screen'];n['title']='Short-rule repeats survive; A30 B2/H3 legality gates are prepared';n['observed']+=' Step936: LEGAL_GATE_READY engineering for both; one-symbol pilot B2 1/1keys and H3 129/60aliases, one exact text per plant, structural/wrong-rule nulls0/0each. Final16shards/rule give4.527x/5.749xslowest-rate gains over932; eight-case forecasts21.872082h/13.272396h.';n['limits']+=' The932 EQ size result is historical. Step936 removes EQ entirely; full gate cases remain ungenerated and both request drafts unsubmitted. Legality-only synthetic recovery is not Finnish readability validation or an Eye result. Forecasts assume ideal two-worker scaling and are not bounds.';n['next']='Lane3 runs the frozen H3 A30 legality gate after small_key_gate, b2_eye_a27 if earned, and h3_key_gate; B2 A30 draft is also earned. The owner declined932 boundary-aware EQ follow-up.';n['evidence']+=[dict(path='notes/A30_LEGAL_GATE_20261102.md',label='Step936 legality-only pilots, exact controls and limits'),dict(path='results/a30_legal_gate_20261102/FORECAST.json',label='Conservative final full-width extrapolations'),dict(path='results/a30_legal_gate_20261102/PILOT.json',label='Sealed one-symbol recovery and strict zero-key null tests')]
 n=by['small-key-recovery-gate-controls'];n['observed']+=' Folded934: all12finite encoders built; E1/E5/E3 reduced pilots6/6exact; separate E1 owner gate4/4exact,0/4readable904/759nulls,0caps; later Eye package ready, no Eye read.';n['limits']+=' The934statement is an administrative handoff preserved by936, not a replay here; its finite screens, shared DIFF carrier and non-novelty qualifications remain in the ledger. Step936 separately permits a legality-only A30 gate; no language score is substituted or claimed calibrated.';n['next']='Require each frozen full recovery gate and independent completion before that rule’s single Eye run. For936A30 use the strict zero-key-null legality protocol; retain929reserved-book scoring restrictions.';n['evidence'].append(dict(path='notes/MARATHON60_20261102.md',label='Folded934 finite screens, E1 gate and limits; no replay by936'))
 n=by['joint-passages-v2-ladder'];n['observed']+=' Folded935: with all action maps supplied,2fresh framed plants0/2SAT at300s; matched nullUNKNOWN at109.693s. Supplying readers/origin too leaves two240sUNKNOWN calls, ACTIONS_NOT_ENOUGH.';n['limits']+=' The935caps supply no exclusion, recovery gate, Eye access or submitted request; its B2 running checkpoint is historical, not a936job inspection.';n['evidence'].append(dict(path='notes/ARC_TIED_ACTIONS_20261102.md',label='Folded935 supplied-action wall, preserved capped scope'))
 data['history'].insert(0,dict(date='2026-11-02',summary='Step936: A30 B2/H3 LEGAL_GATE_READY engineering, all4fresh one-symbol plants exact and both null types empty;4.527x/5.749xfaster minimum shard rates, final8case forecasts21.872082h/13.272396h. Full gates ungenerated, drafts only; independent254key/260858character verification and own-child resume pass. No Eye input, weights or Tier2. Folded934E1 gate/package and935ACTIONS_NOT_ENOUGH with original limits.'))
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n');clock('ledger_and_report_checkpoint',folded=len(folded))
if __name__=='__main__':deliver()

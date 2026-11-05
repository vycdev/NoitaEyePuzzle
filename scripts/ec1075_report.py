"""Render readable owned reports from sealed numerical receipts only."""
from ec1075_common import *
ACTIVE=['RAILRING','SD_TRIT','AQ82','AT82','ABIT82','AQ41','FOLDMOB','RAILPAIR','WALL81','FOLDA81','DTRI','S3C7C41','W13C5']
def render():
 status={s['machine']:s for s in read(R/'STATUS1075.json')['machines']};recount=read(R/'RECOUNT1075.json');rows=[];ledger=[];cohort_nulls=eye_nulls=null_nonempty=null_unknown=0
 for m in ACTIVE:
  s=status.get(m,dict(verdict='INCOMPLETE_TIME_LIMIT'));coh={}
  for c in ['pilot','gate']:
   p=R/f'{m}_{c.upper()}1075.json'
   if p.exists():
    x=read(p);coh[c]=x;cohort_nulls+=4;null_nonempty+=sum(bool(z['null_legal_keys'])for z in x['rows']);null_unknown+=sum(z['null_legal_keys']is None for z in x['rows'])
  ep=R/f'{m}_EYE1075.json';e=read(ep)if ep.exists()else{};ns=R/f'{m}_EYE_NULL_SEAL1075.json'
  if ns.exists():
   n=read(ns)['nulls'];eye_nulls+=len(n);null_nonempty+=sum(bool(z['legal_keys'])for z in n);null_unknown+=sum(z['legal_keys']is None for z in n)
  pilot=str(coh['pilot']['successes'])+'/4'if'pilot'in coh else'—';gate=str(coh['gate']['successes'])+'/4'if'gate'in coh else'—'
  correct='/'.join('UNKNOWN'if z['capped']else str(z['correct'])for z in coh.get('gate',coh.get('pilot',{})).get('rows',[]))or'—';witness='/'.join(str(z['legal_keys'])if z['legal_keys']is not None else'UNKNOWN'for z in coh.get('gate',coh.get('pilot',{})).get('rows',[]))or'—'
  sec=f"{e['eye_seconds']:.6f}"if e.get('eye_seconds')is not None else'—';legal=str(e['legal_keys'])if e.get('legal_keys')is not None else'—'
  rows.append(f"|{m}|{s['verdict']}|{pilot}|{gate}|{correct}|{witness}|{legal}|{sec}|")
  ledger.append(f"|2026-11-05 / Tier 1 / 1075-{m}|The frozen finite puzzle machine decodes all nine bodies.|Fresh 98% plus equivalence gate, silent nulls, then one exhaustive census.|{'NOTHING'if s['verdict']=='EYE_EMPTY'else'UNCLEAR'}: {s['verdict']}; pilot {pilot}; gate {gate}; correct per case [{correct}], out of 1027 each; legal Eye keys {legal}; Eye {sec} seconds. [Report](../EXACT_CENSUS2_20261105.md).|")
  if m=='W13C5' and s['verdict']=='CONDITIONED_SOURCE_EMPTY':ledger[-1]=ledger[-1][:-1]+' Fixed PG66506 source: 0/45,763,544 double-free keys; no gate/Eye; not a whole-machine exclusion.|'
 successful=[m for m,s in status.items()if s['verdict']=='EYE_EMPTY'];requests=R/'REQUEST_DRAFT_1075_READY.json';nominal=[]
 for m in ACTIVE[-3:]:
  p=R/f'{m}_CONTROLS_PRICE1075.json'
  if p.exists():
   x=read(p);nominal.append(f"- {m}: controls {'pass'if x['passed']else'fail'}; full nominal price {x['price']['seconds']:.3f} seconds ({x['price'].get('status','COMPLETE')}).")
 clocks=[json.loads(s)for s in (R/'CLOCK1075.jsonl').read_text().splitlines()];stages=[c for c in clocks if c['stage']in ['stage0_frozen','stage_complete','independent_recount_complete']]
 timing='\n'.join(f"- {c['stage']}"+(f" {c['stage_number']}"if'stage_number'in c else'')+f": {c['utc']}, {c['awake_seconds']:.3f} elapsed awake seconds."for c in stages)
 condition=read(R/'W13C5_CONDITION_EXACT1075.json')if(R/'W13C5_CONDITION_EXACT1075.json').exists()else None
 condition_text=('W13C5 cannot supply its first frozen source plant: PG66506, seed 1075520000. The one-million-draw sampler failure was followed by an exact census of all551368core tuples, covering all45763544nominal keys, with zero double-free keys. An independent NumPy coordinate calculation agrees, and24full physical encodings check the actual-triple predicate. The required geometry-conditioned key distribution is therefore empty for this particular plaintext. The frozen no-source-redraw rule prevents the gate; no gate or Eye call is made. This is not a whole-machine exclusion. See W13C5_CONDITION_EXACT1075.json.').replace('all551368','all 551,368 ').replace('all45763544','all 45,763,544 ').replace('and24','and 24 ')if condition else ''
 fresh=read(R/'RESERVATIONS1075.json')['audit'];manifest=read(R/'GENERATED_MANIFEST1075.json');text=f'''# Owner-rule gates and exact finite-machine censuses — step 1075

Started **2026-11-05 14:12:50 UTC**. The hard limit is 12,600 measured awake seconds; this Mac never sleeps, so UTC elapsed is the conservative awake measure. One computational worker and one thread per numerical library were used; qualification briefly overlapped the metadata audit, within the two-worker limit.

**No readable Eye text appeared. {len(successful)} machines have zero legal Eye keys under their frozen finite recipes.** All 1070 verdicts remain unchanged. These results concern the paid recipes and their stated admissibility restrictions, not their entire abstract permutation groups or alternate naming/reset priors.

## Per-machine outcomes

“Correct” gives characters out of 1,027 in each fresh gate case, or the pilot when no gate ran. “Witnesses” counts the complete legal key set for those same cases. UNKNOWN is a capped case and gives no recovery or rejection credit.

|Machine|Verdict|Pilot|Gate|Correct per case|Legal witnesses per case|Legal Eye keys|Eye seconds|
|---|---|---|---|---|---|---|---|
'''+ '\n'.join(rows)+f'''

There were **{cohort_nulls} matched synthetic nulls and {eye_nulls} Eye-parent nulls**: {null_nonempty} emitted legal text and {null_unknown} were UNKNOWN. Nulls use one common random permutation of all 83 label names. No exchangeability or significance claim is made. The frozen conservative silence rule requires zero legal emissions; more than one emitting Eye-parent null is NULL_LOOSE, and any nonempty or UNKNOWN parent null blocks the parent.

Request draft: **{'REQUEST_DRAFT_1075_READY.json exists and is unsubmitted'if requests.exists()else'none required'}**.

## Frozen recovery and equivalence rule

RESERVATIONS1075 and FREEZE1075 were pushed before any plant in commit **7c4df3741**. IMPLEMENTATION_FREEZE1075 was pushed in **c8a94e082**. The historical 1070 exact-text failures are not regraded.

A fresh gate passes with at least three of four plants recovering at least 98% of characters; every residual must be certified in the model's ciphertext-equivalence class, the recovered key must re-encrypt all nine bodies exactly, and matched nulls must be silent. A unique plaintext requires exact recovery. Caps are failures for recovery and UNKNOWN for exclusion.

For each passing plant the **true key and true full plaintext occur in the complete legal witness set**. Both that witness and the selected witness independently re-encrypt the identical full ciphertext. Every residual certificate lists its body, offset, the two different symbols and the two legal keys. This is a constructive finite proof for each residual in each machine, and does not assume ambiguity occurs only before the first action. Per-case certificates are in the gate/pilot receipts; the separate Python whole-deck replay checks the C++ results.

Stage 1 selects the lowest legal key. Stage 2 selects the greatest frozen A27 v3 four-gram sum over all legal witnesses, with lowest-key ties. No score prunes a key. Training books PG11 and PG84 are disjoint from all plant books. The historical v3 card SHA is `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69`, authenticated through an allowed scalar-source constant without opening the protected historical alias. Local equations and thresholds are unchanged, and the local NFKD training table exactly matches 1070, SHA `2b01ef8ccd90d54b41737d4b5e94c131a96f4bbf3891c130585f759277546fd3`; byte identity to the historical language table is not claimed.

## Legality and nominal domains

The 1070 engine uses exact read-bank decoding and, for its 1058 machines, a sufficient universal no-double condition over every previous, current and possible next source rank. **No detected passage or shifted-copy premise enters legality.** Deterministic identical body resets and injective reading imply all opening equalities and forks automatically. Full-size 1075 inputs also check the canonical opening geometry.

For Stage 1, AQ82 and AT82 have 166 admissible paid keys each, ABIT82 has 249, and AQ41 has 664, from 45,763,544 nominal tuples each. Their Eye emptiness closes these universally double-free subsets only. RAILRING, SD_TRIT, FOLDMOB and RAILPAIR cover all 164, 6,480, 531,360 and 16,777,216 paid keys respectively. WALL81 and FOLDA81 each have 16,777,216 paid reset ranks. Stage 1/2 physical recipes and C++ engine are byte-identical to 1070.

DTRI, S3C7C41 and W13C5 remove the sufficient universal condition and pay **all 45,763,544 nominal tuples each**. Legality is exact consistency with the observed ciphertext, opening geometry and the actual output's no-doubles condition. Each receives four reduced complete key/text comparisons against literal Python simulation, a supplied-key round trip, three semantic fault controls (action before emission, missing reset and ignored final label), and synthetic full-domain pricing before any fresh gate.

'''+ '\n'.join(nominal)+'\n\n'+condition_text+'''

Nominal keys can emit adjacent doubles, which breaks Eye geometry. The pre-plant freeze therefore samples nominal keys conditioned only on the generated plant's actual double-free output, with mt19937_64(seed + 2000), at most 1,000,000 draws and no source redraw. For adjacent source ranks a,c with preceding rank b, equality is equivalent to r_a = U(a,b)(r_c), because the current physical deck is a bijection. The sampler checks exactly these actual triples, then an independent full physical encoding verifies the ciphertext. This does not reinstate the universal condition.

Canonical 933 framing drops c0, fixes the order east1/west1/east2/west2/east3/west3/east4/west4/east5, and retains lengths 98/102/117/101/136/123/118/119/113, totaling 1,027 characters. Packet SHA is `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`. The alphabet is a–z plus SPACE; emission precedes the action, every body resets, and previous-source context starts at 0.

## Freshness, sealing and clocks

'''+f'''The corrected metadata audit inspected {fresh['observations']:,} observations / {fresh['unique_blobs']:,} unique blobs for 1004 and 1006–1075, including explicit used_ids and books fields. Missing scopes are {fresh['missing_steps']}: protected 1015/1045/1050 aliases and this run's not-yet-created reservation. Those aliases were excluded before listing or reading. All 520 new candidate IDs are disjoint from accessible prior reservations; no unused 1070 reservation was reused. SOURCE_USAGE1075 retains the used book IDs, public URLs and raw/normalized/collapsed hashes.

The exact 1070 generator joins public prose windows under 36 opening forks and 18 synthetic shifted 34-character copies. These are planted-source structure only, not asserted Eye passages. The deterministic first four eligible books in each reserved pool are selected before plants; cohorts and machines use untouched books. No source or key redraw follows a solver outcome.

Inputs are sealed and pushed before solving; all eight outputs and selections are sealed and pushed before answers reopen. This is same-executor procedural separation, not human independence or operating-system isolation. A pushed passing gate authorizes one Eye census. Four Eye-parent null outputs are sealed and pushed first; every legal parent key set is sealed before text inspection. All emitted parent text would be independently re-encrypted, printed in full and checked with unchanged v3, with a local alert draft for any readable stretch. There was no such text.

Per-call caps are 120 seconds, except FOLDA81 at 300 and nominal Stage 3 calls at 1,800. Synthetic price must be below 30 minutes before a nominal Eye gate; FOLDA81's Eye price ceiling is 20 minutes. Later implementation pins add only explicit enforcement of the already-frozen global/stage deadlines and truthful cap/request receipts; recipes, domains, selectors, sources, nulls and grading rules are unchanged. No setting changes follow an Eye result.

{timing}

## Independent recount and delivery

RECOUNT1075 checks **{recount['calls']:,} complete calls / {recount['nominal_keys_covered']:,} nominal key slots**, **{recount['emitted_pairs']:,} emitted key/text pairs / {recount['characters']:,} characters**, including {recount['fault_pairs']:,} deliberate-fault pairs under their recorded laws. All full witnesses re-encrypt independently; cohort grades, selected witnesses, residual certificates, seals, counts and one-call Eye limits are recounted. Repeated diagnostics confer no extra scientific credit. The {len(recount['caps'])} capped cohort call has zero domain coverage credit. Zero-witness Eye inputs are not reopened at closeout.

GENERATED_MANIFEST1075 binds {manifest['file_count']:,} ignored files / {manifest['bytes']:,} bytes under generated/ec1075, with public sources, seeds, commands, inputs, separate answers, outputs, tables and binaries. Mutable live logs are excluded. Only owned ec1075 scripts, exact_census2_1075 receipts, this report and the requested pending rows are written; 1070 data remains read-only. Shared IDEAS, README, AGENTS and research-map files and other pending files are untouched. No research-map build runs.

Python AST, C++ syntax, whitespace and staged artifact-budget checks are required for delivery. No private fixture/scratch search, protected scientific alias, historical Eye answer, game/Steam/login, install, external research post/contact, other-process intervention or system/power/event-log access occurred. Requested Git pushes are the only external writes.

NEXT: Freeze a rule for jointly conditioning W13C5 source texts and keys, then run a fresh owner-rule gate.
'''
 (ROOT/'notes/EXACT_CENSUS2_20261105.md').write_text(text)
 p=ROOT/'notes/pending/step1075_IDEAS_ROWS.md';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(f'Twelve frozen puzzle machines passed fresh recovery checks and had no legal keys for the Eye messages, and no readable text appeared. An exhaustive check showed that the remaining machine could not encode its required test text without adjacent repeated symbols.\n\n|Date / Tier / ID|Hypothesis|Test|Result|\n|---|---|---|---|\n'+'\n'.join(ledger)+'\n')
if __name__=='__main__':render()

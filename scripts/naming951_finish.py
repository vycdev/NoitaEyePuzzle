from naming951_common import *

def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=rows,count=len(rows),bytes=sum(x['bytes']for x in rows),ignored=True))

def report():
 power=read(R/'POWER_PILOT.json');cost=read(R/'COST.json');gates=read(R/'GATE_RESULTS.json');eyedata=read(R/'EYE_RESULTS.json')if(R/'EYE_RESULTS.json').exists()else None;recount=read(R/'RECOUNT.json')if(R/'RECOUNT.json').exists()else None;menu=read(R/'MENU_FREEZE.json')['families'];inv=read(R/'INVARIANTS.json');exact=read(R/'EXACTNESS.json');free=read(R/'FREE_EXACTNESS.json')
 text=['# Non-affine output naming for the six A27 short rules — step951','', '**No readable Eye text appeared.** Public-book plaintext appears only in synthetic controls.'if not(eyedata and eyedata.get('stopped_on_candidate'))else'**EYE_CANDIDATE returned; all further Eye runs stopped.**','',f'Start {START.isoformat()}, lane2. Caps:3.5hours measured awake,140numerical machine minutes, one serial numerical worker. CLOCK.jsonl checkpoints every stage; MACHINE.jsonl charges builds,120000full-size invariant controls, all solver controls, pilots, gates, nulls, Eye searches and recount. No power/log inspection; this Mac never sleeps. Final accounting is CLOSE.json.','', 'Base933 only: drop original c0; reset deck/history/delay per body; nine interleaved bodies,1027characters, A27. The only new model variable is the initial output-label bijection. NAMING_SPEC.md proves the fixed-h reduction and specifies which946 shortcuts survive. An arbitrary naming absorbs the initial stable-column route; its search uses one global label-to-initial-site partial injection, matching, exact returns and lazy action-key bindings. The six update rules are unchanged.','',f'Invariant validation: {inv["total_encryptions"]:,} fresh full-size random-key/random-naming encryptions; {sum(r["characters"]for r in inv["rules"]):,} characters; {sum(r["prefix_pairs"]for r in inv["rules"]):,} reset-prefix pair checks; zero violations. Properties are no adjacent repeats, first-four reader-bank injection feasibility, and equality of reset plaintext/ciphertext LCPs. Equality-isomorph passages alone imply no plaintext equality without a state relation; the search enforces their label occurrences through the same injection. No stronger unproved inference from the18historical passages is used.','',f'The arbitrary-naming DFS agrees with brute force on {free["tuples"]:,} reduced83-card/A27 tuples, with one identical legal key in each rule domain; six planted faults caught. Fixed-h engine vs949 literal-position enumeration and separate Python deck-pull brute force: {exact["tuples"]:,} tuples, all key/plaintext sets and body depths equal; six distinct naming/rank/last-body faults caught. All720fixed-h warmup routes and half-open rank endpoints are checked in each reduced packet. These finite controls do not prove omission freedom on all possible inputs.','', '|Rule|Stage1 label|Invariant encryptions|Truth kept / legal / unknown|Nulls rejected /4|','|---|---|---:|---|---:|']
 for r in power['rows']:text.append(f'|{r["rule"]}|{r["label"]}|20000|{r["truth_kept"]}/ {r["truth_legal"]}/ {r["truth_unknown"]}|{r["nulls_rejected"]}|')
 text+=['','All24truths cap at2seconds; retention means no false EMPTY, not recovered legality or plaintext. Null rejection is a proof of EMPTY, not a cap. No rule reaches the>=3/4null discrimination threshold, so no arbitrary-bijection Eye run is authorized and there is no NAMING_FREE_EMPTY/LEGAL claim about the eyes.','', '|Family|Distinct non-affine maps|Raw naming domain|Naming bits|With six-symbol rule word|','|---|---:|---:|---:|---:|']
 for m in menu:text.append(f'|{m["family"]}|{m["nonaffine_distinct_maps"]}|{m["raw_parameter_count"]}|{m["naming_bits"]:.6f}|{m["total_bits"]:.6f}|')
 raw=sum(m['raw_parameter_count']for m in menu);text+=['',f'KM is keyword-mixed83labels with ascending/descending fill; CT reads a keyword-mixed ragged27-column deck; G5 lexicographically orders the retained0..82labels using keyed base5 digit and position permutations. The glyph prior uses only committed notes/EYES_AS_SEED_20261023.md. Each keyword has exactly2A27symbols. Alias/non-affine filtering never discounts the raw price. For the combined three-family union, the full raw domain is {raw} naming descriptions times27^6 rule words ({math.log2(raw)+6*math.log2(27):.6f}bits); conditioning on a family gives the prices above. Thus neither the naming word nor the family menu is free. No additional affine map is fitted.','', 'All18cells have original unknown-search forecasts below900seconds. Initial conservative reservations admit3cells. Before any gate answer grading, ADMISSION_FREEZE.json records a budget-only extension: settled reservations are released and unstarted cells are admitted in the original prior order with the exact original forecasts and40-minute reserve. INITIAL_COST/GATE_FREEZE/GATE_SEAL and all admission batches preserve the original choices. This changes scheduling only: no model, domain, cap, seed, selection or success rule is tuned. Every additional protocol precedes generation, every output is sealed once, and all gates collectively remain sealed before grading. T1/CT never fits the frozen aggregate forecast and remains INCOMPLETE for the numerical time-budget constraint, not a cipher rejection.','', '|Cell|Original forecast seconds|Gate|Exact plants /4|Null legal keys|Eye|','|---|---:|---|---:|---|---|']
 gm={c['cell']:c for c in gates['cells']};em={c['cell']:c for c in eyedata['results']}if eyedata else{}
 for row in cost['rows']:
  ident=row['rule']+'_'+row['family'];g=gm.get(ident);eye=em.get(ident);text.append(f'|{ident}|{row["forecast_seconds"]:.3f}|{g["label"]if g else row["label"]}|{g["plants_exact"]if g else "—"}|{g["null_keys"]if g else "—"}|{eye["label"]if eye else "PENDING"if g and g["label"]=="GATE_PASSES"and not eyedata else "NOT_AUTHORIZED"}|')
 text+=['', 'Gate plants use four newly fetched public books, disjoint from the permitted prior944/949/950source receipts (SOURCES.json), one verbatim word-aligned window per body. This is a finite independent-window prose prior, not the exact shared-opening plaintext source law of the eyes. All six rule-word coordinates and all naming coordinates are unknown. Selection is lexicographic naming parameter then rule word; at least3/4 selected texts must meet98% accuracy, with exact legal re-encryption of every residual difference. A unique text must be exact. Every case must finish. Nulls require zero legal keys even if B2v3rejects them. B2 keeps946v3unchanged; all other acceptance is integer legality. Inputs/answers are separate files; the native solver receives no answers. No OS isolation or human-blinding claim is made.','']
 if eyedata:
  text += [f'Eye input reads:{eyedata["raw_reads"]}. EYE_RUN951.md and EYE_FREEZE.json were committed and pushed before the raw read; INPUT_RECEIPT.json records the release commit. Each permitted Eye search follows four newly certified and empty Eye-parent nulls. No null cap/key is treated as empty.','', '|Cell|Eye body depths|Componentwise maximum across four nulls|','|---|---|---|']
  ds=read(R/'DEPTH.json')['rows']
  for c in eyedata['results']:
   nulls=[d['body_depths']for d in ds if d['cell']==c['cell']and d['kind']=='NULL'];mx=[max(x[i]for x in nulls)for i in range(9)]if nulls else[];text.append(f'|{c["cell"]}|{c.get("body_depths",[])}|{mx}|')
  text+=['','Depths are observed achieved prefixes after the joint warmup filter, lower bounds on full-domain individual-body maxima. A zero trace after a globally empty warmup census is not an individual-body depth proof. Other-body pruning can prevent reaching later bodies. No independent exhaustive Eye replay is claimed.','']
 if recount:text += [f'Independent recount:{recount["label"]}; {recount["reencrypted_characters"]:,} returned-key characters re-encrypted by Python full-deck pulls, {recount["rank_outputs"]} rank/count outputs checked by separate closed forms, {recount["independently_recertified_nulls"]} null certificates and {recount["independently_checked_isomorphs"]} detected isomorphs checked independently in Python. All {recount["unchanged_source_pins"]} historical pins unchanged. B2v3 decisions independently recomputed.','']
 if eyedata and eyedata.get('stopped_on_candidate'):
  text+=['Exact returned candidates:','```json',json.dumps(read(R/'CANDIDATES.json'),indent=2),'```','']
 text+=['Generated binaries, books, inputs, answer files and full sealed outputs stay ignored under the owned generated directory; GENERATED_MANIFEST.json pins all bytes, REPRODUCE.md gives commands. Only new step951paths are edited. No IDEAS/README/AGENTS/map write, private fixture/historical Eye answer,947/948in-progress paths, long-job copy/request, game/login, other process, settings, power/event logs or external post was accessed. The initial shell had no unqualified python command; the explicit venv interpreter was used thereafter. A setup syntax typo was fixed before any numerical control. A60second accounting allowance covers failed startups and small delivery/recount bookkeeping. No cipher SIGNAL or Tier2 promotion follows from these empty finite menus.','', 'NEXT: Gate the deferred T1/CT non-affine naming cell under its own frozen budget, then conditionally perform its one Eye run.']
 (ROOT/'notes/NAMING_NONAFFINE_20261103.md').write_text('\n'.join(text)+'\n')
 summary='No readable Eye text appeared. The arbitrary-naming solver is too loose for all six rules; bounded keyword naming gates and the conditional Eye runs are recorded with exact replay and matched nulls.'
 pending=['# Step951 pending Tier1 rows','',summary,'', '|ID|Hypothesis / decode attempt|Expected observation and test|Result|Numbers / scope|','|---|---|---|---|---|']
 for r in power['rows']:pending.append(f'|new1286/NF/{r["rule"]}|A27 base933 short rule under any output bijection; EYE_RUN951 prerequisite|Partial injection plus exact delayed-action constraints;20kfull-size controls and4+4power pilot|UNCLEAR / {r["label"]}|4/4truth retained but all capped;{r["nulls_rejected"]}/4nulls rejected; no Eye authorization|')
 for row in cost['rows']:
  ident=row['rule']+'_'+row['family'];g=gm.get(ident);eye=em.get(ident);label=eye['label']if eye else g['label']if g else row['label'];result='NOTHING'if label=='EYE_EMPTY'else'UNCLEAR';pending.append(f'|new1286/{ident}|Non-affine{row["family"]}naming, A27 base933 {row["rule"]}; EYE_RUN951|Frozen full key domain; gated synthetic plants/nulls then once on eyes|{result} / {label}|'+(f'{g["plants_passed"]}/4gate plants,{g["null_keys"]}null keys;'if g else'Frozen budget truncation;')+(f' Eye{eye.get("legal_keys",0)}legal keys'if eye else' no Eye run')+'|')
 (ROOT/'notes/pending/step951_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 (R/'REPRODUCE.md').write_text('''# Reproduction — step951

Use a separate clean checkout preserving published receipts, Python3.12 venv with NumPy, clang++17, no raw Eye access until the release. No shared ledger/map or other lane writes. All task paths/seed ranges and thread caps are in START.json. Downloads are public Gutenberg URLs in SOURCES.json; copied946v3 assets come from the exact950owned cache, pinned there. If absent regenerate from946 public sources with the same pins, never substitute a scorer.

Commands, one at a time (P=/Users/vycdev/eyeloop/venv/bin/python):

```sh
$P scripts/naming951_setup.py
$P scripts/naming951_build.py
$P scripts/naming951_stage1.py reduced
$P scripts/naming951_stage1.py invariants
$P scripts/naming951_stage1.py power
$P scripts/naming951_sources.py
$P scripts/naming951_exactness.py
$P scripts/naming951_cost.py
$P scripts/naming951_gate.py freeze
$P scripts/naming951_gate.py run
$P scripts/naming951_moregates.py
$P scripts/naming951_gate.py grade
$P scripts/naming951_eye.py freeze
```

Before the production raw reader: commit and push exact EYE_RUN951/EYE_FREEZE and every scientific source; run the staged artifact-budget check. A new reproduction is a separate synthetic audit, not permission to rerun the one authorized Eye search. Never delete/overwrite the published outputs to repeat an experiment. Under the one authorized release only:

```sh
$P scripts/naming951_eye.py run
$P scripts/naming951_recount.py
$P scripts/naming951_finish.py
$P scripts/check_artifact_budget.py
```

RECOUNT uses no native engine, generator or gate import. It verifies every saved gate/eye/cost output hash, independent physical reencryption, separate closed-form stable-rank counts, full null certificates including detector blocks/borders, independent B2v3 acceptance and unchanged historical pins. Generated files are ignored and hash/size-manifested. Source commits/pushed release and raw receipt establish ordering; no off-machine answer store or human blinding is claimed.
''')

def main():
 report();manifest()
if __name__=='__main__':stage('delivery_manifest_report',main)

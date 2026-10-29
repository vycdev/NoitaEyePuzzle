"""Compact task-local provenance/receipt closeout; never reads external answers."""
import datetime as dt
import json
import re
from pathlib import Path
import subprocess
import sys
from run import OUT, ROOT, GEN, read, save, sha, clock


def tidy_prose(text):
    prefixes='the|all|at|most|least|between|below|above|after|before|in|of|to|for|or|with|by|from|has|have|hard|fresh|balanced|took|accumulated|within|and|a|an|one|among|than|only|are|is'
    lines=[]
    for line in text.splitlines():
        if not line.startswith('|'):
            parts=re.split(r'(`[^`]*`)',line)
            for i in range(0,len(parts),2):
                part=re.sub(r'\b('+prefixes+r')(?=\d)',r'\1 ',parts[i],flags=re.I)
                part=re.sub(r'\b(Tier|Stage|step|lane)(?=\d)',r'\1 ',part)
                part=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',part)
                part=re.sub(r'(?<=[;:])(?=\d)',' ',part)
                part=part.replace('October29,2026','October 29, 2026').replace('2EN/2FI','2 EN/2 FI')
                parts[i]=part
            line=''.join(parts)
        lines.append(line)
    return '\n'.join(lines)+'\n'


def report(summary):
    protocol=read('protocol.json'); pilot=read('PILOT.json'); main=read('MAIN.json')
    info=read('INFORMATION.json'); residual=read('RESIDUAL.json')
    validation=read('VALIDATION.json'); factory=read('FACTORY_CONTROL.json')
    digest=sha(OUT/'protocol.json')
    clocks=[json.loads(x) for x in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    charged=clocks[-1]['charged_seconds']
    rows=[]
    for cell in protocol['cells']:
        case=[x for x in info['cases'] if x['cell']==cell]
        for lang in ('en','fi'):
            x=next(r for r in case if r['language']==lang)
            rows.append(f"|{cell}|{lang}|{x['requested_recipe_bits']:.3f}|{x['requested_slack_bits']:+.3f}|{x['gauge_fixed_support_upper_bits']:.3f}|")
    pilots='\n'.join(f"|{r['id']}|{r['status']}|{r['process_seconds']:.3f}|{int(r['witness'])}|{'N/A' if r['held_accuracy'] is None else format(r['held_accuracy'],'.4%')}|" for r in pilot['cases'])
    residual_rows='\n'.join(f"|{r['id']}|{r['cell']}|{r['bodies']}|{r['free_transposition_layers_total']}|{r['unresolved_deck_labels']}|{r['certified_training_key_class_log2_lower_bound']:.3f}|{r['representative_held_accuracy']:.4%}|" for r in residual['cases'])
    alt=sum(r['nontrivial_alternative'] for r in residual['cases'] if r['bodies']==9)
    pred_fail=sum(r['representative_held_accuracy']<.98 for r in residual['cases'] if r['bodies']==9)
    pred_diff=sum(r['representative_held_accuracy']<1 for r in residual['cases'] if r['bodies']==9)
    statuses='; '.join(f"{r['cell']}: {r['main_attempted']}/4 attempted" for r in summary['main'])
    search=read('SEARCH_SUMMARY.json')
    real=[r for r in search if not r['id'].endswith('.null')]
    build_range=[min(r['build_seconds'] for r in real),max(r['build_seconds'] for r in real)]
    conflicts=sum(r.get('conflicts',0) for r in real)
    note=f'''# Known-text fixed-action deck rung — October29,2026 (step123, lane3)

**No readable text was recovered. The binding pilot produced {pilot['exact_training_witnesses']}/4 legal exact training witnesses; the two shuffled-plaintext nulls produced {pilot['null_witnesses']} witnesses and {pilot['null_unsat']}/2 UNSAT proofs.** Main status: `{main['status']}`. A capped solver is UNKNOWN for family exclusion and does not establish identifiability. The supplied public-source plaintext is not recovered text. No Eye input was read, hashed or fitted; this known-text study earns zero owner recovery-gate credit.

**Separately, complete letter actions are not uniquely identifiable in any of the12 frozen full training plants:** each has a certified different legal action tuple with identical nine-body ciphertext. The selected alternatives change the held-out prediction in{pred_diff}/12 cases and fall below98% in{pred_fail}/12. This disproves unique action/prediction identification in those individual cases; it does not prove a98% recovery method impossible under source/key priors or estimate a population failure rate.

Owner/orchestrator Tier1 direction. Conservative UTC start `{protocol['start_utc']}`; hard12600-second measured-awake cap including closeout. Protocol frozen `{protocol['frozen_utc']}`, SHA256 `{digest}`, before any plant. Latest receipt checkpoint uses {charged:.3f} charged seconds; CLOCK.jsonl also includes before/after checks for every stage and fit. The Mac never sleeps per owner; charge is max(UTC elapsed, monotonic elapsed).

## Model, inputs and separation

83 sites,27 English or30 Finnish symbols. Emit `D[r[a]]`, then `D←D∘S∘T_a`, with an exact product of m transpositions fixed for each named letter. Uniform cells use m8/m16 and one83-cycle S with an independent reader bank; TC-m16-L3 uses the unchanged step109 two-class factory with c=.015673386. All actions satisfy universal no-double legality. Same-key reset for every body. The only scientific factory change is a fresh123000000 namespace; post-seal reference-copy controls match all {len(factory['cases'])} plant key tuples exactly.

All nine lengths are98/102/117/101/136/123/118/119/113 (1027 total), with the published shared-opening tree. Arm-A is unchanged: public natural background,12% substitutions, manufactured opening tree and optional/forced motif copies. Each model has four fresh plants, balanced2EN/2FI. The pilot has four additional m8 plants using only its first three bodies (317 raw characters). The hidden tenth body is a fresh256-character same-book natural window, encrypted from reset. JOBS.json records all trials; source loaders verify all nine public-book pins. Solver packets contain neither held-out body nor planted key.

`D0=id` fixes only the83! coordinate gauge. Readers, S and actions remain unknown. TC's c lies strictly between0 and1, so its legal support permits every S and every transposition endpoint pair; its nonuniform prior is not a hard constraint. LAW.md proves this and states the gauge, exact transposition-support count and oracle residual certificate.

The solver reads one explicit packet in generated/solver_worktree; answers stay in generated/evaluator. Every primary stage output was SHA-sealed before the evaluator opened a hidden key. This is process-interface separation, not an OS-enforced security boundary; the controller/evaluator is not blind. No key initialization, corpus lookup or language scorer enters the primary solver.

## Stage1: information and expected slack

The1027 observations reduce to918 distinct plaintext-prefix/current-letter observations;109 shared-prefix copies add no new observation. These are distinct histories, not proved distinct hidden physical states. The output ceiling is918·log2(83)=5852.286 bits. It is not an independent-information estimate. INFORMATION.json gives every letter's occurrence count, distinct clock positions and distinct prefix/read constraints for every full plant.

|Cell|Language|Requested 414+A·12m recipe bits|Output ceiling minus recipe|Gauge-fixed support upper bits including readers|
|---|---|---:|---:|---:|
{chr(10).join(rows)}

The requested recipe count overcounts ordered swap transcripts. Exact distinct T support has77.886539 bits at m8 and140.473571 at m16, before no-double conditioning. Even adding an unknown shuffle and injective readers gives at most2682.083–2933.086 bits for m8 and4371.933–4810.697 for m16. These are conservative support upper counts, not key entropy or observable-behavior lower counts. In particular, the nominal Finnish m16 deficit is insufficient to invoke the information-shortage bypass. The binding m8 pilot therefore ran. Some rare letters occur only once or are absent entirely; their future-output effects require the post-seal dependency audit rather than treating current-letter output counts as action information.

## Stage2: binding pilot

The exact Z3 array/bitvector solver enforces permutation S, the uniform single-cycle orbit, injective readers, exact m swap-store layers, inverse actions and universal no-double. A complete plaintext-prefix trie shares opening paths; each observed card is propagated through its last observation. No supplied component, shortened crib, answer hint or incomplete suffix is used. One solver thread, one numerical worker, fixed seed and1200-second solver budget per fit;1202-second own-child wall guard includes output overhead. All four plants and two nulls were run with unchanged settings.

|Case|Status|Process seconds|Legal exact training witness|Held-out accuracy from solver|
|---|---|---:|---:|---:|
{pilots}

Pilot gate: at least3/4 exact training witnesses plus both nulls proved UNSAT. Result: **{'PASS' if pilot['passed'] else 'FAIL'}**. A missing witness after timeout is not an UNSAT result. OUTPUT_SEALS.jsonl commits every primary output; raw search counters, build time and cap reasons are in the manifested outputs. Wrong-plaintext nulls independently shuffle complete bodies, so they can violate reset/shared-opening reader constraints; their rejection does not measure tree-preserving false-crib rejection.

The measured failure point is constraint search: primary model builds took{build_range[0]:.3f}–{build_range[1]:.3f} seconds, and the four fits accumulated{conflicts:,.0f} conflicts without an accepted witness. SEARCH_SUMMARY.json retains compact build/path/assertion/search counters. No case was rerun or retuned.

## Stage3: full main

{statuses}. Main status is `{main['status']}`. No full-cell RUNG PASS or PARTIAL is claimed without an actual recovered key. Full nine-body solver successes, solver held-out accuracy and main null witnesses are unmeasured when the binding pilot stops the run. The12 full plants were generated before the pilot for Stage1 counts and the requested post-seal freedom measurement; oracle replays below are not main solver attempts.

The frozen main upper cap is25 minutes per fit. Because18 such fits plus the pilot cannot all consume that maximum within3.5 hours, the protocol would divide the remaining research budget equally across all18 fits and reserve900 seconds for closeout. No budget extension or case rerun occurred.
All16 planted keys become exposed development data during the oracle audit; the12 unrun full plants must not be reused as fresh blind tests.

## Constructive residual freedom after sealing

With the planted coordinates/key supplied only to the evaluator, walk every output dependency backwards through all earlier actions. A generating transposition is free only when both endpoints are outside every query at its layer, across all repeated letter occurrences. Enumerate one selected free layer per letter, filter universal legality, and multiply the independent per-letter distinct-action counts. Permutations of unqueried initial-deck labels add a factorial factor. LAW.md gives the proof; RESIDUAL.json gives every per-letter queried-site count, free layer index and exact selected-family count. This reports a lower bound, not all feasible keys or independent freedom for every displayed free layer.

|Packet|Cell|Bodies|Free generating layers|Unresolved initial labels with other components fixed|Certified log2 training-key-class lower bound|Oracle alternative held-out accuracy|
|---|---|---:|---:|---:|---:|---:|
{residual_rows}

Among12 full plants, {alt} have a nontrivial action/deck alternative in this restricted constructive family; {pred_fail} selected alternatives predict below98%. Every representative re-encrypts every supplied body exactly under a legal exact-m key. Alternative choice is lexicographic, without held-out selection; the representative swaps the first two unqueried initial-deck labels when at least two exist. One unqueried label is forced by permutation completion and is not reported as unresolved freedom. Its accuracy is an oracle identifiability diagnostic, never recovered-key accuracy or gate credit. A matching held-out prediction or a zero log2 lower bound does not prove uniqueness. The independent83! coordinate gauge contributes413.899301 bits of naming ambiguity but no prediction freedom.

CERTIFICATES.json pins the complete alternative keys and held-out difference positions under ignored generated/certificates. A separate export pass reconstructs each key from the compact displayed layer/deck changes, checks its exact-m factorization/legality, and independently physically re-encrypts every training body before sealing it. These finite legal-key witnesses make each non-identifiability claim directly reproducible.

Primary success requires a legal exact training fit and at least98% held-out ciphertext prediction. Any nonexact residual must have the exact all-word functional-equivalence certificate (synchronized-site BFS, at most83² pairs); this entails identical predictions for the deterministic model. Merely sharing the training-fit set is not this certificate. Exact held-out prediction is accepted as specified, without claiming universal identification from one finite held-out body.

## Validation, limits and delivery

The independent physical-card encoder/inverse-position decoder verifies {len(validation['supplied_key_cases'])} supplied-key cases and {validation['supplied_key_characters']} characters, with legal keys and exact held-out replay. All16 random coordinate conjugations also pass the all-word equivalence certificate and physical training replay. {len(validation['tiny_complete_comparisons'])} tiny full-known-ciphertext SAT comparisons match exhaustive complete-key enumeration, using {validation['tiny_legal_gauge_keys']} legal N5/A2/m1 gauge tuples. These validate the new encoding; they do not repeat or depend on step118's audit of step104 split-and-rejoin counts. All output seals and frozen code pins are checked. FACTORY_CONTROL.json separately verifies the copied step109 factory.

Four full-size nine-body SMT controls with every key component supplied pass in2.034–2.508 seconds, covering all three cells and both alphabet sizes. A fifth supplied-key control changes the final ciphertext symbol and is UNSAT in1.542 seconds. These use an explicitly marked diagnostic copy that additionally fixes swap endpoints; the primary solver and frozen worktree copy remain byte-identical. Both pilot nulls also have independent reset-prefix impossibility certificates (plaintext pair prefix0 versus ciphertext prefix24). VALIDATION.json records these checks.

Search failure and oracle alternative keys do not recover unknown plaintext, supply a new cipher SIGNAL, promote Tier2, exclude a family or change the owner's98%+proven-equivalence gate. Frozen null rejection is limited to independently shuffled plaintexts. The main cohort is not a passed recovery campaign. Future work needs a stronger constraint search and separate evidence for prediction identifiability.

Every task output, explicit cache and temporary path is repository-local. No package installation, game/saves/login, contact, external research posting, system/power change, power/event-log audit or other-process intervention occurred. macOS refused nice -n10; lower scheduling priority is unconfirmed, while one-worker/one-thread limits were maintained. Initial filename-only results discovery was broader than the exact-path rule; no restricted contents were exposed. DEVIATIONS.json records both limits and the conservative null/equivalence readings. Historical receipts and all shared ledger/map files remain unchanged. Only this report, task receipts/code and step123 pending rows are owned writes.

Reproduction: results/known_text_deck_rung_20261029/REPRODUCE.md. Compact evidence: protocol.json/.sha256, CLOCK.jsonl, INFORMATION.json, PILOT.json, MAIN.json, RESIDUAL.json, VALIDATION.json, FACTORY_CONTROL.json, SUMMARY.json, PROVENANCE.json and GENERATED_MANIFEST.json. Bulk stays ignored.

NEXT: Benchmark full-size m8 action recovery with S and the reader map supplied.
'''
    (ROOT/'notes/KNOWN_TEXT_DECK_RUNG_20261029.md').write_text(tidy_prose(note))
    pending=f'''The exact known-text solver found {pilot['exact_training_witnesses']} legal training witnesses in four full-deck three-body pilots, so the binding pilot {'passed' if pilot['passed'] else 'failed'} and the main status is {main['status']}. No readable text was recovered; post-seal oracle alternatives and parameter counts diagnose the remaining search and identifiability questions without reading or fitting the Eyes.

|Tier1 ID|Idea and falsifiable prediction|Finite test and numerical result|Reading and limits|Evidence|
|---|---|---|---|---|
|step123-information|Nine-body known plaintext may identify fixed finite-m actions|918 history/read constraints,5852.286-bit output ceiling; m8 recipe slack+2558.387 to+2846.387 bits; m16−321.613 to+254.387; distinct T support77.887/140.474 bits|UNKNOWN for uniqueness; recipe deficits overcount transcripts; no actual-input work|[Report](../KNOWN_TEXT_DECK_RUNG_20261029.md), INFORMATION.json, LAW.md|
|step123-known-text-solver|Exact unknown-component finite-action solver can pass known-text rung|Pilot {pilot['exact_training_witnesses']}/4 exact training fits; {pilot['null_witnesses']} null witnesses, {pilot['null_unsat']}/2 UNSAT; main {main['status']}|{'PASS pilot only' if pilot['passed'] else 'FAIL binding pilot'}; capped search UNKNOWN for model exclusion; no readable recovery, SIGNAL or owner-gate credit|PILOT.json, MAIN.json, OUTPUT_SEALS.jsonl|
|step123-residual|Training-equivalent legal actions/decks can leave held-out predictions undetermined|{alt}/12 full plants have a nontrivial certificate in the restricted oracle family; {pred_fail}/12 selected alternatives below98% held-out|Constructive lower bounds with planted components; not unknown-key solver success or a total class count|RESIDUAL.json, SUMMARY.json|

NEXT: Benchmark full-size m8 action recovery with S and the reader map supplied.
'''
    (ROOT/'notes/pending/step123_IDEAS_ROWS.md').write_text(tidy_prose(pending))


def main():
    clock('closeout_before_receipts')
    protocol=read('protocol.json')
    assert sha(OUT/'protocol.json')==(OUT/'protocol.sha256').read_text().split()[0]
    for pin in protocol['code_pins']: assert sha(OUT/pin['path'])==pin['sha256']
    for pin in protocol['reference_pins']: assert sha(pin['path'])==pin['sha256']
    assert sha(GEN/'solver_worktree/solver.py')==sha(OUT/'solver.py')
    inputs=read('generated/GENERATOR_IO.json')['files']
    source=[]
    for name in inputs:
        p=Path(name)
        assert '/scratch/' not in name and '/data/derived/' not in name
        source.append(dict(path=name,bytes=p.stat().st_size,sha256=sha(p)))
    for name in ['audit.py','factory_control.cjs','finalize.py']:
        p=OUT/name; source.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p),role='post-seal diagnostic code'))
    save('PROVENANCE.json',dict(files=source,policy='Only generator IO allowlist plus own post-seal diagnostic code. No step118/actual Eye/private input.'))
    bulk=[]
    # Enumerate only this owned generated directory, never historical results.
    for p in sorted(GEN.rglob('*')):
        if p.is_file(): bulk.append(dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=sha(p)))
    save('GENERATED_MANIFEST.json',dict(files=bulk,total_bytes=sum(x['bytes'] for x in bulk)))
    pilot=read('PILOT.json'); main=read('MAIN.json'); residual=read('RESIDUAL.json')
    bycell=[]
    for cell in protocol['cells']:
        full=[r for r in residual['cases'] if r['cell']==cell and r['bodies']==9]
        bycell.append(dict(cell=cell,main_status=main['status'],main_attempted=0 if main['status'].startswith('NOT_RUN') else 4,
            residual_log2_lower_bound_range=[min(r['certified_training_key_class_log2_lower_bound'] for r in full),max(r['certified_training_key_class_log2_lower_bound'] for r in full)],
            free_transposition_layer_range=[min(r['free_transposition_layers_total'] for r in full),max(r['free_transposition_layers_total'] for r in full)],
            unresolved_deck_labels_range=[min(r['unresolved_deck_labels'] for r in full),max(r['unresolved_deck_labels'] for r in full)],
            representative_held_accuracy_range=[min(r['representative_held_accuracy'] for r in full),max(r['representative_held_accuracy'] for r in full)],
            nontrivial_alternative_cases=sum(r['nontrivial_alternative'] for r in full),
            alternative_prediction_failures=sum(r['representative_held_accuracy']<.98 for r in full)))
    summary=dict(pilot_exact_training=pilot['exact_training_witnesses'],pilot_cases=4,
        pilot_null_witnesses=pilot['null_witnesses'],pilot_null_unsat=pilot['null_unsat'],pilot_passed=pilot['passed'],
        main=bycell,readable_recovered=False,actual_eye_access=False,owner_gate_credit=0,
        inference='Binding pilot failure is solver failure/UNKNOWN for model identifiability. Oracle residual alternatives are constructive lower bounds, not recovered keys.')
    save('SUMMARY.json',summary)
    full=[r for r in residual['cases'] if r['bodies']==9]
    summary['full_plant_nonunique_action_cases']=sum(r['changed_letter_actions']>0 for r in full)
    summary['full_plant_selected_alternative_prediction_changes']=sum(r['representative_held_accuracy']<1 for r in full)
    summary['full_plant_selected_alternative_below98']=sum(r['representative_held_accuracy']<.98 for r in full)
    summary['inference']='Unknown-key solver fails its binding pilot. Legal different actions prove non-uniqueness for all12 frozen nine-body plants; selected heldout counterexamples are individual-case results, not a population rate or proof that98% recovery with priors is impossible.'
    save('SUMMARY.json',summary)
    search=[]
    for r in pilot['cases']:
        out=read('generated/solver_worktree/'+r['id']+'.output.json')
        z={k:out.get(k) for k in ['status','seconds','build_seconds','path_variables','trie_nodes','assertions','reason']}
        z['id']=r['id']
        for name in ['conflicts','decisions','max-memory','time']:
            match=re.search(r':'+name+r'\s+([0-9.]+)',out.get('statistics',''))
            if match: z[name]=float(match.group(1))
        search.append(z)
    save('SEARCH_SUMMARY.json',search)
    clock('closeout_receipts_checkpoint')
    report(summary)


if __name__=='__main__': main()

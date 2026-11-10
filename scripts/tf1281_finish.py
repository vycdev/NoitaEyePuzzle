"""Close the explicitly gated FI-stop path and preserve compact receipts."""
from tf1281_common import *
from tf1281_replay import replay, manifest

def main():
    clock('closeout_start')
    dev=read(R/'DEV_FI.json');assert not dev['passes'],'CONTINUE_GATED_STAGES_IF_FI_PASSES'
    stage0=read(R/'STAGE0.json');out=read(G/'outputs/dev_FI_completion.json')
    if not (R/'INPUT_SCOPE.json').exists():
        p=read(G/'inputs/dev_FI_completion.json');present={v for row in p['crib'] for v in row if v is not None}
        absent=sorted(set(range(27))-present);facts=p['witness_rows']
        dump('INPUT_SCOPE',dict(utc=utc(),known_characters=sum(v is not None for row in p['crib'] for v in row),
             distinct_known_letters=len(present),absent_letters=[dict(letter=j,name=ABC[j]) for j in absent],
             witnessed_rows=sum(map(len,facts.values())),free_rows=27*83-sum(map(len,facts.values())),
             free_rows_on_absent_letters=sum(83-len(facts.get(str(j),{})) for j in absent),
             scope='Input/certified-prefix-only accounting; no planted answers read.'))
    scope=read(R/'INPUT_SCOPE.json')
    progress=out.get('progress',{});stats=out.get('stats',{})
    next_task='Test sparse-move inverse-path propagation on fresh 1249 plants with all plaintext supplied.'
    skipped=dict(status='NOT_RUN',reason='Stage1 FI did not pass within the900-second completion cap; required conditional prerequisite is closed.')
    final=dict(utc=utc(),start=START,elapsed_seconds=clock('final_summary'),
          status='STOP_STAGE1_FI_FAILED',stage0_status='PASS',fi=dev,en=skipped,
          fresh_rungs=[dict(fraction=f,plants_tested=0,passes=None,nulls_tested=0,**skipped) for f in (.75,.5,.25)],
          tracked=dict(solver='TCFIX1281 assumption-row1245 + literal card provenance',
               family='1249 narrow identity/3-cycle/two swaps; names supplied; k=26',
               known_counts=[73,76,87,75,102,92,88,89,84],known_total=766,characters=1027,
               lowest_passing_known_letter_rung=None,budget=dict(prefix=840,completion=900),fresh_tested=0),
          input_scope=scope,gate_credit=0,partial_text_route_closed=True,readable='Synthetic supplied-key/near-complete-key control texts only; no full FI suffix certificate or Eye text.',
          no_eye_read_hash_or_fit=True,next=next_task)
    dump('FINAL',final)
    witnessed=dev['witnessed_rows'];released=dev['released_rows'];kept=dev['kept_rows']
    seconds=dev['call']['seconds'];suffixes=dev['distinct_suffix_texts']
    selected=dev['selected'];correct=selected[0]['correct'] if selected else None
    character_result=f"{correct}/1027" if correct is not None else 'not gradable: no full selected text'
    uniqueness='proved under final assumptions' if dev['enumeration_exhausted'] and suffixes==1 else 'UNKNOWN'
    sol=progress.get('solver',{})
    note=f'''# TCFIX — step 1281, lane 2

**Conditional FI completion does not pass: {out['status']} after {seconds:.2f}s; {suffixes} full suffix certificates.** The 900-second cap is the precise blocker. Stage0 passes; EN, fresh 75%/50%/25% plants and both language nulls are not run because FI success is their explicit prerequisite. Readable synthetic control texts appeared; no new full FI development text or Eye text appeared. This closes lane2's partial-text route without a passing rung.

**Tracked number:** TCFIX1281 / 1249 narrow law, names supplied, k=26 / known letters tested **766/1,027**, lowest sufficient rung **unestablished** / prefix **840s** + completion **900s** per gated case / fresh **0 tested, 0 passes credited**.

|Check / development result|Receipt|
|---|---|
|Pins and FI prefix|6c440be673cc716159f38db1bfeea776793a906b and 7d20f7b8d5c407bd78f50f5bd0762bbf23f01e94 verified; 766 letters,360 retained ties|
|1278 suite replay|10/10 roundtrips (10,270 characters),10/10 three-free-row exact completions; wrong hard row and legal wrong move UNSAT;66 legal six-card keys and12 prefix row classes agree|
|New assumption controls|Wrong witnessed row occurs in returned core; releasing only it recovers exact text; automatic loop also exact (2 rows released); assumption-based tiny enumeration agrees; Stage0 {stage0['call']['seconds']:.2f}s|
|FI rows|{witnessed} witnessed; {released} released; {kept} kept; {dev['solve_calls']} native SAT calls; {len(out.get('releases',[]))} core release events|
|FI full characters / suffixes|{character_result}; {suffixes} distinct suffix texts; uniqueness {uniqueness}; no full re-encryption or residual-equivalence certificate|
|EN and fresh rungs/nulls|NOT RUN; FI conditional prerequisite failed; no owner-gate credit or actual-input authorization|

Witnessed rows are taken only from the certified FI prefix key's inverse observation paths, never from the plant. Each enters as a selector assumption implying its action row value; none is promoted to a forced fact. Unwitnessed rows remain variable; supplied named letters, reader bank and the model's fixed identity move remain hard. Of719 free rows,581 belong to seven letters absent from the known prefixes (20 distinct known letters). A literal forward deck tracks action-edge provenance, learns guarded contradictions, and would return an UNSAT core over witnessed selectors. The release rule uses the smallest certified core found by at most16 bounded deletion trials, then releases all its rows; it does not claim a globally minimum core. Once a full text exists, whole-suffix blockers enumerate up to20 texts under unchanged final assumptions.

The fixed model is emit, cyclic advance, then identity/3-cycle/two swaps, with selected S3 branch (6,70),(7,83). Known counts/message are [73,76,87,75,102,92,88,89,84]. FI used {progress.get('rounds',0):,} refinement/native rounds, {sol.get('decisions',0):,} SAT decisions and {sol.get('conflicts',0):,} conflicts; reason `{out.get('reason')}`. These are capped search costs, not an impossibility result. No omitted stage is attributed to missing implementation or unavailable data.

Start {START}; nonsleeping Mac UTC is charged as awake. One single-thread solver child at a time, timed and reaped, with a6GiB disk floor before every launch. All new files are task-owned; old inputs and shared ledgers/maps remain untouched. Compact receipts are in `results/tcfix_1281_20261110/`; ignored bulk in `generated/tf1281/`. Regeneration/dependencies/hashes are in `BULK_MANIFEST.json`; independent physical replay is `scripts/tf1281_replay.py`. SAT cores trust the pinned encoding; no independent DRAT proof is claimed.

NEXT: {next_task}
'''
    (ROOT/'notes/TCFIX_20261110.md').write_text(note)
    pending=f'''# Step1281 — TCFIX, lane2

Releasable witnessed-row completion passes all correctness controls but FI caps without a full suffix certificate. All later development/fresh/null stages remain gated off; there is no readable Eye output, owner-gate credit or passing known-letter rung, and this partial-text route is closed.

|Tier|Hypothesis / expected observation|Test|Result / numerical scope|Evidence|
|---|---|---|---|---|
|1|Prefix-witnessed rows, held as assumptions, make unknown suffixes tractable without proving row entailment.|Pinned1249 law; full variable action rows; literal deck provenance; native UNSAT-core release;900s FI completion.|UNCLEAR: {witnessed} witnessed, {released} released, {kept} kept; {dev['solve_calls']} SAT calls; {suffixes} full suffixes; full characters {character_result}; uniqueness {uniqueness}. Capped search, no family exclusion; EN/fresh75/50/25/nulls NOT_RUN.|[Report](../TCFIX_20261110.md); results/tcfix_1281_20261110/DEV_FI.json|
|1|A wrong witnessed row can be located and released without weakening known letters.|1278 suite plus wrong-selector core, exact recovery after release and finite assumption enumeration.|PASS:10/10 exact three-row controls;66-key/12-row finite agreement;wrong selector in core;release-only-wrong andautomatic loop exact;Stage0 {stage0['call']['seconds']:.2f}s.|results/tcfix_1281_20261110/STAGE0.json; REPLAY.json|

Tracked number: TCFIX1281 | 1249 narrow law; names supplied;k=26 | known766/1027, counts[73,76,87,75,102,92,88,89,84];lowest passing rungUNESTABLISHED | prefix840s+completion900s | fresh0 tested/0 credited.

NEXT: {next_task}
'''
    target=ROOT/'notes/pending/step1281_IDEAS_ROWS.md';target.parent.mkdir(exist_ok=True);target.write_text(pending)
    replay();manifest();checkpoint('CLOSEOUT',status=final['status'])
    dump('DELIVERY_CODE',dict(utc=utc(),files=[pin(v) for v in sorted((ROOT/'scripts').glob('tf1281_*.py'))],
         notes=[pin(ROOT/'notes/TCFIX_20261110.md'),pin(target)],
         changes_after_fi_freeze='Only replay and gated-stop reporting scripts added; fitting/runtime code unchanged.'))
    print('CLOSEOUT',final['status'],flush=True)

if __name__=='__main__':main()

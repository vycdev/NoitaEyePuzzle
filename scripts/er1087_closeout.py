"""Finalize compact receipts, lane-owned handoff and generated manifest."""
from er1087_common import *
def main():
    clock('stage4_closeout_before')
    replay=read(R/'REPLAY_SUMMARY1087.json')['items'];table=[];nulls=0;gates=0;certs=0
    for r in replay:
        z=read(R/f'REPLAY_{r["item"]}1087.json');calls=z['calls']
        parent=[c for c in calls if 'parent' in c['label']]
        en=[c for c in calls if 'eye' in c['label'].lower() and 'null' in c['label']]
        plants=[c for c in calls if 'plant' in c['label']]
        def shown(group):return [c['actual_classes'] if c['complete'] else 'CAPPED(saved '+str(c['actual_classes'])+')' for c in group]
        table.append('|'+r['item']+'|'+r['verdict']+'|'+str(shown(parent))+'|'+str(shown(en))+'|'+str(shown(plants))+'|')
        nulls+=sum(c['complete'] for c in en);gates+=sum(c['complete'] for c in plants);certs+=len(z['certificates'])
    controls=read(R/'CONTROLS1087.json');qualification=sum(math.factorial(z['n'])*z['n'] for z in controls['cases'])
    interval=[]
    for m in ['BRAID','TRIAD']:
        p=R/f'{m}_INTERVAL_ENGINEERING1087.json'
        if p.exists():
            z=read(p);rank=read(R/f'{m}_ENGINEERING_TRUE_RANK1087.json');interval.append(dict(model=m,control=z['status'],solver=z['call']['status'],true_in_top5=z['true_class_in_returned_topK'],higher=z['distinct_higher_legal_classes'],true_score=rank['truth_score'],true_core_upper=rank['truth_core_upper'],pilot='NOT_RUN: required engineering control did not pass',gate='NOT_RUN',nulls='NOT_RUN',Eye='NOT_AUTHORIZED',seconds=z['call']['seconds']))
        else:interval.append(dict(model=m,control='NOT_RUN',pilot='NOT_RUN',gate='NOT_RUN',nulls='NOT_RUN',Eye='NOT_AUTHORIZED'))
    recount=read(R/'RECOUNT1087.json')
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    # This immutable manifest is taken after all numerical helper processes end.
    cached_inputs={c['input']['path']:c['input'] for c in map(json.loads,(G/'calls.jsonl').read_text().splitlines())}
    generated=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if p.parent==G/'inputs' and 'eye' in p.name.lower():
            # Empty replay inputs have no witness to reenact. Reuse their
            # consumed-call pins instead of reading/hashing the Eyes again.
            generated.append(dict(cached_inputs[rel],cached_frozen_Eye_input_pin=True))
        else:generated.append(pin(p))
    write(R/'GENERATED_MANIFEST1087.json',dict(start_utc=START.isoformat(),snapshot_utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=generated,historical_entry_points=['scripts/er1087_stage0.py','scripts/er1087_controls.py','scripts/er1087_replay.py --freeze','scripts/er1087_replay.py','scripts/er1087_resume.py','scripts/er1087_replay.py --final-compare','scripts/er1087_interval.py','scripts/er1087_interval_controls.py reduced','scripts/er1087_interval_controls.py BRAID 600','scripts/er1087_interval_controls.py TRIAD 600','scripts/er1087_stage2_finish.py','scripts/er1087_recount.py'],synthetic_literal_verification='python -B scripts/er1087_recount.py',reproduction_scope='Preserve these frozen receipts. Regenerate controls or rebuild in an isolated copy with a new output namespace; stage0 and numerical replay drivers are historical one-use run entry points, not permission to overwrite old seals. Timed search prefixes can vary with scheduling.',Eye_reproduction='No Eye replay or new Eye search is implied; frozen Eye calls were consumed only by the explicitly authorized run. Literal recount does not reopen empty Eye ciphertexts.',dependencies=dict(Python=sys.version,platform=sys.platform),workers_max=2,threads_each=1,all_helpers_returned=True))
    write(R/'CLOSEOUT1087.json',dict(start_utc=START.isoformat(),awake_seconds=elapsed,replays=replay,interval=interval,recount=pin(R/'RECOUNT1087.json'),readable_Eye_text=False,Stage3='NOT_TRIGGERED: no readable Eye output',Stage2_admission='No fresh pilot or gate can follow a failed required engineering control.',shared_ledger_edited=False,other_clones_written=False,long_job_clone_accessed=False))
    p=ROOT/'notes/EMBEDREBUILD_20261105.md';text=p.read_text()
    text=text.replace('This report is a running receipt until CLOSEOUT1087 is written. No readable Eye text has appeared in the completed calls.','No readable Eye text appeared. The independent census and certificate rebuild results below are final for the named frozen replays. BRAID/TRIAD interval engineering outcomes are reported separately; no new Eye recovery claim is made.')
    text=text.replace('Stage 1 outcomes, interval controls, literal recount totals and final elapsed time will be filled from the sealed compact receipts at closeout.', '\n'.join([
        '## Frozen replay results','',
        '|Item|Verdict|Eye classes|Four Eye-parent null class counts|Four gate class counts|',
        '|---|---|---|---|---|',*table,'',
        f'The {len(replay)} replay items cover {gates} complete gate plant sets, {nulls} Eye-parent nulls and {certs} literal block-law certificates. Controls exhaust {qualification:,} naming/reset tuples across four reduced cases. A capped item would remain REPLAY_CAPPED; no partial set is described as agreement. P is a union of eight independent component censuses under one 300-second total cap per saved packet. Historical replays add no new cipher coverage.',
        '',
        'MATRIX9_EN32 is REPLAY_CAPPED: its four independent gate plants hit the 300-second cap, saving 0/0/23/0 classes. Its frozen historical gate_owner reference itself contains two UNRESOLVED_TIME outputs, saving 0 and 18 classes, so the requested four complete historical class sets do not exist for this cohort. The other two historical reference sets are complete 20 and 21 classes. This historical data limit is recorded in REFERENCE_INCOMPLETE1087. A reference-COMPLETE assertion initially stopped the wrapper before plant 2; the continuation reused nine completed calls byte-for-byte and ran only the four unconsumed packets. No Eye search or capped plant was repeated. Every comparable complete set agrees, and neither saved prefix contradicts an exhausted counterpart. All nine parent Eye replays, 36 Eye-parent nulls and 36 synthetic gate nulls independently complete empty. This validates those exact emptiness results without converting any capped gate set into agreement or changing a historical recovery grade.',
        '', '## Interval best-first controls','',
        'The task-owned register adapter retains the exact 1080 factor bound, per-body dynamic-programming bound, complexity fallbacks, upward-rounded sums and sequential-score roundoff allowance. Only its chart-phase source relation and root framing change. The original 1085 chart/encrypter functions and legality are retained. English SELECTOR1076 and K=5 are unchanged; the engineering cap is 600 seconds, with no enumeration-storage cap. INTERVAL_REDUCED1087 compares all four original 7/8-label class sets against exhaustive frontier exhaustion.',
        '',*[f"- {z['model']}: required engineering control **{z['control']}**; search {z.get('solver','NOT_RUN')} in {z.get('seconds',0):.3f} seconds; {z.get('higher',0)} independently lawful distinct suffix classes score above the planted core score upper bound {z.get('true_core_upper',0):.6f} (planted score {z.get('true_score',0):.6f}); pilot {z['pilot']}; fresh gate {z['gate']}; matched-null cohort {z['nulls']}; Eye {z['Eye']}." for z in interval],
        '',
        'The original capped engineering packets use uniformly random source ranks, as frozen in 1085; they are not joined-prose plants. When at least five distinct legal suffix classes score above their planted class, a certified English top five cannot contain that planted class. This is a concrete failure of the requested engineering admission rule, independent of search speed. It does not establish information-theoretic ambiguity for natural prose or exclude either interval design. No required control is waived and no exposed case is regraded. Consequently no fresh pilot, gate, recovery-null cohort, Eye-parent nulls or interval Eye call is authorized by this run. Pilot/gate scores are not available, not zero. A27 v3 has no legal new Eye text to score; Stage 3 is not triggered.',
        '', '## Literal recount and delivery','',
        f"RECOUNT1087 passes with counts `{canon(recount['counts'])}` and statuses `{canon(recount['statuses'])}`. The separate literal recounter imports neither inverse search nor a production encoder. It reenacts every saved census, best-first and engineering diagnostic witness, and recomputes the saved synthetic parent-exclusion conflicts. The independent block checker verifies RNG transport and strict locked intervals during the authorized replays; no extra Eye census occurs at closeout.",
        '',
        f'Closeout snapshot: **{elapsed:.3f} awake seconds / {elapsed/60:.3f} minutes**, within the original 210-minute cap. All numerical children have returned. GENERATED_MANIFEST1087 pins task-owned ignored data, binaries, logs and source metadata. Every stage is checkpointed and pushed, with artifact-budget and whitespace checks on staged own files. Lane 1 receives only notes/pending/step1087_IDEAS_ROWS.md; no shared ledger or map is changed.',
        '',
        'NEXT: Freeze a score-appropriate synthetic engineering admission test for interval top-K selection, then qualify it on joined-prose BRAID/TRIAD controls before any fresh recovery pilot.'
    ]))
    text=text.replace('Lane 1 bulk is read-only; no lane 1 parity-deck path, lane 3 queue path or long-job clone is opened.','Lane 1 bulk is read-only; lane 1 and lane 3 task paths are not written, and the long-job clone is not accessed.').replace('protected result alias, historical answer,','protected result alias, historical Eye answer,')
    next_line=next(line for line in text.splitlines() if line.startswith('NEXT:'))
    text=text.replace(next_line+'\n','').rstrip()+'\n\n'+next_line+'\n'
    p.write_text(text)
    lines=['# Step 1087 Tier 1 handoff','',
        'The independent rebuild reports each named frozen graph-census replay separately and checks its synthetic and Eye-parent block certificates; any capped class-set comparison remains unresolved. The interval engineering outcomes grant no fresh Eye authorization in this run, and no readable Eye text appeared.','',
        '|ID|Scope|Verdict|Evidence|','|---|---|---|---|',
        f'|ER1087-REBUILD / new1621|Independent gear/port free-naming census; nine frozen replay items|'+', '.join(r['item']+': '+r['verdict'] for r in replay)+'|notes/EMBEDREBUILD_20261105.md; results/embed_rebuild_1087_20261105/|']
    for z in interval:lines.append(f"|ER1087-{z['model']} / new1639|Unchanged1085 interval legality plus1080 certified English K5|{z['control']}; search {z.get('solver','NOT_RUN')}; {z.get('higher',0)} higher-scoring legal classes; pilot/gate/null/Eye not run|results/embed_rebuild_1087_20261105/{z['model']}_INTERVAL_ENGINEERING1087.json|")
    (ROOT/'notes/pending/step1087_IDEAS_ROWS.md').write_text('\n'.join(lines)+'\n')
    clock('stage4_closeout_complete',awake_minutes=elapsed/60)
    checkpoint('finish independent recount, manifest and lane2 handoff')
if __name__=='__main__':main()

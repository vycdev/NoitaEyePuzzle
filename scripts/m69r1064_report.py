"""Compact final report and lane1 pending rows from sealed step1064 receipts."""
from m69r1064_audit import *

def main():
    recount=read(R/'RECOUNT1064.json')
    assert recount['status']=='PASS'
    pins=read(R/'PINS1064.json')
    collector=read(R/'COLLECT1009_READY.json')
    account=read(R/'ACCOUNT1064.json')
    eyes=[read(R/f'EYE1064_{name}.json') for name in IDS if (R/f'EYE1064_{name}.json').exists()]
    hits=sum(len(e['legal_keys']) for e in eyes)
    rows=[
        '# Frozen M69-02 / M69-05 sweeps and 1009 collector — step 1064, lane 3','',
        ('**Readable text appeared only in synthetic controls. No readable Eye text appeared.**'
         if not hits else '**Legal Eye keys appeared; retained text needs Tier 2 review. No solved claim.**'),
        '',f'Start: **{START.isoformat()}**. Recount checkpoint: **{account["utc"]}**, '
        f'**{account["awake_seconds"]/60:.2f} awake minutes**. Git delivery follows this checkpoint. '
        'All UTC elapsed time is conservatively charged as awake under the supplied never-sleeps premise. '
        'One numerical worker and library thread limits of one throughout; no engine was launched for collector tests. '
        'The four-hour cap includes setup, waits, checks and closeout.',
        '',f'Stage 0 **PASS: {len(pins["checks"])} pin checks**. REQUEST_DRAFT_989, '
        f'freeze **{pins["freeze_commit"]}**, implementation **{pins["implementation_commit"]}**, '
        'all frozen consumer hashes, inherited pins, gate results, binaries and exact sizes/hashes of '
        'the six required ignored inputs match. Ten named historical synthetic replay inputs/answers/outputs '
        'also match the original manifest. No rebuild. Both rows retain their historical **4/4 exact gates**; '
        'this step earns no new gate credit. See [PINS1064](../results/m69run_1064_20261105/PINS1064.json).',
        '', 'The copied consumer changes **only its output-containment directory**, exactly the 1059 adaptation '
        'with the path changed to this task. Numerical code, framing, seed law, binaries, read bank, alphabet '
        'and 40-second / 2^24-seed maximum native chunks are frozen. '
        '[LONGRUN_STORAGE_DIFF1064.patch](../results/m69run_1064_20261105/LONGRUN_STORAGE_DIFF1064.patch) '
        'records the complete diff. The supervisor seals/pushes nulls at the existing null/Eye boundary and '
        'stops after the first durably written key-containing chunk. Its actual run body and trace pass three '
        'fake-engine checks. Python 3.12 emits unbound-local RuntimeWarnings during the deliberate trace jump; '
        'the exact saved results and boundaries pass and warnings were not suppressed.',
        '', 'Stage 1 **PASS** for both machines: **four timing-blind native replay pairs**, '
        'two exact planted keys / **2,054 plaintext characters**, all nine bodies independently decoded and '
        're-encrypted per plant, and complete deck/action table equality. Both gate nulls are empty. '
        '**Two wrong-window faults** exclude their planted seed and miss. Canonicalization removes only '
        'top-level measured `seconds`; every other field, histogram, counter and hit remains. '
        'See [REPLAY1064](../results/m69run_1064_20261105/REPLAY1064.json).','',
        '|Machine|Frozen null seeds|Null seeds checked|Eye interval checked|Eye seeds|Keys|Native Eye minutes|Result|',
        '|---|---|---:|---|---:|---:|---:|---|']
    for e in eyes:
        q=next(x['row'] for x in pins['rows'] if x['row']['id']==e['id'])
        a,b=e['completed_range']
        rows.append(f'|{e["id"]}|{q["eye_null_seeds"][0]}–{q["eye_null_seeds"][-1]}|'
                    f'{e["null_seeds_covered"]:,}|[{a:,}, {b:,})|{e["covered_seeds"]:,}|'
                    f'{len(e["legal_keys"])}|{e["native_seconds"]/60:.3f}|{e["status"]}|')
    for e in eyes:
        name=e['id']
        rows.extend(['', f'**{name}**: its four certified parent-null windows are **NULL_EMPTY**, '
            f'{e["null_seeds_covered"]:,} seeds and zero legal keys in '
            f'{e["null_native_seconds"]/60:.3f} native minutes. Input/output hashes were committed and pushed '
            f'as **{e["null_seal_commit"]}** before its Eye loop. All certificate checks pass. '
            'These finite null windows do not establish a universal emission rate. '
            f'[NULLS1064_{name}](../results/m69run_1064_20261105/NULLS1064_{name}.json) and '
            f'[EYE1064_{name}](../results/m69run_1064_20261105/EYE1064_{name}.json) bind the receipts.'])
        if e['resume_command']:
            a,b=e['resume_range']
            rows.extend(['',f'The exact unsearched remainder is **[{a:,}, {b:,})**, '
                f'**{b-a:,} seeds**. It remains UNKNOWN because of the task time limit. '
                'No covered Eye seed is rerun. Future continuation reuses the pushed null seals and refuses '
                'any overlap; its three fake-engine controls pass. The command is ready and was not executed:',
                '', '```sh',e['resume_command'],'```'])
    if len(eyes)<2:
        rows.extend(['','The second machine was not swept; see the precise stage-admission receipt.'])
    rows.extend(['', 'Every native row, requested/covered interval, depth-histogram total, ciphertext hash, '
        'output seal and pre-Eye null Git receipt passes the independent recount. Coverage is contiguous '
        'and nonrepeated. A complete EMPTY result closes only that exact frozen seeded-deck machine and '
        'legal integer domain. Partial remainders and other cipher families remain open. '
        'No key exists to score when the corresponding sweep is empty; frozen A27 v3 is then inapplicable.',
        '', '**Conditional key handling READY.** Four missing A27 v3 ignored assets were copied read-only '
        'from exact lane-1 paths into this task and match all historical MODEL_PINS hashes. No download or '
        'other-clone write. The independent 946 Readability class is compiled with only its data-directory '
        'literal changed. Any Eye key stops both sweeps, is sealed before decoding, and receives independent '
        'all-nine-body physical re-encryption and frozen v3 scoring. Acceptance alone never means solved. '
        '[HIT_PROTOCOL1064](../results/m69run_1064_20261105/HIT_PROTOCOL1064.json) records the pins.',
        '', f'**COLLECT1009_READY: {collector["tests_passed"]}/{collector["tests_passed"]} checks pass**, '
        'with **71 local package hash/size checks**, **42 frozen shards**, '
        '**2,079,771 planned calls**: 352,800 null and 1,726,971 Eye calls '
        '(822,367 real, 822,367 D1, 82,237 D2). The collector imports neither the numerical runner nor '
        'its repairing ledger reader and launches no engine. It independently reconstructs exact native '
        'inputs, physical/logical call identity and order, rung conditions, raw hashes, deterministic '
        'transcripts, shard seals, cap status and all emitted witnesses, including interrupted/STOP text.',
        '', 'Tests cover a complete 30-call two-shard fake job; missing shard; duplicated logical and '
        'physical calls; a missing null-first prefix; freshly planted real/null/decoy keys '
        '(1,027 characters physically decoded/re-encrypted each); final 60+600-second cap with zero absence '
        'credit; timing/counter/unknown-field identity faults; exact frozen input compiler identity; '
        'future collection independent of the expired task clock; and mocked running-job refusal before '
        'any source-path operation. New control seed **1064100000** only. Earlier fake directories are '
        'preserved. Fake EMPTY summaries and null labels are schema fixtures, **not native search results '
        'or gate evidence**.',
        '', 'The frozen runner drops blocked shards from its progress totals. The collector retains their '
        'durable ledger rows and reports the discrepancy; the cap fixture demonstrates this. Missing '
        'shards, interrupted/uncommitted calls, truncated tails and final caps remain UNKNOWN. Any '
        'negative-control key is CONSUMER_LOOSE; any actual real key requires Tier 2 review. The future '
        'command requires exact named terminal scheduler status before any job path is opened. '
        '**No protected 1009 job output, running copy, alias or submission slot was read or touched.** '
        '[COLLECT1009_READY](../results/m69run_1064_20261105/COLLECT1009_READY.json) includes the command '
        'and exact script hashes.',
        '', '[RECOUNT1064](../results/m69run_1064_20261105/RECOUNT1064.json) records the final numbers. '
        '[GENERATED_MANIFEST1064](../results/m69run_1064_20261105/GENERATED_MANIFEST1064.json) authenticates '
        'all owned ignored bulk with exact sizes, SHA256 values, dependencies and guarded reproduction '
        'commands. All own numerical helpers have returned; the long-job slot was not used.',
        '', 'Only new task scripts/receipts, this note and `notes/pending/step1064_IDEAS_ROWS.md` are owned. '
        'Shared ledger, README, AGENTS, maps and other pending files are untouched. One early filename-only '
        'discovery over results found REQUEST_DRAFT_1009 after a singular/plural path typo; no scratch, '
        'private fixture or historical Eye-answer content was opened or hashed. Subsequent reads were '
        'exact-path allowlisted. No game/save/login, installation/download, contact/external research post, '
        'other-process intervention, system/power change or event-log access occurred. All writes are '
        'repository-local. The owner recovery gate remains **98% plus proven equivalence**. No new cipher '
        'SIGNAL, Tier 2 promotion or solved claim is made.',
        '', 'Closeout repair: the final report writer recreates the missing `notes/pending/` directory '
        'before writing this task\'s rows. The directory was absent after the parallel-lane rebase. '
        'No numerical result, input, seal or shared ledger changed; see REPAIRS1064.json.'])
    partial=next((e for e in eyes if e['resume_command']),None)
    next_task=(f'Continue only the frozen {partial["id"]} suffix '
        f'[{partial["resume_range"][0]}, {partial["resume_range"][1]}) using its pushed null seals and ready continuation helper.'
        if partial else 'Run the next cheapest unsearched frozen M69 row, with its four parent-null windows sealed first.')
    rows.extend(['','NEXT: '+next_task])
    (ROOT/'notes/M69RUN2_20261105.md').write_text('\n'.join(rows)+'\n')
    pending=[
        'The frozen M69 sweeps checked the exact intervals reported below after four sealed empty null windows per machine, and no readable Eye text appeared. '
        f'The 1009 terminal collector is ready with {collector["tests_passed"]} passing fake-job and guard checks; the running job outputs remain unopened.','',
        '|Tier|Hypothesis / expected observation|Test / key numbers|Result|Receipt|',
        '|---|---|---|---|---|']
    for e in eyes:
        pending.append(f'|1|Frozen {e["id"]} seed may legally decode all nine Eye bodies|'
            f'{e["covered_seeds"]:,} contiguous seeds; four null windows / {e["null_seeds_covered"]:,} seeds; '
            f'{len(e["legal_keys"])} keys; {e["native_seconds"]/60:.3f} native minutes|'
            f'{"UNCLEAR: unsearched suffix remains" if e["resume_command"] else "NOTHING within complete frozen domain"}|'
            f'notes/M69RUN2_20261105.md; EYE1064_{e["id"]}.json|')
    pending.append(f'|1|Frozen 1009 outputs can be independently collected after terminal status|'
        f'42 shards / 2,079,771 planned calls; 71 pins; {collector["tests_passed"]} passing checks; zero live output reads|'
        'READY, unexecuted on production|COLLECT1009_READY.json|')
    pending_path=ROOT/'notes/pending/step1064_IDEAS_ROWS.md'
    pending_path.parent.mkdir(parents=True,exist_ok=True)
    pending_path.write_text('\n'.join(pending)+'\n')
    clock('final_report_checkpoint',eye_keys=hits,collector_tests=collector['tests_passed'])

if __name__=='__main__':
    main()

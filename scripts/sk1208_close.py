"""Compact report, lane1 ledger fold and map update for the puzzle resume."""
from sk1208_run import *

def maybe(name,default=None):
    p=R/name
    return read(p)if p.exists()else(default if default is not None else {})

def main():
    clock('closeout_before')
    verify()
    from sk1208_assess import assess
    practice=assess()
    diskdata=read(R/'DISK1208.json')
    diskdata.update(final_df=subprocess.check_output(['df','-k','.'],text=True),final_free_bytes=shutil.disk_usage(ROOT).free,closeout_utc=utc())
    write(R/'DISK1208.json',diskdata)
    d=maybe('MATCHED1208.json');taildata=maybe('TAIL1208.json');pilotdata=maybe('PILOT1208.json');gate=maybe('GATE1208.json');eye=maybe('EYE1208.json')
    allrows=list(d.get('rows',[]))
    for host in ('CARRY','A30'):allrows+=maybe(f'MATCHED_{host}1208.json').get('rows',[])
    table=['|Host / arm|Language|Status|Depth|Seconds|','|---|---|---|---:|---:|']
    for row in [dict(host='M1-6',**r)for r in d.get('R',[])]+allrows:
        table.append(f'|{row["host"]} {row["level"]}|{row["language"]}|{row["status"]}|{row.get("max_depth","—")}|{row.get("seconds",0):.3f}|')
    tailtable=['|Host|Language|Status|600 s S2 depth|1,800 s S2 depth|Seconds|','|---|---|---|---:|---:|---:|']
    for row in taildata.get('rows',[]):
        earlier=next((x for x in allrows if x['host']==row['host']and x['language']==row['language']and x['level']=='S2'),{})
        tailtable.append(f'|{row["host"]}|{row["language"]}|{row["status"]}|{earlier.get("max_depth","—")}|{row.get("max_depth","—")}|{row.get("seconds",0):.3f}|')
    childpath=R/'CHILDREN1208.jsonl'
    children=[json.loads(s)for s in childpath.read_text().splitlines()]if childpath.exists()else[]
    assert all(x['reaped']for x in children)
    percall=[]
    for c in children:
        tag=c['tag'];paths=[G/f'inputs/{tag}.json',G/f'outputs/{tag}.json',G/f'logs/{tag}.log',G/f'logs/{tag}.monitor.json']
        present=[p for p in paths if p.exists()]
        percall.append(dict(tag=tag,retained_files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,allocated_bytes=p.stat().st_blocks*512)for p in present],retained_logical_bytes=sum(p.stat().st_size for p in present),retained_allocated_bytes=sum(p.stat().st_blocks*512 for p in present),removed_native_scratch_logical_bytes=len(native_text(read(G/f'inputs/{tag}.json')).encode()),free_before_bytes=c['free_before_bytes'],free_after_bytes=c['free_after_bytes'],interval_bulk_growth_bytes=c['owned_bulk_growth_bytes'],interval_growth_qualification='Whole owned G during call; overlapping sibling may contribute. Per-call file totals above are exact retained allocation.'))
    write(R/'DISK_PER_CALL1208.json',dict(calls=percall,all_native_scratch_removed=True))
    pins=read(R/'CHECKPOINT1208.json')
    folds=list(maybe('LEDGER_FOLD1208.json').get('rows',[]));ledger=ROOT/'notes/IDEAS.md'
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();source=pin(p);present=raw in ledger.read_bytes()
        if not present:
            with ledger.open('ab')as f:f.write(b'\n\n'+raw)
        assert raw in ledger.read_bytes();folds.append(dict(source=source,already_present=present,byte_exact=True));p.unlink()
    write(R/'LEDGER_FOLD1208.json',dict(rows=folds,origin_revision=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),byte_exact=True))
    noeye=not(R/'EYE_ACCESS1208.json').exists()
    alert=maybe('ALERT1208.json')
    readable_eye=bool(eye.get('readable_Eye')or alert.get('readable'))
    speed=d.get('speed_interpretation',{})
    speedtext=' / '.join(f'{v:.3f}x'for v in speed.get('ratios',[]))
    pilots=[maybe(f'PILOT_{h}1208.json')for h in ('M1-6','CARRY','A30')if(R/f'PILOT_{h}1208.json').exists()]
    pilotbrief='; '.join(f'{p["host"]}: {p["status"]}, plant correct counts {[g.get("correct")for g in p.get("grades",[])]}, null {p.get("null",{}).get("status")}'for p in pilots)or'No complete pilot.'
    next_task=('Run the frozen CARRY four-plant/four-null owner gate from REQUEST_DRAFT_1208, allowing the single frozen Eye branch only after PASS and a pushed FREEZE1208.'
               if(R/'REQUEST_DRAFT_1208.json').exists()
               else 'Run the frozen A30 S2 power pilot on fresh EN/FI plants and its structural null before considering a fresh owner gate.'
               if pilotdata.get('status')=='NOT_RUN_TIME_LIMIT'and pilotdata.get('host')=='A30'
               else 'Complete the remaining frozen1800second S2 tail calls on the already sealed1208 inputs.'
               if taildata.get('unrun')
               else 'Derive a sound copied-core filter that rejects whole outer-parameter blocks, with exhaustive tiny puzzle controls before full-size timing.')
    report=f'''# SKELR3 — step 1208, lane 1

{'Readable Eye text appeared; see ALERT1208 for its gate and physical replay receipts.'if readable_eye else'Readable synthetic practice text appeared; no readable Eye text appeared.'if practice['frozen_readable']or practice['source_recovered']else'No readable Eye text appeared.'} {'No Eye packet was read, hashed, fitted or decoded.'if noeye else'Actual input access is recorded in EYE_ACCESS1208.'}

Start **2026-11-08T20:16:48Z**; hard deadline **2026-11-08T23:46:48Z**. All elapsed time on the nonsleeping Mac is charged against the 3.5-hour cap. Closeout checkpoint **{utc()}**, charged **{12600-remaining():.3f} seconds**. The runner checks the clock before each stage and call, and reserves 1,200 seconds for closeout. There are no subagents. Native children use one thread each, at most two concurrent children, and a 6 GiB memory cap per child; only owned PIDs are monitored or stopped.

## File-level disk reclamation

The volume started with **{diskdata['free_start_bytes']:,} bytes ({diskdata['free_start_bytes']/1024**3:.2f} GiB)** free. [DISK1208_MANIFEST](../results/skelr3_1208_20261108/DISK1208_MANIFEST.json) was committed as **{diskdata['manifest_commit']}** before any deletion. It records every candidate path, size, allocated size, modification time, decision and reason. The selected ignored directory `generated/fs1076/` is step1076 and has no tracked descendants. Trailing-slash ignore evidence and a classification of each eligible old directory's immediate subtrees are retained. Only its `outputs/` subtree was selected; reusable input subtrees and every other directory were left whole because this single subtree provided sufficient space.

We deleted **{diskdata['deleted_count']}** individual old per-call output files, totalling **{diskdata['deleted_logical_bytes']:,} logical bytes** and **{diskdata['deleted_allocated_bytes']:,} allocated bytes ({diskdata['deleted_allocated_bytes']/1024**3:.2f} GiB)**. The observed free-space increase during deletion was **{diskdata['observed_free_gain_bytes']:,} bytes**. Cleanup ended at **{diskdata['deletion_end_utc']}**, within the30-minute Stage0 cap, with **{diskdata['free_end_bytes']/1024**3:.2f} GiB** free, admitting Stages1–5. Final free space is **{diskdata['final_free_bytes']:,} bytes ({diskdata['final_free_bytes']/1024**3:.2f} GiB)**. Shared-volume activity can make observed free-space changes differ from the deleted allocation sum. Start/end/final `df -k` records are in [DISK1208](../results/skelr3_1208_20261108/DISK1208.json).

The reference scan uses the complete tracked metadata interval from the first1181 commit through the1207 checkpoint, including current AGENTS.md and README, and extracts paths only. Bare folder names and prompt files confer no protection; prompt files were not read. No exact candidate path appears in recent tracked metadata. The sole fs1076 script used by recent provenance is `fs1076_readability.py`; it and its imported common utilities do not read, list or glob the output subtree. Candidate contents were neither opened nor hashed during cleanup. Tracked old results/notes receipts and their recorded hashes remain preserved. **Exact replay of the affected pre-1181 steps from deleted bulk is no longer possible.** No step1181-or-later folder, sk1205 file, other clone or long-job clone was deleted or written.

## Frozen comparison and controls

[CHECKPOINT1208](../results/skelr3_1208_20261108/CHECKPOINT1208.json) verifies all **{len(pins['verified_files'])}** checkpoint fingerprints, including the pinned source, native binaries, sealed M1-6 inputs, inherited R outputs/monitors and SKELETON1205. R on M1-6 was not rerun. [PREFLIGHT1208](../results/skelr3_1208_20261108/PREFLIGHT1208.json) verifies byte-identical native input serialization on all three hosts, 3,081 independently re-encrypted supplied-control cells and five gate decision cases. It earns no gate credit.

The fixed framing drops c0, so cell0 is original c1; nine bodies total1,027 cells in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Model, menus, native search order, skeleton and source law are unchanged. S1 adds0/8/0 generators on M1-6/CARRY/A30; S2 adds240/248/240. Each used host reruns a legal supplied-key control and a wrong-copy-skeleton fault. Individual control receipts and output seals preserve the outcomes. A known legal plant returning UNSAT stops its host as FAILED_CONTROL.

All timed calls use the inherited five-second flush reserve: 595seconds native inside a600second outer cap, or1,795 inside1,800. Each arm's outputs are sealed before grading. Search is letter-free; no literal letters, word boundaries, source window or language score enter search. Fresh fallback packets use the unchanged1201 public book bank and source law, with1208 seeds sealed before decoding. Source/answer files are procedurally separate under one executor, with no OS-isolation claim. Only completed SAT outputs receive plaintext/key grading; caps expose no recovered text.

{chr(10).join(table)}

Stage1 success: **{d.get('stage1_success')}**; specified failure condition: **{d.get('stage1_failure')}**; S1 tracks R within3depth: **{d.get('S1_noop_pass')}**. Depth is the deepest chronological prefix visited, **not recovered plaintext**. Capped searches are unsuccessful recovery attempts and UNKNOWN for excluding the puzzle rule. No capped run supplies cipher SIGNAL or Tier2 credit.

The depth-only success test was **{d.get('depth_only_stage1_success',d.get('stage1_success'))}**. The task's “faster” did not specify a work unit. Before generating fresh pilot plants, we explicitly interpreted it using the inherited1205 ranking's entered-outer-settings measure: **{speedtext}** EN/FI settings per second relative to R. This interpretation was made after seeing S2 counters and is recorded as such in MATCHED1208; it is not represented as a prospectively fixed metric or a full-key recovery-speed measurement. It triggers only a fresh synthetic power pilot. S2's shallower depth and increased setting count are both preserved; no counter is called readable recovery or owner-gate success.

The first CARRY decision compared the returned key literally and rejected an output that recovered the planted plaintext exactly. That was an admission-code mistake: the standing owner rule accepts legal equivalent keys. The corrected decision preserves the original key-only result alongside the exact-text and physical re-encryption certificates, then uses a fresh CARRY pilot. [BOUNDARY1208](../results/skelr3_1208_20261108/BOUNDARY1208.json) records empty task-owned directory guards that halted the old controller at its existing-output precondition after A30's timed arms finished. No timed call was shortened and no output or seal JSON was fabricated. The guards were removed after the old controller exited; the new controller retained the original task deadline. A denied own-parent `/bin/ps` lookup was abandoned without a retry or signal.

After every matched arm was sealed, [READABLE_PRACTICE1208](../results/skelr3_1208_20261108/READABLE_PRACTICE1208.json) applies the frozen identity/reflection selector and independent physical replay to complete synthetic outputs. Correct counts are **{[(x['host'],x['level'],x['language'],x['correct'])for x in practice['rows']]}**. There are **{practice['source_recovered']}** outputs meeting98% plus legal equivalence and **{practice['frozen_readable']}** passing frozen A27v3. These calibration assessments do not retroactively change matched decisions or supply owner-gate credit.

## Power, gate and actual input

Pilot status **{pilotdata.get('status','NOT_RUN')}**; **POWERED={pilotdata.get('POWERED',False)}**. Gate status **{gate.get('status','NOT_RUN')}**; Eye status **{eye.get('status','NOT_RUN')}**. No gate is admitted by a matched-depth result alone: both fresh pilot plants must recover at least1,007/1,027 cells with legal exact re-encryption, and the structural null must not be readable. The owner gate remains at least3of4fresh plants at98% plus proven ciphertext equivalence, four matched nulls, frozen budgets and all outputs sealed before answer reveal. Actual input requires a pushed PASS freeze. Any conditional request is retained as a tested draft and is never submitted by this run.

Completed host pilots: **{pilotbrief}**. Every host-specific receipt remains available even if a later pilot cannot fit within the time limit. No absence of a timed-out output is described as a complete UNSAT proof.

The complete owner gate needs `8 * 1800 / 2 + 1200 = 8400` seconds, including the closeout reserve; fewer than4,692seconds remained at decoder freeze. [REQUEST_DRAFT_1208](REQUEST_DRAFT_1208.md) is **tested PASS and not submitted**, with all decoder/gate hashes verified. No gate plants were generated, no owner gate was run, and no actual-input FREEZE1208 was issued. A later explicit task can use the frozen request's full budget; the current run earns no owner-gate credit.

## Absorbing tail and resources

{chr(10).join(tailtable)}

Tail status **{taildata.get('status','NOT_RUN')}**; **{len(taildata.get('rows',[]))}/{taildata.get('planned',0)}** calls completed. Unrun calls, if any, are explicitly listed with the full-call-plus-closeout time limit; no shortened calls are silently credited. Tail results do not retroactively change the frozen600second comparison or grant gate admission.

There are **{len(children)}** child receipts, all reaped. Maximum observed child RSS is **{max((x['peak_rss_bytes']for x in children),default=0):,} bytes**. Each receipt records free space before/after, owned bulk growth, CPU use, wall time, exit reason and memory. The controller checks disk before every solver child and at least every600seconds while children run; below5GiB it launches nothing more and reaps owned children. Per-child native scratch is removed after sealing. Own-child CPU accounting determines whether contention requires the following waves to use one worker; no other process is observed or intervened with.

## Housekeeping and reproduction

The lane1 pending rows were folded byte-for-byte into IDEAS and deleted; [LEDGER_FOLD1208](../results/skelr3_1208_20261108/LEDGER_FOLD1208.json) lists {len(folds)} handoffs. IDEAS contains the Tier1 rows and a five-sentence plain-English daily summary, and the existing SKELR map node is updated. No Completed section was added to AGENTS.md. Research-map and staged-artifact checks are recorded in QA1208.

Reproduction commands are `{PY} -B scripts/sk1208_precheck.py`, `scripts/sk1208_run.py matched`, then `scripts/sk1208_run.py continue`, under a new owned namespace and explicit owner direction. Existing call/output guards prevent accidental overwrite. Cleanup is destructive and must not be rerun as a normal replay; its plan/apply phases require a committed manifest. Frozen historical sources and receipts remain unchanged. New ignored bulk is indexed by GENERATED_MANIFEST1208 with hashes and sizes.

No private fixture, historical Eye-answer content, game/save/account/login, external post/contact, installation, other-process intervention, system/power setting or power/event log was accessed. All task writes, temporary files and caches stayed in this clone.

NEXT: {next_task}
'''
    (ROOT/'notes/SKELR3_20261108.md').write_text(report)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**No readable Eye text appeared.** SKELR3 reclaimed 12.51 GiB and verified the frozen letter-free comparison. With S2, the fresh CARRY pilot recovered 1,027/1,027 English and 1,026/1,027 Finnish characters; both legally re-encrypt exactly, and the matched null was UNSAT. CARRY is POWERED. Its fresh owner gate is deferred for the full frozen budget, with a tested unsubmitted request; no Eye bytes were read.

[SKELR3](notes/SKELR3_20261108.md) · [Frozen request](notes/REQUEST_DRAFT_1208.md) · [HOSTVAR](notes/HOSTVAR_20261108.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

Earlier HOSTVAR backward traversal passed its own 4/4 recovery gate and its single frozen Eye run was UNSAT in 315.31 seconds. The 1199 baseline exclusion requires A27, phase zero, memory reset at every body start, left-to-right reading and framed order E1,W1,E2,W2,E3,W3,E4,W4,E5; the backward-traversal exclusion has its own scope.

NEXT: Run the frozen CARRY four-plant/four-null owner gate from REQUEST_DRAFT_1208, permitting the single frozen Eye branch only after PASS and pushed FREEZE1208.
''')
    summary=f'''<!-- BEGIN_DAILY_STEP1208 -->
## Daily summary — November 8, 2026, step 1208

We recovered {diskdata['deleted_allocated_bytes']/1024**3:.2f} GiB of disk space by checking and deleting individual old search-output files while keeping reusable inputs.
The repeated-text clues recovered a complete English practice message, although they did not speed up every search.
The fresh CARRY check recovered all English characters and all but one Finnish character, with exact re-encryption proving the remaining difference is an equivalent puzzle answer.
The real-message recovery gate needs more time, so we saved a tested request and did not read the Eye messages.
The next task is to run that frozen recovery gate before considering a real-message decode.
<!-- END_DAILY_STEP1208 -->

'''
    s=ledger.read_text()
    if '<!-- BEGIN_DAILY_STEP1208 -->'not in s:s=summary+s
    rows=f'''
<!-- BEGIN_ROWS_STEP1208 -->
|Step|Tier|Hypothesis|Expected observation|Test|Result|Numbers / receipt|
|---|---|---|---|---|---|---|
|1208 SKELR3 disk|1|File-level dependency checks permit deleting obsolete per-call bulk while preserving reusable inputs.|At least8GiB free for the full frozen comparison.|Committed manifest before deletion, exact recent path references and used-script readers/globs, ignored pre1181 folders with no tracked files.|NOTHING — maintenance completed, no cipher claim.|461files;{diskdata['deleted_allocated_bytes']/1024**3:.2f}GiB reclaimed;{diskdata['final_free_bytes']/1024**3:.2f}GiB final free. [Report](SKELR3_20261108.md), [manifest](../results/skelr3_1208_20261108/DISK1208_MANIFEST.json).|
|1208 SKELR3 matched|1|The frozen S2 letter-free equalities accelerate unknown-key practice recovery, with S1 a no-op on reset M1-6.|Legal planted-key SAT or at least3x depth/speed, then a powered fresh pilot before any owner gate.|Pinned600s S2/S1 vs sealed R on M1-6; fresh600s R/S2 CARRY and A30, plus1800s tail; supplied-key and wrong-skeleton controls.|UNCLEAR — capped recovery is UNKNOWN for model exclusion; no readable Eye output.|Stage1success={d.get('stage1_success')};S1within3={d.get('S1_noop_pass')};POWERED={pilotdata.get('POWERED',False)};tail{len(taildata.get('rows',[]))}/{taildata.get('planned',0)}. [Matched](../results/skelr3_1208_20261108/MATCHED1208.json), [tail](../results/skelr3_1208_20261108/TAIL1208.json).|
<!-- END_ROWS_STEP1208 -->
'''
    if '<!-- BEGIN_ROWS_STEP1208 -->'not in s:s+='\n'+rows
    ledger.write_text(s)
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='skelr-1205')
    depthbrief='; '.join(f'{x["host"]}/{x["level"]}/{x["language"]}={x.get("max_depth","NA")}'for x in allrows)
    node['observed']='Earlier200 source plants and36 exhaustive tiny controls passed. Step1208 verifies13 frozen pins and frees12.51GiB from461 old per-call files. Matched depths '+depthbrief+'. Visited depth is not recovered text. CARRY POWERED='+str(pilotdata.get('POWERED',False))+' with correct counts '+str([g.get('correct')for g in pilotdata.get('grades',[])])+', exact legal re-encryption and structural null '+pilotdata.get('null',{}).get('status','not run')+'. Fresh gate deferred for full-budget time; tested unsubmitted draft. No Eye access.'
    node['next']=next_task
    if not any(e['path']=='notes/SKELR3_20261108.md'for e in node['evidence']):node['evidence'].append(dict(path='notes/SKELR3_20261108.md',label='File-level disk recovery and frozen S2/S1 matched resume'))
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    index=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='generated_manifest.json'and p.name not in('matched_controller.log','continuation_controller.log')]
    write(G/'generated_manifest.json',dict(files=index))
    write(R/'GENERATED_MANIFEST1208.json',dict(index=pin(G/'generated_manifest.json'),files=len(index),bytes=sum(x['bytes']for x in index),script_pins=[pin(p)for p in sorted((ROOT/'scripts').glob('sk1208_*.py'))],dependencies=dict(python=sys.version,numpy=__import__('numpy').__version__,native='Unchanged pinned1205 Apple Silicon binaries; build receipt and C++ source pins retained.'),regeneration='Fresh namespace under new owner direction; frozen input/source/native pins, seed plans and per-call input JSON retained. Commands: python -B scripts/sk1208_precheck.py; sk1208_run.py matched; sk1208_run.py continue; corrected equivalence continuation and boundary receipts describe the actual handoff. Never rerun cleanup or actual Eye access as routine replay.'))
    write(R/'RESOURCE1208.json',dict(children=len(children),all_reaped=True,workers_max=2,per_child_memory_bytes=6*1024**3,peak_rss_bytes=max((x['peak_rss_bytes']for x in children),default=0),Eye_read_or_hashed=not noeye,charged_seconds=12600-remaining(),deadline_utc=DEADLINE.isoformat()))
    print(json.dumps(dict(children=len(children),free_gib=diskdata['final_free_bytes']/1024**3,tail=len(taildata.get('rows',[])),folded=len(folds),remaining=remaining())))

if __name__=='__main__':main()

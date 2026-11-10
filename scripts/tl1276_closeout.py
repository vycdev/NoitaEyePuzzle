"""TCLONG negative-result note and lane-1 shared-ledger housekeeping."""
from tl1276_common import *
import re

def fold_links(body, source):
    def fix(match):
        label,target=match.group(1),match.group(2)
        if target.startswith(('#','/','http:','https:','mailto:')):return match.group(0)
        path,sep,anchor=target.partition('#')
        candidate=(source.parent/path).resolve()
        if not candidate.exists():
            alternate=ROOT/path.lstrip('./')
            if alternate.exists():candidate=alternate
        if candidate.exists() and candidate.is_relative_to(ROOT):
            target=os.path.relpath(candidate,ROOT/'notes')+(sep+anchor if sep else '')
        return '['+label+']('+target+')'
    return re.sub(r'\[([^\]]*)\]\(([^)]+)\)',fix,body)

def main():
    clock('stage4_housekeeping')
    g=read(R/'GRADE_pilot.json');assert g['certificates']==0 and not g['stage1_gate_pass']
    assert read(R/'REPLAY.json')['status']=='PASS'
    note='''# TCLONG — step 1276, lane 1

**One hour did not clear the names-unknown wall: 0/2 certificates.** The task's operational verdict is “not a time wall up to one hour” under the frozen test. EN gains only 10 names; FI loses 34 under the unchanged primary-state rule. Neither meets the required +15/83 in both plants. Stages 2 and 3 are not eligible: zero fresh plants or controls were generated. **Names-unknown work pauses here.** No new readable text appeared in this run; no Eye input was read, hashed or fitted. Capped searches remain UNKNOWN for family exclusion.

|State / elapsed point|EN names /83|FI names /83|EN moved rows /91|FI moved rows /77|
|---|---:|---:|---:|---:|
|Original 1266, 600s budget|15|55|0|6|
|Scaled run, 600s|15|2|0|0|
|Scaled run, 1,200s|25|21|0|0|
|Scaled run, 1,800s|25|21|0|0|
|Scaled run, final under 3,600s budget|25|21|0|0|

EN ends CAPPED in **3,516.576s**; FI is killed/reaped at the strict outer cap in **3,600.111s**, with no over-cap output credited. Original times were 587.360s and 600.331s. Both complete depths 1/2/4/8/12 and stall at 20; final retractions are 26/4. The last row is the end state, not a claim that EN ran for exactly 3,600s.

The 1266 primary report prefers a returned full key, then the latest completed exact-prefix model, then saved soft tables. FI's old result used soft tables; the longer run has a completed prefix model. Separately, raw soft names are **41→41 EN and 55→58 FI**; moved-row top-1 is **4→4/91 EN and 6→35/77 FI**. Both longer soft passes finish all 480 unchanged iterations, in 498.925s/471.782s, below their 1,440s targets. These soft gains also fail the names rule and yield no legal full-body key.

Solver sources are rebuilt from **7d913182f** into owned ignored storage. The adapter scales absolute active-path time targets by s=B/600 only: opening 30→180s; unknown-name soft 240→1,440s; supplied-name soft 120→720s; exact search deadline 585→3,510s; output reserve 15→90s. Progress cadence and timer floor also scale. Model, framing, seeds, iteration limits, depth schedule, candidate pool, beam and exact name completion remain pinned. The two pilot inputs are the already-graded 1266 EN/FI pilot26 plants, copied read-only with only cap changed; this is development evidence.

Stage 0 reruns the original 600s **EN k1 qualification: 1/1 certificate**, all nine bodies and 1,027/1,027 letters, 83/83 names and 4/4 moved rows, in **248.107s** (old 320.241s). Independent post-seal replay passes 36 saved-prefix checks /1,620 character checks, including checkpoint repeats, plus the full qualification. All three input packets regenerate from public corpora/seeds; retained answer files are not read. Every full certificate passes legal-key, scalar physical, pull and decode checks. All three solver children are timed and reaped; logs stay below 1MiB.

Start **2026-11-10T20:23:10Z**; four-hour deadline **2026-11-11T00:23:10Z**. UTC elapsed conservatively charges awake time. Initial pin-stage free disk 16,343,040,000 bytes; every child launches with 16,302,080,000 bytes, above 6GiB. At most two single-thread numerical children; task/cache/bulk writes remain owned. No installation, external research post, game/account access, settings or unrelated-process intervention; AGENTS and historical pins remain unchanged. Whole practice text is supplied: **zero owner recovery-gate credit**.

|Date|Step|Solver|Family / names / k|Known letters needed|Budget / result|
|---|---|---|---|---|---|
|2026-11-10|1276|Pinned1266 exact depth layers + exact reset-name completion|1249 TC/K0 narrow; names unknown; k=26|1,027 supplied; lower rung untested|3,600s inclusive/case; two workers; 0/2 dev certificates|

Compact receipts: `results/tclong_1276_20261110/`; 30,706,944 bytes of ignored bulk are pinned by `BULK_MANIFEST.json`. Replay: `/Users/vycdev/eyeloop/venv/bin/python -B scripts/tl1276_audit.py`. The manifest gives regeneration commands; timed fits may vary. No long-job request.

NEXT: Test conditional FI suffix completion with witnessed prefix rows hard-fixed, preserving those rows without claiming global entailment; keep names-unknown work paused.
'''
    (ROOT/'notes/TCLONG_20261110.md').write_text(note)
    ledger_path=ROOT/'notes/IDEAS.md';ledger=ledger_path.read_text();folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        row=pin(p);body=fold_links(p.read_text(),p)
        marker='<!-- FOLDED1276 '+row['path']+' '+row['sha256']+' -->'
        assert marker not in ledger
        ledger+='\n\n'+marker+'\n'+body
        p.unlink();folded.append(row)
    summary='''<!-- BEGIN_DAILY_STEP1276 -->
## Daily summary — November 10, 2026, step 1276

We gave the same practice-puzzle solver an hour per example to test whether its earlier failures only needed more time.
An easier example still passed every check, but neither harder example produced a complete legal key.
The longer runs ended with twenty-five and twenty-one correct card names out of eighty-three, below the required improvement.
No new readable text appeared in this run, and every practice letter was supplied.
We are pausing work on unknown card names and will next test missing-text completion while preserving the card-move rows witnessed by known prefixes.
<!-- END_DAILY_STEP1276 -->

'''
    assert '<!-- BEGIN_TCLONG1276 -->' not in ledger
    ledger+='''

<!-- BEGIN_TCLONG1276 -->
### TCLONG — step 1276

|Tier|Hypothesis and expected observation|Frozen test|Result and scope|
|---|---|---|---|
|1|The names-unknown wall is only a 600s time limit; sixfold timing should certify at least one plant or gain at least 15/83 names in both.|1266 at7d913182f; all active clock targets ×6, all method settings pinned; same two graded EN/FI k26 practice plants, whole text supplied.|NOTHING for the continuation gate: 0/2 certificates; old600s names15/55, end25/21; gains+10/−34. New600/1200/1800/end names EN15/25/25/25, FI2/21/21/21. Primary moved rows0/91 and0/77 throughout. Calls3516.576/3600.111s. Stages2/3 not eligible; names-unknown line paused. [Report](TCLONG_20261110.md).|
|1|The budget adapter preserves exact puzzle certificates and saved partial models.|One original600s k1 qualification; input-only seed regeneration; independent physical prefix/full-key replay; sealed outputs.|PASS: qualification1/1,1027/1027 chars,83/83 names,4/4 moved rows in248.107s;36 prefix-checkpoint replays/1620 character checks;3/3 own children reaped. Rawsoft names41/58 versus old41/55; no full key. No readable text in this run, Eye access, owner-gate credit or family exclusion.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1276|Pinned1266 depth-layered exact names/moves and exact name completion|1249 TC/K0 narrow; names unknown; k26|1027 supplied; lower rung untested|3600s inclusive/case;2 workers;0/2 dev certificates|

NEXT: Test conditional FI suffix completion with witnessed prefix rows hard-fixed, without a global-entailment claim; keep names-unknown work paused.
<!-- END_TCLONG1276 -->
'''
    ledger_path.write_text(summary+ledger)
    dump('LEDGER_FOLD',dict(utc=utc(),rows=folded,folded=len(folded),remaining_pending=len(list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')))))
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='deck-shuffles')
    assert 'Step1276' not in node['observed']
    node['observed']+=' Step1276 budget-only pinned1266 TC/K0 names-unknown k26 dev pilot:3600s budget,0/2 certificates; names25/83 EN and21/83 FI versus15/55 at600s. Both complete depth12, cap at20. The k1 qualification certifies1027/1027 characters;36 saved-prefix replays pass. No fresh cohort or Eye access; names-unknown line pauses by owner direction.'
    node['limits']+=' Step1276 has whole plaintext supplied and already-graded plants; no owner recovery-gate credit. Primary names prefer completed exact prefixes over soft tables; rawsoft41/58 also fails the declared improvement. Failure up to one hour is UNKNOWN for longer budgets or family exclusion.'
    node['next']='Keep the TC/K0 names-unknown line paused after step1276. On the supplied-name branch, test conditional FI suffix completion with witnessed prefix rows hard-fixed, explicitly without claiming global row entailment.'
    node['evidence'].append(dict(label='Step1276 one-hour frozen names-unknown pilot, failed continuation gate and pause',path='notes/TCLONG_20261110.md'))
    mp.write_text(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
    dump('STAGE4',dict(utc=utc(),housekeeping='folded all local pending rows; five-sentence summary and tracked row; existing map node updated',folded_pending=len(folded),final_solver_files=[pin(ROOT/'scripts'/n) for n in ('tl1276_common.py','tl1276_solver.py','tl1276_run.py')],report_words=len(note.split()),no_new_completed_AGENTS_section=True))
    print('FOLDED',len(folded),'REPORT_WORDS',len(note.split()),flush=True)

if __name__=='__main__':main()

"""Close the mandatory Finnish-control stop without changing frozen search code."""
from tz1294_run import *

NEXT='Add best-first lazy card-path expansion with an admissible bound on the existing tie score, then repeat the same Finnish50% control.'

def finish():
    clock('closeout_before');stage=read(R/'STAGE0.json');assert stage['status']=='FAIL','USE_THE_CONDITIONAL_LADDER_AFTER_A_PASS'
    row=read(R/'POSITIVE.json');out=read(G/'outputs/p29_fi_known50.json');assert read(R/'REPLAY.json')['status']=='PASS'
    curves=row['survival'];firstloss=next((s['first_loss'] for s in curves if s['first_loss']),None)
    last=next((s['last'] for s in reversed(curves) if s['last']),None)
    position=last['position'] if last else None
    if firstloss:
        cause='width/tie pruning' if firstloss.get('true_candidate_before_pruning') else 'earlier true-path loss'
        survival=f"First true-path loss: position {firstloss['position']} (event {firstloss['event']}), {cause}; best true candidate rank {firstloss.get('true_rank_before_pruning')}."
    else:
        survival=f"The true partial key survives through position {position} (event {last['event'] if last else None}), at retained rank {last['true_rank'] if last else None}. The next observation expansion times out; no completed layer loses the true path."
        cause='time before the next completed observation, not an observed LM/width loss'
    readable=row['readable_complete_output'];sentence='Readable Finnish practice text appeared.' if readable else 'No complete readable text appeared.'
    selected='none' if row['selected_LM'] is None else f"{row['selected_LM']:.6f}"
    matched='none' if row['true_matched_prefix_LM'] is None else f"{row['true_matched_prefix_LM']:.6f}"
    branches=out.get('branches');rejects=out.get('rejected');branchtext=f'{branches:,}' if branches is not None else 'unknown'
    maxfirst=row['max_first_use_branch'];maxquery=row['max_query_branch'];names=row['names_correct']
    scoretext=f"Full true LM {row['true_LM']:.6f}; selected emitted-prefix LM {selected}; true LM on that same prefix {matched}. A partial score cannot rank against the full text."
    dump('STAGES',dict(stage0='FAIL: mandatory Finnish50 control',stage1='NOT_RUN: required Stage0 stop',stage2='NOT_RUN: required Stage0 stop',stage3='NOT_RUN: required Stage0 stop',fresh_tested=0,nulls_tested=0,p83='UNCHANGED',cause=cause))
    dump('SUMMARY',dict(answer='Lazy image branching meets the bound, but the Finnish50 control fails; mandatory close.',positive=row,first_true_loss=firstloss,last_survival=last,branches=branches,rejected=rejects,fresh='0/0',nulls='0/0 untested',p29='Proxy only; no passing beam rung established.',p83='UNCHANGED',next=NEXT))
    note=f'''# TCLAZY — step1294, lane1

**Lazy move domains meet the branching bound but fail the required Finnish50% recovery control.** Stage0's stop rule ends the experiment before the EN/FI ladder, fresh plants, nulls or optional p41 recovery. {sentence} Synthetic only; no Eye read, hash or fit, no recovery-gate credit; **p83 unchanged**.

|Language|50% /511 known|25% /253 known|10% /98 known|0 known|
|---|---|---|---|---|
|EN|Not run|Not run|Not run|Not run|
|FI|Required control failed|Not run|Not run|Not run|

FI50 returns **{row['characters_correct']}/1027 correct**, across **{row['covered_characters']} emitted characters**; names **{names}/29**, candidate-key legality **{row['legal_key']}**, full all-nine certificate **{row['certified']}**, in **{row['seconds']:.3f}s inclusive**. Known supplied letters are511; an emitted known prefix is not recovered missing text. {survival} The failure is **{cause}**. {scoretext}

**Checks:** unlimited toy sets **83,520 /20,880 /5,400** at0/1/2 supplied letters exactly equal the independent enumerator over **14,515,200 key/text pairs**. The six1291 known-key round trips pass, **6,162 characters**, with six wrong-glyph certificates rejected; two p41 cases are correctness controls only. Largest measured first lazy query split **{maxfirst}**, largest image-query split **{maxquery}**, both≤29. Control search: **{branchtext} lazy branches**, **{rejects:,} exact rejects**. Independent push-location replay verifies all full-key controls and the selected prefix, seals, grades, frozen pins and every child reap.

Each node holds an injective partial reset naming and immutable subsets of each letter's legal moves. To check an emission, it traces the reader backwards through prior letters; a queried image partitions a domain into at mostp outcomes, and empty choices are rejected. Fixed images, singleton moves and the final name-bijection entry complete automatically. A whole move is never guessed. Every completed observation has a legal action/name completion; independent physical replay checks the selected completion. This is exact constraint propagation on observed paths, with heuristic finite-width pruning. Composing many individually small image splits can still require enormous observation-layer expansion. Exact pre-pruning rank diagnostics also retain per-candidate score pairs and add allocation cost; retained-beam ranks alone would cost less.

The unchanged1283 float64 four-gram LM, source/model/reader/geometry pins and original1291 dev input/answer hashes match. LawL1249: shared reset deck; emitD(r_a), advance+1, then identity/3-cycle/two swaps; letter0 identity and729 no-double constraints. Same nine synthetic lengths total1027. LM remains primary; the same supplied-prefix smoother breaks ties using the maximum weight among moves still in each domain. Frozen widths **2048/8192/32768**, diversity64, share1200s including the smoother; no later width is promised time. Only the diagnostic observer reads dev truth, and cannot return values to selection or alter scores/pruning. Full curves are in the compact receipts.

Fresh **0/0**, nulls **0/0**, both untested; no readable-null or fresh-success claim. No lowest passing beam rung is established for either language. Historical1283 p29 dev50 EN691/FI1027, dev75 both1027 and fresh50 2/4 remain separate; this run does not improve those numbers or reach the language-ranking question.

Start **2026-11-11T02:10:43+00:00**, hard12600s awake cap on the never-sleeping Mac; UTC checkpoints and final charge inCLOSE.json. Single-thread numerical kernels, at most2 workers; every native call timed/reaped; ≥6GiB free before launch. Bulk/cache/temp:generated/tz1294; receipts:results/tclazy_1294_20261111. No installs, accounts, external posting/contact, game data, other-lane writes, settings changes or historical/AGENTS edits.

|Date|Step|Solver / law|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1294|Lazy exact-prefix beam /L1249 **p29 proxy**, A27, names unknown|No passing rung; FI511 control fails; EN untested|1200s inclusive; frozen2048/8192/32768; ≤2 workers; p83 unchanged|

NEXT: {NEXT}
'''
    (ROOT/'notes/TCLAZY_20261111.md').write_text(note)
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        blob=p.read_bytes();sha=hashlib.sha256(blob).hexdigest();relative=str(p.relative_to(ROOT));mark=f'<!-- FOLDED1294 {relative} {sha} -->'
        if mark not in text:text+='\n\n'+mark+'\n'+blob.decode().strip()+'\n'
        folded.append(dict(path=relative,sha256=sha,bytes=len(blob)));p.unlink()
    dump('LEDGER_FOLD',dict(rows=folded,count=len(folded)))
    daily='''<!-- BEGIN_DAILY_STEP1294 -->
## Daily summary — November 11, 2026, step1294

We rebuilt the practice-puzzle search so it keeps ambiguous card moves open and splits them only when a card observation needs an answer.
It matched all possible solutions in three small tests and passed six complete-key checks covering 6,162 characters.
The Finnish test with half the letters supplied still failed because the search could not finish enough observations within twenty minutes.
No complete readable text appeared, and the required stop rule kept the development ladder, fresh tests and real puzzle untouched.
The next task is to expand the most promising partial card paths first while preserving the existing scoring rule.
<!-- END_DAILY_STEP1294 -->

'''
    block=f'''

<!-- BEGIN_TCLAZY1294 -->
### TCLAZY — step1294

|Tier|Hypothesis / expected observation|Test / control|Result / numerical line|
|---|---|---|---|
|1|Lazy legal move domains remove eager whole-move branching and lower L1249/p29 supplied-text requirements.|Same1291 plants/readers/law and1283 LM; unlimited toy sets;6 known-key round trips; required FI50≥1007/1027 plus legal all-nine replay before ladder.|UNCLEAR — mandatory positive fails. Toy83520/20880/5400 exact,14515200 tuples;6/6 controls6162chars. First lazy split≤{maxfirst}; FI50 {row['characters_correct']}/1027 correct,{row['covered_characters']} emitted,{names}/29names; all-nine certified {int(row['certified'])};{row['seconds']:.3f}s;{branchtext} lazy branches. {survival} {scoretext} EN ladder/fresh/nulls not run; no Eye, gate or family-exclusion credit. [Report](TCLAZY_20261111.md).|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-11|1294|Lazy exact-prefix beam, widths2048/8192/32768, diversity64|L1249 **p=29 proxy**, A27, names unknown|No passing beam rung; FI511 fails, EN untested; historical1283 dev50 ENfail/FIpass andfresh2/4 unchanged|1200s inclusive; at most2 workers; **p83 tracked number unchanged**|

NEXT: {NEXT}
<!-- END_TCLAZY1294 -->
'''
    assert '<!-- BEGIN_TCLAZY1294 -->' not in text;ledger.write_text(daily+text+block)
    mp=ROOT/'data/research-map.json';data=read(mp);updated=[]
    for node in data['nodes']:
        if any(e['path']=='notes/TCLADDER_20261110.md' for e in node.get('evidence',[])):
            node['evidence'].append(dict(label='TCLAZY1294 lazy domains and required Finnish control',path='notes/TCLAZY_20261111.md'))
            node['observed']+=f" Step1294 lazy image-domain beam: exact toy sets83520/20880/5400 and6/6full-key checks6162chars pass; first image split≤{maxfirst}. FI50 {row['characters_correct']}/1027 correct,{row['covered_characters']}emitted;0/1complete certificates. True path retained through position{position}; observation expansion caps. EN ladder/fresh/nulls not run by required stop; p83 unchanged."
            node['limits']+=' Step1294 bounds each queried image split, not the product of latent path choices for an emission; no complete decode or full-text LM comparison. Dev truth is diagnostic only.'
            node['next']=NEXT;updated.append(node['id'])
    write(mp,data)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes'] for p in files),regeneration='python -B scripts/tz1294_run.py checks; python -B scripts/tz1294_run.py positive; python -B scripts/tz1294_replay.py --record. Each run uses fresh task storage to preserve existing outputs.1283 v2 public sources/LM regeneration: scripts/tq1283_restore.py if absent. Exact pins,seeds,flags in1294 controllers and PROTOCOL; native clang++ -std=c++17 -O3 -DNDEBUG.',dependencies='Python3.12,numpy,scipy,clang++; explicit /Users/vycdev/eyeloop/venv/bin/python because login-shell python is absent. No install.'))
    clock('closeout_checkpoint');print(json.dumps(dict(status='PASS',note_words=len(note.split()),folded=len(folded),map_nodes=updated)))

if __name__=='__main__':finish()

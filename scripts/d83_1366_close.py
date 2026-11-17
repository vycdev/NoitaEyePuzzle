"""Compact task record and lane-one shared-ledger integration."""
from d83_1366_common import *
import re
def main():
    background();clock('close_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json')
    assert s1['status']=='STOP_NO_GO','GO requires conditional ladder and potential fresh handoff before close'
    diag=read(R/'DIAGNOSIS.json')
    call([PY,'-B',ROOT/'scripts/d83_1366_verify.py'],'final_verifier',120)
    rows=s1['rows'];plants=[x for x in rows if x['case']!='null75'];nulls=[x for x in rows if x['case']=='null75'];ratio=s0['sweep_rate_ratio83_to29']
    assert all(not x['accepted'] for x in nulls)
    nxt='Build an83-card prefix move-repair initializer that enforces shared card-name consistency before annealing, starting with tiny exhaustive controls.'
    lines=[]
    for row in rows:
        acc=f'{row["correct"]}/1027 ({100*row["accuracy"]:.2f}%)' if 'correct' in row else 'null; no planted answer'
        lines.append(f'|{row["tag"]}|{row["suffix_mean"]:.6f}|{acc}|{row["reader_hits"]}/1027; {row["crib_hits"]}/766|{row["accepted"]}; {row["certificate"]}|')
    diagtext='; '.join(f'{x["language"].upper()} {x["correct"]}/1027, certificate {x["certificate"]}, {x["seconds"]:.2f}s' for x in diag['rows'])
    conflicttext='; '.join(f'{x["tag"]}: {x["kind"]}, depth{x["depth"]}' for x in diag['pilot_fixed_move_conflicts'])
    note=f'''# DECK83 — step1366, November 17, 2026

**The current decoder does not carry to83 cards in this finite pilot: EN0/2 and FI0/2 accepted at75% known.** No readable unknown-key physical decode appeared. Both true-move beam ceilings read all1027 synthetic characters, so readable text appears only in supplied-move controls. The null is0/2 accepted and unreadable; no Eye input was read, hashed or fitted.

L1249:83 cards,27 letters including space, unknown names/moves, supplied readers **r_j=3j, j=0..26 (0..78)**, reset per message; emit, cyclic advance, sparse identity/3-cycle/two-disjoint-swap pull action. Nine supplied lengths total1027; per-message floor(75% length) prefixes supply **766**, leaving261 unknown. Texts are already-open1346 en0/fi0, copied by hash; keys1366001/1366002 are new. The null preserves prefixes and shuffles pooled unknown ciphertext positions with seed1366099.

**Correctness PASS.** The unchanged1298 binary supports runtime n; original and83-card copies both SHA256 `a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba`. Native and independent PUSH/PULL round trips each recover1027/1027 for both languages across all nine lengths. The1324-style width256 naming beam changes only storage32→128 and its size assertion: true moves/no names recover **EN1027/1027 in{s0['plants'][0]['beam']['seconds']:.3f}s; FI1027/1027 in{s0['plants'][1]['beam']['seconds']:.3f}s**. Saved1360 dev endpoint en0_r716_s0 reproduces plaintext, reader/crib hits and both scores exactly (objective−1501.8488466998624, LM−4659.648846699864; suffix mean−6.306329422361547).

20-second same-text75% known throughput probes:29 cards **{s0['rates'][0]['proposals_per_second']:.2f}** versus83 cards **{s0['rates'][1]['proposals_per_second']:.2f} proposals/s**; ratio **{ratio:.6f}**. One reported sweep is27 proposal evaluations: {s0['rates'][0]['sweeps_per_second']:.2f} versus{s0['rates'][1]['sweeps_per_second']:.2f}/s. This is a brief warm-key throughput measurement, not a speed guarantee.

Frozen before pilot: unchanged1298 initialization (≤120s/480iterations), rounding and annealer; **1440s inclusive per restart**, independent seeds in FREEZE, final endpoint only; legal all-nine exact physical certificate plus frozen1360 unknown-suffix4gram mean≥−2.46. Six matched calls fit three two-worker waves inside75minutes. Scaling1200s by throughput would require2378s/call and violate that stage cap with the required nulls; this budget limitation qualifies the negative result.

|Endpoint|Suffix mean|Projected correctness|Reader hits; known hits|Accepted; physical certificate|
|---|---:|---|---|---|
{chr(10).join(lines)}

The supplied766 characters are forced in invalid projected paths; those correctness counts are **not recovered physical plaintext**. No certificate reached50% physical recovery, and no endpoint met the accepted≥98% GO rule. Stage2, Finnish50%, extra English restarts and fresh handoff are **SKIPPED_RULE**, not missing implementations. No frozen fresh cases were generated or opened; no long job was requested. The capped pilot cannot exclude L1249 or establish any recovery gate.

Fixed-true-move diagnostic, using1298's own name swaps and Hungarian fitnames with moves held fixed and identity starting names: **{diagtext}**. Each has a300s ceiling and stops at its first complete certificate. The pilot move contradiction checks give {conflicttext}. Full diagnostic and physical/score replays are in compact receipts.

Start **2026-11-17T10:56:19Z**; close checkpoint **{clock('report'):.1f}/14400 awake seconds**; Stage0 **{s0['awake_seconds']:.1f}s**, Stage1 **{s1['seconds']:.1f}s** under4500. Initial free disk **{read(R/'START.json')['initial_free_bytes']/1024**3:.2f}GiB**; every launch checks6GiB. At most2 numerical workers/one thread each; all prior children reaped. A child-namespace bootstrap error was corrected before any solver ran; failed logs and original freeze are preserved, settings/seeds unchanged. Final timed verifier checks scores, certificates, source/input pins and child lifecycle. Bulk/cache/temp remain in ignored generated/d83_1366; compact receipts and regeneration manifest are in results/deck83_1366_20261117. Historical artifacts and owner gate preserved; no protected fresh data, other clone, private fixture, game, external posting/contact or system change.

NEXT: {nxt}
'''
    (ROOT/'notes/DECK83_20261117.md').write_text(note)
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[];folded_summaries=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        receipt=pin(p);body=p.read_text().replace('](../','](');marker='<!-- FOLDED1366 '+receipt['path']+' '+receipt['sha256']+' -->'
        if receipt['sha256'] not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        folded.append(receipt)
        prose=next((line.strip() for line in body.splitlines() if line.strip() and not line.startswith(('|','NEXT:','TRACKED_NUMBER','Tracked-number'))),'See folded ledger row.')
        link=re.search(r'\[Report\]\(([^)]+)\)',body)
        folded_summaries.append(dict(step=p.stem.split('_')[0],summary=prose[:450],report=('notes/'+link.group(1)) if link else 'notes/IDEAS.md'))
        p.unlink()
    dump('LEDGER_FOLD',dict(utc=utc(),rows=folded))
    summary='''<!-- BEGIN_DAILY_STEP1366 -->
## Daily summary — November 17, 2026, step1366

We tested the current practice-puzzle decoder on the real deck size of eighty-three cards using synthetic English and Finnish texts.
With three quarters of each message supplied, neither language produced an accepted physical decode in two independent searches, and both shuffled controls stayed unreadable.
The search ran at about half the smaller deck's speed, while supplying the true moves let the naming beam recover every character in both languages.
Finished records from the other lanes were folded into the shared ledger without opening their working data.
The next useful test is an initializer that repairs move contradictions across the known prefixes before ordinary search begins.
<!-- END_DAILY_STEP1366 -->
'''
    tracked='|2026-11-17|1366|unchanged 1298 restarts plus frozen 1360 accept rule|names unknown, 83 cards|75%,766/1027|dev EN0/2,FI0/2;null0/2accepted;NO GO|1440s/restart|'
    entry='''
<!-- BEGIN_DECK83_1366 -->
## Step1366 — DECK83

|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1366-CORRECT|Runtime1298 and naming beam preserve83-card physical puzzles.|PASS:EN/FI roundtrip+true-move beam each1027/1027;29-card saved dev endpoint both scores exact;83/29 throughput ratio'''+f'{ratio:.6f}'+'''. [Report](DECK83_20261117.md).|
|2026-11-17 /1366-PILOT|Unchanged restarts plus1360 acceptance carry to83 cards at75% known.|NOTHING in finite pilot:EN0/2,FI0/2accepted;null0/2accepted/unreadable;1440s each,6 calls;all unaccepted projections remain uncertified. Stage2/fresh skipped by GO rule. No Eye or gate credit.|
|2026-11-17 /1366-DIAGNOSE|True moves separate naming failure from move search.|'''+diagtext+''';fixed moves/name-only diagnostic earns no unknown-key recovery credit.|

|Date|Step|Solver|Version|Known|Dev result|Budget per restart|
|---|---|---|---|---|---|---|
'''+tracked+'\n\nNEXT: '+nxt+'\n<!-- END_DECK83_1366 -->\n'
    ledger.write_text(summary+'\n'+entry+'\n'+text)
    readme=ROOT/'README.md';old=readme.read_text();start=old.index('\n\n');old=old[start+2:]
    brief='''# Noita Eye Messages

**The current decoder gives0/2 English and0/2 Finnish accepted outputs on83-card synthetic puzzles at75% known.** [DECK83](notes/DECK83_20261117.md) used the unchanged1298 solver and frozen1360 accept rule for six1440-second calls, including two clean shuffled controls. Both supplied-true-move naming beams recover1027/1027;83-card search runs at50.5% of29-card speed. This finite search failure supplies no family exclusion, fresh gate or Eye-input credit.

'''
    old=old.replace('NEXT: Request the frozen English continuation after the current long job ends, up to 30 total restarts per plant at two workers.','NEXT: '+nxt)
    old+='\nFolded step1365 BLANKMAX: nominal19 blank rows on both dev plants; full Finnish27-row blank gives984/1027 and is rejected;44calls,0/20wrong selections accepted. [Ledger](notes/IDEAS.md).\n'
    old+='\n'+'\n'.join('- ['+x['step']+']('+x['report']+'): '+x['summary'] for x in folded_summaries)+'\n'
    table='''[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/deck83_1366_20261117/)

|Date / step|Solver / version|Known|Result|Budget per restart|
|---|---|---|---|---|
|2026-11-17 /1366|unchanged1298 plus frozen1360 rule; names unknown,83cards|75%,766/1027|EN0/2,FI0/2;null0/2accepted|1440s|
|2026-11-17 /1361|unchanged1298 long job,29cards|50%,511/1027|Fresh3/4pass;bothnullsclean|14worker-hours/case|
|2026-11-17 /1360|unchanged1298 plus frozen rule,29cards|7/16,449/1027|Fresh2/4accepted,undecided;null0/3accepted|1200s|

The [50% practice gate](notes/TCGRADE_20261117.md) and [7/16 portfolio](notes/PORTFOLIO_20261117.md) retain their separate scopes. Their fresh outcomes give no83-card or actual Eye-input recovery credit.

'''
    pending='\n'.join('- ['+x['step']+']('+x['report']+'): '+x['summary'] for x in folded_summaries)
    readme.write_text(brief+table+pending+'\n\nNEXT: '+nxt+'\n')
    mp=ROOT/'data/research-map.json';data=read(mp)
    for n in data['nodes']:
        if n['id'] in ('deck-shuffles','tc-k0-unpowered-1234'):
            n['observed']+=' Step1366 DECK83: unchanged1298+frozen1360 at83cards,readers3j,names/movesunknown,766/1027known;EN0/2,FI0/2accepted;null0/2accepted/unreadable,1440s/call;true-move beam EN/FI1027/1027;throughput83/29='+f'{ratio:.6f}'+';true-move name-only '+diagtext+'. Step1365 BLANKMAX pending record folded:nominal19blank rows bothdev,fi27blank984/1027rejected,44calls,0/20wrong selected accepted;no new fresh recovery.'
            n['limits']+=' DECK83 is an opened-text,new-key synthetic dev pilot at75%;forced known-letter projections are not physical plaintext. NO GO;50% ladder/fresh handoff skipped. Stage1 matched-control cap limits each restart1440s. No Eye or owner-gate credit;finite capped search is UNKNOWN for exclusion.'
            n['observed']+=' Shared pending records folded: '+'; '.join(x['step']+': '+x['summary'] for x in folded_summaries)
            n['next']=nxt
            if not any(e['path']=='notes/DECK83_20261117.md' for e in n['evidence']):n['evidence'].append(dict(label='DECK83 1366:83-card75% synthetic pilot',path='notes/DECK83_20261117.md'))
    mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    call([PY,'scripts/build_research_map.py'],'build_map',60);call(['node','tests/test_research_map.cjs'],'test_map',60)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    dump('BULK_MANIFEST',dict(files=files,total_bytes=sum(x['bytes'] for x in files),restore=['python -B scripts/d83_1366_rebuild.py (deterministic inputs, keys, null, tables and tools only; preserves all receipts/endpoints)'],original_run=['python -B scripts/d83_1366_stage0.py','python -B scripts/d83_1366_run.py freeze','python -B scripts/d83_1366_run.py pilot','python -B scripts/d83_1366_diagnose.py (only STOP_NO_GO)','python -B scripts/d83_1366_close.py'],dependencies='Python3.12,numpy,scipy,clang++,node;all numerical thread env variables1',note='Synthetic source hashes and frozen keys/seeds in STAGE0/FREEZE;elapsed-time annealing endpoints are hardware/scheduling dependent;byte-for-byte search rerun is not claimed. Existing raw native endpoints enable exact score/certificate replay. Run close once;ledger integration is not a research rerun.'))
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('close_complete'),outcome='NO_GO_83CARD75',accepted=0,plant_restarts=4,null_restarts=2,allocated_worker_seconds=6*1440,measured_worker_seconds=sum(r['seconds'] for r in rows),stage2='SKIPPED_RULE',fresh_cases=0,Eye_access=False,next=nxt))
    subprocess.run(['git','add','--','notes/IDEAS.md','notes/pending','README.md','data/research-map.json','research-map.html'],check=True)
    checkpoint('close')
if __name__=='__main__':main()

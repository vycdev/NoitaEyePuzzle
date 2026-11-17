"""Compact ENGLADDER1378 delivery and preservation audit; synthetic puzzles only."""
import sys
sys.dont_write_bytecode=True
import collections, json
from pathlib import Path
import el1378_run as b

def expanded_diagnosis():
    rows={}
    for plant in ('en0','fi0'):
        path=b.G/'outputs'/('DIAG_'+plant+'.json.expansions.jsonl')
        rs=[json.loads(s) for s in path.read_text().splitlines()]
        bytruth=[]
        for dep in sorted({r['truth_depth'] for r in rs if r['truth_depth']>=0}):
            ss=[r for r in rs if r['truth_depth']==dep]
            bytruth.append(dict(truth_depth=dep,expansions_while_waiting=len(ss),best_rank=min(r['truth_rank'] for r in ss),worst_rank=max(r['truth_rank'] for r in ss),
                frontier_min=min(r['frontier'] for r in ss),frontier_max=max(r['frontier'] for r in ss),
                unknown_decided_min=min(r['truth_decided'] for r in ss),unknown_decided_max=max(r['truth_decided'] for r in ss)))
        true=[r for r in rs if r['truth']]
        first=next((r for r in rs if r['decided']),None)
        gd=b.read(b.R/('GRADE_DIAG_'+plant+'.json'))
        rows[plant]=dict(branch_expansions=len(rs),zero_scored_expansions=sum(r['decided']==0 for r in rs),
            legal_children=dict(collections.Counter(r['children'] for r in rs)),
            mean_legal_children=sum(r['children'] for r in rs)/len(rs),
            first_scored_expansion=first,last=rs[-1],true_path=true,per_truth_depth=bytruth,
            max_true_expanded_depth=max(r['depth'] for r in true),grade=gd)
        if plant=='fi0':
            replay=[json.loads(s) for s in (b.G/'outputs/REPLAY_ON.json.expansions.jsonl').read_text().splitlines()]
            node=b.read(b.R/'SEAL_REPLAY_ON.json')['expanded']
            assert [r for r in rs if r['node']<node]==replay
            before=next(r for r in rs if r['node']==node-1)
            after=next(r for r in rs if r['node']==node+1)
            assert before['truth_rank']==2 and before['truth_decided']==578 and after['truth_rank']==-1
            assert before['frontier']<gd['frontier_peak'] and b.read(b.G/'outputs/DIAG_fi0.json.observation.json')['truth_pruned_depth']==-1
            rows[plant]['truth_terminal']=dict(node=node,depth=before['truth_depth'],decided=578,
                evidence='Same complete pre-certificate branch sequence as first-certificate replay. Truth rank2 before node1565, no pruning at frontier1241; absent at1567. The intervening terminal1566 is the exact first certificate.',
                inferred_from_sealed_logs=True)
    verdict='C: unscored priority plateau and depth tie starvation; no evidence of S misranking scored English text'
    b.checkpoint('DIAGNOSIS',verdict=verdict,rows=rows)
    return verdict,rows

def finish():
    b.clock('closeout_before')
    verdict,diag=expanded_diagnosis()
    children=[json.loads(s) for s in (b.R/'CHILDREN.jsonl').read_text().splitlines()]
    assert collections.Counter((r['tag'],r['pid']) for r in children if r['event']=='launch')==collections.Counter((r['tag'],r['pid']) for r in children if r['event']=='reap')
    for p in b.read(b.R/'PINS.json')['pins']:assert b.pin(b.ROOT/p['path'])==p
    for name in ('FREEZE','STAGE3_FREEZE'):
        frozen=b.read(b.R/(name+'.json'))
        for field in ('source','binary'):assert b.pin(b.ROOT/frozen[field]['path'])==frozen[field]
    evaluator=[];manifest={r['path']:r for r in b.read(b.ROOT/'results/blankseeds_1368_20261117/BULK_MANIFEST.json')['files']}
    for plant in ('en0','en1','fi0','fi1'):
        p=b.OLD/'outputs'/(plant+'_KNOWN.bin');actual=b.pin(p);assert actual==manifest[actual['path']];evaluator.append(actual)
    seals=[b.read(p) for p in sorted(b.R.glob('SEAL_*.json'))]
    for seal in seals:
        for f in seal['files']:assert b.pin(b.ROOT/f['path'])==f
        assert len(b.records(seal['tag']))<=1000
        meta=b.G/'outputs'/(seal['tag']+'.json.certificates.jsonl')
        assert (sum(1 for _ in meta.open()) if meta.exists() else 0)==seal['distinct_texts']
    bulk=[b.pin(p) for p in sorted(b.G.rglob('*')) if p.is_file()]
    total=sum(r['bytes'] for r in bulk);assert total<8*1024**3
    b.write(b.R/'BULK_MANIFEST.json',dict(files=bulk,total_bytes=total))
    stage3=b.read(b.R/'STAGE3.json');selected=stage3['rows'];ladder=b.read(b.R/'STAGE2.json')['rows'];freeze=b.read(b.R/'STAGE3_FREEZE.json')
    plants=[r for r in selected if not r['plant'].startswith('null')];null=next(r for r in selected if r['plant'].startswith('null'))
    passed=[r['plant'] for r in plants if r['pass_98_equivalent']]
    false=sum(r['S_false_accept'] or r['null_readable'] for r in selected)
    native=sum(r['elapsed_seconds'] for r in seals)
    clocks=[json.loads(s) for s in (b.R/'CLOCK.jsonl').read_text().splitlines()]
    result=dict(status='COMPLETE',diagnosis=verdict,decoded=passed,null_clean=null['null_clean'],S_false_accepts=false,
        oracle_S_false_accepts=sum(r['S_false_accept'] for r in ladder),
        solver_native_seconds=native,solver_children=len(seals),all_children_reaped=True,children=len(children)//2,
        bulk_bytes=total,free_bytes_min=min(r['free_bytes'] for r in clocks),awake_seconds_at_audit=b.clock('final_audit'),
        evaluator_pins=evaluator,historical_pins_preserved=True,fresh_cases_run=0,Eye_inputs_read=0)
    b.checkpoint('FINAL',**result)
    def table(rows,oracle=False):
        out=[]
        for r in rows:
            name=r['tag'].replace('LADDER_','').replace('DECODE_','') if oracle else r['plant']
            c=str(r['returned_correct']) if r['returned_correct'] is not None else r['outcome']
            first=f"{r['first_certificate_seconds']:.3f}" if r['first_certificate_seconds']>=0 else '—'
            rank=r['true_S_rank'] if r['true_S_rank'] is not None else 'not seen'
            out.append(f"|{name}|{c}|{r['certified_texts']:,}|{first}|{rank}|{r['rule1360_verdict']} ({r['rule1360_accepted']:,})|")
        return '\n'.join(out)
    e=diag['en0'];f=diag['fi0'];d32=next(r for r in e['per_truth_depth'] if r['truth_depth']==32)
    root_min={p:min(r['root_legal_rows'] for r in b.read(b.R/('DIAG_'+p+'.json'))['letters'] if r['letter'] and r['known_count']) for p in ('en0','fi0')}
    note=f'''# ENGLADDER — step 1378, lane 3

**Diagnosis C: unscored priority plateau and depth tie starvation. Stage 3 decoded: {', '.join(passed) or 'none'}; English en0/en1: {sum(r['pass_98_equivalent'] for r in plants if r['plant'].startswith('en'))}/2.** Synthetic development puzzles only; no Eye fit or fresh-gate credit.

**Correctness.** The 1374 source/binary, twelve S tables, margin and 1368 inputs match committed pins. Seven-card set equals 1374's one text; true rows with original partial names certify truth; one wrong legal row is UNSAT. Four known-key controls pass 36 messages/4,108 characters. Both 60 s tracker-on/off replays stop at first exact certificate after 1,566 identical expansions; full-domain/depth SHA256 agrees. Truth affects logging only. `TOY_PLANTED_CORRECTION.json` records replacement of an equivalent toy witness by the regenerated planted key; both checks pass. A pre-run receipt timestamp error was fixed before any decode call. CAPPED denotes a time limit.

**Diagnosis (300 s each).** English: {e['grade']['expanded']:,} popped states, depth {e['grade']['maximum_depth']}, frontier peak {e['grade']['frontier_peak']}, no pruning/certificates. All {e['branch_expansions']:,} logged branches score **zero** unknown characters; popped priorities equal −3.5. Truth waits at depth 32, ranks {d32['best_rank']}–{d32['worst_rank']}; mean propagated binary children {e['mean_legal_children']:.3f}. Finnish: {f['grade']['expanded']:,} states, depth {f['grade']['maximum_depth']}, frontier {f['grade']['frontier_peak']}, {f['grade']['pruned']:,} discards; mean children {f['mean_legal_children']:.3f}. Its first scored expansion is node 243/depth 85 (511 unknowns); truth completes at depth 93/node 1566 (578 unknowns), inferred from the identical first-certificate replay and frontier logs. Two texts certify; truth returns exactly, S rank 1, gap 0.016926. The smallest observed root row set outside fixed row 0 is {root_min['en0']} English versus {root_min['fi0']} Finnish. Per-letter counts/legal rows and per-depth branch/frontier/rank tables: `DIAG_*.json`/`DIAGNOSIS.json`; definitions/limits: `SCHEMA.json`. This diagnoses these plants, not English or the law generally.

**Oracle ladder (300 s caps; all outputs sealed before grading).** Names means all 29 card names; top/least rows are chosen by true unknown-letter frequency, alphabetic tie-break, including row 0. Diagnostic only; no rung earns decode credit.

|Rung|Returned correct /1,027|Certificates|First cert s|Truth S rank|1360 verdict (accepted)|
|---|---:|---:|---:|---:|---|
'''+table(ladder,True)+f'''

en1's top-seven-row best text is 1,024/1,027; its 0.002155 gap forces abstention. The 300 s limits are caps; that rung ends with a pruned frontier exhausted at 104.832 s.

**One frozen input-only change:** {freeze['description']} Frequent rows help both plants in the oracle ladder, but rarity is not uniquely isolated; this uses the requested fallback. The estimate uses supplied text only. S, legal rows, physical propagation, final selection and the ≤0.00533242767891994 margin stay frozen. No truth file or oracle component enters Stage 3. `STAGE3_FREEZE.json` pins source/binary/settings and the pre-run note. The observation flag changes the 256 MiB effective frontier from 3,216 to 3,215 states; neither English diagnosis nor the non-pruning replay hits it. This is not an isolated speed comparison.

|Stage 3|Returned correct /1,027|Certificates|First cert s|Truth S rank|1360 verdict (accepted)|
|---|---:|---:|---:|---:|---|
'''+table(selected)+f'''

Null: **{'CLEAN' if null['null_clean'] else 'FALSE ACCEPT'}** under frozen A27v3 (unknown conditional four-gram mean ≥−2.46 is readable). S decoder false accepts: **{false}**. The 1360 rule accepts exactly one text, abstains on multiple, and returns none on zero; raw false accepts among retained Stage 3 texts: {sum(r['rule1360_false_accepts_retained'] for r in selected)}. Every retained key passes independent legal pull/push re-encryption, all nine messages and all known characters. For plants, both the planted and returned keys reproduce identical ciphertext, certifying every residual difference. An abstention fails recovery; pruning/time caps prevent optimum or family-exclusion claims. No fresh handoff is produced because en1 fails.

|Cards|Law|Names/readers|Known fraction|Plants decoded|Budget|
|---|---|---|---|---|---|
|29|L1249|unknown/supplied|7/16 nominal; 449/1,027 actual|{len(passed)}/{len(plants)} Stage 3 dev|900 s/case; {native:.3f} s total solver; one worker|

Start {b.read(b.R/'START.json')['start_utc']}; audit {result['awake_seconds_at_audit']:.1f}/12,600 awake s. Minimum free disk {result['free_bytes_min']/1024**3:.2f} GiB; bulk {total:,} bytes (<8 GiB), with hashes/sizes and exact inputs under `generated/el1378`. All {result['children']} managed children reaped. Historical/read-only pins preserved; no shared-ledger, protected-job, other-clone write, fresh plant or Eye access. Replay command and prerequisites: `results/engladder_1378_20261117/REPRODUCE.md`; replay writes stay isolated under `generated/el1378/replays/`.
'''
    note_path=b.R/'ENGLADDER.md' if b.REPLAY else b.ROOT/'notes/ENGLADDER_20261117.md'
    note_path.write_text(note)
    nexttask=stage3['next_task']
    pending=f'''# Step1378 Tier1 rows

English full-blank search spends its budget expanding branches with no decoded unknown characters, while Finnish reaches useful language evidence and decodes exactly. The single frozen input-only change decoded {len(passed)}/{len(plants)} development plants; the null was {'clean' if null['null_clean'] else 'unclean'}, with no fresh or Eye run.

|Hypothesis|Expected observation|Test|Result|Numerical line|
|---|---|---|---|---|
|English full-blank failure is a search priority plateau|Truth partial waits without language scores|300 s English/Finnish tracker comparison and sealed supplied-name/row ladder|UNCLEAR|en0 {e['grade']['expanded']:,} states; truth depth 32 rank{d32['best_rank']}–{d32['worst_rank']}; 0/{e['branch_expansions']:,} scored branches; fi0 exact rank 1|
|Prioritising supplied-text letter frequency enables English decoding|≥1,007/1,027 returned with legal all-nine equivalence|Frozen 900 s en0/en1/null/fi0 calls|UNCLEAR|29 cards L1249, 449/1,027 known, {len(passed)}/{len(plants)} dev pass; {native:.3f} total solver s; S false accepts {false}|

Report: notes/ENGLADDER_20261117.md. Receipts: results/engladder_1378_20261117/. Diagnostic development evidence only; no fresh-gate credit.

NEXT: {nexttask}
'''
    pending_path=b.R/'IDEAS_ROWS.md' if b.REPLAY else b.ROOT/'notes/pending/step1378_IDEAS_ROWS.md'
    pending_path.write_text(pending)
    print(json.dumps(result),flush=True)

if __name__=='__main__':finish()

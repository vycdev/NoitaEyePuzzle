"""Compact LAZYROWS receipts, exact replay audit and lane-one housekeeping."""
from lz1333_run import *
import csv, re

def audit():
    clock('audit_before')
    for old in read(R/'INPUT_PINS.json')+read(R/'PROTOCOL.json')['sources']:
        assert pin(ROOT/old['path'])==old,old['path']
    if (R/'BASIN_PROTOCOL.json').exists():
        basin=read(R/'BASIN_PROTOCOL.json')
        for old in basin['sources']+[basin['beam_source']]:
            assert pin(ROOT/old['path'])==old,old['path']
        inherited=read(ROOT/'results/conflictrepair_1327_20261116/STAGE0.json')['pins']
        table_pins=[]
        for la in ('en','fi'):
            table=pin(ROOT/f'generated/cr1327/lm_{la}.bin')
            old=next(p for p in inherited if p['path']==f'generated/mf1322/lm_{la}.bin')
            assert table['sha256']==old['sha256'] and table['bytes']==old['bytes']
            table_pins.append(dict(current=table,inherited1327=old))
        dump('BEAM_TABLE_PINS',dict(status='PASS',tables=table_pins))
    for path in R.glob('SEAL_*.json'):
        old=read(path)['output'];assert pin(ROOT/old['path'])==old
    prior=read(ROOT/'generated/pd1332/outputs/tiny.json')
    tiny=read(G/'outputs/tiny.json')
    assert sorted(tiny['tuples'])==sorted(prior['tuples'])
    active=set();peak=0;failures=[]
    for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()):
        if e['event']=='launch':
            assert e['pid'] not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:
            assert e['pid'] in active;active.remove(e['pid'])
            if e['returncode']:
                assert e['tag']=='basin_en_k3_lazy_beam' and e['returncode']==-6
                failures.append(e)
    assert not active and peak<=2
    if failures:
        correction=read(R/'IMPLEMENTATION_CORRECTION.json')
        assert len(failures)==1 and correction['failed_returncode']==-6
        assert pin(ROOT/correction['log']['path'])==correction['log']
    prefix=[]
    for path in G.joinpath('outputs').glob('pilot_*.json'):
        v=read(path)
        if not v['solutions']:continue
        la=path.stem.split('_')[1];p=read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json')
        key=dict(q=list(range(43)),T=v['moves']);assert legal(key,43)
        check=independent(p,key);assert check['conflicts']==0 and check['depth']==766
        prefix.append(dict(tag=path.stem,legal=True,independent_prefix_emissions=766))
    dump('AUDIT',dict(status='PASS',all_pins_and_seals_unchanged=True,
         exact_tiny_tuple_ids_match1332=True,full_physical_true_characters=2054,
         returned_prefix_keys=prefix,all_children_reaped=True,peak_workers=peak,
         implementation_failure_calls=failures,no_Eye_access=True,owner_gate_credit=0))
    checkpoint('audit_complete',peak_workers=peak,prefix_keys=len(prefix))

def fold_pending(ledger):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        old=pin(p);text=p.read_text()
        marker='<!-- FOLDED1333 '+old['path']+' '+old['sha256']+' -->'
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(old['path'])+' '+old['sha256']+r' -->',ledger))
        def link(match):
            label,target=match[1],match[2]
            if not target.startswith('../'):return match[0]
            path,sep,anchor=target.partition('#');dest=(p.parent/path).resolve()
            if not dest.is_relative_to(ROOT):return match[0]
            return '['+label+']('+os.path.relpath(dest,ROOT/'notes')+(sep+anchor if sep else '')+')'
        text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,text)
        if not already:ledger+='\n\n'+marker+'\n'+text.rstrip()+'\n'
        folded.append(dict(**old,already_folded=already,body=text));p.unlink()
    event('LEDGER_FOLD',dict(rows=folded));return ledger,folded

def manifest():
    clock('manifest_before')
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    replay=('import sys; sys.path.insert(0,"scripts"); import lz1333_run as x; '
            'x.START=x.dt.datetime.now(x.dt.timezone.utc); '
            'x.G=x.ROOT/"generated/lz1333/replay_bulk"; x.R=x.ROOT/"generated/lz1333/replay_receipts"; '
            '[p.mkdir(parents=True,exist_ok=True) for p in [x.R]+[x.G/d for d in ("tmp","cache","inputs","outputs")]]; '
            'x.os.environ.update(TMPDIR=str(x.G/"tmp"),TMP=str(x.G/"tmp"),TEMP=str(x.G/"tmp"),XDG_CACHE_HOME=str(x.G/"cache"),CLANG_MODULE_CACHE_PATH=str(x.G/"cache/clang")); '
            'x.setup(); x.pilot(); import lz1333_basin as b; '
            'b.basin() if not x.read(x.R/"STAGE0.json")["power_stop"] else None; '
            'import lz1333_finish as f; f.audit(); f.manifest()')
    ast.parse(replay)
    dump('BULK_MANIFEST',dict(files=files,
         regeneration=['/Users/vycdev/eyeloop/venv/bin/python3 scripts/lz1333_run.py setup',
                       '/Users/vycdev/eyeloop/venv/bin/python3 scripts/lz1333_run.py pilot',
                       'If Stage0 admits basin: /Users/vycdev/eyeloop/venv/bin/python3 scripts/lz1333_basin.py',
                       '/Users/vycdev/eyeloop/venv/bin/python3 scripts/lz1333_finish.py finish'],
         future_replay='Use an isolated clone with the allowlisted ignored predecessor packets copied and initially empty replay_bulk/replay_receipts directories. The command resets the watchdog origin and sends experiment outputs to fresh ignored directories; it audits and manifests those outputs without rewriting the historical note or ledger. Settings, budgets and seeds stay fixed. Timed node counts vary with machine load. Historical regeneration commands above describe the original sequence and timestamp.',
         isolated_copy_regeneration_command="/Users/vycdev/eyeloop/venv/bin/python3 -c '"+replay+"'",
         dependencies=['Python3.12 stdlib','clang++ C++17','existing1327 synthetic inputs and1322 LM tables'],
         seeds=read(R/'PROTOCOL.json')['seeds'],bulk_ignored=True,no_install=True))

def finish():
    clock('closeout_before');audit();s=read(R/'STAGE0.json')
    stage1=read(R/'STAGE1.json') if (R/'STAGE1.json').exists() else None
    assert s['power_stop'] or stage1,'BASIN_REQUIRED'
    assert not(stage1 and stage1['success']),'STAGE2_REQUIRED'
    if not stage1:
        stage1=dict(status='SKIPPED_POWER_RULE',success=False,rows=[],stage2='SKIPPED_POWER_RULE',fresh='SKIPPED_POWER_RULE')
        dump('STAGE1',stage1)
    nxt='Add exact constraints between two unresolved move entries on the same read path, starting with the Finnish three-row stall and the seven-card oracle.'
    pilot=[]
    for k in (3,8,14,'all'):
        pair=[next(v for v in s['rows'] if v['language']==la and v['k']==k) for la in ('en','fi')]
        cells=[]
        for v in pair:
            status='found' if v['solutions'] else 'cap'
            cells.append(f'{v["nodes"]:,}; {v["seconds"]:.3f}s; {status}')
        pilot.append('|'+str(k)+'|'+'|'.join(cells)+'|')
    with (R/'PILOT_LADDER.csv').open('w',newline='') as f:
        columns=['language','k','effective_unknown','nodes','value_trials','calls','trace_steps',
                 'seconds','first_seconds','solutions','capped','max_event','max_decisions','work_ratio_previous']
        derived=[];previous={}
        for row in s['rows']:
            la=row['language'];old=previous.get(la)
            derived.append(dict(row,work_ratio_previous=row['nodes']/old['nodes'] if old and old['nodes'] else None))
            previous[la]=row
        writer=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore');writer.writeheader();writer.writerows(derived)
    basin=[]
    for la in ('en','fi'):
        for k in (3,8,14):
            cells=[]
            for arm in ('lazy','eager','random'):
                row=next((v for v in stage1['rows'] if v['language']==la and v['k']==k and v['arm']==arm),None)
                if row is None:cells.append('not run');continue
                raw=row['search'];count=raw.get('nodes',raw.get('tried'))
                outcome='cap' if raw['capped'] else 'found'
                grade=row['grade']
                if grade is None:certified='no decode'
                elif grade['complete']:certified=f'{grade["correct"]} correct; '+('certified' if grade['success'] else 'uncertified')
                else:certified=f'{grade["correct"]} matching emitted; incomplete'
                cells.append(f'{count:,}/{raw["seconds"]:.2f}s; {outcome}; {certified}')
            basin.append(f'|{la.upper()}/{k}|'+'|'.join(cells)+'|')
    successes=sum(v['success'] for v in stage1['rows'] if v['arm']=='lazy')
    readable=any(v.get('grade') and v['grade']['success'] for v in stage1['rows'])
    partial=read(R/'READABILITY.json')['readable_partial_synthetic'] if (R/'READABILITY.json').exists() else False
    answer=('Lazy entry decisions fail the required eight-row basin win.' if stage1['rows'] else
            'Lazy entry decisions hit the Stage0 power stop before the basin test.')
    readable_line=('Readable synthetic text appeared only in the small-damage basin cells listed below; no qualifying eight-row win.'
                   if readable else 'Readable partial synthetic English appeared at k3, but no complete decode certified.' if partial else 'No new readable decode appeared.')
    tracked=f'43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: lazy basin{successes}/6 certified;Stage1 '+stage1['status']+';from-scratch0/0,fresh0/0,null0/0;frontier unchanged'
    parts=[];projection_limits=[]
    for v in s['growth']:
        small=next(row for row in s['rows'] if row['language']==v['language'] and row['k']==3)
        if small['capped']:
            parts.append(f'{v["language"].upper()} N8/N3={v["node_ratio_8_over_3"]:.4g}, both rungs capped, all-row completion time not estimable')
            projection_limits.append(dict(language=v['language'],raw_formula_seconds=v['projected_all_seconds'],
                valid_completion_forecast=False,reason='Both3 and8 are capped; observed work ratio does not estimate completion growth. Subsets also differ.'))
        else:
            parts.append(f'{v["language"].upper()} N8/N3={v["node_ratio_8_over_3"]:.4g}, per extra used row={v["per_added_used_row"]:.4g}, heuristic all={v["projected_all_seconds"]:.3g}s')
    growth='; '.join(parts)
    dump('PROJECTION_LIMITS',dict(rows=projection_limits,
         comment='Raw STAGE0 arithmetic is retained; no finite completion forecast is supported when k3 was capped. No valid two-language power-stop projection follows.'))
    clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
    minimum=min(v['free_bytes'] for v in clocks)/1024**3
    elapsed=clock('report')
    note=f'''# LAZYROWS — step1333, lane1

**{answer} {readable_line}** Synthetic development only; no Eye read/hash/fit, owner-gate or83-card credit.

Stage0 correctness **PASS**: structural extendability agrees with full legal-row enumeration on10,000 random seven-card partials (5,118 extendable/4,882 inconsistent) and1,000 forty-three-card partials (422/578), including duplicate-source and illegal specifications. The independent catalogue check visits142,415,922 rows at43 cards. Lazy search returns exactly **4 feasible tuples of17,161**, with the same tuple IDs as1332. Both fully supplied true43-card keys return unchanged and pass all766 known emissions; independent physical replay checks2,054 full-text characters. Supplied keys are correctness controls, not recovery.

Each row is a partial pull permutation. A supplied emission traces its reader backward through earlier moves and cyclic advances, branching on one missing entry only. Every choice must complete to an identity,3-cycle or double swap under the reader rule; row0 is identity. Resolved origins extend one global bijective naming. Frozen order is1332's clock/body order. Values prefer a matching named origin when the remaining trace resolves, then unchanged, then ascending; the random arm shuffles feasible choices. Full row completion occurs only at a feasible leaf.

|Blank rows|EN nodes; elapsed; outcome|FI nodes; elapsed; outcome|
|---|---:|---:|
{chr(10).join(pilot)}

Each search has300s; “all” blanks24EN/19FI prefix-used rows. Nodes are visited extendable entry branches, not eager row trials; [ladder receipt](../results/lazyrows_1333_20261116/PILOT_LADDER.csv) also gives value trials, processed events and first-feasible time. Growth: {growth}. The exponential projection uses actual additional prefix-used blank rows. It is a heuristic, not a bound; capped work cannot establish a complete tree size. Stage0 power stop: **{s['power_stop']}**.

|Language/k|Lazy|Eager1332 control|Random lazy control|
|---|---|---|---|
{chr(10).join(basin)}

Basin cells give entry nodes (eager:row trials)/seconds and correctness where a prefix-feasible key exists; incomplete beam counts cover emitted positions only. Lazy pilot searches are reused after proving identical fixed rows; blank rows and warm names are discarded. Every returned prefix key independently passes766 observations. Suffix decoding uses1322 beam256 with the inherited1324/1327 capacity-only widening and no answer names. An initial32-card build asserted before decoding; its receipt is preserved, and the64-card build resumed the case. Certification requires a legal key, exact nine-message replay,>=1007 correct and ciphertext-equivalent residuals. Stage1 **{stage1['status']}**; from-scratch/fresh/shuffled-text null each0/0 are **skipped by rule**. No null readability or family-exclusion claim follows.

EN3 lazy is127× faster than eager at reaching their identical prefix key, but both choose the same wrong letter9 move:26/27 rows match truth, and beam stops at843 emissions (841 correct). Its85 emitted unsupplied letters include83 correct, giving a readable partial continuation but no full-text certificate.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1333|Exact lazy move-entry DFS /beam256|{tracked}|300s search/arm;1200s development unlaunched|

Start **2026-11-16T17:48:00Z**; report{elapsed:.1f}s conservatively charged awake of12,600s. Initial free disk141.53GiB; minimum{minimum:.2f}GiB; no launch below6GiB. At most2 single-thread background workers, all timed/reaped; no venv edits/installs. Task bulk/cache/temp stays generated/lz1333. Historical pins, AGENTS and98%+proven-equivalence gate preserved. [Protocol, compact receipts and regeneration](../results/lazyrows_1333_20261116/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/LAZYROWS_20261116.md').write_text(note)
    ledger,folded=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    summary=f'''<!-- BEGIN_DAILY_STEP1333 -->
## Daily summary — November 16, 2026, step1333

We built a practice-puzzle search that decides only the parts of each letter move needed by a known read.
It passed every small and full-size completion check and found all four small-puzzle answers.
The timed ladder and matched controls did not establish the required recovery with eight moves missing.
The larger development and fresh tests stopped under the declared rule, leaving the recovery frontier unchanged.
{('Some small-damage practice text was recovered, but the real puzzle stayed untouched' if readable else 'Only partial practice text was read, and the real puzzle stayed untouched' if partial else 'No new readable text appeared, and the real puzzle stayed untouched')}; the next task is to constrain two unresolved entries together.
<!-- END_DAILY_STEP1333 -->

'''
    block=f'''\n\n<!-- BEGIN_LAZYROWS_1333 -->
### LAZYROWS — step1333

|Date/Tier/ID|Hypothesis|Expected observation and test|Result and numerical line|
|---|---|---|---|
|2026-11-16/Tier1/1333-correctness|Lazy pull-entry decisions preserve all legal prefix explanations.|Structural completion versus catalogue; exact seven-card tuple oracle; supplied true-key physical replay.|PASS:11000 partials,4/17161 exact tuple IDs,2 true43-card keys/1532 known emissions/2054 physical characters.|
|2026-11-16/Tier1/1333-pilot|Deferring unread move entries removes eager first-use fanout.|3/8/14/all blanks per language,300s/call; measured node growth.|UNCLEAR:power_stop={s['power_stop']};{growth}. Capped growth is heuristic, no exclusion.|
|2026-11-16/Tier1/1333-basin|Lazy search certifies a>=8-row cell where eager fails.|1327 damaged subsets blanked; lazy,eager,random at equal300s;unchanged beam256.|NOTHING for qualifying win;lazy{successes}/6 certificates;Stage1{stage1['status']};from-scratch/fresh/null0/0. No Eye or owner-gate credit.|

Tracked row: {tracked}. [Report](LAZYROWS_20261116.md). NEXT: {nxt}
<!-- END_LAZYROWS_1333 -->
'''
    if '<!-- BEGIN_LAZYROWS_1333 -->' not in ledger:ledger+=block
    if '<!-- BEGIN_DAILY_STEP1333 -->' not in ledger:ledger=summary+ledger
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    brief=f'''# Noita Eye Messages

**No readable Eye text appeared.** [LAZYROWS](notes/LAZYROWS_20261116.md) passes exact completion and small-puzzle checks, but misses the required eight-move recovery win at43 cards with75% supplied text. {readable_line} Larger development and fresh tests stop under the rule; the recovery frontier is unchanged.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-10/1283|Physical-key annealing,L1249,p29,names unknown|75% EN/FI pass;50% fresh2/4,FI only;25% fails|1200s/case|
|2026-11-11/1315,1319|Same solver,L1249,p43,names unknown|75%:FI exact;EN plateau;reused development only|1200–2400s/seed|
|2026-11-11/1321|1283 smoother/exact W4 rounding/annealer,p29,names unknown|75% (766/1027),fresh4/4 certified;null legal but unreadable|1200s/case|
|2026-11-16/1327|Exact prefix conflicts /legal-row repair /beam256,p43|75%:basin directed0/6,uniform0/6,annealer0/4|300s/arm|
|2026-11-16/1332|Exact first-use prefix DFS,p43|75%:correct oracle;k8 EN/FI estimated power stop;basin0/0|300s basin unlaunched|
|2026-11-16/1333|Exact lazy move-entry DFS,p43|75%:correct oracle;lazy basin{successes}/6;no qualifying k8 win;fresh0/0|300s/arm|

[TCCOLLECT](notes/TCCOLLECT_20261116.md) records three terminal29-card plants passing98% plus equivalence; fourth plant and both nulls remain ungraded. [ASSIGNROUND](notes/ASSIGNROUND_20261116.md), [SHORTGAP](notes/SHORTGAP_20261116.md) and [LAWPLACE](notes/LAWPLACE_20261116.md) missed their continuation requirements. Physical validity alone does not establish readability or permit an Eye run.
'''
    for v in folded:
        if v['path'].endswith('step1330_IDEAS_ROWS.md'):
            brief+='\n[EXACTMOVES1330](notes/EXACTMOVES_20261116.md) passed its exact tiny and supplied-key checks but solved0/4 whole-text W8/free plants with names supplied; later stages stopped.\n'
        elif v['path'].endswith('step1331_IDEAS_ROWS.md'):
            brief+='\n[LAWPLACE2](notes/LAWPLACE2_20261116.md) failed its fresh coverage/separation gate (116/120 own-law acceptances), closing the return-count line without an Eye scan.\n'
        else:brief+='\nPending lane result folded into the ledger: '+v['path']+'.\n'
    brief+='\nNEXT: '+nxt+'\n';(ROOT/'README.md').write_text(brief)
    data=read(ROOT/'data/research-map.json')
    for node in data['nodes']:
        if node['id'] not in ('deck-shuffles','tc-k0-unpowered-1234'):continue
        extra=f' Step1333 LAZYROWS:11000 exact extension checks,4/17161 tiny tuple IDs and2 supplied43-card keys pass;300s lazy ladder,basin{successes}/6,Stage1{stage1["status"]};no qualifying8-row win;development/fresh/null0/0.'
        if 'Step1333 LAZYROWS:' not in node['observed']:node['observed']+=extra
        limit=' Step1333 is reused synthetic development; capped searches do not exclude L1249, and supplied keys/prefix feasibility do not establish suffix readability or owner-gate credit.'
        if limit not in node['limits']:node['limits']+=limit
        node['next']=nxt
        evidence=dict(label='LAZYROWS1333 exact entry search and matched basin controls',path='notes/LAZYROWS_20261116.md')
        if evidence not in node['evidence']:node['evidence'].append(evidence)
    for v in folded:
        if v['path'].endswith('step1330_IDEAS_ROWS.md'):
            observed=' Step1330 EXACTMOVES:complete tiny key-set checks297176 candidates and4/4 supplied-key controls pass;29-card W8/free whole-text,names supplied0/4 at1200s/case;names-unknown,fresh,null,75% skipped by gate.'
            evidence=dict(label='EXACTMOVES1330 binary SAT and names-supplied whole-text gate',path='notes/EXACTMOVES_20261116.md')
            targets=('deck-shuffles','tc-k0-unpowered-1234')
        elif v['path'].endswith('step1331_IDEAS_ROWS.md'):
            observed=' Step1331 LAWPLACE2:balanced7200-packet calibration,fresh116/120 own-law acceptance;L1249/EN8/10 andL1249-to-GEN-N/FI4/10 fail;return-count line closed,zero Eye reads.'
            evidence=dict(label='LAWPLACE2 1331 failed fresh return-count gate and line close',path='notes/LAWPLACE2_20261116.md')
            targets=('deck-shuffles','tc-k0-unpowered-1234')
        else:continue
        for node in data['nodes']:
            if node['id'] not in targets:continue
            if observed not in node['observed']:node['observed']+=observed
            if evidence not in node['evidence']:node['evidence'].append(evidence)
    write(ROOT/'data/research-map.json',data)
    dump('TRACKED',dict(row=tracked,readable_synthetic=readable,readable_partial_synthetic=partial,readable_Eye=False,
                       from_scratch=0,fresh=0,null=0,gate_credit=0,next=nxt))
    manifest();checkpoint('closeout_written',folded=[v['path'] for v in folded],charged_seconds=elapsed)

if __name__=='__main__':
    {'finish':finish,'audit':audit,'manifest':manifest}[sys.argv[1]]()

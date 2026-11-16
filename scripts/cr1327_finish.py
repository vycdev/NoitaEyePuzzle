"""Independent replay, compact research record and lane-one closeout."""
from cr1327_common import *
import re
defs(ROOT/'scripts/mf1322_finish.py',{'physical_prefix'})
from cr1327_common import physical_prefix

def audit():
    clock('audit_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');protocol=read(R/'PROTOCOL.json')
    for old in s0['pins']+protocol['code']:assert pin(ROOT/old['path'])==old
    checked=[];selected=[];prefix_chars=0
    for ss in sorted(R.glob('SEAL_*.json')):
        old=read(ss)['output'];assert pin(ROOT/old['path'])==old
    for row in s1['rows']:
        tag=row['tag'];p=read(G/f'inputs/{tag}.json');ans=read(G/f'answers/p43_{row["language"]}_75.json')
        for arm,receipt in row['arms'].items():
            stem=G/'outputs'/f'{tag}_{arm}'
            if arm=='anneal':
                out=parse(str(stem)+'.out');assert grade(p,ans,out)==receipt['grade']
            else:
                raw=read(str(stem)+'.json');key=dict(q=list(range(43)),T=raw['moves'])
                assert raw['evaluation']==independent(p,key)
                prev=None
                for point in raw['curve']:
                    value=(point[1],-point[2]);assert prev is None or value<prev;prev=value
                out=beam_parse(str(stem)+'_beam.out');assert out['key']['T']==key['T']
                assert grade(p,ans,out)==receipt['grade'];physical_prefix(p,out['key'],out['plaintext'],out['depth']);prefix_chars+=out['depth']
                warm=list(map(int,Path(str(stem)+'_beam.warm').read_text().split()));assert warm[:43]==list(range(43))
            if receipt['grade']['certificate']:assert physical(out['plaintext'],out['key'],43)==p['ciphertext']
            checked.append(dict(tag=tag,arm=arm,**receipt['grade']))
            selected.append(dict(tag=tag,arm=arm,key=out['key'],grade=receipt['grade']))
    active=set();peak=0
    for e in map(json.loads,(R/'CHILDREN.jsonl').read_text().splitlines()):
        if e['event']=='launch':assert e['pid']not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:assert e['pid']in active and e['returncode']==0;active.remove(e['pid'])
    assert not active and peak<=2
    dump('SELECTED_KEYS',dict(scope='Synthetic development selections, no plaintext bulk',rows=selected))
    dump('AUDIT',dict(status='PASS',cases=checked,physical_beam_prefix_characters=prefix_chars,all_children_reaped=True,peak_native_workers=peak,all_seals_and_frozen_sources_unchanged=True,names_not_supplied_to_repair_or_beam=True,annealer_source_unchanged=True,Eye_access=False,owner_gate_credit=0))
    checkpoint('audit_complete',cases=len(checked),peak_workers=peak)

def fold_pending(ledger):
    rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        old=pin(p);body=p.read_text();already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(old['path'])+' '+old['sha256']+r' -->',ledger))
        def relative_link(match):
            label,target=match[1],match[2]
            if not target.startswith('../'):return match[0]
            path,sep,anchor=target.partition('#');dest=(p.parent/path).resolve()
            if not dest.is_relative_to(ROOT):return match[0]
            return '['+label+']('+os.path.relpath(dest,ROOT/'notes')+(sep+anchor if sep else'')+')'
        body=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',relative_link,body)
        if not already:ledger+='\n\n<!-- FOLDED1327 '+old['path']+' '+old['sha256']+' -->\n'+body.rstrip()+'\n'
        rows.append(dict(**old,already_folded=already));p.unlink()
    event('LEDGER_FOLD',dict(rows=rows));return ledger,rows

def finish():
    clock('closeout_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');assert not s1['success'],'Successful basin requires conditional stages before final closeout'
    audit();elapsed=clock('report');lines=[]
    for row in s1['rows']:
        arms=row['arms'];d=arms['directed'];u=arms['uniform'];aa=arms.get('anneal')
        def cell(r):return f'{r["grade"]["correct"]};'+('yes'if r['grade']['success']else'no')
        lines.append(f'|{row["language"].upper()} / {row["k"]}|{d["search"]["curve"][0][1]}→{d["search"]["evaluation"]["conflicts"]}|{cell(d)}|{u["search"]["evaluation"]["conflicts"]}; {cell(u)}|{cell(aa)if aa else"—"}|')
    directed=sum(v['arms']['directed']['grade']['success']for v in s1['rows']);uniform=sum(v['arms']['uniform']['grade']['success']for v in s1['rows']);anneal=sum(v['arms'].get('anneal',{}).get('grade',{}).get('success',False)for v in s1['rows'])
    neighbours=s0['neighbourhood'];tiny=s0['tiny'];clocks=list(map(json.loads,(R/'CLOCK.jsonl').read_text().splitlines()));minfree=min(e['free_bytes']for e in clocks)/1024**3
    nxt='Test whether jointly changing two culprit-letter moves can remove the remaining exact prefix conflicts, starting with a tiny exhaustive oracle and a supplied-component control.'
    tracked=f'43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: damaged-move basin directed{directed}/6,uniform{uniform}/6,annealer{anneal}/4;Stage1 FAIL;plateau0/0;fresh0/0;43 FI/29 bilingual and83-card numbers unchanged'
    readable=any(r['arms'][a]['grade']['success']for r in s1['rows']for a in r['arms'])
    note=f'''# CONFLICTREPAIR — step1327, lane1

**The exact prefix checker passes, but conflict-directed single-letter repair fails the frozen basin rule. It does not earn a certified English plateau decode at 75% known.** Readable synthetic text appeared in the true-move EN/FI ceilings{'; basin successes are listed below'if readable else'; no basin output certified'}. No Eye input was read, hashed or fitted; owner-gate credit0.

Stage0 **PASS**. True43-card keys give0 conflicts and beam256 reads1027/1027 in both languages with independent physical replay. The seven-card/three-letter oracle checks **{tiny['move_tuples']:,} complete move tuples** against **{tiny['naming_trials']:,} brute naming trials**: zero-conflict and naming-feasible sets agree exactly (**{tiny['zero_conflict_tuples']} tuples**). All{tiny['culprit_checks']:,} false-key witness checks and{tiny['actual_dependency_checks']:,} replacement-dependency checks pass. Both saved EN keys reproduce1324's first contradiction after68 emissions: body3/clock4 versus body6/clock7, glyph7, origin29/27 and31/29 respectively; initial total conflicts8548/8366. The first implementation used the earliest repeated prior observation; the corrected convention uses the latest as1324 does. Both identify the same impossibility; the initial receipt is retained.

Zero conflicts is **far from unique as a full move key**. Exhaustively replacing any one variable row around two random43-card plants tests{neighbours[0]['tested']:,} distinct move sets per plant and finds **{neighbours[0]['zero_conflict_move_sets']:,} EN / {neighbours[1]['zero_conflict_move_sets']:,} FI** zero-conflict sets, including truth. All EN alternatives change the two absent letters10/16; FI has seven absent letters plus678 alternatives for used letter2. Thus EN is one-row unique on observed moves in this neighbourhood, while FI is not. This does not establish suffix readability or count distinct plaintexts. Per-letter counts and seeds1327010/11 are in STAGE0.

|Language / damaged rows|Directed conflicts, start→best|Directed correct; certified≥1007|Uniform conflicts; correct; certified|Unchanged1283 correct; certified|
|---|---:|---|---|---|
{chr(10).join(lines)}

Each arm receives300s, the same damaged moves and no planted names. Annealer names are fitted from supplied prefixes by maximum-agreement assignment. Repair enumerates one selected letter's complete legal L1249 row catalogue, minimizing incompatible emission pairs; ties maximize first-conflict depth, exact ties are rejected. Select a random eligible letter from the union applied before the two conflicting emissions, with two-sweep tabu; every30s restart from best and perturb one eligible row. Uniform control substitutes all26 variable letters; mandatory row0 remains fixed. On zero conflicts, run the unchanged1322 beam256 on the suffix. Incomplete beam counts are emitted-prefix matches; failed annealer counts include766 forced letters and are invalid full-text projections. Correct counts do not replace legal-key/exact-replay certification.

Success required a certified≥1007 result at k≥8 where both matched controls fail. Directed **{directed}/6**, uniform **{uniform}/6**, annealer **{anneal}/4**; no qualifying win. **Stages2/3 SKIPPED_RULE**: saved plateau repairs0/0, Finnish no-loss0/0, fresh cohort0/0, shuffled-text null0/0. No null readability claim or family exclusion follows. Full best-conflict curves are in CASE receipts.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1327|Exact names-free prefix pairs / legal-row repair / beam256|{tracked}|300s/arm;12600s task cap|

Start **2026-11-16T16:31:23Z**; report{elapsed:.1f}s charged awake, including setup/waits. First disk check45GiB free; minimum recorded{minfree:.2f}GiB; no launch below6GiB. At most2 single-thread native workers; all timed/reaped. Existing Python runtime works; no venv edits or installs. Task temp/cache/bulk remain generated/cr1327; historical inputs, AGENTS and owner gate preserved. Lane1326 pending rows folded into ledger/README/map. [Receipts and regeneration](../results/conflictrepair_1327_20261116/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/CONFLICTREPAIR_20261116.md').write_text(note)
    ledger,folded=fold_pending((ROOT/'notes/IDEAS.md').read_text())
    block=f'''\n\n<!-- BEGIN_CONFLICTREPAIR_1327 -->
### CONFLICTREPAIR — step1327

|Tier|Hypothesis / expected observation|Test|Result / numerical line|
|---|---|---|---|
|1|Exact supplied-prefix origin/glyph conflicts detect impossible move keys without names.|True43-card EN/FI; seven-card complete move/naming enumeration; saved1324 contradictions.|PASS:0 true conflicts;{tiny['move_tuples']} tuples/{tiny['zero_conflict_tuples']} feasible;{tiny['actual_dependency_checks']} dependency checks; both saved contradictions at68. [Report](CONFLICTREPAIR_20261116.md).|
|1|Zero conflicts nearly identifies moves at75% known.|Two random43-card keys, exhaustive one-row legal neighbourhood.|UNCLEAR for plaintext: {neighbours[0]['zero_conflict_move_sets']}/{neighbours[1]['zero_conflict_move_sets']} zero-conflict move sets out of{neighbours[0]['tested']} each; not key-unique.|
|1|Conflict-directed legal-row repair beats random-letter and unchanged1283 controls.|EN/FI,k3/8/14,300s; unchanged1283 at k8/14; beam256/certify.|NOTHING for frozen success rule: directed{directed}/6,uniform{uniform}/6,annealer{anneal}/4; no qualifying k≥8 win. Plateau/fresh/null stages skipped by rule; no Eye/gate credit.|

Tracked row:2026-11-16|1327|exact prefix conflict repair+beam256|{tracked}|300s/arm,12600s cap.

NEXT: {nxt}
<!-- END_CONFLICTREPAIR_1327 -->
'''
    if '<!-- BEGIN_CONFLICTREPAIR_1327 -->'not in ledger:ledger+=block
    daily=f'''<!-- BEGIN_DAILY_STEP1327 -->
## Daily summary — November 16, 2026, step1327

We built an exact check that finds contradictory card observations using only the supplied practice text.
It agreed with every possible naming in the small puzzle and reproduced both saved English contradictions.
Many different move keys passed the supplied text, so a zero-conflict result still needs a full decode certificate.
The directed repair recovered {directed} of six damaged starts and did not beat both comparison methods as required, so the saved-key and fresh tests stopped under the rule.
The real puzzle stayed untouched, and the next task is to test whether changing two implicated moves together can clear the remaining contradictions.
<!-- END_DAILY_STEP1327 -->

'''
    if '<!-- BEGIN_DAILY_STEP1327 -->'in ledger:ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1327 -->.*?<!-- END_DAILY_STEP1327 -->\n*','',ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(daily+ledger)
    readme=(ROOT/'README.md').read_text();first=readme.index('[Ledger]')
    readme='# Noita Eye Messages\n\n**No readable Eye text appeared.** [CONFLICTREPAIR](notes/CONFLICTREPAIR_20261116.md) passes the exact names-free prefix checks but fails its damaged-move basin rule. Directed repair certifies'+str(directed)+'/6 starts; saved English plateau repairs and fresh43-card validation were not admitted. The83-card number is unchanged.\n\n'+readme[first:]
    pos=readme.index('\n\n[HEAVYMOVE]');readme=readme[:pos]+f'\n|2026-11-16/1327|Exact prefix conflicts / legal-row repair / beam256,p43|75%:basin directed{directed}/6,uniform{uniform}/6,annealer{anneal}/4;no qualifying win;frontier unchanged|300s/arm|'+readme[pos:]
    if any('step1326' in x['path']for x in folded):readme=readme.replace('\nNEXT:', '\n[TCCOLLECT](notes/TCCOLLECT_20261116.md) records three terminal29-card plants passing98% plus equivalence (3079/3081 characters); the fourth plant and both nulls remain ungraded. This earns no83-card or owner-gate credit.\n\nNEXT:')
    readme=re.sub(r'NEXT:.*',lambda _:'NEXT: '+nxt,readme);(ROOT/'README.md').write_text(readme)
    data=read(ROOT/'data/research-map.json');data['updated']='2026-11-16'
    for node in data['nodes']:
        if node['id']not in {'deck-shuffles','tc-k0-unpowered-1234'}:continue
        if 'Step1327 CONFLICTREPAIR:'not in node['observed']:node['observed']+=f' Step1327 CONFLICTREPAIR: exact names-free prefix oracle passes17161 move tuples; neighbourhood0-conflict sets{neighbours[0]["zero_conflict_move_sets"]}/{neighbours[1]["zero_conflict_move_sets"]};43-card75% basin directed{directed}/6,uniform{uniform}/6,unchanged1283{anneal}/4;no qualifying win;plateau/fresh stages skipped.'
        if any('step1326'in x['path']for x in folded)and'Step1326 TCCOLLECT:'not in node['observed']:node['observed']+=' Step1326 TCCOLLECT: three terminalp29 plants certified3079/3081characters,residuals0/2/0 equivalent; fourth plant and both nulls ungraded; original job resume requested20h/two workers, no owner-gate/p83 credit.'
        node['limits']+=' Step1327 is reused synthetic basin development; pair-conflict zero is naming feasibility, not unique moves or suffix readability. No43-card bilingual advancement or Eye access.'
        node['next']=nxt
        for label,path in [('CONFLICTREPAIR1327 exact prefix repair','notes/CONFLICTREPAIR_20261116.md')]+([('TCCOLLECT1326 terminal certificates','notes/TCCOLLECT_20261116.md')]if any('step1326'in x['path']for x in folded)else[]):
            if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    dump('SUMMARY',dict(answer='Exact checker passes; conflict-directed single-row repair fails frozen basin rule.',directed_successes=directed,uniform_successes=uniform,annealer_successes=anneal,stage2='SKIPPED_RULE',stage3='SKIPPED_RULE',tracked_number=tracked,readable_synthetic=True,no_Eye_access=True,owner_gate_credit=0,next=nxt,charged_awake_seconds=elapsed))
    files=[p for p in sorted(G.rglob('*'))if p.is_file()and'cache'not in p.relative_to(G).parts]
    dump('BULK_MANIFEST',dict(files=[pin(p)for p in files],scripts=[pin(p)for p in sorted((ROOT/'scripts').glob('cr1327_*'))],dependencies='Existing Python3/numpy/scipy; clang++ -O3 -std=c++17; one numerical thread per native worker; no installation.',commands=['/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/cr1327_run.py stage0','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/cr1327_run.py prepare','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/cr1327_run.py stage1','/Users/vycdev/eyeloop/venv/bin/python3 -B scripts/cr1327_finish.py audit'],restoration='Exact inherited input/answer/LM/beam paths and hashes in STAGE0; native binaries rebuilt by stage0. Set a new START and empty owned storage for a new timed run. Seeds and frozen rules in PROTOCOL/STAGE1_INPUTS. Wall-time searches are not promised bit-identical. No bulk plaintext committed.'))
    checkpoint('closeout_files_complete')

if __name__=='__main__':
    if sys.argv[1]=='audit':audit()
    elif sys.argv[1]=='finish':finish()

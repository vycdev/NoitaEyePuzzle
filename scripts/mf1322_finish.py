"""Compact MOVESFIRST receipts, physical replay and lane-one ledger upkeep."""
from mf1322_run import *
import re

def physical_prefix(p,key,text,depth):
    # Independent literal PUSH locations, including the unlabelled origin deck.
    n=p['n'];a=p['a'];positions=[list(range(n))for _ in p['ciphertext']]
    names={};inverse_names={};visited=0;letter_count=0;lookup={r:j for j,r in enumerate(p['readers'])}
    pushes=[]
    for move in key['T']:
        push=[0]*n
        for r,v in enumerate(move):push[(v+1)%n]=r
        pushes.append(push)
    for t in range(max(map(len,p['ciphertext']))):
        for b,row in enumerate(p['ciphertext']):
            if t>=len(row):continue
            x=text[b][t]
            if visited>=depth:assert x==-1;continue
            assert x>=0;letter_count+=1
            card=positions[b].index(p['readers'][x]);y=row[t]
            assert names.get(card,y)==y and inverse_names.get(y,card)==card
            names[card]=y;inverse_names[y]=card
            assert key['q'][card]==y
            assert p['crib'][b][t]is None or p['crib'][b][t]==x
            positions[b]=[pushes[x][v]for v in positions[b]];visited+=1
    assert visited==depth and letter_count==depth
    return dict(verified_prefix=depth,forced_names=len(names))

def replay():
    clock('replay_before');f=read(R/'FREEZE.json');assert pin(ROOT/'scripts/mf1322_beam.cpp')==f['source']
    for pp in read(R/'RESTORE.json')['pins']:assert pin(ROOT/pp['path'])==pp
    assert pin(ROOT/'scripts/mf1322_run.py')==f['runner']
    for name in ('search','search.cpp','lm_en.bin','lm_fi.bin','lm_en.npz','lm_fi.npz'):
        assert pin(G/name)['sha256']==pin(OG/name)['sha256']
    agents=(ROOT/'AGENTS.md').read_bytes()
    assert agents==subprocess.check_output(['git','show',read(R/'START.json')['head']+':AGENTS.md'])
    assert (G/'outputs/basin_en_names.native').read_bytes()==(OG/'outputs/basin_en_names.native').read_bytes()
    rows=[]
    # Recheck every sealed numerical output, including reduced controls.
    for seal in sorted(R.glob('SEAL_*.json')):
        for pp in read(seal)['outputs']:
            path=ROOT/pp['path'];assert pin(path)==pp
            if path.name.endswith('.native') or '.control.out'in path.name:continue
            stem=path.with_suffix('');o=beam_parse(path)
            input_stem=stem if Path(str(stem)+'.in').exists() else G/'inputs'/stem.name
            z=iter(Path(str(input_stem)+'.in').read_text().split());n,a,m=[int(next(z))for _ in range(3)];rs=[int(next(z))for _ in range(a)];ct=[];cr=[]
            for b in range(m):
                nn=int(next(z));ct.append([int(next(z))for _ in range(nn)]);cr.append([None if (v:=int(next(z)))<0 else v for _ in range(nn)])
            p=dict(n=n,a=a,readers=rs,ciphertext=ct,crib=cr,ties=[[[b,t]]for b,row in enumerate(ct)for t in range(len(row))])
            assert legal(o['key'],n,a)
            rr=physical_prefix(p,o['key'],o['plaintext'],o['depth'])
            assert o['complete']==(o['depth']==sum(map(len,ct)))
            if o['complete']:assert certificate(p,o['key'],o['plaintext'])
            raw=list(map(int,Path(str(input_stem)+'.warm').read_text().split()));assert raw[:n]==list(range(n)),'Names were not supplied to beam'
            assert o['lm']==o['lm']and math.isfinite(o['objective'])
            rows.append(dict(tag=stem.name,complete=o['complete'],**rr))
    active=set();peak=0
    for e in [json.loads(s)for s in (R/'CHILDREN.jsonl').read_text().splitlines()]:
        if e['event']=='launch':assert e['pid']not in active;active.add(e['pid']);peak=max(peak,len(active))
        else:assert e['pid']in active and e['reaped']and e['returncode']==0;active.remove(e['pid'])
    assert not active and peak<=2
    # Annealer controls and the required fixed-work reproduction use another decoder.
    inherited=[]
    for tag in ('basin_en_names','en_k8','fi_k8','en_k15','fi_k15'):
        basin=tag.startswith('basin');p=read(G/'inputs'/(tag+'.json'));path=G/'outputs'/(tag+('.native'if basin else'.control.out'));o=parse(path)
        assert legal(o['key'],29)and not violations(o['plaintext'],p['ties'])
        count=sum(x==y for r,s in zip(encrypt(o['plaintext'],o['key'],29),p['ciphertext'])for x,y in zip(r,s))
        assert count==o['reader_hits'];inherited.append(dict(tag=tag,physical_hits=count,characters=1027,certificate=certificate(p,o['key'],o['plaintext'])))
    dump('REPLAY',dict(status='PASS',rows=rows,physical_prefix_characters=sum(r['verified_prefix']for r in rows),inherited=inherited,inherited_characters=1027*len(inherited),all_children_reaped=True,peak_workers=peak,names_never_supplied=True,all_seals_unchanged=True,AGENTS_unchanged=True,inherited_code_and_tables_unchanged=True))
    clock('replay_checkpoint')

def fold_pending(text):
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pp=pin(p);body=p.read_text();marker='<!-- FOLDED1322 '+pp['path']+' '+pp['sha256']+' -->'
        def rebase(m):
            target=m[2]
            if not target.startswith('../'):return m[0]
            dest=(p.parent/target.split('#',1)[0]).resolve()
            if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists()or not dest.is_relative_to(ROOT):return m[0]
            return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if '#'in target else'')+m[3]
        body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
        already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(pp['path'])+' '+pp['sha256']+r' -->',text))
        if not already:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
        pp['already_folded']=already;folded.append(pp);p.unlink()
    event('LEDGER_FOLD',dict(rows=folded));return text

def finish():
    clock('closeout_before');replay();s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');f=read(R/'FREEZE.json')
    passes=sum(r['pass_rule']for r in s1['rows']);controlpasses=sum(r['pass_rule']for r in s1['controls']);null=s1['null'][0];largest=s1['largest_k'];allowed=s1['next_movesfirst_step_allowed']
    answer=('Moves-first passes the basin pilot.'if s1['status']=='PASS'else'The move landscape is the wall: the name-free scorer passes, but moves-first fails the basin pilot.')
    readable=f'Readable synthetic text appeared in the known-key/true-move controls and reproduced English 392→1027 basin row; passes were {passes}/8 move-search calls and {controlpasses}/4 matched annealer controls.'
    nxt=('Test a prefix-guided grouped-move proposal on the same synthetic basin ladder, preserving the frozen name-free decoder.'if allowed else'Close the moves-first line and test an exact multi-card transition likelihood on tiny synthetic decks, measuring the joint information lost by marginal warm starts.')
    if s2['passes']>=2:nxt='Freeze a fresh balanced synthetic25% cohort and matched shuffled controls for the successful moves-first settings.'
    tracked='29 cards,L1249,names unknown,readers supplied:75% EN/FI pass;50% FI only(fresh2/4);25% and below fail;83-card result unchanged'
    if s2['passes']>=2:tracked=f'29 cards,L1249,names unknown,readers supplied:25% dev{s2["passes"]}/4 certified;no fresh or owner-gate credit;83-card unchanged'
    control={r['tag']:r for r in s1['controls']}
    curve=[]
    for r in s1['rows']:
        k=int(r['tag'].split('k')[-1]);c=control.get(r['tag'])
        curve.append('|'+r['language'].upper()+f' {k}|{r["moves"]}/27|{r["correct"]}|{r["depth"]}|'+('yes'if r['pass_rule']else'no')+'|'+(f'{c["correct"]};{c["moves"]}/27;'+('yes'if c['pass_rule']else'no')if c else'—')+'|')
    elapsed=clock('report_clock');frozen=f['temperature'];stage2=f'{s2["status"]}: {s2["passes"]}/{s2["calls"]} from-scratch passes.'
    note=f'''# MOVESFIRST — step 1322, lane 1

**{answer}** {readable} Synthetic development only; no Eye read/hash/fit, fresh cohort, or owner-gate credit.

Stage 0 **PASS**: inherited EN/FI known keys each recover 1027/1027 with exact nine-body replay. The unchanged 8,392,960-proposal English basin run reproduces 392→1027, with 29 names/25 exact moves and bitwise-identical native output. The five-card/three-letter oracle explicitly enumerates 87,480 naming/text pairs; best text, used-card names and score match at 0/1/all supplied letters (compatible pairs 12/6/6). With full text and true moves, forced names match all 29 used cards in both languages. At 25% supplied and **no names supplied**, true moves give **EN 1027/1027, FI 1027/1027**, both certified at width 128. Before the first unknown letter, 28 EN/29 FI names are forced; the last EN name follows by bijection. This is chiefly a physical ceiling, not new LM power.

The beam visits increasing clock then body, carrying nine reset decks and one shared injective naming. First use binds origin→glyph; any forward or inverse naming clash kills that path. Score is 64 per legal emission +20 per supplied-letter agreement +the unchanged inherited conditional 1–4gram LM. Supplied letters are hard constraints. On death, only the deepest legal prefix is returned; unvisited characters stay −1. Legal prefixes can differ from the planted text; correct counts measure actual matches. Uncertified control counts are invalid full-text projections. Only complete legal replay certifies. Names in input files are ignored identity placeholders.

Frozen on one 75% EN plant before 25% search: width 128, 300s/call, 30s reheats, temperature {frozen:g}→.025×, 35% random legal-row replacements/65% transposition conjugations; exact score ties rejected. Both 60s temperature pilots stop at a 112-character prefix; depth/score tie-breaking selects the lower temperature. Endpoints are identity, a 3-cycle or two disjoint swaps: 78,562 before reader filtering. All 26 variable moves remain searchable; no true move is fixed. Corrupt starts use uniform legal endpoints different from truth; controls use the same moves and 16 EN/18 FI correct names. Both methods receive 300s.

|Language,k damaged|Moves-first exact moves|Correct/1027|Emitted prefix|Certified|Control correct;moves;certified|
|---|---:|---:|---:|---|---|
{chr(10).join(curve)}

Largest certified k: EN {largest['en']}, FI {largest['fi']} (0 means none of 3/8/15/26). Basin rule: **{s1['status']}**; matched-control improvement={s1['beats_control']}. Shuffled-ciphertext k8 null: {null['depth']} emitted, {null['correct']} matching parent characters, certificate={null['certificate']}; no readable null text. {stage2} The conditional stage was {'skipped under the failed basin rule'if s2['calls']==0 else'run with frozen settings'}. {'One more moves-first step is permitted because k≥8 was recovered.'if allowed else'No further moves-first extension is permitted: k≥8 was not recovered.'} These bounded failures do not exclude the puzzle family.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-11/1322|Move-only SA +forced-name beam; L1249, p29|{tracked}|300s/call; beam128; 12600s total cap|

Start 2026-11-11T14:54:18Z; report {elapsed:.1f}s charged awake; initial 121.3 GiB free, launches ≥6 GiB. Peak 2 numerical children; every child timed/reaped. Bulk/temp/cache only generated/mf1322. Independent PUSH replay verifies all selected prefixes and complete witnesses; inherited inputs, AGENTS and the 98%+equivalence gate preserved. [Compact receipts and regeneration](../results/movesfirst_1322_20261111/BULK_MANIFEST.json).

NEXT: {nxt}
'''
    (ROOT/'notes/MOVESFIRST_20261111.md').write_text(note)
    ledger=fold_pending((ROOT/'notes/IDEAS.md').read_text());marker='<!-- BEGIN_MOVESFIRST_1322 -->'
    body=f'''{marker}
### MOVESFIRST — step1322

|Tier|Hypothesis / expected observation|Test|Result / scope|
|---|---|---|---|
|1|Fixed moves force unknown card names clock by clock, preserving exact text.|87,480 toy key/text pairs; full-text forced naming; width128 true-move25% ceiling.|UNCLEAR for move recovery; correctness PASS; EN/FI1027/1027 certified. [Report](MOVESFIRST_20261111.md).|
|1|Searching moves alone repairs larger damaged-move basins than the unchanged joint annealer.|k3/8/15/26 per language,300s each; four matched controls; one shuffled k8 packet.|{'UNCLEAR; development basin rule passes'if s1['status']=='PASS'else'NOTHING for the frozen move-search basin rule'}. Passes{passes}/8; largest k EN{largest['en']}/FI{largest['fi']}; null certified=False. Scorer ceiling passes, so search landscape is the tested wall.|
|1|Moves-first from random legal moves can advance the25% development rung.|Four calls only on basin success; conditional10%.|{stage2} No fresh-cohort, Eye or owner-gate credit.|

Numerical line: beam true-move ceiling EN/FI1027/1027; basin{passes}/8; largest k{largest}; null certificateFalse; from scratch{s2['passes']}/{s2['calls']}.

Tracked row:2026-11-11|1322|move-only SA+forced-name beam128|{tracked}|300s/call,12600s total.

NEXT: {nxt}
<!-- END_MOVESFIRST_1322 -->
'''
    if marker not in ledger:ledger+='\n\n'+body
    else:ledger=re.sub(re.escape(marker)+r'.*?<!-- END_MOVESFIRST_1322 -->\n?',lambda _:body,ledger,flags=re.S)
    summary=f'''<!-- BEGIN_DAILY_STEP1322 -->
## Daily summary — November 11, 2026, step1322

We built a practice-puzzle decoder that guesses card moves and lets the text force the names on the cards.
With the right moves and a quarter of the letters supplied, it reads all 1,027 letters in both English and Finnish.
Starting with damaged moves, the new search recovered {passes} of eight practice messages under the fixed budget.
The shuffled-message check produced no complete readable answer, and the from-scratch stage {'ran'if s2['calls']else'was skipped because the required basin result failed'}.
The real puzzle stayed untouched, and the tracked recovery result {'remains unchanged'if s2['passes']<2 else'advances only for reused development messages'}.
<!-- END_DAILY_STEP1322 -->

'''
    if '<!-- BEGIN_DAILY_STEP1322 -->'not in ledger:ledger=summary+ledger
    else:ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1322 -->.*?<!-- END_DAILY_STEP1322 -->\n*',lambda _:summary,ledger,flags=re.S)
    (ROOT/'notes/IDEAS.md').write_text(ledger)
    data=read(ROOT/'data/research-map.json')
    for node in data['nodes']:
        if node['id']not in {'deck-shuffles','tc-k0-unpowered-1234'}:continue
        if 'Step1322 MOVESFIRST:'not in node['observed']:
            node['observed']+=f' Step1322 MOVESFIRST: forced-name beam128 true-move25% ceiling1027/1027 EN/FI;87,480 toy pairs pass; k3/8/15/26 basin{passes}/8,largest k EN{largest["en"]}/FI{largest["fi"]}; shuffled null no certificate; from-scratch{s2["passes"]}/{s2["calls"]}.'
            node['limits']+=' Step1322 uses reused synthetic development and oracle damaged-move starts; exact prefix death is not an exclusion. No Eye, fresh-cohort or owner-gate credit.'
        node['next']=nxt
        if not any(e['path']=='notes/MOVESFIRST_20261111.md'for e in node['evidence']):node['evidence'].append(dict(label='MOVESFIRST1322 forced-name beam and move basin',path='notes/MOVESFIRST_20261111.md'))
    (ROOT/'data/research-map.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    dump('SUMMARY',dict(answer=answer,readable=readable,basin_passes=passes,control_passes=controlpasses,largest_k=largest,stage1_status=s1['status'],from_scratch=s2,tracked_number=tracked,next=nxt,owner_gate_credit=0,charged_awake_seconds=elapsed))
    dump('BULK_MANIFEST',dict(utc=utc(),regeneration=['nice -n 10 '+PY+' -B scripts/mf1322_run.py '+s for s in ('setup','beam_checks','calibration','stage0_checkpoint','stage1','stage2')]+['nice -n 10 '+PY+' -B scripts/mf1322_finish.py finish'],dependencies=dict(python=sys.version,native='clang++ -O3 -std=c++17; inherited1309 binary; one thread per call; no packages installed'),seeds=dict(toy=1322000,outer_walk=1322001,calibration_corruption=132275,null=1322999,annealer=1309001,basin_corruption='1322000+100*(language==FI)+k'),files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()],scripts=[pin(ROOT/'scripts'/n)for n in ('mf1322_run.py','mf1322_beam.cpp','mf1322_finish.py')]))
    clock('closeout_checkpoint');print(json.dumps(read(R/'SUMMARY.json')),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='finish':finish()
    elif sys.argv[1]=='fold':
        p=ROOT/'notes/IDEAS.md';p.write_text(fold_pending(p.read_text()))

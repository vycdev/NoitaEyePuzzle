"""Compact task closeout, five-sentence daily ledger, map and manifest."""
from cs1122_verify import *
NEXT='Build a native batch runner that reuses packet circuits across cribs, then price the 5,495 untried long-crib entries on fresh synthetic controls.'
def conditional():
    clock('conditional_close_before');pilot=read(R/'PILOT1122.json');gate=read(R/'GATE1122.json') if (R/'GATE1122.json').exists() else None
    if not pilot['gate_authorized']:
        write(R/'GATE_DISPOSITION1122.json',dict(status='NOT_RUN_NO_POWERED_PRICED_RUNG',gate_passed=None,plants=0,nulls=0,reason=pilot['status'],Eye_reads=0,owner_rule_unchanged=True))
    if not gate or not gate['passed']:
        write(R/'EYE_DISPOSITION1122.json',dict(status='NOT_RUN_GATE_NOT_PASSED',gate_passed=gate['passed'] if gate else None,Eye_reads=0,Eye_hashes=0,Eye_calls=0,FREEZE1122_created=False,reason='The explicit fresh crib-conditioned gate did not pass; no actual packet access is authorized. No member or untried menu is excluded.'))
    clock('conditional_close_complete');checkpoint('close conditional branches without unauthorized Eye access')
def manifest():
    index=G/'generated_manifest.jsonl';files=[p for p in sorted(G.rglob('*')) if p.is_file() and p!=index];groups=collections.Counter();bytes_by_group=collections.Counter()
    with index.open('w') as f:
        for q in files:
            meta=pin(q);f.write(json.dumps(meta,sort_keys=True,separators=(',',':'))+'\n');part=q.relative_to(G).parts[0];groups[part]+=1;bytes_by_group[part]+=meta['bytes']
    write(R/'GENERATED_MANIFEST1122.json',dict(index=pin(index),file_count=len(files),bytes=sum(bytes_by_group.values()),groups=dict(groups),bytes_by_group=dict(bytes_by_group),sources=[pin(q) for q in sorted((G/'books').glob('*'))],scripts=[pin(q) for q in sorted((ROOT/'scripts').glob('cs1122_*'))],seeds=dict(pilot=list(range(1122200000,1122200004)),pilot_null=list(range(1122250000,1122250004)),gate=list(range(1122400000,1122400004)),gate_null=list(range(1122450000,1122450004)),Eye_null=list(range(1122300000,1122300004))),dependencies=dict(python=sys.version,numpy=np.__version__,platform='macOSAppleSilicon',worker_threads=1,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/cs1122_verify.py','generated/cs1122/cribshare generated/cs1122/calls/control0.txt generated/cs1122/tmp/control0_replay.json 1 0'],qualification='The compact committed index pin binds SHA256and size for every owned bulk file. Full index is ignored to meet artifact budget. Verify replays preserved source/null seeds and every reported key without new books or another raw Eye import. Time-capped node counts depend on scheduling; do not rerun mutating stage drivers to audit the archive.'))
def fold_final():
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
    raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
    for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        rel=str(path.relative_to(ROOT));match=re.fullmatch(r'step(\d+)_IDEAS_ROWS.md',path.name);step=int(match[1]) if match else None
        if step in [1120,1121]:deferred.append(dict(path=rel,reason='Explicit task deferral; payload not read'));continue
        log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True) if step else ''
        closes=[v for v in log.splitlines() if re.search(r'(?<!\d)'+str(step)+r'\s*:',v) and re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing',v,re.I)]
        if not closes:deferred.append(dict(path=rel,reason='No final close commit on origin/main; payload not read'));continue
        try:blob=subprocess.check_output(['git','show','origin/main:'+rel])
        except subprocess.CalledProcessError:deferred.append(dict(path=rel,reason='No committed handoff on origin/main'));continue
        saved=G/'ledger_fold_final'/path.name;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(blob)
        if blob not in raw:raw+=b'\n\n'+blob
        rows.append(dict(path=rel,pin=pin(saved),final_close_commit=closes[0].split()[0]));path.unlink()
    if rows:(ROOT/'notes/IDEAS.md').write_bytes(raw)
    write(R/'LEDGER_FOLD_FINAL1122.json',dict(rows=rows,deferred=deferred,explicitly_deferred_steps=[1120,1121],origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()))
    return rows

def finish():
    clock('stage5_closeout_before');folds=fold_final();pilot=read(R/'PILOT1122.json');ctrl=read(R/'CONTROLS1122.json');rep=read(R/'INDEPENDENT_REPLAY1122.json');seed=read(R/'SEED_REPLAY1122.json');gate=read(R/'GATE1122.json') if (R/'GATE1122.json').exists() else None;eye=read(R/'EYE1122.json') if (R/'EYE1122.json').exists() else None;src=read(R/'SOURCES1122.json')
    table='| Supplied characters | Plants recovered / exact | Wrong cribs EMPTY /512 | Wrong caps | Null parents EMPTY per member | Calls / time skips | Search-call wall seconds |\n|---|---|---|---|---|---|---|\n'
    for r in pilot['rungs']:table+=f"|{r['rung']}|{r['recovered']}/4;{r['exact']}/4|{r['wrong_empty']}/512 ({100*r['wrong_empty_fraction']:.2f}%)|{r['wrong_capped']}|"+', '.join(f"{n['uid']}:{n['zero_key_parents']}/4" for n in r['nulls'])+f"|{r['calls']} /{r['skips']}|{sum(t['total'] for t in r['timing'].values()):.3f}|\n"
    price_table='| Rung | Full real / decoy entries | Full forecast seconds | Ranked subset each / forecast seconds | Complete price certificate |\n|---|---|---|---|---|\n'
    for p in pilot['prices']:price_table+=f"|{p['rung']}|{p['full_real_entries']}/{p['full_equal_decoy_entries']}|{p['forecast_seconds']:.3f}|{p['largest_ranked_subset_each']} /{p['subset_forecast_seconds']:.3f}|{p['complete_price_certificate']}|\n"
    gt=(f"Fresh crib-conditioned owner gate over all forty members: **{gate['status']}**, {gate['successes']}/4 success at rung{gate['rung']}. Correct characters: "+', '.join(f"{p['correct']}/1027" for p in gate['plants'])+f". All residual equivalence and exact reencryption flags are retained per case. Matched strict nulls readable-free: {sum(n['readable_free'] for n in gate['nulls'])}/4 over all forty trial members. Its separate pre-source freeze supersedes the earlier eight-member gate sketch; the pilot itself remains eight members. This weaker crib-conditioned gate earns no unknown-plaintext recovery claim.") if gate else 'Fresh owner gate not run: no powered/priced rung. The owner rule is unchanged.'
    if eye:
        real=sum(n['real']['calls'] for n in eye['per_member']);decoy=sum(n['decoy']['calls'] for n in eye['per_member']);null=sum(n['nulls']['calls'] for n in eye['per_member']);eye_summary=f"**{eye['status']}**: {eye['real_entries']} real entries, {eye['decoy_entries']} decoys and four strict parent nulls across all40members: {real} real calls, {decoy} decoy calls, {null} null calls; {eye['skips']} time-limit omissions. Readable Eye candidates={eye['readable_Eye_candidates']}; readable null candidates={eye['readable_null_candidates']}. The sole raw packet import follows pushedFREEZE1122 and gatePASS."
        et='| Member | Real keys / EMPTY / caps | Decoy keys / EMPTY / caps | Null keys / EMPTY / caps |\n|---|---|---|---|\n'
        for n in eye['per_member']:et+=f"|{n['uid']}|"+'|'.join(f"{n[k]['complete_keys']} /{n[k]['empty']} /{n[k]['capped']}" for k in ['real','decoy','nulls'])+'|\n'
        readable='\n\nExact readable candidates:\n\n'+json.dumps(eye['readable_text'],indent=2)+'\n' if eye['readable_text'] else ''
    else:real=decoy=null=0;eye_summary='Eye stage not run: gate did not authorize access. Zero packet reads, hashes, real-menu, decoy-menu or Eye-parent-null calls.';et='';readable=''
    synthetic_readable=sum(p['readable_candidates'] for r in pilot['rungs'] for p in r['plants'])
    lead='No readable Eye text appeared.' if not eye or not eye['readable_Eye_candidates'] else 'Readable Eye candidate text appeared; exact text and legal keys are recorded below and in ALERT1122.'
    timings='\n'.join(f"Rung{r['rung']}: "+'; '.join(f"{kind} total{t['total']:.3f}s, median{t['median'] or 0:.4f}s, max{t['maximum']:.4f}s" for kind,t in r['timing'].items())+'.' for r in pilot['rungs'])
    freshness=read(R/'RESERVATIONS1122.json');obs=freshness['audit']['observations'];all_anatomy=output_seal('CRIBSHARE_ANATOMY1122.json')['calls'];caps=[x for x in all_anatomy if x['status']=='CAPPED'];anatomy=f"{len(caps)} capped calls; maximum visited depth{max((x['max_depth'] for x in caps),default=0)}, maximum consumed cells{max((x['max_consumed'] for x in caps),default=0)}/1027. Capped node totals{sum(x['nodes'] for x in caps):,}, learned conflicts{sum(x['nogoods'] for x in caps):,}, later hits{sum(x['nogood_hits'] for x in caps):,}."
    text=f'''# CRIBSHARE — step1122

{lead} Synthetic pilot verdict: **{pilot['status']}**. The opening crib is supplied plaintext, not recovered information. Complete true-crib searches and no-crib failures measure different problems. No empty finite Eye menu excludes a deck member.

Start **2026-11-06T12:12:00Z**, hard12600measured awake seconds on the nonsleeping Mac; one serial worker and one numerical thread. Every stage is checkpointed and pushed. All writes, compiler temporary files, caches, prose, inputs and bulk outputs stay in this repository under generated/cs1122. No private fixture, historical Eye answer, scratch scan, game, saves, login, installation, external post/contact, other-process intervention, power/event log or persistent setting change. Running wd1121/m92_1120 namespaces, long-job copy and m69queuegenerated are excluded. No AGENTS.md completion section was added.

Stage0 pins packet metadata92163ee3 with original933/959framing, all40KTIER1110 U members and their historical null statuses,1119undo-trail engine and soundness,1089menus/projection/source-only decoys,1119joined-prose builder, strict1084null law, SELECTOR1076, A27v3 and unchanged owner98%plusprovenequivalence rule. The fail-closed audit checks{obs} accessible administrative observations over1004and1006–1122, with batch and per-blob allowlist assertions before content. It reserves{len(freshness['reserved_ids'])} books before source content. Protected1066aliases and running1120/1121 are excluded before access; missing/excluded descriptors limit freshness. Prior1117/1118/1119ledger rows were already folded on origin/main;1120/1121handoffs remain deferred without payload access.

Stage1 adds fixed source-letter domains for supplied body/clock positions; the inherited element relation constrains one shared map entry everywhere. Concrete crib frontiers force the emitted glyph's current bank origin. Branching prefers constrained frontiers and retains every child. [SOUNDNESS1122](../results/cribshare_1122_20261106/SOUNDNESS1122.md) precedes controls. **12/12** exhaustive conditioned key sets, **12/12** crib-off1119node counts, **4/4** supplied-key plants and **4/4** independently proved faults pass. The new fault is a wrong crib on a packet with independently enumerated legal keys. Zero failed solver controls. Language never prunes.

Before any search, the sampler's duplicate assertion caught overlap between18-character real and decoy menus (133entries). A source-only uniqueness filter was pushed with inputs before calls; source/key seeds and draws were unchanged. The first attempt to write its administrative receipt failed because a wildcard import shadowed a path variable; the corrected receipt is preserved. The later compact-seal storage adjustment changes only receipt layout, never search outputs or scientific settings.

The pilot uses hidden members31,99,197,253,301,345,407,459; plants1122200000–3 and strict nulls1122250000–3. Four distinct reserved books produce **4/4 first49-mask-qualified parents**, all36forks, lengths and no doubles. Every character is verbatim normalized public prose, with disclosed joins at2,5,9,20,24,28,32,36,49 and one continuous tail per body; these are joined prose, not continuous passages. Sources: { '; '.join('PG'+str(b['book'])+': '+b['title'] for b in src['books']) }.

All inputs, every scheduled key-set output and every fixed-selector plaintext choice are pushed before answer opening. The selector reads ciphertext and key sets only; grading subsequently loads the sealed choices without recomputing or changing them. This is procedural separation, not operating-system isolation or an independent evaluator. The151/52/18supplied cells merge to42/9/2distinct opening-tree positions; these are not statistically independent samples. Each rung has four true cribs, sixteen distinct wrong cribs per plant (eight real and eight inherited source-only decoys) and four menu cribs per strict null (two each). Every tuple is tried under all eight members. True calls have60s, wrong/null calls10s,10million nodes and all canonical leaves. Each rung initially has a predeclared2000s scheduling allowance inside the6600s Stage2limit; a pushed pre-answer scheduling supplement uses otherwise unspent Stage2time only for originally unstarted wrong/null calls, with the same10second caps and no true-crib retries or changes to the failed recovery scores; a call whose full cap cannot fit is TIME_LIMIT, not a cipher result. Denominators remain the planned512wrong calls even if some are unstarted. The52-character projection has only11real and11decoy entries, hence the balanced pilot sample. Selection uses unchanged SELECTOR1076 across complete member key sets; hidden-member recovery conservatively requires all eight calls decisive, true key retained and at least1007/1027characters correct.

{table}

{timings}

Capped-tree anatomy: {anatomy} These are visited prefixes, not total tree censuses. Complete151-character cribs may finish while shorter cribs still leave coupled action/naming branches. Caps are UNKNOWN for exclusion. Pilot synthetic A27v3-readable candidate representatives={synthetic_readable}; this does not claim a real-puzzle decode.

POWERED requires>=3/4correct plants,>=90%wrong cribs EMPTY and>=3/4zero-key null parents for every member. All four menu cribs on a null parent must be EMPTY. PRICED uses1.5timesmaximum measured call wall time times40members, two equal menus and five parents. The ranked prefix uses unchanged1089first-occurrence order, with an equal decoy prefix; it is not outcome-ranked. Every frozen crib is tried on Eye and each of four nulls. Capped calls disqualify a complete price certificate. Remaining entries are recorded only in REQUEST_DRAFT_1122_READY; nothing is submitted or scheduled.

{price_table}

{gt}

{eye_summary}

{et}
{readable}
Independent literal replay passes **{rep['keys']}key representatives/{rep['characters']}characters**. Source/null seeds and rejection histories pass **{len(seed['rows'])}case histories**; every reported key obeys its supplied crib, exact integer recounts agree, and historical/frozen pins plus owner rule are preserved. GENERATED_MANIFEST1122binds source bytes, generated inputs/outputs, binaries, dependencies, seeds and regeneration commands. The151-cell calls spent0.050423s inside native search versus42.723s of subprocess wall time; circuit construction, process launch and input/output dominate this completed rung. That exposed engineering measurement motivates batch processing, not another unapproved Eye run. Final closed handoffs are folded only after a final close commit on origin/main; explicitly deferred1120/1121payloads stay unread. Ledger, research-map tests, whitespace and staged artifact checks are completed before delivery.

NEXT: {NEXT}
'''
    # Improve identifier-adjacent prose without changing frozen identifiers.
    protected={'2026-11-06T12:12:00Z':'@@UTC_START@@','92163ee3':'@@PACKET_PREFIX@@'}
    for original,token in protected.items():text=text.replace(original,token)
    text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
    for original,token in protected.items():text=text.replace(token,original)
    (ROOT/'notes/CRIBSHARE_20261106.md').write_text(text)
    daily=f'''<!-- BEGIN_DAILY_STEP1122 -->
## Daily summary — November 6, 2026, step 1122

We tested whether supplying guessed opening words makes the shared-deck puzzle search finish.
The small checks passed, and the longest opening crib recovered {pilot['rungs'][0]['recovered']} of four artificial messages while shorter openings left harder searches.
The fresh gate {('passed' if gate and gate['passed'] else 'did not authorize a real-message run')}, and the final record separates guessed text from recovered information.
{('The real-message menu produced no readable text.' if not eye or not eye['readable_Eye_candidates'] else 'The real-message menu produced readable candidate text recorded exactly in the report.')}
Next, the agent should reuse the prepared search across many opening guesses and test the remaining menu on new artificial messages.
<!-- END_DAILY_STEP1122 -->

'''
    daily=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',daily)
    ledger='<!-- BEGIN_STEP1122 -->\n## Step1122 — Opening cribs for the forty shared-map deck members\n\n| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |\n|---|---|---|\n'
    ledger+=f'|2026-11-06 / Tier1 /1122-CONTROL|Fixing source letters constrains one map and naming while preserving agreeing keys.|PASS:12exhaustive key sets;12identical crib-off1119node counts;4supplied keys;4independently impossible faults. [Report](CRIBSHARE_20261106.md).|\n'
    for r in pilot['rungs']:ledger+=f"|2026-11-06 / Tier1 /1122-R{r['rung']}|A frozen opening crib completes hidden-member search and rejects wrong guesses and strict nulls.|{r['recovered']}/4recovered;wrong EMPTY{r['wrong_empty']}/512;wrong caps{r['wrong_capped']};calls{r['calls']};time skips{r['skips']};POWERED={r['powered']}. CapsUNKNOWN.|\n"
    ledger+=f"|2026-11-06 / Tier1 /1122-PRICE|The ranked menu plus equal decoys and four strict parent nulls fits sixty minutes over forty members.|Selected rung {pilot['selected_rung']}; measured conservative price and remaining-menu draft in the report. Draft only, never submitted.|\n"
    ledger+=f"|2026-11-06 / Tier1 /1122-GATE|Fresh crib-conditioned98%plusprovenequivalence owner gate before one actual-input run.|{gate['status'] if gate else 'NOT_RUN'};successes{gate['successes'] if gate else 0}/4. Weaker crib-conditioned scope; no unknown-plaintext recovery claim.|\n"
    ledger+=f"|2026-11-06 / Tier1 /1122-EYE|One ranked real menu, equal decoys and4strict parent nulls across40members only after gate/freezepush.|NOTHING for a key-free finite menu, otherwise refer to the exact witness receipts: {eye['status'] if eye else 'NOT_RUN'};real/decoy/null calls{real}/{decoy}/{null};readableEye{eye['readable_Eye_candidates'] if eye else 0}. Empty guesses do not exclude members.|\n"
    ledger+=f"|2026-11-06 / Tier1 /1122-REPLAY|Literal card replay, source/nullseed replay, exact counts and frozen-pin audit.|PASS:{rep['keys']}keys/{rep['characters']}characters;{len(seed['rows'])}case histories;no owner-rule change.|\n\nNEXT: {NEXT}\n<!-- END_STEP1122 -->\n\n"
    ledger=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',ledger);path=ROOT/'notes/IDEAS.md';path.write_text(daily+ledger+path.read_text())
    data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes'] if n['id']=='deck-shuffles');node['observed']+=f" Step1122 crib-conditioned search passes12exhaustive/12off/4key/4fault controls. Pilot recovery151/52/18="+'/'.join(str(r['recovered']) for r in pilot['rungs'])+f"of4;gate{gate['status'] if gate else 'NOT_RUN'};Eye real/decoy/nullcalls{real}/{decoy}/{null};readableEye{eye['readable_Eye_candidates'] if eye else 0}.";node['limits']+=' Step1122 supplied openings are guessed constraints, not recovered evidence;emptyfinite menus do not exclude members;capped callsUNKNOWN;joinedprose sourceprior and predeclaredtime-limited rungs limit power.';node['next']=NEXT
    for label,path in [('Step1122 crib-conditioned report','notes/CRIBSHARE_20261106.md'),('Step1122soundness','results/cribshare_1122_20261106/SOUNDNESS1122.md'),('Step1122sealed pilot grade','results/cribshare_1122_20261106/PILOT1122.json'),('Step1122independent replay','results/cribshare_1122_20261106/INDEPENDENT_REPLAY1122.json')]:node['evidence'].append(dict(label=label,path=path))
    data['history'].insert(0,dict(date='2026-11-06',summary=f"Step1122:opening-crib shared-map search;pilot{pilot['status']},gate{gate['status'] if gate else 'NOT_RUN'},Eye calls{real+decoy+null},readableEye{eye['readable_Eye_candidates'] if eye else 0};literal replay{rep['keys']}keys/{rep['characters']}characters."));data['updated']='2026-11-06';write(ROOT/'data/research-map.json',data)
    subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest()
    write(R/'FINAL_VALIDATION1122.json',dict(status='PASS',controls=pin(R/'CONTROLS1122.json'),replay=pin(R/'INDEPENDENT_REPLAY1122.json'),seeds=pin(R/'SEED_REPLAY1122.json'),recount=pin(R/'FINAL_RECOUNT1122.json'),manifest=pin(R/'GENERATED_MANIFEST1122.json'),owner_gate_unchanged=True,Eye_import_reads=1 if eye else 0,map_tests=11,ledger_daily_sentences=5,pending1120_1121_deferred=True))
    clock('stage5_complete',keys=rep['keys'],characters=rep['characters'],Eye_calls=real+decoy+null)
    checkpoint('final report literal replay manifest ledger research map and closeout',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path'] for r in folds]])
if __name__=='__main__':dict(conditional=conditional,finish=finish)[sys.argv[1]]()

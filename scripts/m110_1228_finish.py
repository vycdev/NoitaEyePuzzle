"""Compact handoff and preservation audit; never parses an Eye packet."""
from m110_1228_models import *
def link(n):return f'[{n}](../results/marathon110_1228_20261109/{n}.json)'
def first_death(r):
    x=r['packets'][0]['first_death']
    if x is None:return 'none'
    return x['constraint']+' '+str(x.get('cell',x.get('cells',x.get('unmatched'))))
def prose_spacing(text):
    # Keep artifact links and code paths byte-for-byte while spacing compact
    # experiment notation in the surrounding English prose.
    parts=re.split(r'(\[[^\]]+\]\([^)]*\)|`[^`]+`|(?:scripts|generated|results|data)/[^\s]+)',text)
    for i in range(0,len(parts),2):
        s=parts[i];s=re.sub(r'(?<=[a-z])(?=\d)',' ',s);s=re.sub(r'(?<=\d)(?=[a-z])',' ',s)
        s=re.sub(r'(?<=\d)(?=(?:EN|FI|Eye|UNKNOWN|UNSAT|SAT|PASS)\b)',' ',s)
        s=s.replace('PGFinnish','Project Gutenberg Finnish').replace('EyeRcalls','Eye R calls').replace('EyeRor','Eye R or').replace('EyeR','Eye R')
        s=re.sub(r'(?<=[a-z])([.:,])(?=\d)',r'\1 ',s)
        for a,b in {'FIcases':'Finnish cases','FIcohort':'Finnish cohort','FIpool':'Finnish pool','FIadmission':'Finnish admission','FIreplication':'Finnish replication','FIsource':'Finnish source','fresh-Finnish':'fresh Finnish','unaryF':'unary F','CP-SATencoding':'CP-SAT encoding','SAToutputs':'SAT outputs','UNSATfaults':'UNSAT faults','Eyescreen':'Eye screen','directclang++invocation':'direct clang++ invocation','A27 v 3':'A27 v3','83!naming':'83! naming','959NULLS_SOUND':'959 NULLS_SOUND','18S3':'18 S3'}.items():s=s.replace(a,b)
        parts[i]=s
    return ''.join(parts)
def report():
    setup();clock('closeout_report');disk('closeout_report')
    adm=read(R/'ADMISSION1228.json');roots=read(R/'EYE_CONTRAST1228.json');lit=read(R/'LITERAL_RESULTS1228.json');stage4=read(R/'PILOTS_GATES_EYE1228.json');tail=read(R/'TAIL1228.json')
    tailrows=[read(ROOT/p['path']) for p in tail['results']];ds=designs();rr={x['name']:x for x in roots['rows']};aa={x['name']:x for x in adm['rows']};fi=read(R/'FI_RECHECK1228.json')
    new=7;readable=lit['readable_Eye'];head='Readable Eye candidate appeared.' if readable else 'No readable Eye text appeared.'
    lines=[head+' MARATHON110, step1228, lane3, began at '+START.isoformat()+'. All elapsed UTC is charged to the12600second awake cap; the owner states this Mac does not sleep. The fixed closeout boundary is '+TAIL_END.isoformat()+'.',
        '',f'Eight new personas proposed12non-copy designs:7conservatively new specified recipes/combinations and5extensions. The original freeze counted8new; the Gray naming is prospectively described more conservatively as an extension, without regrading data. This is no novelty claim for generic clocks, checksums, geometric sorting or finite memory.',
        '', 'The personas were '+', '.join(PERSONAS)+'. All12are driven by headers, public body lengths/order, physical row coordinates or endings. None releases a copied cell, adds a per-window entrance chart, carries the protected continuing-transport hosts, or assumes the contradicted common map for clauses10/11.',
        '', 'The prospective protocols, source/model pins and paid-key audit are '+link('MARATHON1228')+', '+link('ROOT_FREEZE1228')+', '+link('PINS1228')+' and '+link('COUNTING1228')+'. Eight unknown-key models pay4mechanical bits plus413.899301naming bits.16*83! bounds their all-text alias classes. Each unrestricted causal emission has exactly27images; S3ties/terminal checksums only reduce continuation reach. All8pass the conservative `new1834`/`new2020` expectation conditions. The768paired first-death diagnostics are synthetic; no numeric glyph was conditioned. Fixed literal keys pay0bits and are exempt from a fitted recovery gate.',
        '', 'The committed physical geometry is data/derived/messages.json, with rows and trigram coordinates/index reading order. Stage2verified every digit coordinate and all9body arrays against the pinned packet after dropping c0. Body lengths are98/102/117/101/136/123/118/119/113. The row personas were retained. '+link('PHYSICAL_LAYOUT1228')+' records the layout/hash; no reading-order parameter was fitted.',
        '', 'Admission retains the pinned1216thirteen numeric targets, inverted-CDF2.5/97.5bands,>=10joint-plus-mask draws/language, unaryF and a joint physical witness. All4800original admission packets use the original segmented tree/mask/34cell source law and are independently re-encoded. The2400original FIcases reused1223panel books and earn no independent fresh-FIsource credit. A separately frozen Stage5replacement FIcohort is reported below, without regrading old outputs or extending the Stage2 budget of35 minutes. Full S3actual-coordinate plaintext equalities are an additional hypothesis for the physical witness and exact root; the original copy statistic is not silently replaced. These source ties are not proven Eye plaintext facts.',
        '', '|Design / persona|Novelty / route|EN/FI joint passes|Missing admission features EN; FI|Eye root /8parents|First key0 death|',
        '|---|---|---:|---|---|---|']
    for d in ds:
        a=aa[d['name']];r=rr[d['name']];credit='NEW' if d['new'] and d['name']!='LITERAL_HEADER_GRAY' else 'EXTENSION'
        misses='; '.join(','.join('`'+x+'`' for x in a['languages'][l]['target_misses']) or 'none' for l in ('EN','FI'))
        lines.append(f"|{d['name']} / {d['persona']}|{credit} / {d['route']}|{a['languages']['EN']['joint_pass']}/{a['languages']['FI']['joint_pass']}|{misses}|{r['Eye']} / {r['parents']}|{first_death(r)}|")
    deaths=collections.Counter(x['packets'][0]['first_death']['constraint'] for x in roots['rows'] if x['Eye']=='REJECTS')
    lines += ['',f"Admission: {len(adm['admitted'])}/12. Exact necessary Eye roots: {dict(collections.Counter(x['Eye'] for x in roots['rows']))}; matched parent roots: {dict(sum((collections.Counter(x['parents']) for x in roots['rows']),collections.Counter()))}. EYE_CONTRAST1228={roots['EYE_CONTRAST1228']}. All2400positive full-size root controls survive and retain the true inverse naming. Most common first-death category: {dict(deaths)}.",
        '',f"The separate corrected Finnish check completed{fi['plants']}new plants in{fi['seconds']:.3f}seconds, with no Eye access. Joint passes by design: "+str({x['name']:x['joint_pass'] for x in fi['rows']})+'. '+link('FI_RECHECK1228')+' preserves its bands, missing features and source hashes. The old source mistake does not change the corpus-independent S3root contradictions or supplied-key correctness controls.',
        '', 'Root propagation intersects exactly reachable occupied-site domains, common source-rank domains for every S3class, and Hall naming matching. It never lifts a full glyph map beyond an observed window. Each Eye rejection covers every declared orientation and every shared83!naming under this source hypothesis; a surviving necessary root would not prove SAT. '+link('EYE_CONTRAST1228')+' and '+link('DEATH_CERTIFICATES1228')+' preserve every first cell/tie certificate. No new independent cipher SIGNAL follows, especially when parents reject too.',
        '', 'The8parents are exactly the pinned1222/1224cohort, not8new independent draws. Their inherited959NULLS_SOUND certificates, lengths, histograms, labels, no doubles, forks and all18S3isomorphs verify. They do not all preserve the49mask; that is a diagnostic rather than an extra parent precondition. A precheck initially asserted it and stopped before any admission/root call; the pushed engineering amendment corrects that extra premise. The original freeze and stop are preserved. The Python positive-control panel was later interrupted through its owned tool session and reaped; a prospective native-propagation amendment resumed only unfinished panels under the same35minute clock.20native/Python comparisons agree in exact inverse-name domains. Remaining failed-percentile panels short-circuit physical construction, preserving the same admission conjunction. HEADER_SYNDROME has an inert latch: reset36and subsequent field weights9make its checksum identically0; no nontrivial header-syndrome coverage is claimed.',
        '', f"All12unaryF probes have status {dict(collections.Counter(x['unary']['status'] for x in adm['rows']))}. Joint physical construction statuses: {dict(collections.Counter(x['physical']['status'] for x in adm['rows']))}; the60second caps are UNKNOWN construction outcomes, not family exclusions.",
        '', 'Four fixed natural-key literal recipes were frozen in '+link('LITERAL1228')+': header Gray sort,49mask fold, finite differences of body lengths, and length residues at2/3/5/7. Each ran once on Eye and8parents. Each complete1027rank quotient reading was scored by the unchanged A27v3 rules; invalid stencil/context sites are recorded and never repaired. Independent feature sums and full physical replay were checked.',
        '', '|Literal trial|Eye A27 score|Parent upper rank|Eye invalid sites|A27 accepted|',
        '|---|---:|---:|---:|---|']
    for x in lit['rows']:
        e=x['packets'][0];lines.append(f"|{x['name']}|{e['score']:.6f}|{x['Eye_parent_upper_rank']:.6f}|{e['illegal_sites']}|{e['accepted_v3']}|")
    lines += ['',f"Literal totals:36outputs; A27accepted={lit['accepted']}; exact physical decodes={lit['valid']}; {lit['seconds']:.3f}seconds. Eight supplied fixed-key controls recover1027/1027and re-encrypt. Scores/ranks are descriptive; no new threshold or p-value was selected. "+link('LITERAL_RESULTS1228')+'.']
    for c in lit['candidates']:
        lines += ['', 'A27 candidate '+c['design']+' / '+c['packet']+'; exact reencryption='+str(c['reencrypts'])+':','',*c['text']]
    controls=[]
    for d in ds:
        p=R/('CONTROLS1228_'+d['name']+'.json')
        if p.exists():controls.append(read(p))
    lines += ['', 'An exact single-worker CP-SATencoding is in [the solver](../scripts/m110_1228_solver.py). It has one global inverse naming, plaintext ranks, deterministic states/atlases, and every S3source equality; complete SAToutputs must independently re-encrypt. '+str(len(controls))+'design control panels completed, totaling'+str(sum(x.get('supplied_key_characters',0) for x in controls))+'supplied-key characters and'+str(len(controls))+'proved illegal-site UNSATfaults with the supplied key. These are engineering controls, not unknown-key recovery gates.',
        '', f"Retained designs={roots['retained']}. Original recovery pilots={stage4['pilot_calls']} / {stage4['pilot_seconds']}s; owner gates={stage4['owner_gate_calls']} / {stage4['owner_gate_seconds']}s; EyeRcalls={stage4['Eye_R_calls']} / {stage4['Eye_R_seconds']}s. No design had admission/retention authorization for these conditional stages. No gate passed and no fitted Eye decode ran. "+link('PILOTS_GATES_EYE1228')+'.',
        '', f"The required admitted-unretained1800second Eye legality queue contained{len(read(R/'TAIL_FREEZE1228.json')['unretained'])}designs, so{tail['unretained_legality_calls']}calls were due/completed. The second round continued to the fixed closeout boundary: {tail['rounds']}proposals, {tail['distinct']}distinct completed emission protocols, {tail['admitted']}admitted, {tail['Eye_survivors']}Eye root survivors; EYE_CONTRAST1228={tail['EYE_CONTRAST1228']}. Tail0/1used the old FIpool and have no independent source credit; tail002was cancelled during physical construction before its root/Eyescreen. All subsequent completed rounds use the corrected pool.",
        '', '|Tail family|Distinct rounds|Admitted|Eye roots|', '|---|---:|---:|---|']
    grouped=collections.defaultdict(list)
    for x in tailrows:
        if 'duplicate_of' not in x and x.get('Eye') in ('SURVIVES','REJECTS'):
            i=x['index'];grouped[proposal_family(i)].append(x)
    for family,rows in grouped.items():lines.append(f"|{family}|{len(rows)}|{sum(x['admitted'] for x in rows)}|{dict(collections.Counter(x['Eye'] for x in rows))}|")
    lines += ['', 'These are prospective global field-coalescence, length Beatty/remainder, physical seam/turn and end-distance repairs. Each complete round froze before its400new EN/FIadmission plants,64death probes, physical witness and200positive roots, then made only its disclosed9packet root screen. Parameter variants earn no new-idea credit. '+link('TAIL1228')+' links all compact round receipts. Short final time was used for fresh synthetic-only encoder/root consistency oracles, not extra target calls.',
        '', 'Source correction and limits: the initial audit omitted the permitted1223source selections, causing reuse of Suomalainen1846and Asiamies1914. This was a mistake; old receipts are preserved with zero independent FIreplication credit. The corrected audit reads direct actual-book/explicit-role metadata for the task-specified1204–1225and1227scope, rather than confusing inherited catalogue-only candidate/exclusion inventories with books used in these24steps. Five replacement PGFinnish works (79948,79900,79898,79897,79754) pass language/header/content checks. No all-history-independent corpus claim is made. Disjointness against the exact1226book list cannot be certified: permitted1227metadata supplies its hashes/paths but not its IDs/titles, and this task forbids opening contgate_1226. No protected path was followed. This external access-boundary limit earns no unconditional1204–1227freshness or recovery-gate credit. '+link('SOURCE_REUSE_CORRECTION1228')+' and '+link('SOURCES_REPAIR1228')+'.',
        '', 'Preservation: no private fixture, historical Eye answer, protected generated/long-job path, game/save/Steam/login/contact/external research post, global installation, unrelated-process intervention, persistent setting or power/event log was accessed or changed. Shared ledger/map files were read only for novelty and were not modified. An initial filename-only discovery over results was broader than the exact-path rule; no fixture/answer content was opened or hashed. Later reads were exact allowlists. Explicit task outputs, bulk and Python-managed caches/temp stay in this clone. The one directclang++invocation inherited its compiler temporary-directory environment; compiler-managed intermediate routing was not audited, so universal temporary-path compliance is not claimed. No long job was submitted. Pushes use normal rebase on concurrent main updates. The artifact-budget checker is run on staged own files; lane1owns the shared ledger/map.',
        '', 'NEXT: Test a nonzero header checksum driving the body clock, using full-S3 synthetic controls before a gated crib menu.']
    oracle=read(R/'TAIL_FINAL_ORACLES1228.json');audit=read(R/'SYNTHETIC_REPLAY1228.json')
    lines.insert(-2,f"Final synthetic-only consistency checks: {oracle['n']:,} fresh cases / {oracle['characters']:,} characters, with exact encoder replay and true-key root preservation; no extra Eye reads or gate credit. Offline replay verifies {audit['public_corpora']['public_corpus_snapshots']} raw-to-body corpus snapshots and {len(audit['panels'])} frozen200-plant panels ({audit['plants']:,} plants / {audit['characters']:,} characters), all byte-identical. "+link('SYNTHETIC_REPLAY1228')+'.')
    (ROOT/'notes/MARATHON110_20261109.md').write_text('\n'.join(prose_spacing(x) for x in lines)+'\n')
    pending=[head,
        f'Eight personas proposed 12 non-copy designs, including seven new recipes, and the tail completed {tail["distinct"]} further framing trials; {len(adm["admitted"])} passed admission, all original Eye and parent roots rejected, {lit["accepted"]} of 36 literal outputs passed A27, no fitted Eye run occurred, a separate 2,400-plant cohort corrected initial Finnish book reuse, and the step1226 book audit remains blocked by the access boundary.',
        '', '|Tier|Step / design|Hypothesis / nearest scope|Result|Receipt|', '|---|---|---|---|---|']
    for d in ds:
        r=rr[d['name']];credit='NEW' if d['new'] and d['name']!='LITERAL_HEADER_GRAY' else 'EXTENSION'
        extra=' Implemented header latch is identically zero after reset36; no nontrivial checksum coverage.' if d['name']=='HEADER_SYNDROME' else ''
        if d['route']=='c':
            lr=next(x for x in lit['rows'] if x['name']==d['name']);extra=f" Literal once-only cohort: {sum(p['accepted_v3'] for p in lr['packets'])}/9 A27accepted; Eye illegal sites {lr['packets'][0]['illegal_sites']}; no readable decode."
        pending.append(f"|1|1228-{d['name']}|{credit}; {d['persona']}; {d['mechanism']} Nearest:{d['nearest_row']}.|ADMISSION_FAIL; Eye {r['Eye']}, parents{r['parents']}; EYE_CONTRAST={r['EYE_CONTRAST1228']}; no recovery credit.{extra}|[MARATHON110](../MARATHON110_20261109.md)|")
    pending.append(f"|1|1228-tail framing repairs|Prospective global-field, length-clock, physical-row and ending variants; extensions, no copied-cell release.|{tail['rounds']}proposals/{tail['distinct']}distinct;{tail['admitted']}admitted; Eye survivors{tail['Eye_survivors']}; no fitted EyeRor readable result.|[Tail receipts](../../results/marathon110_1228_20261109/TAIL1228.json)|")
    (ROOT/'notes/pending/step1228_IDEAS_ROWS.md').write_text('\n'.join(prose_spacing(x) for x in pending)+'\n')
def proposal_family(i):return ('FIELD','BEATTY','ROW_STITCH','END_DISTANCE','LENGTH_REMAINDER','ROW_TURN')[i%6]
def preservation():
    clock('closeout_preservation');pins=read(R/'PINS1228.json')['pins'];checks=[]
    for p in pins:
        actual=pin(ROOT/p['path']);checks.append(dict(path=p['path'],unchanged=all(actual[k]==p[k] for k in ('bytes','sha256'))))
    assert all(x['unchanged'] for x in checks)
    bulk=[]
    # Exactly the owned generated subtree, never a repository-wide results/raw
    # or scratch walk. Bulk remains ignored; only hashes/sizes are committed.
    for p in sorted(G.rglob('*')):
        if p.is_file():bulk.append(pin(p))
    dump('GENERATED_MANIFEST1228',dict(utc=utc(),files=bulk,total_bytes=sum(x['bytes'] for x in bulk),
        synthetic_replay_commands=[PY+' scripts/m110_1228_replay.py --restore-public-corpora',PY+' scripts/m110_1228_replay.py primary 0 EN',PY+' scripts/m110_1228_replay.py primary 0 FI',PY+' scripts/m110_1228_replay.py fi-recheck 0 FI',PY+' scripts/m110_1228_replay.py tail 0 FI',PY+' scripts/m110_1228_replay.py tail 3 FI'],
        replay_scope='Commands verify exact frozen public corpus hashes and regenerate200-case admission panels into generated/m110_1228/replay. They compare original byte hashes, never overwrite scientific receipts, and never read an Eye packet. Other panel indexes/languages use the same CLI and recorded seed rules. Physical-layout metadata is the pinned Stage2export, not a new target read.',
        native_build=dict(cwd=str(ROOT),environment=dict(TMPDIR=str(G/'tmp'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang')),argv=['clang++','-O2','-std=c++17','-dynamiclib','scripts/m110_1228_root_native.cpp','-o','generated/m110_1228/root1228.dylib']),
        source_rules='Original and corrected corpus URLs/hashes: SOURCES1228 andSOURCES_REPAIR1228. Frozen source seeding: MARATHON1228,FI_RECHECK_FREEZE1228,and per-roundTAIL_PROPOSAL files. Atlas/source dependencies match initial Gitbytes inBORROWED_DEPENDENCIES1228. Native propagation is independently checked against Python domains inNATIVE_ROOT_EQUIVALENCE1228.',
        target_rules='Frozen target trial recipes and input pins are inROOT_FREEZE1228,LITERAL1228,NATIVE_AMENDMENT1228and eachTAIL_PROPOSAL. No target call is made by the synthetic replay utility. Historical replay is not fresh evidence.',
        dependencies='Python3.12,numpy,ortools,clang++; one numerical worker; no packages installed.'))
    samples=[json.loads(s) for s in (R/'DISK1228.jsonl').read_text().splitlines()]
    dump('PRESERVATION1228',dict(utc=utc(),checks=checks,minimum_free_bytes=min(x['free_bytes'] for x in samples),shared_files_edited=False,private_fixture_access=False,protected_paths_opened=False,long_job_submitted=False,threads=1,bulk_files=len(bulk),bulk_bytes=sum(x['bytes'] for x in bulk)))
    dump('FINAL1228',dict(utc=utc(),charged_awake_seconds=clock('closeout_complete'),deadline=DEADLINE.isoformat(),source_freshness_limit='1226book IDs not exposed through permitted metadata',status='COMPLETE_WITH_DISCLOSED_SOURCE_AUDIT_LIMIT',readable=False))
    checkpoint('final report pending rows preservation manifest and artifact checks')
if __name__=='__main__':report();preservation()

"""Synthetic replays, exact key replay, compact record and lane1housekeeping."""
from m95_1137_power import *
from m95_1137_stage0 import fold
from m95_1137_admission import _placeholder_source
def synthetic_replays(output=None,include_core=True):
    outdir=Path(output) if output else G/'replay';outdir.mkdir(parents=True,exist_ok=True);rows=[];copies=[]
    paths=corpus_paths();corpora=[p.read_text().strip()[:25000] for p in paths]
    for bid,c in zip([11,84],corpora):
        p=G/f'books/TRAIN{bid}_PREFIX.txt'
        if not p.exists():p.write_text(c)
    documents=[('initial_invalid','ADMISSION_ROUND1_1137.json'),('qualified','ADMISSION_QUALIFIED1137.json'),('round2','ADMISSION_ROUND2_1137.json')]
    for kind,name in documents:
        for modelrow in read(R/name)['rows']:
            for c in modelrow['invariant_cases']:
                obj=read(ROOT/c['artifact']['path']);builder=_placeholder_source if kind=='initial_invalid' else base_source
                pt,prov=builder(corpora[c['case']],obj['seed']);ct=literal(obj['model'],obj['key'],pt)
                assert pt==obj['plaintext'] and ct==obj['ciphertext'] and json.loads(json.dumps(prov))==obj['provenance']
                rows.append(dict(kind='development_'+kind,model=obj['model'],seed=obj['seed'],characters=sum(map(len,ct)),exact=True))
    controls=read(R/'CONTROLS1137.json')['rows']
    for group in controls:
        model=group['model'];assert group['status']=='PASS'
        for case in group['reduced']:
            obj=read(ROOT/case['artifact']['path']);rng=random.Random(obj['seed']);n=obj['n'];A=obj['A'];ci=case['case'];key=[ci%4,1+rng.randrange(n-1),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(4+ci%2)] for _ in range(2)]
            assert key==obj['key'] and pt==obj['plaintext'] and literal(model,key,pt,n,A,obj['switch'])==obj['ciphertext']
            rows.append(dict(kind='reduced',model=model,seed=obj['seed'],exact=True));copies.append((case['call'],obj['ciphertext'],n,A,obj['switch']))
        for case in group['full_size']:
            obj=read(ROOT/case['artifact']['path']);rng=random.Random(obj['seed']);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L]
            assert key==obj['key'] and pt==obj['plaintext'] and literal(model,key,pt)==obj['ciphertext']
            rows.append(dict(kind='full_size',model=model,seed=obj['seed'],exact=True));copies.append((case['call'],obj['ciphertext'],83,27,49))
    jobs=read(G/'pilot_jobs.json');answers={};books={b['book']:b for b in read(R/'PILOT_SOURCES1137.json')['books']}
    seal=read(R/'PILOT_OUTPUT_SEAL1137.json')
    for job in jobs:
        if job['kind']!='plant':continue
        obj=read(ROOT/job['answer_path']);book=books[obj['provenance']['book']];corpus=(ROOT/book['normalized']['path']).read_text();rng=random.Random(job['seed']);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)]
        regen,prov=joined(job['model'],key,job['seed'],corpus,book['book']);assert json.loads(json.dumps(regen))==obj
        answers[job['model'],job['case']]=obj
        rows.append(dict(kind='pilot_plant',model=job['model'],seed=job['seed'],exact=True))
        op=outdir/f'{job["label"]}.json';write(op,regen)
    for job in jobs:
        ct=read(ROOT/job['input']['path'])['ciphertext']
        if job['kind']=='null':
            parent=answers[job['model'],job['case']%2]['ciphertext'];child,cert=strict_null(parent,job['seed']);assert child==ct and json.loads(json.dumps(cert))==read(ROOT/job['certificate']['path'])
            rows.append(dict(kind='pilot_null',model=job['model'],seed=job['seed'],exact=True))
        rec=next(r['call'] for r in seal['rows'] if r['label']==job['label']);copies.append((rec,ct,83,27,49))
    # Every returned consumer key, not merely a selected representative.
    reencryption=[];characters=0;keys_checked=0
    for rec,ct,n,A,sw in copies:
        obj=read(ROOT/rec['output']['path']);assert obj['status']==rec['status'] and len(obj['solutions'])==rec['keys']
        for witness in obj['solutions']:
            assert literal(rec['model'],witness['key'],witness['plaintext'],n,A,sw)==ct
            keys_checked+=1;characters+=sum(map(len,ct))
        reencryption.append(dict(label=rec['label'],keys=len(obj['solutions']),all_literal_reencrypt=True))
    # Independent forward replay of every SAT partial-key return. These are
    # already sealed small core facts, never a new full Eye import/census.
    core_keys=0;core_characters=0
    for p in sorted((G/'outputs').glob('*.core.json')) if include_core else []:
        obj=read(p)
        if obj['status']!='SAT':continue
        inp=G/'inputs'/(p.name[:-5]+'.txt');tokens=inp.read_text().split();n,A,mi,B=map(int,tokens[:4]);cursor=5;constraints=[]
        for b in range(B):length=int(tokens[cursor]);cursor+=1;constraints.append(list(map(int,tokens[cursor:cursor+length])));cursor+=length
        assert cursor==len(tokens)
        cy=literal(ROUND2[mi],obj['key'],obj['plaintext'],n,A,99);assert all(g<0 or cy[b][t]==g for b,row in enumerate(constraints) for t,g in enumerate(row))
        core_keys+=1;core_characters+=sum(map(len,cy))
    receipt=dict(status='PASS',replay_cases=len(rows),by_kind=dict(collections.Counter(r['kind'] for r in rows)),rows=rows,additional_raw_Eye_reads=0,Eye_parent_null_replay=pin(R/'EYE_SEED_REPLAY1137.json'))
    reenc=dict(status='PASS',consumer_keys=keys_checked,consumer_characters=characters,core_partial_keys=core_keys,core_partial_characters=core_characters,total_keys=keys_checked+core_keys,total_characters=characters+core_characters,calls=reencryption,scope='Separate forward implementation, every returned consumer key and every SATpartial-core key, including nonselected and deletion witnesses; no plaintext projected from an invalid key.')
    write(outdir/'seed_replay.json',receipt);write(outdir/'reencryption.json',reenc)
    return receipt,reenc
def grammar_novelty():
    rows=[]
    # Every1135grammar member has exactly two source actions, chosen only by
    # source parity. Equal-parity one-letter prefixes therefore have identical
    # state before any common suffix. Violating that output equality proves a
    # complete normalized rule is not a1135member at the displayed legal key.
    for model in MODELS+ROUND2:
        for k in range(4):
            found=None
            for a,b in itertools.combinations(range(27),2):
                if a%2!=b%2:continue
                for c in range(27):
                    cy=literal(model,[k,1,0],[[a,c],[b,c]])
                    if cy[0][1]!=cy[1][1]:found=dict(a=a,b=b,suffix=c,outputs=[cy[0][1],cy[1][1]]);break
                if found:break
            assert found is not None,(model,k)
            rows.append(dict(model=model,k=k,naming=[1,0],witness=found))
    write(R/'GRAMMAR_SEPARATION1137.json',dict(status='PASS',witnesses=rows,count=len(rows),grammar=pin('results/coresynth_1135_20261106/GRAMMAR1135.md'),proof='Same-parity first letters induce exactly the same RorTRTupdate in both FINITEandDECK. Therefore every common next source letter must emit the same glyph in the same reset/body/clock. Each displayed legal identity-naming key of all24complete proposed rules violates that equality. This is a normalized complete-rule separation; not an exhaustive quotient of all possible named-glyph-feedback parameters or arbitrary source-alphabet permutations.'))
def preserve():
    rows=[]
    for rec in read(R/'PINS1137.json')['files']:
        now=pin(ROOT/rec['path']);rows.append(dict(path=rec['path'],unchanged=now==rec));assert now==rec,rec['path']
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==read(R/'PINS1137.json')['owner_rule_sha256']
    frozen=[]
    for name in ['PILOT_PROTOCOL1137.json','FREEZE1137.json']:
        obj=read(R/name)
        values=obj['files'] if 'files' in obj else [obj[k] for k in ['consumer','models_source','literal','source']]
        for rec in values:
            assert pin(ROOT/rec['path'])==rec,rec['path'];frozen.append(dict(protocol=name,path=rec['path'],unchanged=True))
    write(R/'PRESERVATION1137.json',dict(status='PASS',inherited=rows,frozen=frozen,owner_rule_unchanged=True,AGENTS_completed_sections_added=0,other_clone_writes=0,raw_imports=read(R/'EYE_IMPORT1137.json')['raw_reads']))
def manifest():
    cached={r['path']:r for r in read(R/'EYE_CACHE_MANIFEST1137.json')['files']};files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file() or p.suffix=='.log' or '/replay/' in str(p) or '/regeneration/' in str(p):continue
        rel=str(p.relative_to(ROOT));files.append(cached.get(rel) or pin(p))
    write(R/'GENERATED_MANIFEST1137.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),volatile_excluded='Operational*.logfiles; duplicate replay/regeneration directories. Scientific inputs/answers/outputs/publicbooks/nativebinaries retained and hashed. Eye input pins reused from the census-stage manifest, no raw source reopening.',dependencies=dict(python=sys.version,numpy=np.__version__,compiler='Appleclang++ -O2 -std=c++17;oneworker/thread'),seeds=read(R/'RESERVATIONS1137.json')['seeds'],synthetic_regeneration=f'{PY} -B scripts/m95_1137_regenerate.py --output generated/m95_1137/regeneration',Eye_regeneration='Do not rerun Eye import/census; preserve pushedFREEZE1137andsealed receipts. Four Eye-parent null seeds already replayed inside the sole census stage.'))
def ledger_and_note(replay,reenc):
    admission=read(R/'ADMISSION_COMPLETE1137.json');eyes=read(R/'EYE_CENSUS1137.json')['rows'];power=read(R/'POWER1137.json');corerows=read(R/'EXACT_CORESCREEN_FINAL1137.json')['rows'];lookup={r['model']:r for r in eyes}
    kill=[]
    for r in admission['rows']:
        if r['status']=='KILLED_SOURCE_CONTRACT':screen='1054';fact=', '.join(r['killing_facts']);scope='Fixedtwo-source contract only; no general exclusion'
        else:screen='EYE_FULL_DOMAIN';fact=f"0/27224keys;{lookup[r['id']]['core']['size']}cell independently checked deletion-minimal core";scope='Exact frozen affine-naming design only'
        kill.append(dict(design=r['id'],round=r['round'],screen=screen,fact=fact,scope=scope,core_atoms=lookup[r['id']]['core']['atoms'] if r['id'] in lookup else None))
    write(R/'KILL_TABLE1137.json',dict(rows=kill,by_first_rejection=dict(collections.Counter(r['screen'] for r in kill)),next_marathon_brief='Keep the finite-source1054failures distinct from exact deaths. Compile the seven new ordered E1prefix cores into a reusable pre-Eye admission screen for emitted-glyph-feedback, multi-voice and context-reader proposals. New rules must pass all current stages before a whole Eye census.',current_caps=0))
    nexttask='Promote the seven certified ordered prefix cores into a reusable pre-Eye admission screen for feedback, voice, and context-reader designs.'
    table='| Design | First rejecting screen | Killing fact or certificate |\n|---|---|---|\n'+'\n'.join('|'+r['design']+'|'+r['screen']+'|'+r['fact']+'|' for r in kill)+'\n'
    eyetable='| Design | Exact edge-screen tuples | Pilot | Eye keys / full domain | Core cells |\n|---|---:|---|---:|---:|\n'+'\n'.join(f"|{r['model']}|{next(c['survivors'] for c in corerows if c['model']==r['model'])}|2/2exact;4/4nullEMPTY|0/27,224|{r['core']['size']}|" for r in eyes)+'\n'
    elapsed=clock('stage5_report_before')
    note=f'''# Marathon95 — small feedback, voice and context-reader puzzles, step1137

No readable Eye text appeared. **24proposals /12scoped new complete rules /5unused personas /7admitted and POWERED /7EyeDEAD /0owner-gate runs.** Every Eye legality census exhausts its full27,224parameter tuples, with independently checked deletion-minimal cores of9–11cells. No selected Eye decode or request for one runs because no design is EyeOPEN.

Start **2026-11-06T17:07:40Z**, lane1; hard12,600measured awake seconds. The nonsleeping Mac charges every elapsed second. Report preparation reaches **{elapsed:.3f}seconds ({elapsed/60:.2f}minutes)**, before final checks/push. One serial numerical worker/thread; synchronous children are waited/reaped. Every stage is committed and pushed; ordinary concurrent push races use pull--rebase/push. No subagents or other-process intervention.

The five unused perspectives were **magnetotactic bacterial chain-fracture microscopist; radiolarian skeleton-lattice curator; cryoconite granule microstratigraphy technician; saccadic corollary-discharge physiologist; bacteriophage capsid-portal motor biophysicist**. [PERSONAS1137](../results/marathon95_1137_20261106/PERSONAS1137.json) audits occupation stems against all earlier marathon notes, IDEAS and the map. These are perspectives of one executor. The first round has16rules/8new and the kill-table-informed second round8rules/4new. [NOVELTY1137](../results/marathon95_1137_20261106/NOVELTY1137.json) and [round2novelty](../results/marathon95_1137_20261106/NOVELTY_ROUND2_1137.json) credit earlier feedback, interleaving, context, deleted-symbol and reader-walk primitives; NEWmeans a complete local rule, not a new abstract family or worldwide novelty. {96}literal same-parity forgetting counterexamples separate the normalized rules from the1135R/TRTgrammar; this is not an exhaustive arbitrary-naming/source-relabelling quotient.

Each complete design pays two mechanical bits and one of6,806affine glyph namings, **27,224tuples /{math.log2(27224):.6f}bits**. A27source names stay fixed. No checker supports an83!free naming, hidden deck or fitted chart. Emitted numeric glyphs drive the threeCTtrajectories after naming; every naming therefore remains paid. The other rules keep small voice/context/reader registers. The inverse is defined before catalogue screens and never uses language to prune. [Class inversion](../results/marathon95_1137_20261106/CLASS_INVERSION1137.md), [proposals](../results/marathon95_1137_20261106/PROPOSALS1137.json), [round2](../results/marathon95_1137_20261106/ROUND2_PLAN1137.json).

Stage0 pins92163ee3packet metadata under933/959framing, UNARY_SCREEN1100,1054,CORESCREEN1133,MASKSAT1133,1119joined prose,1084strict nulls,A27v3and the unchanged owner98%plus proven-equivalence rule. The exact-path reservation audit parses used_idsandreserves320IDs before source content. Missing/protected descriptors supply no freshness assurance. Running1135/1136scientific results remain unopened; only their committed reservation metadata and1135grammar definition are eligible. Fresh pilot books arePG52001*The Little Child's Book of Divinity* andPG52002*Mitchelhurst Place,Vol.2*. This is joined normalized prose, including doctrinal/question-and-answer prose, not two continuous fiction passages. Every window and artificial join is recorded. TrainingPG11/84is reused development material and gets no freshness or recovery-gate credit.

Admission is finally replayed in the required order: exact existentialFpaths;1054labelling-invariant source checks; exact reachable-edge relations for all241committed facts and their482unary endpoints, jointly over class parameters; then literal complete49-clock projected-mask witnesses. All24rules admitF. Seventeen fail the frozen two-source1054contract; these are source/design failures, not class-wide cipher exclusions. Seven survive. Exact83bitstate DPs saturate all legal raw/context states in3–7outputs, before both chart domains; they certify prefix, chart-boundary and tail relations. Six retain27,224tuples, LAG_DIFFERENCE867. These are individual-edge feasibility counts, not whole-packet legality. The later census restores each full27,224tuple domain. The initial conservative all-distinct-pair envelope earns no independent exclusion credit. [Final ordered chain](../results/marathon95_1137_20261106/EXACT_CORESCREEN_FINAL1137.json).

{table}

The exact first49mask is the full projected equality pattern, with no claimed necessity of whole-state rejoining. The first bounded witness domain leaves two one-predecessor rules UNKNOWN; a separately pushed quotient-completion protocol varies four letters and shares one final letter, then independently checks all49outputs. The old caps remain historical UNKNOWN, not regraded recovery failures. All seven final designs have four literal mask witnesses, one per mechanical value. Two reduced exhaustive comparisons qualify every replacement kernel; fourteen additional finite-state edge comparisons agree with all literal source paths.

Every survivor passes **8reduced complete key/plaintext-set comparisons**, **2full-size supplied-key plants** and **2faults whose adjacent-double UNSATpremises are proved before calls**:56/14/14in total. The independent forward-onlyC++core checker also passes14reduced exhaustive partial-source cases and14proved faults. A wrong scientific value would stop that design; none occurs. [Controls](../results/marathon95_1137_20261106/CONTROLS1137.json), [core-checker controls](../results/marathon95_1137_20261106/CORE_CHECKER_CONTROLS1137.json).

The frozen power pilot uses exactly1137100000–1andstrict-null1137150000–3. All14plants recover **1,027/1,027characters**, and all28model/null calls exhaustEMPTY. Two case seeds/books are paired across seven designs, not14independent source/key draws. Outputs and selections are sealed and pushed before answers are graded; separation is procedural in one executor, with no independent evaluator or OS-isolation claim. The predeclared complete-set lexicographic selector never prunes by language. All plants have unique legal plaintexts and recover exactly. [Pilot protocol](../results/marathon95_1137_20261106/PILOT_PROTOCOL1137.json), [output seal](../results/marathon95_1137_20261106/PILOT_OUTPUT_SEAL1137.json), [power](../results/marathon95_1137_20261106/POWER1137.json).

FREEZE1137is pushed before the sole raw Eye import. The framed cache matches92163ee3and all36forks/full49mask. **Seven full-domain Eye calls exhaust190,568tuples with zero legal keys;28model/null calls exhaust762,272tuples with zero keys.** Every DEADcore is deletion-minimal over the full27,224tuple space, independently verified by a forward source-branching checker and an inverse checker, with literal source/key witnesses for every one-cell deletion. Cores total68atoms; removed cells branch over all27source letters. The four shared Eye-parent null packets use1137300000–3andlock the same prefix cores literally, so their0OPENrate is not independent calibration. All four seeds replay inside the census stage. [Freeze](../results/marathon95_1137_20261106/FREEZE1137.json), [censuses and cores](../results/marathon95_1137_20261106/EYE_CENSUS1137.json).

{eyetable}

There are no final CAPPEDcalls, failed scientific controls, priced-completion drafts, owner-gate runs or selected Eye decodes. Fresh owner-gate1137400000–3and1137450000–3seeds are not generated because no design isEyeOPEN. The owner rule stays unchanged; no broader feedback/multi-voice/context family exclusion, readable recovery, cipherSIGNALorTier2promotion is claimed.

Two preparation repairs are explicit. The initial1131base-source adapter left its temporaryW1bridge placeholders equal toE1, so its initial16screen rows lacked a required source fork and receive **zero admission/exclusion/recovery credit**. Those receipts remain unchanged. A separately pushed natural-window preparation adds all36source-fork/all18copy/verbatim-window prechecks before fresh fixed-seed qualified screens. This does not regrade a recovery. A Python syntax error in a new partial-core control comprehension was repaired before its first consumer call; no wrong scientific values were returned. Initial filename-only discovery listed committed results names more broadly than the exact-path rule before filtering; it opened no private/protected content, and subsequent content reads use exact allowlists. [Preparation correction](../results/marathon95_1137_20261106/PREPARATION_CORRECTION1137.json), [build repair](../results/marathon95_1137_20261106/BUILD_REPAIRS1137.json).

Closeout replays **{replay['replay_cases']}synthetic seed cases**, including the preserved invalid preparation, and independently re-encrypts **{reenc['total_keys']}returned keys /{reenc['total_characters']}characters**. All inherited/frozen source and owner pins remain unchanged. The synthetic-only regenerator makes no Eye import or census. Bulk inputs, answers, public texts and binaries remain ignored undergenerated/m95_1137with hashes/regeneration commands. Lane1folds only pending handoffs final onorigin/main, updates24Tier1rows, the five-sentence daily summary and the existing map node with this kill table. AGENTSreceives no newCompletedsection. No private fixture/scratch search, historical puzzle answer, forbidden output namespace, other-clone write, game/Steam/save/login, global install, settings/power/event-log access, contact or external research post occurs. Network use is public Gutenberg retrieval and authorized Git delivery.

NEXT: {nexttask}
'''
    (ROOT/'notes/MARATHON95_20261106.md').write_text(note)
    marker='<!-- BEGIN_STEP1137 -->';ideas=(ROOT/'notes/IDEAS.md').read_text();assert marker not in ideas
    summary='## November 6, 2026 — MARATHON95 step 1137\n\nWe tested twenty-four small puzzle designs using five new reasoning perspectives. Seventeen failed the fixed artificial-message checks, while seven passed all admission tests and recovered both fresh planted messages exactly. Each surviving design then exhausted every declared key on the Eye packet and returned no legal message. Independent checks proved that nine to eleven opening cells already contradict each surviving design, so no readable Eye text appeared and no recovery gate was run. The next task is to turn those opening contradictions into a reusable admission screen before another marathon.\n\n'
    rows='\n\n'+marker+'\n## Step1137 — Marathon95 feedback, voice and context readers\n\n| Date / Tier1 / ID | Hypothesis, expected observation and test | Result and scope |\n|---|---|---|\n'
    for r in kill:
        novelty='NEW' if r['design'] in NEW else 'EXTENSION'
        status='NOTHING / FROZEN_SOURCE_FAILURE' if r['screen']=='1054' else 'NOTHING / EXACT_AFFINE_DESIGN_DEAD'
        rows+=f"|2026-11-06 /Tier1 /1137-{r['design']}/{novelty}|A complete2bitmechanism plus6806affine namings should admitF,1054facts,241physical edges and exact49mask; qualifiers receive exhaustive controls, fresh2plant/4nullpower and full27224tupleEye/nullcensuses.|{status}: {r['fact']}. {r['scope']}. [Report](MARATHON95_20261106.md).|\n"
    rows+='\n<!-- END_STEP1137 -->\n';(ROOT/'notes/IDEAS.md').write_text(summary+ideas+rows)
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='small-key-recovery-gate-controls')
    node['observed']+=' Step1137Marathon95:24proposals/12scopedNEW/5unusedpersonas;17fixed-source1054failures,7exact-chain survivors. Controls56reduced/14full/14provedfaultsPASS;all7pilot2/2exact1027and4/4nullEMPTY. SolefrozenEyecensuses0/190568keys,28nullcalls0/762272;independentdeletion-minimalcores11/9/9/9/11/10/9cells. No freshowner gate/selecteddecode/readabletext. Initialsource-preparationinvalidrows preserved with0credit; finalorderedchainreplayedbeforeEye.'
    node['next']=nexttask
    node['limits']+=' Step1137finiteaffinenaming/2bitcomplete rules only;17source-contract failures are not family exclusions. Four shared Eye-parent nulls lock the killingprefix, so0OPENis not independent calibration. No gate credit or arbitrary83!naming coverage.'
    node['evidence']=[dict(label='Step1137Marathon95 ordered kill table and next-marathon brief',path='results/marathon95_1137_20261106/KILL_TABLE1137.json'),dict(label='Step1137complete Eye censuses and independently checked prefix cores',path='results/marathon95_1137_20261106/EYE_CENSUS1137.json'),dict(label='Step1137readable report and all limits',path='notes/MARATHON95_20261106.md')]+node['evidence']
    data['updated']='2026-11-06';write(mp,data)
def main():
    clock('stage5_before');replay,reenc=synthetic_replays();write(R/'SEED_REPLAY1137.json',replay);write(R/'REENCRYPTION1137.json',reenc);grammar_novelty();preserve()
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);folded=fold('final')
    ledger_and_note(replay,reenc);manifest()
    subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage5_complete',replay_cases=replay['replay_cases'],returned_keys=reenc['total_keys'],characters=reenc['total_characters'],folded=len(folded))
    checkpoint('stage5 replays full report ledger kill table map and artifact manifest',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()

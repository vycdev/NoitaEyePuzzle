"""Manifest/report generation without reopening any Eye payload."""
from m79_1044_common import *
clock('stage5_manifest_before')
recount=read(R/'RECOUNT1044.json');eye=read(R/'EYE1044.json');pilot=read(R/'PILOT1044.json');props=read(R/'PROPOSALS1044.json');reservations=read(R/'RESERVATIONS1044.json')
stored={}
def collect(x):
    if isinstance(x,dict):
        if {'path','bytes','sha256'}<=set(x):stored[str(Path(x['path']).resolve())]=x
        for v in x.values():collect(v)
    elif isinstance(x,list):
        for v in x:collect(v)
for p in R.glob('*.json'):
    if p.name not in ['GENERATED_MANIFEST1044.json','DELIVERY1044.json']:collect(read(p))
for line in (G/'CALLS1044.jsonl').read_text().splitlines():collect(json.loads(line))
# This is a certificate-metadata file, not a ciphertext packet. Its input pins
# were computed duringStage3. Never hash/read those payload files at closeout.
nullcerts=read(G/'EYE_NULL_CERTIFICATES1044.json');collect(nullcerts)
assert len(nullcerts)==488 and all(c['label']=='NULL_CERTIFIED' and all(c['checks'].values()) for c in nullcerts)
rows=[];inherited=0
for p in sorted(G.rglob('*')):
    if not p.is_file():continue
    assert not p.is_symlink()
    rel=str(p.relative_to(G));sensitive=(rel=='EYE_PARENT1044.json' or rel.startswith(('inputs/eye_','inputs/eyes_','inputs/physical_eye','inputs/physical_null')))
    if sensitive:
        old=stored[str(p.resolve())];assert p.stat().st_size==old['bytes']
        item=dict(path=str(p.relative_to(ROOT)),bytes=old['bytes'],sha256=old['sha256'],hash_source='Inherited creation/Stage3 pin; payload not reread atcloseout');inherited+=1
    else:
        item=dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),hash_source='Closeout hash of task-owned non-Eye-payload artifact')
    rows.append(item)
write(R/'GENERATED_MANIFEST1044.json',dict(status='SEALED',files=rows,file_count=len(rows),total_bytes=sum(x['bytes'] for x in rows),eye_payload_hashes_inherited=inherited,
    scope='Only this task-owned generated directory traversed. No other result tree, scratch, protected job namespace or other clone written. Eye payload hashes inherited fromStage3; no Eye payload reopened duringStage5.',
    regeneration=['python scripts/m79_1044_stage0.py','python scripts/m79_1044_proposals.py','python scripts/m79_1044_controls.py','python scripts/m79_1044_pilot.py','python scripts/m79_1044_eye_freeze.py','python scripts/m79_1044_eye.py','python scripts/m79_1044_close.py','python scripts/m79_1044_finish.py'],
    regeneration_scope='Actual autonomous-run sequence, including Git checkpoints. Reproduction requires a fresh task output tree and the two exact hash-pinned exposed normalized public books. Never rerun the single-use Eye stage in this populated tree. Protocols/seed formulae contain no hidden fixture.',
    dependencies=['Python3.12standard library','clang++ C++17','public Gutenberg books PG56600/56601 for exposed pilots, PG57210/57211/57212/57215 reserved but unplanted','Pinned repository puzzle sources and public959framing'],seeds='1044xxxxxx; Eye null1044900000+4j+i, j0..121,i0..3'))
now=dt.datetime.now(dt.timezone.utc);minutes=(now-START).total_seconds()/60;charged=minutes+2
write(R/'DELIVERY1044.json',dict(status='READY_FOR_FINAL_CHECKPOINT',utc=now.isoformat(),start_utc=START.isoformat(),measured_awake_minutes=minutes,conservative_machine_minutes=charged,final_git_allowance_minutes=2,machine_ceiling_minutes=220,awake_ceiling_minutes=240,closeout_allowance_minutes=20,
    scientific_stages_complete=True,stage4_status='NOT_ADMITTED_NO_SURVIVORS',no_helpers_remaining=True,worker_limit=2,actual_numerical_workers=1,
    manifest=pin(R/'GENERATED_MANIFEST1044.json'),recount=pin(R/'RECOUNT1044.json'),readable_eye_text=False,
    validation='Scientific controls and independent physical rechecks pass; all54native outputs revalidated, historical pins unchanged. Final staged artifact-budget/whitespace/owned-path/syntax checks execute before commit/push.',
    checkpoints=dict(stage0_valid='c1d5da0f6',stage1='9d2b990f5',stage2='c871ab5cc',stage3_protocol='46f54b178',stage3_null_seal='573af4d23',stage3_complete='20f4feb5e',stage4_admission='952ac977c')))

eye_by={s['candidate']:s for s in eye['candidates']}
proposalrows=[]
for p in props['proposals']:
    result='EYE_EMPTY' if p['id'] in eye_by else 'DUPLICATE;0newcoverage' if p['status'].startswith('DUPLICATE') else 'DEFERRED;not tested'
    proposalrows.append(f"|{p['id']}|{p['persona']}|{p['label']}|{p['price_machine_minutes']}|{result}|")
numericalrows=[]
for s in eye['candidates']:
    numericalrows.append(f"|{s['candidate']}|4/4|0/16|100%|0/{s['eye_entries']}|0/{s['null_entries']}|1|0.0025|")
report=f'''# Marathon 79 — step 1044

**No readable Eye text appeared.** Four crib-free finite key priors pass their planted legality pilots and are empty on all nine Eye Messages. Matched structural nulls are equally empty: every exact paired p-value is **1**, against the frozen strict threshold **0.0025**. There are no survivors to admit a naming consumer, exposed naming pilot, fresh owner gate or survivor-only Eye decode. The puzzle remains unsolved; these results close only the four finite naming menus under the fixed A27 A4/959 framing.

Start **2026-11-05 01:47:32 UTC**; closeout snapshot **{now.strftime('%Y-%m-%d %H:%M:%S UTC')}**. Measured awake time is **{minutes:.3f} minutes**, conservatively charged **{charged:.3f} machine minutes** including a two-minute final Git allowance, under the 220-minute machine and four-hour awake ceilings. All stage deadlines are met; Stage4 is conditionally unadmitted. One numerical child runs at a time, with thread pools fixed to one; no helper remains. The 20-minute closeout allowance is available and not exhausted. No subagents are used.

The attack leverage is a small **complete-key prior derived from already-public message lengths**, rather than guessed opening text. All nine full bodies constrain each key. Each recipe defines a glyph-to-initial-chart-site bijection; P1 receives that complete naming and enumerates every729 x,k pair with the last two keyword coordinates fixed zero. It receives **zero plaintext letters**, no opening menu, language model or speculative naming branches. No token sequence, opening or body plaintext is selected from a corpus. The intended decode consumer was the unchanged1019 P1,300seconds under that candidate domain; any actual decode still required the exposed-parent and fresh owner gates.

RINGHEAP uses a Cartesian tree of length-based priorities; FERRERS uses a ragged column reading; TIDALPRUFER uses a tree generated from consecutive length differences; ENDWEAVE interleaves alternating row ends. Their exact formulas and32nominal configurations are frozen in PROPOSALS1044 and the hash-pinned model source. RINGHEAP has six exact within-menu naming aliases, merged for Stage3 to26unique entries; the others have32each. These are restricted key hypotheses for an existing puzzle mechanism, not new cipher-family exclusions. The lengths and isomorph facts were already public all-nine information, so they supply no fresh independent structural evidence or mod101 explanation.

The full persona search hashes and searches IDEAS plus every earlier notes/*MARATHON* file. The unused occupation stems are dendrochronologist, dental ceramist, hydrographic surveyor and campanologist. There are twelve proposals, **seven scoped NEW and five EXTENSION**, with four kept, **three NEW**. NEW means the exact finite recipe is absent from that local review; the general ideas of key priors, tree routes, transpositions and non-prose sources have precedents. Nearest prior rows, concrete decode tests, pilots, null laws and prices are recorded individually. Selection uses the frozen plausibility/price ranking. Common initial offsets are removed by1039's gauge proof, and the affine difference proposal is removed as the tested930/933 C1 mechanism; neither gets a repeated test or new credit.

|Proposal|Persona|Scope|Estimated machine minutes|Outcome|
|---|---|---|---:|---|
{chr(10).join(proposalrows)}

Stage0 pins the1019 P1 binary/source,1031 CL portfolio, rebuilt1037 independent checker,1033/1036 native census/physical machinery,1034 propagation-only mode,959 framing/null builder,1030 null law,1011 certificate checker,1023 grader and core751 isomorph clauses. Existing P1 and CL binaries are copied exactly; the missing1037binary is rebuilt locally from its pinned source. The compiled P1 inclusion matches the task-owned pinned engine copy byte-for-byte. Two unused Python wrapper files are separately pinned in PINS_SUPPLEMENT1044 at closeout; they are not claimed as Stage0 pins or scientific dependencies.

The corrected freshness audit covers **913 file/ref records,234unique committed metadata blobs and289explicit source/book/used-ID fields**, across all15lane heads and fetched origin/main. It covers1004 and1006–1043 except1009, which has no committed source manifest. Corrected1035 protected-namespace exclusions are applied by Git before filename discovery or content access. PG57210/57211/57212/57215 are English, unmentioned in the audited metadata, reserved and **unplanted**. All books in1034,1041,1042 and the explicit prohibited English lists are excluded through the collected IDs. Exposed PG56600/56601 supply pilots; they are reused public books, not fresh gate books.

Controls compare **48complete reduced sets** at7cards/3letters,12per kept candidate, over32candidate namings and all9keyword pairs. A separate physical oracle enumerates every7!naming at each root before applying the complete prior. Production/reference recipe construction agrees at7and83cards for **256configurations**. Eight brute-selected recipe faults (order versus inverse and last-two-site corruption in every recipe) and two shared action-consumer faults (inverse pull and shifted letter) are sensitive and caught. The independent physical action construction matches all19,683full-size action rows plus27tiny rows exactly. The36uncorrupted reduced truths survive;12tail-corrupted reduced cases are also included. These are complete finite tests for the supplied finite naming domains, not free-naming recovery controls.

Each candidate then gets four newly generated parents on the exposed public books, for **16parents/16,432characters**, with the correct9lengths, all36opening forks, all83labels and no doubles. Each contains18copied34-letter source-span pairs; **288/288ciphertext pairs are isomorphic**. The actual native detector matches an independent exhaustive detector on every parent, finding20–36protected blocks. The source is stitched normalized public prose with disclosed seams, not continuous-document sampling. Four parent-conditioned nulls per parent give **64nulls**; all certificates pass with no redraw. The unknown recipe index and x,k are not revealed to the counter; it receives the entire finite domain. Nulls count first, and parent/null outputs are hash-sealed before answer-file grading. The controller generated answers and shares a filesystem, so the separation is procedural, not OS-enforced blindness.

Pilot PASS means truth survival in at least3/4parents and either median wrong-configuration kill at least80% or packet-level null survival at most25%. Wrong configurations are all other complete(s,d,x,k)tuples, excluding exact same-q/same-word aliases. Every retained candidate has4/4truths,0/16null packets and100%median wrong-key kill. Legality/supplied-key survival is **zero owner recovery-gate credit**; no readability judge is used.

|Candidate|Pilot truth|Pilot null|Median wrong-key kill|Eye surviving entries|Null surviving entries|Exact paired p|Strict threshold|
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(numericalrows)}

Each per-candidate Eye protocol is committed and pushed before the first actual payload read. The959packet is authenticated in Stage3 only. Its18detected blocks agree between native and independent detectors. **All488null entries are counted, hash-sealed and pushed before any Eye count.** Null seeds are1044900000+4j+i, j0..121,i0..3. The unchanged1030/947/759 law preserves lengths, all83labels, no doubles, per-body histograms, all36exact opening forks, fixed borders and a common permutation on every detected isomorph block; at least30total and10%free positions change. Null construction is feasibility-conditioned, without a mixing guarantee.

Stage3 counts **122unique Eye naming entries/88,938roots** and **488matched-null entries/355,752roots**. Every native call finishes without a cap. Each entry is a full1027-position legality test; counts and keyword IDs are the only scientific output. The primary exact paired test uses the predeclared i=0 null per unique naming, one-sided binomial discordance/McNemar tail. The other three nulls remain controls, rather than four independent copies of the same Eye. All pairs tie dead, giving p=1 exactly. The configuration-level calculation uses the stipulated paired exchangeability model; shared Eye data do not become independent message samples. No statistical SIGNAL occurs.

A separately compiled physical-position checker rechecks **20dead Eye and20dead null entries per candidate**, all729roots each, plus every survivor (none): **160packets/116,640roots**, all agreeing. Stage4 is NOT_ADMITTED_NO_EYE_SURVIVORS. There are zero P1/CL naming calls, zero exposed naming recovery trials, zero owner-gate calls/plants and zero Eye naming runs. All four gate books remain reserved. GATE1044 is not created because no gate runs.

RECOUNT1044 authenticates **54native process calls,9,740packets and2,485,260root visits**. The tiny physical brute calls visit220,631,040complete naming tuples, mostly rejected immediately by supplied naming restrictions; this is not a legal-key count. Measured native CPU/wall totals are21.440/27.746seconds; the conservative machine charge above also includes source work, builds, audit, documentation and Git. Six compiler calls include three1037rebuilds across Stage0 corrections and three Stage2builds. All54outputs revalidate as complete ROOT_CENSUS, with zero language evaluations, speculative naming branches or emitted keys. Historical pins are unchanged. All552synthetic/Eye-parent null certificates pass. All **{len(rows)}generated files/{sum(x['bytes'] for x in rows):,}bytes** are sealed in GENERATED_MANIFEST1044;{inherited}Eye-payload hashes are inherited from their Stage3creation receipts, without reopening those payloads at closeout.

Administrative qualifications are preserved in SCOPE_AUDIT1044. Initial filename-only discovery over results with finite basename globs was broader than the exact-path discovery rule; it opened or hashed no scientific payload, private fixture, protected metadata or historical answer. An unsupported ls-tree glob call failed before returning names. An unanchored exclusion then incorrectly yielded zero audit records: that snapshot and its invalid freshness claim remain in INITIAL_RETAINED receipts and earn no credit; the corrected audit finishes before any plant. A first pilot controller missed an exported validation function and stops before any pilot numerical output; the same frozen seed is replayed after the import fix, with no tuning or regrading. No scientific stage is externally blocked. These corrections do not create extra independent plants or success credit.

Owned files are scripts/m79_1044_*, this result directory, this note and notes/pending/step1044_IDEAS_ROWS.md. The pending file contains the two-sentence plain-English handoff and one Tier1row per proposal. Shared IDEAS, README, AGENTS and research-map files are not edited, and no map build is run. There is no private-fixture or historical-answer access, other-clone write, protected running-job intervention, game/account/login/contact/external research post, global install, unrelated-process action, system/power setting or event-log access. Temporary files, caches, executables and bulk data remain task-local and ignored. Git push is the instructed repository delivery.

Stage checkpoints: valid Stage0 c1d5da0f6; proposals9d2b990f5; controls/pilotsc871ab5cc; Eye protocols46f54b178; null seal573af4d23; Eye counts/replay20f4feb5e; Stage4stop952ac977c. Final closeout runs staged artifact-budget, whitespace, owned-path and Python syntax checks, then commits and pushes. Regeneration commands, exact file hashes, dependencies and seed formulas are in the manifest and scripts; the populated single-use Eye stage must not be rerun.

NEXT: Build and pilot a reverse A4/CL consumer for shared unnamed terminal symbols, with transported final decks and no opening crib.
'''
def polish(text):
    # Prose only: preserve paths in backticks and exact commit identifiers.
    for path in ['scripts/m79_1044_*','notes/pending/step1044_IDEAS_ROWS.md','notes/*MARATHON*']:
        text=text.replace(path,'`'+path+'`')
    for prefix,key in [('proposals','9d2b990f5'),('controls/pilots','c871ab5cc'),('protocols','46f54b178'),('Stage4stop','952ac977c')]:
        text=text.replace(prefix+key,prefix+' '+key)
    protected={}
    def hold(m):
        key='@TOKEN'+chr(65+len(protected)//26)+chr(65+len(protected)%26)+'@';protected[key]=m.group(0);return key
    text=re.sub(r'`[^`]*`|\b[0-9a-f]{9,40}\b',hold,text)
    text=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',text)
    text=re.sub(r'Stage([0-5])',r'Stage \1',text)
    text=re.sub(r'([,;])(?=[A-Za-z])',r'\1 ',text)
    text=re.sub(r'(?<=[A-Za-z%])([,;])(?=\d)',r'\1 ',text)
    text=re.sub(r'([A-Z]\d),(\d)',r'\1, \2',text)
    text=re.sub(r'(?<=[%!])(?=[a-z])',' ',text)
    text=text.replace('newcoverage','new coverage').replace('threshold.0025','threshold 0.0025').replace('exact p 1','exact p=1')
    for key,value in protected.items():text=text.replace(key,value)
    return text
(ROOT/'notes/MARATHON79_20261105.md').write_text(polish(report))
pending=ROOT/'notes/pending/step1044_IDEAS_ROWS.md'
pending.write_text(polish(pending.read_text()).replace('``','`'))
for p in (ROOT/'scripts').glob('m79_1044_*.py'):compile(p.read_text(),str(p),'exec')
for p in [*R.glob('*.json')]:read(p)
def allowed(path):
    return path.startswith(('scripts/m79_1044_','results/marathon79_1044_20261105/')) or path in ['notes/MARATHON79_20261105.md','notes/pending/step1044_IDEAS_ROWS.md']
history=subprocess.check_output(['git','log','--format=%H','--grep=^Step1044 Marathon79:'],text=True).splitlines();owned=set()
for commit in history:
    names=subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',commit],text=True).splitlines()
    assert all(allowed(p) for p in names),(commit,names)
    owned.update(names)
changed=subprocess.check_output(['git','diff','--name-only'],text=True).splitlines()
assert all(allowed(p) for p in changed),changed
write(R/'VALIDATION1044.json',dict(status='PASS',own_commits_audited=len(history),owned_paths=len(owned),shared_ledgers_modified_by_own_commits=False,python_syntax='PASS',compact_json='PASS',all54numerical_output_seals='PASS',artifact_budget='Required checkpoint check immediately follows; commit occurs only on pass',no_eye_payload_read_in_closeout=True))
clock('stage5_complete_before_final_push',measured_minutes=minutes,conservative_machine_minutes=charged,generated_files=len(rows))
checkpoint('final readable report and owned-path validation')

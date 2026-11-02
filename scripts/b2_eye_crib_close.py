"""Compact frozen-menu delivery, explicit admission stop, report and handoff."""
from b2_eye_crib_common import *

def compact():
 z=read(R/'MENU.json');rows={};kindbits={'sentence':1,'paragraph':2,'chapter':4,'letter':8}
 for A,entries in z['alphabets'].items():
  rr=[]
  for e in entries:
   ps=[]
   for p in e['provenance']:
    if p['kind']=='template':ps.append(['T',p['template']])
    elif p['kind']=='well_known_formula':ps.append(['F',p['index'],p['phrase']])
    else:ps.append(['B',p['book'],p['raw_offset'],sum(kindbits[x]for x in p['kinds']),p['frequency']])
   rr.append([e['crib'],ps])
  rows[A]=rr
 obj=dict(schema='alphabets[A] is ordered [literal sixgram, provenance[]]; T=template ID,F=formula index/wording,B=book/body-raw offset/kind bitmask(sentence1 paragraph2 chapter4 letter8)/sixgram frequency. Body-raw offsets are relative to text after Gutenberg START marker, before normalization.',formula_source='Predeclared conventional wording; a hypothesis, not a quotation-based provenance claim',alphabets=rows,statistics=z['statistics'],templates=z['templates'],full_menu_sha256=sha(R/'MENU.json'),personas=z['personas'],proposed=z['proposed'],kept=z['kept'],new_kept=z['new_kept'],dropped=z['dropped'])
 (R/'MENU_COMPACT.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n');assert (R/'MENU_COMPACT.json').stat().st_size<1024*1024
 # Original MENU.json remains at the frozen path with unchanged bytes. The
 # full pretty-printed provenance is local bulk; compact receipt retains every
 # literal guess and every recorded provenance field without changing the menu.
 (R/'.gitignore').write_text('/MENU.json\n')
 write(R/'SOURCE_METADATA_CORRECTION.json',dict(book=13920,frozen_title='Rautatie',actual_raw_title=re.search(r'^Title:\s*(.*)',(G/'pg13920.txt').read_text(),re.M)[1].strip(),impact='Title-only correction. Actual pinned source bytes/book ID/language, menu, controls and frozen files remain byte-identical.',offset_clarification='MENU raw_offset counts from just after Gutenberg START marker; not the untrimmed downloaded file.'))
 write(R/'MENU_DELIVERY.json',dict(full_menu_path='results/b2_eye_crib_20261102/MENU.json',full_menu_sha256=sha(R/'MENU.json'),full_menu_bytes=(R/'MENU.json').stat().st_size,compact_menu_path='results/b2_eye_crib_20261102/MENU_COMPACT.json',compact_menu_sha256=sha(R/'MENU_COMPACT.json'),compact_menu_bytes=(R/'MENU_COMPACT.json').stat().st_size,reason='1MiB committed results blob limit. Frozen original stays ignored in place; every ordered guess/provenance field is committed compactly. No post-freeze menu or order change.'))

def admission_stop():
 checkpoint('stage3_admission_before');controls=read(R/'CONTROLS.json');assert not controls['eye_admission']
 per={str(A):dict(M=4096,OPEN_6=dict(attempted=0,resolved=0,admitted=0,capped=0,unrun=4096,resolved_fraction=0),OPEN_SHARED_6=dict(attempted=0,resolved=0,admitted=0,capped=0,unrun=4096,resolved_fraction=0),rejection_depths='NOT_MEASURED: Eye input not opened')for A in [27,30]}
 write(R/'EYE_STATUS.json',dict(label='FAILED_CONTROL',additional_label='INCOMPLETE',reason='Mandatory literal Eye-matched null construction not certified. The available919/904 operation produces nulls conditional on synthetic parent histograms/openings/isomorphs. Substituting them would weaken the requested control. Generating literal target-conditioned nulls from the ordered committed Eye input would violate the instruction to open that input only after controls pass. No authenticated separate target-histogram/fixed-opening conditioning artifact is an input to the frozen run.',raw_eye_file_reads=0,raw_eye_hashes=0,single_authorized_eye_run_consumed=False,alphabets=per,labels=dict(EYE_MENU_EMPTY=[],EYE_CANDIDATE=[],B2_UNFIT=[],FAILED_CONTROL=['literal Eye null matching/admission'],BUILD_BLOCKED=[],INCOMPLETE=['stage3 all Eye entries unrun','stage4 Eye zero-entry audit unrun']),blocker_type='Rule forbids obtaining missing target-conditioning values from raw Eye before the control gate',synthetic_control_outcome=controls['alphabets']))
 checkpoint('stage3_admission_stopped',raw_eye_reads=0,eye_entries_attempted=0,reason='literal_null_matching_uncertified')

def run():
 checkpoint('stage4_closeout_before');t=time.monotonic();compact();status=read(R/'EYE_STATUS.json');controls=read(R/'CONTROLS.json');recheck=read(R/'RECHECK.json');assert recheck['passed'];menu=read(R/'MENU.json');freeze=read(R/'EYE_FREEZE.json');assert sha(R/'MENU.json')==freeze['menu_sha256']
 # Recheck compact receipt against frozen literals and all provenance.
 cp=read(R/'MENU_COMPACT.json')
 for A,entries in menu['alphabets'].items():assert [e['crib']for e in entries]==[e[0]for e in cp['alphabets'][A]]
 timings=read(G/'timing_rows.json');depth={}
 for A in [27,30]:
  rr=[]
  for i in range(4):rr.extend(json.loads(x)for x in (G/f'control_outputs/null_{A}_{i}.jsonl').read_text().splitlines())
  depth[str(A)]=dict(entries=len(rr),zero_route_labels=sum(not r['labels']for r in rr),keyword_stage=sum(bool(r['labels'])for r in rr),median_warmup_labels=float(np.median([len(r['labels'])for r in rr])),median_words=float(np.median([r['tested_words']for r in rr])),eyes=None,scope='Search-stage counts on synthetic diagnostic nulls; not exact per-character rejection depths and not a literal Eye null comparison.')
 write(R/'REJECTION_STAGES.json',depth)
 charge('stage4_compact_delivery',time.monotonic()-t);charge('administrative_reserve_inclusive',120.,basis='Conservative extra charge for task-owned file/shell/checkpoint/metadata work outside timed numerical stages; one worker only.')
 machine=used()/60
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p)))
 manifest.append(dict(path='MENU.json',bytes=(R/'MENU.json').stat().st_size,sha256=sha(R/'MENU.json')))
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(p['bytes']for p in manifest),full_menu_hash_unchanged=True))
 co=controls['alphabets'];table=[]
 for A in [27,30]:
  c=co[str(A)];table.append(f"|{A}|{c['null_entries']} / {c['null_entries_with_keys']}|{c['exact_plants']}/2; {c['correct_characters']}/2054|{c['wrong_entries']} / {c['wrong_entries_with_keys']}|{c['faults_passed']}/{c['faults']}|{c['caps']}|")
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 note=f'''# B2 Eye crib menu / Marathon58 B2 half — step921, lane2

Only known synthetic public-book controls yielded readable text. **FAILED_CONTROL at literal Eye-null admission; INCOMPLETE for the Eye run. No Eye ciphertext was opened, hashed, searched or decrypted.** The single authorized Eye run is unused. This is not EYE_MENU_EMPTY, B2_UNFIT, a B2 exclusion or a recovery claim.

Start **{START.isoformat()}**; report checkpoint **{now.isoformat()}**, {elapsed:.3f} seconds awake of12600. UTC elapsed is charged as awake on this never-sleeping Mac. Conservative machine charge **{machine:.3f} minutes of70**, one computing worker/thread throughout, no subagents or persistent helpers. CLOCK.jsonl checks each entered stage and checkpoints; MACHINE.jsonl accounts builds, replay, pilot, control search, independent check and120s extra administration reserve. No time cap was hit.

## Stage0: pins, replay and actual control scope

PINS.json hashes919 CRIB_MODE.md/GATE.md/search919.cpp/check919.cpp;898 encoder/native/checker;904 plan/filler/kernel/discoverer and native kernel;902 books/normalizer;917 v3 at exact SHA `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69`. Native sources rebuilt unchanged. One919 gate plant and its paired null regenerated from public source and replayed: **exact canonical packet/output bytes and deterministic coverage fields**, one planted key/all1027 characters/full nine-body physical re-encryption, null zero keys, no caps. Timing fields are inherently variable and excluded from byte equality. No reproduction failure; BUILD_BLOCKED is empty.

Four919-style synthetic Eye-framed nulls per alphabet were built with unchanged904. They have the nine lengths and opening tree, and the kernel preserves each **synthetic parent's** histogram, fixed openings and discovered isomorph blocks. They do **not** certify matching the actual Eye histogram or all actual Eye isomorph blocks. NULL_INPUTS.json says this explicitly. These packets are retained as diagnostics, never relabelled literal Eye-matched controls.

The mandatory Stage0 literal null construction is therefore **incomplete**. The frozen inputs contain no authenticated separate nine-body target histogram/fixed-opening conditioning artifact. The unmodified904 null API requires an ordered parent ciphertext plus mask/fixed values. Obtaining those missing values from data/derived/messages.json before controls pass is forbidden by this task's Stage3-only access rule. No source-code or source-package failure prevents compilation; the blocker is the input/access rule. The available synthetic null cannot silently replace the requested target-conditioned null. Further work below is independent pre-Eye preparation, not a passing Stage0 or Stage2 admission certificate.

The32 public sixgrams/alphabet timed on those diagnostic nulls had median OPEN_6 costs **{read(R/'COST.json')['medians']['27']:.6f}s / {read(R/'COST.json')['medians']['30']:.6f}s**. The specified candidate sizes4096/2048/1024/512/256 select **M4096 per alphabet**, largest allowed. Joint menu/null/positive forecast plus240s positive reserve is **{read(R/'COST.json')['forecasts'][0]['seconds']/60:.3f} machine minutes**, below55. Because timing uses synthetic conditional nulls, this is a planning result, not a literal Eye-null validation.

## Stage1: frozen menu

**16 proposed forms,12 kept,8 narrowly new,4 dropped; four new reasoning perspectives of one executor.** Customs clearance clerk, harbor quarantine recorder, monastic chapter rubricator and estate probate scrivener replace previously used generic ship-log/runo/alchemical roles. Exact semantic forms/literal sixgrams are the novelty claim; generic templates/paired records/ritual formulas are prior work (911,912 EW_PREFIX,M52,904). All12 kept forms have concrete A27/A30 E1 six-character openings and witnesses passing all36 public tree equalities and exact forks (864 checks). The four drops break root2 or the cross-pair24/20 branches. MENU.md and MENU_COMPACT.json record every kept/dropped row and nearest prior.

Each alphabet has **4096 distinct guesses**, randomized with seed921020000+A, charge **log2 M=12bits** each; the bilingual union has8192 entries and13bits if treated as a single menu. The frozen key class remains41.261916/42.173935 nominal bits; no recovered-bit or weight claim follows. Literal OPEN_6 is side information, not ciphertext-only decoding. OPEN_SHARED_6 is exact filtering of the exhaustive OPEN_6 full-decryption superset, unchanged919; copied headers do not multiply independent information.

Public starts from sentence/paragraph/chapter/letter boundaries in PG1400/1342/5186 and11940/13920/7000, plus predeclared conventional formulas, fill the rest by frequency and lexical ties. All book IDs are disjoint from902 T/C/H/P and919. Raw/normalized source hashes and exact boundary offsets are retained. SOURCE_METADATA_CORRECTION.json corrects frozen PG13920's human title from Rautatie to **Kevät ja takatalvi**, without changing source ID/bytes/menu/results; offsets are relative to the Gutenberg body after START, before normalization. The two new positive plants/A use1400/1342 and11940/13920 after the freeze. No in-game Noita text was used.

EYE_FREEZE.json timestamp **{freeze['utc']}**, before new control plants or any raw Eye access; MENU.md SHA `{freeze['menu_md_sha256']}`, full MENU.json SHA `{freeze['menu_sha256']}`. Full pretty-printed MENU.json is4.8MiB and stays ignored at its frozen path. The committed compact receipt preserves every ordered guess, every provenance field and all templates under1MiB; MENU_DELIVERY.json records both hashes. This storage compaction changes no frozen bytes or menu settings.

## Stage2: diagnostic menu-sized controls

All12 packet outputs (3076 search rows) sealed before answer grading. Per positive plant:255 frozen-menu wrong entries plus the true opening inserted at a random position, then one separate919 position5-character fault. Per null: independently seeded256-entry sample from the frozen menu. No score or readability filter enters search.

|A|Null entries / entries with keys|Exact positive plants / characters|Wrong entries / entries with keys|Faults rejected|Caps|
|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Every true entry alone admits exactly the planted key; each full1027-character text re-encrypts all nine bodies. No wrong/fault/null entry admits a key. These successful synthetic checks are **not** the required literal Eye-matched null gate: the framing audit fails that admission condition, so Stage3 is stopped. Readability v3 is not used to rescue admission.

## Stage3 and Stage4 scope

**Eye attempted/resolved/admitted: A27 OPEN_6 0/0/0 of4096; OPEN_SHARED_6 0/0/0 of4096. A30 identical. Resolved fraction0% in both alphabets/shapes; all entries unrun, none declared zero or capped.** No candidate decryption exists to quote. A27 v3 acceptance and Finnish report-only word-hit comparison are empty; no null decryption exists either. Eye rejection depths are unavailable, so B2_UNFIT has no support. REJECTION_STAGES.json retains diagnostic null warmup/full-key stage counts, explicitly not a target comparison or per-character depth distribution.

checker898 independently re-encrypts all4 admitted synthetic keys and recounts every serialized search/menu row. check919 independently rebuilds warmup survivor sets and combinatorial coverage on64 random diagnostic null zero entries per alphabet (128 total), not Eye zeros. All pass; all8 synthetic null histogram/fixed/isomorph preservation checks pass. The requested64 Eye-zero-entry audits/A are **unrun** because no Eye run was admitted; rejected keyword paths are not independently re-exhausted by this warmup audit. RECHECK.json discloses these limits.

Labels: EYE_MENU_EMPTY empty; EYE_CANDIDATE empty; B2_UNFIT empty; FAILED_CONTROL = literal Eye-null matching/admission; BUILD_BLOCKED empty; INCOMPLETE = Stage0 literal-null construction, Stage2 target-null certification, all Stage3 Eye entries and Stage4 Eye-zero audit. The98% plus proven-equivalence rule is unchanged; no new owner-gate or signal credit.

PREPARATION_REPAIR.json preserves two pre-freeze harness fixes (duplicate A in timing-row serialization; preserving the sixth-character separator after normalization). They affect no frozen output. No916/918/920 scientific outputs or small_key_gate long-job clone were used; dependency sources and exact public902 text paths in lane3 were read-only. No private fixture, broad scratch search, historical Eye answer, game/save/Steam/login, package/global install, external post/contact, unrelated-process intervention, system/power setting or event-log access. All writes remain in authorized step921 paths; shared ledger/map/README/AGENTS are untouched. Artifact budget and own-files commit/push finish delivery.

NEXT: Export an authenticated framing-only Eye null-conditioning artifact (nine histograms, fixed opening values and isomorph constraints), then certify literal904 null construction before using this unchanged frozen menu.
'''
 (ROOT/'notes/B2_EYE_CRIB_MENU_20261102.md').write_text(note)
 pending='''# Step921 pending Tier1 rows — lane2

Only known synthetic public-book controls yielded readable text; no Eye input was opened or searched. Marathon58 froze4096 openings per alphabet, but literal Eye-matched null admission was not certified, so the single authorized Eye run remains unused.

|ID / Tier|Hypothesis / menu|Result|Label / scope|
|---|---|---|---|
|921-B2 /1|Frozen OPEN_6 / OPEN_SHARED_6 menu4096 per alphabet,12bits each|Synthetic controls/A:2/2 exact1027-character plants,0/510 wrong,0/1024 null,2/2 faults rejected,0caps. Eye attempted/resolved/admitted0/0/0 in each shape/A.|FAILED_CONTROL at literal Eye-null matching; INCOMPLETE,0% Eye entries resolved. No B2 exclusion, readable unknown text or weight/gate credit.|
|921-forms /1|Four new perspectives;16 forms,12 kept,8 narrowly new,4 drops|Customs/health/exemplar/bequest forms pass36 exact tree/fork relations each/A; independent dates, universal6-title, universal24-invocation and pair-only headers dropped.|Frozen literal form hypotheses only; source-format novelty, no new cipher mechanism.|

Report: [B2_EYE_CRIB_MENU_20261102](../B2_EYE_CRIB_MENU_20261102.md). Receipts: results/b2_eye_crib_20261102/. The904 kernel preserves synthetic-parent histograms/isomorphs; it is not a certificate of literal Eye-matched controls. No Eye run or second menu was attempted.

NEXT: Export an authenticated framing-only Eye null-conditioning artifact, then certify literal904 null construction before the unchanged frozen menu is used.
'''
 (ROOT/'notes/pending/step921_IDEAS_ROWS.md').write_text(pending)
 (R/'REPRODUCE.md').write_text('''# Step921 reproduction and stop scope

Python3.12: /Users/vycdev/eyeloop/venv/bin/python; clang++ C++17 -O3 -dynamiclib; native source919/check919 unchanged; all numerical thread pools1. Task temporary/cache directories under generated/. No installs.

In fresh owned storage, with the same source pins and read-only lane3 public text paths: run scripts/b2_eye_crib_prepare.py, scripts/b2_eye_crib_menu.py, scripts/b2_eye_crib_controls.py, scripts/b2_eye_crib_check.py. Then call b2_eye_crib_close.admission_stop() and b2_eye_crib_close.run(). The existing frozen run refuses to overwrite freeze or search outputs. Timings vary; deterministic result fields and complete canonical gate packets must reproduce. EYE_FREEZE.json records seeds, source/model/protocol pins, menu order, caps and required admission; MENU_COMPACT.json commits all literal entries/provenance. Full MENU.json stays byte-identical at the ignored frozen path. Reproduction of exact byte formatting uses the menu generator and pinned raw public source bytes; source SHA mismatch must stop rather than silently substitute a changed download.

This is a stopped pre-Eye experiment. The diagnostic synthetic nulls do not meet the literal target-conditioning requirement. There is deliberately no raw-Eye entry point or authorized execution/resume command in this delivery. No Eye zero/candidate/depth/readability result follows from the saved synthetic controls. New owner direction and authenticated framing-only null-conditioning inputs are needed before that admission can be reconsidered, with the menu unchanged.
''')
 write(R/'CLOSE.json',dict(label=status['label'],additional_label=status['additional_label'],machine_minutes=machine,awake_seconds=elapsed,utc=now.isoformat(),raw_eye_reads=0,eye_run_consumed=False,M_per_alphabet=4096,control_searches=3076,independent_check_passed=True))
 checkpoint('stage4_complete_and_report',label=status['label'],machine_minutes=machine)
if __name__=='__main__':
 if len(sys.argv)>1:globals()[sys.argv[1]]()
 else:run()

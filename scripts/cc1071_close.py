"""Lane1 ledger fold, compact report, reproducibility manifest and checks."""
from cc1071_common import *
NEXT='Test three-body corroboration of copy cores on fresh synthetic plants, targeting false whole windows before any further Eye use.'
def fold():
    ledger=ROOT/'notes/IDEAS.md';content=ledger.read_bytes();rows=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- step1071-fold {p.name} sha256:{h} -->\n'.encode()
        assert marker not in content
        content+=b'\n\n'+marker+f'## Delivered handoff — {p.stem}\n\n'.encode()+raw
        if not raw.endswith(b'\n'):content+=b'\n'
        assert raw in content;rows.append(dict(path=str(p.relative_to(ROOT)),bytes=len(raw),sha256=h,exact_payload_preserved=True))
    ledger.write_bytes(content)
    for row in rows:(ROOT/row['path']).unlink()
    old=read(R/'LEDGER_FOLD1071.json') if (R/'LEDGER_FOLD1071.json').exists() else dict(files=[])
    old['files']+=rows;old.update(status='PASS',step1064_delivered=any('1064' in p['path'] for p in old['files']),step1070_delivered=any('1070' in p['path'] for p in old['files']),policy='Exact UTF8 bytes embedded in IDEAS and SHA256 retained before deleting delivered handoff. Other result trees and long-job paths untouched.')
    write(R/'LEDGER_FOLD1071.json',old);return rows
def document():
    clock('stage5_document_before');fold();fresh=read(R/'FRESH_RESULT1071.json');t=fresh['pooled'];eye=read(R/'CORES1071.json');count=read(R/'RECOUNT1071.json');res=read(R/'RESERVATIONS1071.json');dev=read(R/'CERTRULE1071.json');p=dev['selected']['pooled'];names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    table=[]
    for h in eye['passages']:
        q=h['core'];o=h['original'];original=f'{names[o["i"]]}[{o["s"]}:{o["t"]}] → {names[o["j"]]}[{o["u"]}:{o["v"]}]'
        core=f'{names[q["i"]]}[{q["s"]}:{q["t"]}] → {names[q["j"]]}[{q["u"]}:{q["v"]}]' if q else 'dropped: shorter than24after trimming'
        table.append(f'|{h["passage"]}|{original}|{core}|')
    groups=[]
    for group in [['RAIL3','SD_SWAP'],['A4'],['AFFINE83','DIHEDRAL83']]:
        rows=[r for r in fresh['rows'] if r['kind']=='plant' and r['family'] in group];a=sum(r['false_positions'] for r in rows);b=sum(r['certified_positions'] for r in rows);c=sum(r['kept_true_copy_positions'] for r in rows);d=sum(r['true_copy_positions'] for r in rows)
        groups.append(f'|{" / ".join(group)}|{a}/{b} ({100*a/b:.4f}%)|{c}/{d} ({100*c/d:.4f}%)|{sum(r["false_windows"]==0 for r in rows)}/4|{sum(r["false_windows"] for r in rows)}|')
    report=f'''# Copy cores — step1071, lane1

**CORES_WEAK. No readable Eye text appeared.** Four of18Eye passages survive the frozen trim as diagnostic candidates. They are not certified plaintext copies. The fresh rule fails its whole-window criterion, so Stage3b and Stage4 are not admitted: all12conditional refutations and the additive Z/83 test remain **STILL_CONDITIONAL**, with zero new joint-solver calls or request drafts.

Start **2026-11-05T13:03:05Z**. CLOCK1071 charges every elapsed UTC second as awake/machine time; one numerical worker and one library thread, no concurrent numerical helper. The stricter ceiling is200minutes including15for closeout. Stage0 ends at4.170minutes; the final Stage1 freeze at6.044; fresh outputs seal at6.771; fresh grading ends at7.036; Stage3 ends at7.836. Work stops at the declared weak branch without using the remaining budget for another experiment.

## Pins, reservations and synthetic-only development

[PINS1071](../results/copy_cores_1071_20261105/PINS1071.json) pins core751, the independent1065detector, the1065generator, MAPS/UNSOUND_WITNESSES/DETECTOR_RATE/MATCHED_NULL_RATE/ROBUSTNESS1065, and the962/964SMT/native/geometry sources. The933packet SHA is recorded from metadata without opening the packet. All frozen pins pass closeout verification.

The corrected1066audit covers1004and1006–1071with explicit `used_ids` and `books` discovery: **{res['audit']['observations']} observations / {res['audit']['unique_blobs']} unique metadata blobs**. The overbroad historical `tolerant` exclusion is narrowed to protected `tolerant_windows_1015`. Protected numeric1045/1050and long-job aliases are excluded before listing. Direct gaps are1015/1045/1050and the not-yet-written own1071reservation; this is no claim to inspect protected contents. Thirty-two English catalogue books were reserved and pushed in588014359before any fresh plant. Fifteen public source files pass language/length/hash checks;12supply Stage2, while3remain unused for the unadmitted Stage4. Source metadata and hashes are in SOURCES1071 and SOURCE_USE1071.

Only the8exposed1065plants, read-only from lane2at their exact sealed paths, develop the rule. The144candidate menu crosses margins2/4/6/8/10/12, minimum lengths12/16/20/24, repeat counts0/2/4and two conflict policies. Initial retention-first selection was pushed in38f5f693c, then corrected **before any fresh plant or generator freeze** to prioritize the requested false-whole-window criterion at>=50%retention. Its exact earlier receipt is preserved as CERTRULE_DEVELOPMENT_V1_1071; no fresh outcome informs this correction. The final CERTRULE1071was pushed indf9e102f4.

**Frozen rule:** trim four positions from each end of every core751window, require at least24remaining positions, and retain only the longest, then richest, then earliest-coordinate member of each connected inconsistent same-pair/same-offset overlap component. There is no extension or Eye-dependent adjustment. On development: **{p['false_positions']}/{p['certified_positions']} false positions ({100*p['false_position_rate']:.4f}%), {p['kept_true_copy_positions']}/{p['true_copy_positions']} retained imposed positions ({100*p['retention']:.4f}%), 7/8plants without a false whole window**. The menu is development evidence, not an independent validation cohort.

Position counts use distinct aligned `(body_i,body_j,source_clock,target_clock)` cells; overlapping detector windows cannot multiply the same position. Each plant has18imposed34-character pair spans,612pair positions. Precision grades every certified cell against actual source equality, including compatible extensions. Whole-window falsehood means at least one unequal source position. Neither a consistent relabelling nor this empirical calibration logically proves source-copy truth or entering context.

## Fresh validation and mandatory stop

The unchanged1065source generator supplies the exact fork tree, lengths and joined-prose copy geometry; it is not conditioned on the literal18Eye coordinates or the49-cell rejoin mask. The cohort is2RAIL3+2SD_SWAP,4leadingA4/A27and2AFFINE83+2DIHEDRAL83. All reset keys are seed-fixed, with no outcome-dependent redraw. Affine/dihedral controls select a legal source-dependent shift so the inverse image of each current reader lies outside the reader bank, proving no doubles for all source pairs. A4uses the independently replayed physical chart; RAIL3/SD_SWAPuse frozen1061actions. Every packet passes all36opening forks, all18planted copy spans, all9lengths and no adjacent doubles.

Four paired nulls preserve exact per-body source histograms, opening forks through the next position, the same family/key/reset and no-double rule, while shuffling post-opening text. They impose no post-opening copies. This is a small feasibility-conditioned calibration, not an exchangeability test or a posterior for Eye copies.

The generator/source freeze was pushed in251d55b28before plants. All16outputs were sealed and pushed inff2b58564before grading. Inputs and answers occupy separate files; this is same-executor procedural sealing, with no independent-human or OS-enforced blindness claim.

|Fresh family|False certified positions|Retained true copy positions|Plants without false whole window|False whole windows|
|---|---:|---:|---:|---:|
'''+ '\n'.join(groups)+f'''
|Pooled|**{t['false_positions']}/{t['certified_positions']} ({100*t['false_position_rate']:.4f}%)**|**{t['kept_true_copy_positions']}/{t['true_copy_positions']} ({100*t['retention']:.4f}%)**|**5/12**|**8/254**|

Fresh thresholds were<=2%false positions,>=50%retention,>=10/12plants without any false whole window, and<=1null window. The nulls emit **0windows across4packets**. Three criteria pass; **5/12misses10/12**, so CORES_WEAK is final. No post-validation rule change, second cohort, algebra screen, K/unknown-key solver arm or queue request follows. Stage4is skipped by the explicit rule, not by missing implementation, source availability or a timeout. Historical962/964caps remain unchanged.

## One diagnostic Eye application

Stage3a reads the exact public933framed cache once, SHA `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`; nine lengths98/102/117/101/136/123/118/119/113,1,027labels,83distinct labels,0adjacent doubles. The source path/bytes are bound in CORES1071. No raw Eye source is opened. The independent and core751detectors agree on all18historical passages, and the frozen rule is applied exactly once. No key, language score, decoder or plaintext fit touches the eyes.

All coordinates are zero-based, half-open; E/W numbers follow public message names.

|Passage|Original window|Frozen result|
|---:|---|---|
'''+ '\n'.join(table)+f'''

The original cliques8/9,10–13and14–16retain8,10and14respectively. The other members already fail the minimum length after trimming, so no remaining inconsistent component needs a tie-break. Passage17also survives. **Critical0is dropped;10and17survive at25characters**, with source equality and entering context still unknown. The four survivors total101pair positions. This is no quality guarantee for those particular passages.

SCREEN_ON_CORES1071records **SKIPPED_CORES_WEAK / STILL_CONDITIONAL** for AQ82,AT82,ABIT82,AQ41,DTRI,S3C7C41,W13C5,SD_TRIT,FOLDMOB,RAILRING,SD_TRIPLE,WALL9and additiveZ83. Components, closure cycles and noncommutation are deliberately not recomputed because Stage3b is forbidden on this branch. No comparison with1070is made; its independent exact finite-machine results do not depend on these copy assumptions and remain unaffected. This task does not re-census any machine or write any1070/1064result or long-job path.

## Independent recount, regeneration and delivery

[RECOUNT1071](../results/copy_cores_1071_20261105/RECOUNT1071.json) separately recomputes every fresh aligned-cell count and checks every detected window with binary equality matrices. It replays all16packets / **16,432characters** using inverse-site motion for11non-A4packets and the independent physical inverse for5A4packets. It confirms **310raw windows,254retained windows,8false whole windows,17false positions,6,033/7,344retained imposed positions**. Detector accounting includes two development passes over the same8packets,16freshcalls and1Eyecall, each with independent-detector agreement; rule calls are2×144×8development,16freshand1Eye. There are0solver/gatecalls and0Eyeplaintext outputs. Recount never reopens the Eye packet or reapplies its rule.

`/Users/vycdev/eyeloop/venv/bin/python scripts/cc1071_regenerate.py --output generated/cc1071/new_replay` regenerates all16synthetic packets and answers in a new owned directory, verifying32sealed file hashes. The performed replay passes32/32and opens no Eye content. Missing public books can be fetched at their exact recorded URL and authenticated. Dependencies are Python3.12standard library, Apple clang++C++17for two detector libraries, Git and Node; no installation. Full source/key/null seeds are in VALIDATION_PLANTS1071, generated files in ignored `generated/cc1071/`, and compact hashes/regeneration details in GENERATED_MANIFEST1071/VALIDATION1071.

Lane1folds all delivered pending rows into IDEASbefore deleting them; LEDGER_FOLD1071retains exact byte hashes and verifies exact payload preservation. Step1064is delivered;1070is folded only if present at close. READMEand existing map nodes reflect this failed copy-premise gate. Required map build/test, Python syntax, whitespace, preservation checks and staged artifact budget are recorded in VALIDATION1071.

Initial filename-only discovery used patterned names under `results/` before the later exact allowlists; that discovery was broader than the repository exact-path guidance. No protected fixture, historical answer or protected long-job content was opened or hashed. All subsequent scientific reads are the named committed metadata, eight exposed development plants, own fresh packets and the single authorized public933cache. No private-fixture/scratch search, game/save/Steam/login, contact/external research post, package installation, other-process intervention or system/power/event-log access occurs. Git pushes are the requested repository delivery. All new files/caches/temporary writes stay in owned repository paths; AGENTSdoes not grow. The98%plus proven-equivalence recovery gate remains unchanged and earns no credit here.

NEXT: {NEXT}
'''
    (ROOT/'notes/COPY_CORES_20261105.md').write_text(report)
    marker='<!-- BEGIN_STEP1071 -->';ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();assert marker not in old
    daily='''<!-- BEGIN_DAILY_STEP1071 -->
## Daily summary — November 5, 2026, step 1071

We tested whether trimming repeated-looking puzzle passages removes their false copied edges.
The frozen rule made 17 false position claims among 6,053 kept positions in twelve new invented examples.
It kept 82.15 percent of the planted copy positions, but only five examples had no false copied window, below the required ten.
Applied once to the public puzzle, it left four of eighteen passages as unproven candidates, dropping passage zero and trimming passages ten and seventeen.
No readable Eye text appeared, and the failed safety check stopped the algebra tests and long solver pricing.
<!-- END_DAILY_STEP1071 -->

<!-- BEGIN_STEP1071 -->
## Step 1071 — Copy-core validation before joint decoding

|Date / tier / ID|Hypothesis and frozen test|Result and scope|
|---|---|---|
|2026-11-05 / Tier 1 / new1587|Ciphertext-only four-position end trim, minimum24, deterministic inconsistent-overlap selection; eight exposed development plants, then12fresh geometry plants and4matched nulls.|UNCLEAR / CORES_WEAK:17/6053false positions(0.2809%),6033/7344retained(82.1487%),only5/12plants false-window-free versus required10;8false whole windows/254cores,nulls0windows. No hard copy proof, exclusion or gate credit.|
|2026-11-05 / Tier 1 / new1574|Apply the frozen rule once and assess critical0/10/17before relabelling refutations or joint price.|Only4/18diagnostic Eye cores(8/10/14/17);0dropped,10and17trimmed to25. All12refutations+additiveZ83STILL_CONDITIONAL; Stage3b/4skipped,0solvercalls,0requestdrafts,0readableEyeoutputs.|

[Report](COPY_CORES_20261105.md) · [Frozen rule](../results/copy_cores_1071_20261105/CERTRULE1071.json) · [Fresh result](../results/copy_cores_1071_20261105/FRESH_RESULT1071.json) · [Eye diagnostic](../results/copy_cores_1071_20261105/CORES1071.json) · [Recount](../results/copy_cores_1071_20261105/RECOUNT1071.json).

NEXT: '''+NEXT+'''
<!-- END_STEP1071 -->

'''
    ledger.write_text(daily+old)
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Copy-core validation is CORES_WEAK. No readable Eye text appeared.**

The frozen trim kept82.15%of planted copy positions with17/6,053false positions(0.281%),but only5/12fresh plants had no false whole window;10were required. Four matched nulls emitted no windows. One public-packet application leaves4/18unproven candidates: passage0drops,10and17shrink to25characters. Relabelling refutations remain conditional, and joint-solver pricing is not admitted.

[Report](notes/COPY_CORES_20261105.md) · [Fresh validation](results/copy_cores_1071_20261105/FRESH_RESULT1071.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: '''+NEXT+'\n')
    mp=ROOT/'data/research-map.json';m=read(mp);summary='Step1071 copy cores: CORES_WEAK;17/6053false positions(0.2809%),6033/7344retained(82.1487%),5/12plants without a false window versus required10,8false windows/254cores,4nulls0windows. One diagnostic Eye application retains4/18passages(8/10/14/17),critical0dropped,10/17trimmed to25. All12conditional refutations+additiveZ83remain STILL_CONDITIONAL; no new screen, solver price, request or readable Eye text.'
    m['updated']='2026-11-05';m['history'].insert(0,dict(date='2026-11-05',summary=summary))
    for n in m['nodes']:
        if n['id']=='joint-passages-v2-ladder':
            n['observed']+=' '+summary;n['limits']+=' Step1071 fails the prerequisite copy-core soundness test; the four diagnostic survivors are not proven source copies. Historical capped solver calls remain UNKNOWN.'
            n['next']=NEXT;n['revisitWhen']='A ciphertext-only copy rule first passes frozen fresh whole-window validation, then the certified-copy solver finishes controlled synthetic pricing.'
            n['evidence'].append(dict(label='Step1071 failed copy-core validation and conditional stop',path='notes/COPY_CORES_20261105.md'))
        elif n['id']=='short-rule-free-naming-crib':
            n['limits']+=' '+summary;n['evidence'].append(dict(label='Step1071 copy-premise qualification for passage-tied decoders',path='results/copy_cores_1071_20261105/FRESH_RESULT1071.json'))
    write(mp,m)
    sources=read(R/'SOURCES1071.json')['books'];used=sorted({c['book'] for c in read(R/'VALIDATION_PLANTS1071.json')['cases'] if c['kind']=='plant'})
    write(R/'SOURCE_USE1071.json',dict(used_ids=used,books=[dict(book=b['book'],role=b['role'],used=b['book'] in used,raw=b['raw'],normalized=b['normalized']) for b in sources],stage4_used_ids=[],sources_selected_before_plants=True))
    clock('stage5_document_complete')
def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1071.json',dict(files=files,regeneration='/Users/vycdev/eyeloop/venv/bin/python scripts/cc1071_regenerate.py --output generated/cc1071/new_replay',scope='Owned generated files only; regenerated synthetic packet/answer bytes match seals; timing/catalogue/audit observations authenticate this run, not future state. No Eye packet cache was copied into owned generated storage.',dependencies='Python3.12standard library; clang++C++17,Git,Node for detectors and delivery.',seeds=read(R/'CERTRULE1071.json')['fresh_design']))
if __name__=='__main__':
    dict(document=document,manifest=manifest,fold=fold)[sys.argv[1]]()

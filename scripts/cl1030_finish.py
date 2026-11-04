import sys;sys.dont_write_bytecode=True
"""Compact final evidence report and lane1 handoff, all conditional branches."""
from cl1030_common import *
clock('closeout_report_start')
c=read(R/'EYE_CENSUS1030.json');power=read(R/'POWER1030.json');rc=read(R/'RECOUNT1030.json');price=read(R/'NULL_PRICE1030.json');fresh=read(R/'RESERVATIONS1030.json');fd=read(R/'FULL_DOMAIN_PILOT1030.json')
assert rc['status']=='PASS'
if fd['status']!='PASS':
 write(R/'GATE1030.json',dict(status='NOT_RUN_FULL_DOMAIN_PREREQUISITE_FAILED',owner_gate_calls=0,gate_books_planted=0,eye_fitted_calls=0,reason='Fresh full-domain pilot needs2/2 within300s; explicit prerequisite stops the owner gate',owner_rule='98% plus proven ciphertext equivalence, at least3/4 fresh positives with matched unreadable controls; unchanged'))
assert(R/'GATE1030.json').exists(),'Required owner gate is incomplete'
gate=read(R/'GATE1030.json')
if gate['status']=='PASS':assert(R/'EYE_SURVIVOR_RUN1030.json').exists(),'Required survivor-only Eye queue is incomplete'
else:write(R/'EYE_SURVIVOR_RUN1030.json',dict(status='NOT_RUN_PREREQUISITE',calls=0,fitted_parent_calls=0,fitted_null_calls=0,language_calls=0,keys=0,reason=gate['status']))
eye=read(R/'EYE_SURVIVOR_RUN1030.json');assert eye['calls']==0
write(R/'REQUEST_DRAFT_1030.json',dict(submitted=False,status='NO_SURVIVORS_NO_FITTING_REQUEST'if gate['status']=='PASS'else'UNQUALIFIED_NO_REQUEST',owner_gate_status=gate['status'],surviving_eye_entries=c['eye_alive'],survivor_receipt=pin(R/'CENSUS_ENTRIES1030.jsonl'),frozen_census=pin(R/'CENSUS_PROTOCOL1030.json'),fitted_eye_calls=0,resume='The complete A27census has no eligible survivor. Do not retry completed entries or frozen capped synthetic calls. Any new fitted campaign requires fresh direction and the applicable frozen gate.',kill_limits='No helper remains; no long-job request submitted.',machine_limit_minutes=240,closeout_reserve_minutes=20))
files=[]
for path in sorted(G.rglob('*')):
 if path.is_file()and path.name!='GENERATED_INVENTORY1030.json':files.append(pin(path))
write(G/'GENERATED_INVENTORY1030.json',dict(files=files))
write(R/'GENERATED_MANIFEST1030.json',dict(inventory=pin(G/'GENERATED_INVENTORY1030.json'),files=len(files),bytes=sum(x['bytes']for x in files),regeneration='REPRODUCE1030.md; no automatic repetition of actual-input work or stopped trials',dependencies='Python3.12stdlib,numpy,scipy,Appleclang++C++17;single-threaded numerical libraries'))
now=datetime.datetime.now(datetime.timezone.utc);minutes=(now-START).total_seconds()/60
write(R/'ACCOUNTING1030.json',dict(start_utc=START.isoformat(),checkpoint_utc=now.isoformat(),awake_minutes=minutes,conservative_machine_minutes=2*minutes,charge='Twice every elapsed second, including two-worker overlap, reasoning, waiting,Gitandcloseout;at most2numerical children',machine_limit_minutes=240,work_cutoff_minutes=220,helpers_remaining=0))
cp=subprocess.check_output(['git','log','--format=%h %s','--','notes/CL_CENSUS_ANNEAL_20261104.md'],text=True).strip()
lines=[]
for i in range(4):
 vals=[]
 for arm in[2,3]:
  r=next(r for r in power['grades']if r['plant']==i and r['arm']==arm);z=r['summary'];vals.append(f"{r['correct']}/1027; {z['seconds']:.3f}s; {z['anneal_evaluations']:,} evaluations")
 lines.append(f"|{i}|{vals[0]}|{vals[1]}|")
frows=[]
for r in fd['grades']:
 ans=read(G/f'answers/{r["name"]}.json');rank=0
 for v in ans['w']:rank=27*rank+v
 frows.append(f"|{r['plant']}|{r['correct']}/1027|{r['summary']['status']}|{r['summary']['seconds']:.3f}|{r['summary']['words']}|{rank+1}|")
fullbooks=read(R/'STAGE5_FRESHNESS1030.json')['pilot_books'];bookids=', '.join('PG'+str(b['book'])for b in fullbooks)
gatecalls=len(gate.get('grades',[]));gatepositive=gate.get('positive_passes',0);gateneg=gate.get('negative_passes',0)
if fd['status']=='PASS':
 gtext=f"The fresh full-domain prerequisite passes **2/2**. One English owner gate is frozen before generating four new plants from PG56400–56403, eight wrong-opening controls and four matched nulls; positives finish first and all 16 outputs are sealed before grading. Gate result: **{gate['status']}**, **{gatepositive}/4 positives** and **{gateneg}/12 no-output negatives**. The negative rule is zero emitted keys/text within the frozen 300-second budget; capped no-output controls remain UNKNOWN for exclusion. All qualifying residuals require a legal complete keyword/card permutation and exact independent physical re-encryption. No alternate arm or second gate is tried."
else:
 gtext="The fresh full-domain prerequisite fails its required **2/2**, so the explicit rule blocks owner-gate generation and fitting. **Owner-gate calls 0, gate plants 0, fitted Eye calls 0.** This is a solver-power failure, UNKNOWN for family exclusion. No additional arm, seed or gate is tried."
if gate['status']=='PASS':etext="The gate passes, but the frozen survivor-only Eye queue contains **zero entries**. Its null-first queue is closed EMPTY under a frozen 40-machine-minute ceiling with **zero fitted calls**, zero keys and zero language calls. The complete legality census already ruled out every eligible A27 crib under CL. No request is submitted and no actual-input fit is substituted."
else:etext=f"Owner gate status is **{gate['status']}**. The survivor-only fitting stage is not released; fitted Eye parent/null calls and language calls are **0**. Stage 2 remains the sole Eye contact."
note=f'''# CL opening legality census and naming annealing — step 1030

**Readable text appeared only in synthetic controls. No readable Eye text appeared. The complete frozen A27 opening menu is CL_LEGALITY_EMPTY: 1,534 dead parent entries and zero survivors.**

Start **2026-11-04 21:05:25 UTC**; report checkpoint **{now.isoformat()}**. Measured awake **{minutes:.3f}/240 minutes**; conservative machine **{2*minutes:.3f}/240 minutes**, charging twice every elapsed second, including all two-worker overlap, orchestration, reasoning, waiting, Git and closeout. Twenty machine minutes are reserved for closeout. Numerical libraries have one thread and at most two numerical children run. All owned helpers finish before the manifest. No power/event logs or unrelated-process audit is used.

Stage 0 pins the 1027 root census source/binary and receipt, 981 CL engine, independent 992 solver and physical encrypter, 1013/1019 LDS and order-five models, 1011 certificate, 959/947 null builder and detector, frozen 1013 menu and 1019 A27 receipt. All inherited pins match. The framing hash comes from committed metadata before Eye access. The reservation audit consumes **{fresh['manifests']:,} committed metadata manifests** across all available clones and recursively reads every located used/reserved-ID field, including pushed running-lane pins. The only step absent from numbered reservation-name coverage is 1009; its inherited 1004 source pins are separately recorded in RESERVATION_SUPPLEMENT1030. The later delta audit checks changed committed metadata before fresh plants. PG56400–56403 transfer as never-planted gate reservations; PG56404/56406 remain exposed. Two new public English books, **{bookids}**, supply the fresh full-domain pilot. Raw, normalized and collapsed hashes and all clone heads are authenticated.

The environment has no `python` alias, so commands use `/Users/vycdev/eyeloop/venv/bin/python`. An initial soundness launch preceded compilation and stopped with FileNotFoundError, before any solver call or comparison. A syntax precheck created only task-owned bytecode under scripts; those files were removed and entrypoints now disable bytecode before imports. PRECHECK1030 preserves both corrections. Soundness overlaps only the final metadata scan within the worker limit. No scientific control failed or was tuned after exposure.

Stage 1 **PASS**: **12 reduced physical-coordinate keyword sets**, covering **138,240 nominal complete keys**, exactly match brute force. These reduced controls use full cribs; census-dead keywords equal keywords lacking any complete key on these finite cases. **10/10 planted true keywords survive**: four exposed 992 plants, two exposed 1027 plants and four new synthetic plants. Wrong-action, dropped-forced-card and unconditional overstrong-root-prune faults each change at least one brute-force answer and are caught.

In general the proof is one-way: a crib or already named card forces its origin; card origins are injective; deterministic forced propagation cannot be repaired by later assignments; simultaneous frontiers require a common unused physical origin. Failure of a necessary condition rules out every complete key below that root. A survivor is **OPEN**, not a key or evidence. CENSUS_PROTOCOL1030 freezes hashes, menu, seeds, pricing and the count/keyword-ID-only schema before Eye ciphertext read.

Stage 2 completes **531,441 keywords per entry**, with no naming branches, language, fitting or key output. The first 20 Eye-parent nulls project **{price['four_per_entry_projected_machine_minutes']:.3f} machine minutes** for four per entry, above 60. The frozen rule therefore selects **one null per entry**, i=0 at seed 1030900000+4j. The priced 20 are included once, without redraws. Each null independently checks lengths, label set, per-body histograms, no doubles, opening forks, fixed borders, protected isomorphs/common permutation and nontrivial changes. All nulls finish before the parent.

|Input|Dead|Alive|
|---|---:|---:|
|Eye parent|{c['eye_dead']}|{c['eye_alive']}|
|Eye-parent nulls|{c['null_dead']}|{c['null_alive']}|

CENSUS_ENTRIES1030.jsonl gives every entry's survivor count and full keyword-ID list. Fisher dead/alive **p={c['fisher_report_only']['p']}** is report-only; related menu entries and conditioned nulls are not independent population samples. The scope is the eligible **1,334 real + 200 D1 A27 opening entries**, **151 crib letters**, nine reset bodies, read at 3a then CL update, and the frozen keyword law/common initial naming. The exact alphabet order is `abcdefghijklmnopqrstuvwxyz ` (SPACE last); N=83, body lengths are 98/102/117/101/136/123/118/119/113, and crib lengths are 24/24/24/5/9/5/20/20/20. Each letter a selects keyword entry w[a mod 4]; all 83! initial card namings are admitted. The hash-pinned body framing is used unchanged. This excludes those crib/model combinations, not CL under other openings or framing. No complete root/key occurs. The independent 992 solver exhausts a seeded **50 dead Eye + 50 dead null** sample: **100 EMPTY, zero keys, zero caps**. The unmodified 993 source has no census/ID-output mode, so the optional A30 branch is not taken.

Stage 3 ports 1013 swap annealing into the 981/1027 CL free-naming subtree. Unbound labels are swapped among unused physical origins in a complete permutation. Every proposal is physically decoded; fitness is six times decoded depth plus the frozen order-five log score. Geometric cooling/reheating and deterministic restarts follow the 1013 idea. ANNEAL uses the full cap; P1 allocates half to annealing, then increasing exact 1027 LDS bands with annealed names first and every other legal site retained. No language threshold accepts or rejects a key. Each emitted completion passes a separate destination replay and independent physical re-encryption.

Annealer controls **PASS**: P1 matches all-key/all-plaintext sets for **12 exposed reduced partial-crib cases**; four exposed full-text truths pass both arms (**8/8**); all three 1027 faults are caught. The physical invariants, complete finite sets and hashes are in ANNEAL_CONTROLS1030 and ANNEAL_BUILD1030.

Stage 4 freezes both 300-native-second arms on four exposed 992 plants, true keyword supplied, 151 known letters and free naming. All eight streams are sealed before grading. Both arms recover **4/4 exact texts**, all 1,027 characters per plant; all eight legal keys re-encrypt all nine messages exactly. The historical uniform 992 baseline is 1/4. Exposed tests earn no owner-gate credit. A pre-grade tie rule selects ANNEAL arm 2.

|Plant|ANNEAL: correct; native time; evaluations|P1: correct; native time; evaluations|
|---|---|---|
{chr(10).join(lines)}

POWER1030 also records truth and best-naming log scores, physical depth and annealing/LDS time. A partial physical score is never treated as a full readable text.

Stage 5 freezes two fresh English source books, seeds, full 531,441-keyword domain, ANNEAL arm, 151-letter framing, 300-second first-witness cap and the owner 98%-plus-constructive-equivalence rule before generating the fresh plants. Inputs are committed before solving; both outputs are sealed before grading. Source windows follow the independently pinned 1023/1027 equality-chain law with 36 opening relationships and 18 copied passages; these are conditioned prose windows with disclosed seams, not continuous natural documents. Separate evaluator answer files provide procedural single-executor separation, not OS or independent-human blinding.

|Fresh plant|Correct|Status|Native seconds|Keywords visited|Planted keyword numeric rank|
|---|---|---|---:|---:|---:|
{chr(10).join(frows)}

{gtext}

Post-seal anatomy identifies the full-domain failure: plant 0 spends its budget inside the **wrong keyword at numeric rank 138,171**, before reaching the planted rank **147,648**. Its best naming physically decodes only **227 characters** after **40,857,427 evaluations**; it emits no key. Plant 1 reaches its planted rank **441,484** and recovers exactly. Thus one surviving forced root is not guaranteed to be the planted keyword, and the current first-root budget policy can prevent reaching a valid later root. This is diagnostic, with no retry, tuning or regrading.

{etext}

Independent closeout recount **PASS**: **{rc['primary_calls']:,} primary native calls**, **{rc['total_keywords_visited']:,} keyword visits**, **{rc['emitted_witnesses']} synthetic witnesses / {rc['independently_reencrypted_characters']:,} independently re-encrypted characters**. All primary input/output hashes, public census rows, keyword coverage, independent empty results, eight exposed grades and **{rc['fresh_grades_reconstructed']} fresh grades** are reconstructed; **{rc['fresh_input_seed_replays']} fresh plants** regenerate exactly from frozen seeds and source hashes. Unknown capped searches remain UNKNOWN for exclusion. Generated inputs, nulls/certificates, source books, evaluator answers, binaries, streams and caches are ignored and authenticated by GENERATED_MANIFEST1030. REPRODUCE1030 gives exact commands. The owner recovery rule is unchanged.

Writes are confined to new cl1030 scripts, task results, this report and step 1030 pending rows. Shared ledgers/maps/README/AGENTS, other task paths and long-job paths remain untouched. No private fixture, broad scratch/raw/truth search, historical Eye answer, game/save/Steam/login, package/global installation, contact/external research post, settings or other-process intervention occurs. Only the two public Gutenberg books are downloaded. Repository pushes are owner-requested checkpoints. No cipher SIGNAL or Tier 2 promotion.

Checkpoint history before closeout:

```text
{cp}
```

NEXT: Enumerate every surviving CL keyword first, then freeze and test fair annealing across all roots on fresh full-domain synthetic plants.
'''
(ROOT/'notes/CL_CENSUS_ANNEAL_20261104.md').write_text(note)
summary='The complete frozen opening menu using the English alphabet had no legal CL keyword, and no readable Eye text appeared. Both naming methods recovered all four exposed synthetic messages, but the fresh full-domain pilot recovered only one of two, so the owner gate and fitted Eye run stayed blocked.'
(ROOT/'notes/pending').mkdir(exist_ok=True)
(ROOT/'notes/pending/step1030_IDEAS_ROWS.md').write_text(summary+f'''\n\n|Step|Tier|Hypothesis|Expected observation|Test|Result|Numerical scope|\n|---|---|---|---|---|---|---|\n|1030a|1|A frozen A27 opening may admit a CL key.|A surviving forced root.|Complete nulls-first census, physical soundness and separate 992 sample.|NOTHING for this menu|Eye 1534 dead/0 alive; null 1534 dead/0 alive; 531441 keywords each; independent 100 EMPTY; report-only Fisher p=1.|\n|1030b|1|Swap annealing can recover CL card naming.|At least 3/4 exposed and 2/2 fresh full-domain plants.|Frozen ANNEAL/P1, sealed outputs and exact physical replay.|UNCLEAR for Eye plaintext|Exposed ANNEAL 4/4, P1 4/4 exact; fresh full-domain {fd['positive_passes']}/2 (capped at wrong keyword before planted keyword); owner gate {gate['status']}; fitted Eye calls 0.|\n\nReport: notes/CL_CENSUS_ANNEAL_20261104.md; compact receipts: results/cl_census_anneal_1030_20261104/.\n''')
clock('closeout_report_complete')

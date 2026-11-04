import sys;sys.dont_write_bytecode=True
"""Compact task report, owned-output manifest and lane1 pending handoff."""
from cl1030_common import *
clock('closeout_report_start')
c=read(R/'EYE_CENSUS1030.json');s=read(R/'SOUNDNESS1030.json');p=read(R/'POWER1030.json');rc=read(R/'RECOUNT1030.json');price=read(R/'NULL_PRICE1030.json');a=read(R/'ANNEAL_CONTROLS1030.json');fresh=read(R/'RESERVATIONS1030.json')
assert rc['status']=='PASS';assert p['status']=='FAIL_POWER','Passing power requires Stage5; do not close prematurely'
write(R/'GATE1030.json',dict(status='NOT_RUN_POWER_PREREQUISITE_FAILED',fresh_full_domain_pilot_calls=0,owner_gate_calls=0,gate_books_planted=0,eye_fitted_calls=0,eye_language_calls=0,readable_eye_text=False,reason='Neither arm reaches3/4 on exposed power plants; explicit Stage4 stop',owner_rule='98% plus proven ciphertext equivalence, at least3/4 fresh positives with matched unreadable negatives; unchanged'))
write(R/'REQUEST_DRAFT_1030.json',dict(submitted=False,status='UNQUALIFIED_NO_REQUEST',passing_arms=[],remaining_eye_survivors=sum(r['eye_alive']for r in[c]),survivor_receipt=pin(R/'CENSUS_ENTRIES1030.jsonl'),frozen_census=pin(R/'CENSUS_PROTOCOL1030.json'),fit_resume='Not authorized: power prerequisite failed; a new method must pass fresh full-domain pilot and frozen owner gate before a fitted Eye call.',kill_limits='No helper remains. Census is complete and must not be retried under a request draft.',machine_limit=240,closeout_reserve=20))
files=[]
for path in sorted(G.rglob('*')):
 if path.is_file()and path.name not in['GENERATED_INVENTORY1030.json']:files.append(pin(path))
write(G/'GENERATED_INVENTORY1030.json',dict(files=files))
write(R/'GENERATED_MANIFEST1030.json',dict(inventory=pin(G/'GENERATED_INVENTORY1030.json'),files=len(files),bytes=sum(x['bytes']for x in files),regeneration='See REPRODUCE1030.md; do not automatically repeat actual-input census or stopped pilots',dependencies='Python3.12stdlib,numpy,scipy;Appleclang++C++17; all numeric libraries single-threaded; no installation or external download'))
now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()/60
write(R/'ACCOUNTING1030.json',dict(start_utc=START.isoformat(),checkpoint_utc=now.isoformat(),awake_minutes=elapsed,conservative_machine_minutes=2*elapsed,charge='Twice every elapsed second, including all two-worker overlap, reasoning, waiting, Git and closeout. Maximum2numerical children; no library threading.',machine_limit_minutes=240,work_cutoff_minutes=220,helpers_remaining=0))
cp=subprocess.check_output(['git','log','--format=%h %s','--','notes/CL_CENSUS_ANNEAL_20261104.md'],text=True).strip()
rows=[]
for i in range(4):
 gs=[next(r for r in p['grades']if r['plant']==i and r['arm']==arm)for arm in[2,3]]
 vals=[]
 for r in gs:
  z=r['summary'];b=r['best_anneal_score'];vals.append(f"{r['correct']}/1027; {z['anneal_evaluations']:,} proposals; depth {b['depth'] if b else 'none'}")
 rows.append(f"|{i}|{vals[0]}|{vals[1]}|")
text=f'''# CL opening legality census and naming annealing — step 1030

**No readable Eye text appeared. The frozen A27 opening menu is CL_LEGALITY_EMPTY for every one of its 1,534 entries. Both synthetic naming arms failed the power prerequisite, so no fresh full-domain pilot, owner gate or fitted Eye run occurred.**

Start **2026-11-04 21:05:25 UTC**; report checkpoint **{now.isoformat()}**. Awake **{elapsed:.3f}/240 minutes**; conservative machine **{2*elapsed:.3f}/240 minutes**, charging twice all elapsed time, including two-worker overlap, orchestration, reasoning, waiting and closeout. Twenty machine minutes were reserved for closeout. Numerical libraries use one thread; there are at most two numerical children. The Mac sleep assumption came from the task; no power/event logs or unrelated-process audit was used. All owned workers finish before the manifest.

Stage 0 pins the original1027root source/binary and ROOT_CENSUS1027,981CL engine, independent992solver and physical encrypter,1013/1019LDS and order-five models,1011certificate checker,959null builder/kernel/detector, frozen menu and1019A27receipt. Every inherited pin matches. The Eye packet hash is taken from committed framing metadata until the frozen census begins. RESERVATIONS1030 authenticates **{fresh['manifests']:,} committed metadata files** across available clones, all located used/reserved-ID fields and clone heads, including pushed1028/1029pins. The only numbered step absent from the metadata-name subset is1009; its PINS1009receipt is inspected separately and contains inherited1004source pins, not a new book reservation. PG56400–56403 remain gate reservations, with no new plants generated; PG56404/56406 are exposed. No gate freshness credit is claimed. Seeds use1030xxxxxx.

The shell has no `python` alias, so commands use `/Users/vycdev/eyeloop/venv/bin/python`. An initial soundness launch preceded compilation and stopped with FileNotFoundError; zero solver calls or comparisons occurred. PRECHECK1030 retains this setup error. Soundness ran after compilation, overlapping the last metadata scan within the worker limit. The Stage0checkpoint includes the completed soundness receipt, followed by a separate Stage1protocol checkpoint. No scientific control failure was repaired after exposure.

Stage 1 **PASS**: all **12 reduced physical-coordinate keyword sets**, covering138,240nominal complete keys, match brute force exactly: census-dead keywords equal keywords without a complete key on these finite cases. **10/10 true keywords survive**: four exposed992plants, two1027plants and four fresh synthetic plants. Three injected faults—wrong action table, dropped forced-card binding and unconditional overstrong root rejection—each change at least one brute-force answer and are caught. The controls use full reduced cribs; the partial-crib naming controls are separate below.

Soundness is one-way in general: every bound card is forced by a supplied crib or a previously named card; different labels require distinct origins; deterministic propagation cannot be repaired by later assignments; a simultaneous frontier must have at least one common unused physical origin. A root rejected by one of these necessary conditions has no complete legal key. A surviving root is **OPEN**, never a complete-key claim. CENSUS_PROTOCOL1030 freezes binary/menu hashes, all seeds, pricing, output schema and this reading rule before Eye ciphertext access.

Stage 2 completes all **531,441 keywords per entry**, with no language, naming branches, fitting or key emission. The first20Eye-parent nulls project **{price['four_per_entry_projected_machine_minutes']:.3f} machine minutes** for four nulls per entry, exceeding60; the frozen rule selects **one null per entry**, i=0, seeds1030900000+4j. The priced20are included once, without retries or redraws. Null generation uses the frozen959/947law and independently checks body histograms, lengths, label set, no doubles, opening forks, fixed borders, protected isomorph blocks, common protected permutation and nontrivial changes. Each null and certificate is authenticated under generated storage. All null entries finish before parent calls.

|Input|Dead|Alive|Keyword domain per entry|
|---|---:|---:|---:|
|Eye parent|{c['eye_dead']}|{c['eye_alive']}|531,441|
|Eye-parent nulls|{c['null_dead']}|{c['null_alive']}|531,441|

The full per-entry survivor counts and keyword IDs are in CENSUS_ENTRIES1030.jsonl. Fisher dead/alive comparison gives **p={c['fisher_report_only']['p']}**, report-only: related menu entries and conditioned nulls are not independent population samples. The scope is exactly the eligible1,334real plus200D1 A27opening entries,151crib letters, nine reset bodies and the frozenCLlaw. This rules out those crib/model combinations, not CL with other openings or framing. No complete root/key occurs. A separate **992solver exhausts50seeded dead Eye entries and50dead nulls**, all **100EMPTY, zero keys, zero caps**, without language. The unmodified993A30source has no census mode/IDoutput, so the optional A30alternative is not taken; Stage3remains the requested naming development.

Stage 3 ports1013swap annealing into the981/1027CL free-naming subtree. Unbound labels are shuffled among unoccupied physical origins; each swap is decoded under a complete physical permutation. Fitness is6times decoded depth plus order-five log probability. Geometric cooling/reheating and deterministic restarts reproduce the1013idea. **ANNEAL** uses its full budget; **P1** gives half the total budget to annealing, then increasing exact1027LDSbands, with the best annealed name first and every other legal site retained. No language threshold accepts or rejects a key. Full emissions pass a separate physical destination replay and the independent992physical encrypter. Build/source/model hashes and exact settings are in ANNEAL_BUILD1030.

Annealer controls **PASS**:12exposed reduced **partial-crib** all-key/all-plaintext sets match brute force underP1; four exposed full-text truths pass both arms (8/8calls); all three1027faults are caught. These establish finite completeness and replay controls, not recovery power.

Stage 4 freezes both300native-second arms on four exposed992plants, supplied true keyword,151known letters and free naming. All8output streams are sealed before grading under the owner98%-plus-proven-equivalence rule. The uniform992historical baseline is1/4. Neither arm emits a witness, so no residual certificate is needed and no partial projection is graded.

|Plant|ANNEAL: correct; proposals; best physical depth|P1: correct; proposals; best physical depth|
|---|---|---|
{chr(10).join(rows)}

ANNEAL **{p['per_arm']['2']}/4**, P1 **{p['per_arm']['3']}/4**; required3/4. Unknown/capped searches are failures for this prerequisite and remain UNKNOWN for model exclusion. POWER1030 includes per-plant truth order-five log score, truth fitness and the best wrong complete naming's physically decodable depth/score; partial scores are not full-message readability scores. Native annealing/LDS times and candidate counts locate the remaining wall in naming. These exposed tests earn zero owner-gate credit. The explicit power stop prevents Stage5: **fresh full-domain calls0, owner-gate calls0, fitted Eye calls0, Eye language calls0**. REQUEST_DRAFT_1030 is unqualified and unsubmitted. The owner recovery rule is unchanged.

Independent closeout recount **PASS**: **{rc['primary_calls']:,} primary native calls**, **{rc['total_keywords_visited']:,} keyword visits**, **{rc['emitted_witnesses']} synthetic witnesses /{rc['independently_reencrypted_characters']:,} independently re-encrypted characters**. Every input/output seal, complete census coverage, public survivor row, independent empty and all8pilot grades are reconstructed. Synthetic controls contain known prose; no uncribbed readable Eye text appears. Generated inputs, nulls/certificates, evaluator answers, binaries, full streams and caches are ignored and authenticated by GENERATED_MANIFEST1030. REPRODUCE1030 gives exact commands and preservation limits.

Writes are limited to newcl1030scripts, task results, this report and step1030pending handoff. Shared ledgers/maps/README/AGENTS, other lane paths and long-job paths are untouched. No private fixture, broad scratch/raw/truth search, historical Eye answer, game/save/Steam/login, package/global install, download, contact/external research post, settings, power/event log or unrelated-process intervention occurred. Git pushes are the requested repository checkpoints. No cipher SIGNAL or Tier2promotion.

Checkpoint history before closeout:

```text
{cp}
```

NEXT: Test a disturbance-aware partial-naming repair move on fresh synthetic CL plants, using the complete physical continuation constraints at the first failed card.
'''
# Restore normal spacing around technical step identifiers in the report.
text=re.sub(r'(?<=[a-zA-Z])(?=\d)', ' ',text)
text=re.sub(r'(?<=\d)(?=[a-zA-Z])', ' ',text)
(ROOT/'notes/CL_CENSUS_ANNEAL_20261104.md').write_text(text)
summary='The complete frozen A27 opening menu has no legal CL keyword under its151known letters, and matched nulls are equally empty. Two physically checked naming methods fail synthetic recovery power, so no gate or fitted Eye run is released.'
summary=summary.replace('its151known','its 151 known')
(ROOT/'notes/pending').mkdir(exist_ok=True)
(ROOT/'notes/pending/step1030_IDEAS_ROWS.md').write_text(summary+f'''\n\n|Step|Tier|Hypothesis|Expected observation|Test|Result|Numerical scope|\n|---|---|---|---|---|---|---|\n|1030a|1|CL may admit a legal key for a frozen A27 opening entry.|A surviving forced-propagation keyword.|Complete nulls-first no-language keyword census; reduced soundness and separate992sample.|NOTHING for this menu|Eye {c['eye_dead']} dead/{c['eye_alive']} alive; null {c['null_dead']} dead/{c['null_alive']} alive;531,441keywords each;100/100independentEMPTY; report-only Fisher p={c['fisher_report_only']['p']}.|\n|1030b|1|Physical swap annealing followed by CL LDS may recover the free naming.|At least3/4exposed plants at300seconds.|Frozen ANNEAL andP1, outputs sealed; complete physical replay.|UNCLEAR; power failed|ANNEAL{p['per_arm']['2']}/4;P1{p['per_arm']['3']}/4; no owner gate or fitted Eye call; no readable Eye text.|\n\nReport: notes/CL_CENSUS_ANNEAL_20261104.md; receipts: results/cl_census_anneal_1030_20261104/.\n''')
clock('closeout_report_complete',awake_minutes_final=elapsed,conservative_machine_minutes_final=2*elapsed)

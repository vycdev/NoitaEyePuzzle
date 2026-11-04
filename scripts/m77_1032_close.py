"""Lane1 closeout: preserve receipts, fold pending rows, update shared brief."""
from m77_1032_common import *
import urllib.parse
NEXT='Build an exact reduced-card oracle for the joint E1/W1 mask and shifted-copy source constraints, then check whether the construction beam discarded valid sources.'
assert '<!-- BEGIN_STEP1032 -->' not in (ROOT/'notes/IDEAS.md').read_text(), 'Step1032 closeout is already folded; do not duplicate it'
clock('stage6_close_before')
pilot=read(R/'PILOT1032.json');recount=read(R/'RECOUNT1032.json');proposal=read(R/'PROPOSALS1032.json');summaries=pilot['summaries'];nativecaps=sum(s['status']=='UNKNOWN'for r in pilot['records']for s in r['stages']);elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
# Fold every present handoff, keeping its original blob and content hash.
ledger_path=ROOT/'notes/IDEAS.md';ledger=ledger_path.read_text();folds=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 raw=p.read_bytes();rel=str(p.relative_to(ROOT));blob=subprocess.run(['git','rev-parse','HEAD:'+rel],text=True,capture_output=True).stdout.strip();body=raw.decode()
 def link(match):
  label,target=match.groups()
  if '://'in target or target.startswith(('/', '#')):return match.group(0)
  path,sep,anchor=target.partition('#');absolute=(p.parent/path).resolve();new=os.path.relpath(absolute,ROOT/'notes')
  return '['+label+']('+new+('#'+anchor if sep else'')+')'
 adjusted=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,body)
 ledger+='\n\n## Folded completion handoff — '+p.stem+'\n\n'+adjusted.rstrip()+'\n'
 folds.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob=blob or None,source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),link_policy='Only relative Markdown destinations rebased from notes/pending to notes; body otherwise preserved. Handoff status is preserved as received, not promoted.'))
 p.unlink()
write(R/'LEDGER_FOLD1032.json',dict(folded=folds,count=len(folds)))
# Five complete sentences, intentionally written for a non-specialist.
daily='''## Daily summary — November 4, 2026 (UTC), step 1032

We tested two changes to the card rules that could make a correct guessed opening fail.
Both programs passed small exhaustive checks and full length examples.
The fixed source searches could not reproduce all the required Eye structures in any of eight attempts.
Separate ordinary text tests recovered four of eight test sets, while seven shuffled controls finished empty and one remained unresolved.
No Eye text was read or decoded, and an exact source feasibility check is needed before these rules can earn an Eye test.
'''
section='''\n<!-- BEGIN_STEP1032 -->
## Step 1032 — Marathon77: paired crib deaths under a wrong rule

Three scoped new proposals out of twelve; the requested six-new target was missed and the directed continuation was followed. New roles: piano action regulator, Jacquard card lacing mechanic, chemical nomenclature indexer and proofreading collator. One executor, no subagents.

|Date/tier/ID|Assumption and decode test|Result and limits|
|---|---|---|
'''
for p in proposal['proposals']:
 if p['kept']:
  s=next(s for s in summaries if s['model']==p['id']);result=f'UNCLEAR / POWER_NOT_ADMITTED:12 complete controls,4 supplied-text truths,3 sensitive faults pass;0/4 required full-mask sources; ordinary diagnostic{s["diagnostic_owner_grades"]}/4exact; nulls{s["null_empty"]}/4empty,0keys; no gate/Eye.'
 else:result='UNCLEAR / DEFERRED:0 calls,0 coverage; below the frozen top-two score'+('; overlaps running lane3 blank-field work.'if p['id']=='SIBLINGPAIR'else'; inherited proposals remain extensions where marked.')
 section+=f'|2026-11-04/Tier1/1032-{p["id"]}|{p["novelty"]}; {p["model_change"]} Decode: {p["decode_or_crib_test"]}|{result}|\n'
section+='''|2026-11-04/Tier1/1032-wrong-rule|Apply ordinary A4 to genuine changed-rule plants and their matched nulls with correct151-letter cribs.|NOTHING for these16 finite inputs:0 roots in all8 genuine plants and all8 nulls before language; own-rule genuine roots1/1each. Synthetic counterexample only, no Eye inference.|
|2026-11-04/Tier1/1032-audit|Independent physical recount and same-seed input regeneration.|PASS:82 decoder calls,12 source-construction calls plus8 same-case source replays;107 witnesses/13274characters;30 reduced complete sets;16 input packets reproduce. No family exclusion or gate credit.|

[Report](MARATHON77_20261104.md); [proposals](../results/marathon77_1032_20261104/PROPOSALS1032.json); [pilot](../results/marathon77_1032_20261104/PILOT1032.json); [recount](../results/marathon77_1032_20261104/RECOUNT1032.json).

NEXT: '''+NEXT+'\n<!-- END_STEP1032 -->\n'
# Keep the newest daily summary/rows near the top; all historical bytes remain.
ledger_path.write_text('<!-- BEGIN_DAILY_STEP1032 -->\n\n'+daily+'<!-- END_DAILY_STEP1032 -->\n'+section+'\n'+ledger)

source_depths=[s['construction']['completed']for s in read(R/'PILOT_INPUT_SEAL1032.json')['sources']]
rows=[]
for s in summaries:rows.append(f'|{s["model"]}|{s["required_structures"]}/4|{s["diagnostic_owner_grades"]}/4|{s["null_empty"]}/4|{s["null_keys"]}|{s["unresolved"]}|')
report=f'''# Marathon77 — paired crib deaths, step1032, lane1

No readable Eye text appeared. No Eye payload was read, hashed or fitted. Four ordinary synthetic test sets were recovered exactly; they are disclosed public-book window constructions, not recovered Eye text or nine continuous documents.

The concrete result is a synthetic counterexample: ordinary A4 rejects the correct151-letter opening on all8 changed-rule parents and all8 structure-preserving nulls before language. The independent physical root check finds exactly1 surviving keyword for each genuine parent under its own rule, versus0 under A4. Four of eight nulls also retain a root under the correct rule. Paired parent/null deaths alone therefore do not identify which assumption is wrong for the eyes.

## Pins, resources and proposals

Start **{START.isoformat()}**. Every UTC second is conservatively charged on the owner-declared never-sleep Mac; native calls use monotonic caps. Snapshot at report creation: **{elapsed:.3f} minutes**, within210machine minutes and240awake minutes, with20minutes reserved for closeout. One numerical worker and one thread at a time; no helper service remains. Final time is in DELIVERY1032.json. No power/event logs or settings were accessed.

Stage0 finishes at3.787minutes. PINS1032 covers959 framing/null sources,1011 certificate,1023 grader, MODELS1013/assets,1019P1binary and all reused source consumers. The binary matches its committed1019SHA. Committed source/reservation metadata from all15 lane heads plus origin main gives569files and716explicit ID fields. The eight1025books retained unplanted by1029 have no foreign actual-use descriptors in that audit; inherited used_ids mentions are retained separately. Those eight reserved gate books remain unused. The ordinary pilots deliberately reuse four exposed1025public books; SOURCES_USED1032 makes that scope explicit. Seeds are1032-prefixed; reserved Eye-null seeds1032900000+4*j+i are unused.

Four previously unused Marathons70–76 roles of this one executor are **piano action regulator, Jacquard card lacing mechanic, chemical nomenclature indexer and proofreading collator**. There are **12 proposals,3 scoped new and9 extensions**. **The six-new requirement was missed.** This is recorded as NOVELTY_TARGET_MISSED_CONTINUE_AS_DIRECTED, not repaired by relabelling extensions. The local novelty audit names nearest ledger/map/marathon precedents and does not claim worldwide novelty. No subagents or independent-human review are claimed.

The frozen cheapness×plausibility scores select **PRETURN20** and **RESERVEWEAVE16**. PRETURN reverses physical turn/shuffle composition and is an extension. RESERVEWEAVE changes the non-reader route to its even-ranked sites followed by odd-ranked sites, retaining the existing advance, reader bank and rotations; this concrete combination is scoped new. READLACE and CASESTENCIL are the other scoped new proposals. The remaining ten proposals are deferred before tests with individual reasons in PROPOSALS1032. No1031CL portfolio/ladder,1028blank-field or joint_long_964 work was started or modified; the held1029source-aware GROW score was neither proposed nor run.

## Build and controls

The unchanged1019P1binary consumes task-owned action tables for each changed rule. Exact all-body propagation, the full A²keyword domain and83-card free naming remain. The diagnostic budget is **12seconds ANNEAL then48seconds LDS**, stopping on the first complete physical witness. A source/key is never supplied to that unknown-key consumer; only the correct151-letter opening is supplied.

Both candidates pass **12 complete reduced answer sets each**, **four exposed full-size whole-text truths each**, and **three brute-selected answer-changing fault tables each**. The three faults are inverse pull, suppressed zero-letter turn and shifted action-letter indexing; all six change the complete brute-force answer set and are detected. The1011exact/1018-of1027leading-equivalence checks and the1023independent grader are calibrated only on their original A4 law; no certificate is transferred silently to a changed law. Changed-rule residual certification requires two complete legal physical keys with identical full ciphertext. All four recovered ordinary texts are exact, so the equivalence class used for grading is trivial.

Eight exposed null constructions across the original and full18-pair preflights pass. Twelve null-invariant fault fixtures are repeated after protecting every declared copy pair, even where detector thresholds omit a pair. The final law preserves per-body histograms, all36exact opening forks, every full E1/W1mask bit, no doubles, all83labels, all18declared shifted blocks and every detected block/border. It requires at least30changes and10percent of free sites changed. These are feasibility-conditioned nulls with no mixing guarantee.

## Frozen four-case study

The protocol was pushed as **{read(R/'PILOT_PUSHED1032.json')['commit']}** before the four-case cohorts. Each candidate gets two English/two Finnish cases, fixed source/key/null seeds, one source construction attempt and no redraw or wider rescue. The source starts with the36fork/18copied34-character public-window law. A supplied-key source-only beam tries to impose the complete98-bit E1/W1mask, keeping the shared opening fixed; local pair bound12, width131072, cap60seconds. Every edited source coordinate would be disclosed. This is a conditioned, joined source prior, not unedited natural prose.

**All8 required-structure attempts empty their bounded beam after {min(source_depths)}–{max(source_depths)}processed characters.** This is **UNKNOWN feasibility**, not proof that these puzzle rules cannot realize the structure. Two earlier exploratory constructor versions also failed their exposed prechecks; their four calls earn no model exclusion or power credit.

The frozen fallback is explicitly diagnostic: on that same case only, decode the original ordinary public-window parent and its matched null. It is never substituted into the required owner-power denominator. All candidate outputs and then all baseline outputs are sealed before answer-file grading; separation is procedural within one executor, not OS-enforced blindness.

|Candidate|Required full-mask sources|Ordinary exact decodes|Nulls exhaustive empty|Null keys|Final unresolved calls|
|---|---:|---:|---:|---:|---:|
'''+ '\n'.join(rows)+f'''

The four returned texts each match **1027/1027characters** and re-encrypt all nine bodies exactly. Four positive decoder calls and one null call remain unresolved; there is no correctness estimate for unreturned texts. **{nativecaps}native arm caps** include an annealer cap followed by a completed LDS result. All8nulls return0keys;7exhaust empty and1caps. No readable null witness appears. A4’s separate sixteen one-second baseline calls exhaust empty, and the independent root checker confirms that all16deaths occur before language or naming search.

Neither candidate reaches the3/4required-structure/recovery criterion; even the ordinary diagnostics are only2/4each. **No Stage4owner gate is admitted or generated; no Stage5Eye or Eye-parent-null call runs.** GATE1032 and EYE_RUN1032 record the rule-based nonadmission. Caps and beam failures provide no cipher-family exclusion, independent Eye SIGNAL, Tier2promotion or recovery credit. No REQUEST_DRAFT is needed because no gated Eye job exists.

## Independent recount and closeout

The third physical coordinate implementation verifies all six full-size normal action tables, repeats all24normal and6fault complete tiny answer sets, independently counts roots for all16diagnostic parents/nulls, and re-encrypts **107returned witnesses /13274characters**. It authenticates **82decoder calls and12source-constructor calls**. The primary native budgets total **{recount['native_decode_seconds']:.3f}decoder seconds** and **{recount['source_seconds']:.3f}source seconds**. Eight preflight/eight pilot null constructions are accounted separately.

A separate regeneration command replays the same eight source/null seeds and reproduces **all16frozen input packets exactly**, without another decode or extra power case. Including that check gives **102numerical executable calls** (82decoder,12primary source,8source replay) plus **24null constructions** including8same-seed replays. No seed replay supplies additional statistical power. RECOUNT1032 is PASS. Bulk books, tables, binaries, inputs, answers, outputs and caches remain ignored with GENERATED_MANIFEST1032 and the regeneration command.

Administrative corrections are preserved in SETUP1032: a duplicated receipt field was fixed after the first completed control, whose output was consumed without a numerical rerun; a missing random binding was added before the full-size source section began; the regeneration launcher’s missing receipts directory was fixed before any numerical replay. Initial filename-only discovery exceeded the later metadata allowlist, but no private fixture, historical puzzle answer or Eye payload content was opened or hashed. None of these changes alters a frozen recovery outcome. Concurrent Git publication is handled by rebase and retry, preserving all scientific pins.

Lane1 folds every pending IDEAS handoff present at close, retaining source hashes/blobs in LEDGER_FOLD1032 and preserving each received status. All twelve proposal rows and a five-sentence non-specialist summary are in IDEAS. The existing research-map node and README brief are updated; AGENTS receives no new section. Final map/tests/artifact results are in FINAL_CHECKS1032.

No private fixture/historical Eye answer, game/save/Steam/login, login-dependent download, global install, contact, external research post, unrelated-process intervention, persistent setting or power/event-log action occurs. All writes are repository-local; other clones are read only for pinned assets/committed metadata. The owner98percent plus proven-equivalence rule is unchanged.

NEXT: {NEXT}
'''
(ROOT/'notes/MARATHON77_20261104.md').write_text(report)

mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
addition=' Step1032Marathon77:12proposals/3scopednew, six-new target missed; PRETURN/RESERVEWEAVE controls24sets/8truths/6faults pass. Required full-mask source beam0/8, ordinary decodes2/4each; null7empty/1unresolved/0keys. Wrong A4 gives0roots on8genuine changed-rule parents and8matched nulls; a synthetic counterexample only.0owner gates/0Eye reads or calls. Independent82decoder+12source calls,107witnesses/13274chars;16inputs regenerate.'
node['observed']+=addition;node['limits']+=' Step1032ordinary-source diagnostics cannot substitute for the full98-bit E1/W1mask; source beam exhaustion and decoder caps remain UNKNOWN. No inference identifies the Eye rule. The1029source-aware GROW score remains separately held.';node['next']=NEXT
for label,path in [('Marathon77 report','notes/MARATHON77_20261104.md'),('Step1032pilot','results/marathon77_1032_20261104/PILOT1032.json'),('Step1032independent recount','results/marathon77_1032_20261104/RECOUNT1032.json')]:node.setdefault('evidence',[]).append(dict(label=label,path=path))
data['history'].insert(0,dict(date='2026-11-04',summary=addition.strip()));data['updated']='2026-11-04';write(mp,data)
(ROOT/'README.md').write_text('''# Noita Eye Messages

**Step1032: wrong card rules reproduce paired crib deaths in synthetic tests. No Eye text was read or decoded.**

A4 rejected correct openings on eight genuine changed-rule test sets and all eight matched nulls before language scoring. Each changed rule recovered two of four ordinary test sets, while the required Eye-shaped source construction failed its bounded search in all eight attempts. Neither candidate earned a gate or Eye run; these finite results identify no Eye rule or broad family exclusion.

Details: [report](notes/MARATHON77_20261104.md), [pilot](results/marathon77_1032_20261104/PILOT1032.json), [independent recount](results/marathon77_1032_20261104/RECOUNT1032.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Other lanes’ handoffs retain their received limits in the ledger.

NEXT: '''+NEXT+'\n')
# All generated files are task-owned. The manifest excludes itself and contains
# hashes/sizes, never bulk plaintext or a search outside this task directory.
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
write(R/'GENERATED_MANIFEST1032.json',dict(files=files,total_files=len(files),total_bytes=sum(p['bytes']for p in files),regeneration_command=PY+' scripts/m77_1032_regenerate.py --output results/marathon77_1032_20261104/generated/reproduce_fresh',replay_scope='Rebuild frozen pilot inputs/answers with exactly the same source/key/null seeds, no decoder run. Timing/log bytes are observational; hashes preserve the original outputs. Prototype source prechecks are exploratory only, not frozen recovery claims.',primary_commands=[PY+' scripts/m77_1032_stage0.py',PY+' scripts/m77_1032_proposals.py',PY+' scripts/m77_1032_controls.py',PY+' scripts/m77_1032_pilot.py freeze','git commit and push frozen protocol before run',PY+' scripts/m77_1032_pilot.py run',PY+' scripts/m77_1032_recount.py'],dependencies=['Python3.12standard library','Apple clang++ C++17','pinned1019P1binary','pinned1013order5models','four public Gutenberg books in SOURCES_USED1032'],seeds='All1032-prefixed schedules in PILOT_FREEZE1032; Eye seeds reserved only.'))
clock('stage6_report_ledger_map_written',folded=len(folds),generated_files=len(files))

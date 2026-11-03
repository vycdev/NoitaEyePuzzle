"""Close the explicit no-tight branch; preserve drafts and owner gates."""
from mtn973_common import *
def close_branch():
 rows=read(R/'CELL_TABLE.json')['rows'];assert len(rows)==12;assert not any(z['label']in('TIES_TIGHT_1X','TIES_TIGHT_0X')for z in rows),'Tight cells require Stage3; no stop-branch shortcut'
 clock('stage3_4_no_tight_branch')
 write(R/'GATES.json',dict(run=0,passes=0,fails=0,deferred=12,reason='No cell qualifies at1x or0x, so task explicitly skips Stages3-4. No fresh gate books or cases generated.'))
 write(R/'EYE_RESULTS.json',dict(run=0,null_parent_calls=0,candidates=0,readable=0,access=False,hash_access=False,reason='No eligible owner gate; no Eye packet read, hash, parse or fit. No authorization consumed.'))
 long=read(R/'LONG_REPORT.json')['rows'];finished=[x for x in long if x['call']['exhaustive']and x['call']['grade']['correct']and min(x['call']['grade']['correct'])>=1007]
 if finished:
  best=min(finished,key=lambda x:x['call']['seconds']);d=dict(status='DRAFT_NOT_SUBMITTED',lane=3,after='active44hour joint job',cell=dict(rule=best['rule'],A=best['A']),pilot_only=True,source='step973 report-only300second completion',observed=best,proposed=dict(workers=1,maximum_machine_hours=40,allocation='4h development census and tied controls,24h fresh4plant+4null menu gate,10h conditionally earned parent+4null Eye menu,2h reserve'),limit='Allocation proposal, not completion prediction; TIES_IMPURE needs a justified corrected source/tie rule before any new gate. No live REQUEST written.',supersedes_972=False)
  write(R/'REQUEST_DRAFT_973.json',d)
 write(R/'DRAFT_STATUS.json',dict(draft973=(R/'REQUEST_DRAFT_973.json').exists(),draft972_superseded=False,draft972_status='Preserved unsubmitted, not made necessary or authorized by this tied pilot.',reason='A tied search with empirical false equalities cannot replace the original untied H3/A27 protocol; report-only completions do not retroactively qualify frozen30second cells.'))
 clock('stage3_4_checkpoint',gates=0,eyes=0)

def fold_close():
 rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_text();srcsha=sha(p);copy=G/'pending'/p.name;copy.parent.mkdir(parents=True,exist_ok=True);copy.write_bytes(p.read_bytes());count=0
  def link(match):
   nonlocal count
   target=match.group(1)
   if '://'in target or target.startswith(('#','/')):return match.group(0)
   parts=target.split('#',1);resolved=(p.parent/parts[0]).resolve()
   assert resolved.is_relative_to(ROOT)
   replacement=os.path.relpath(resolved,ROOT/'notes')+('#'+parts[1]if len(parts)>1 else'')
   count+=replacement!=target;return ']('+replacement+')'
  body=re.sub(r'\]\(([^)]+)\)',link,raw)
  with(ROOT/'notes/IDEAS.md').open('a')as f:f.write('\n\n'+body.rstrip()+'\n')
  rows.append(dict(path=str(p.relative_to(ROOT)),sha256=srcsha,bytes=p.stat().st_size,original_copy=str(copy.relative_to(ROOT)),normalized_links=count,claims_preserved=True));p.unlink()
 return rows

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
 write(R/'GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(x['bytes']for x in files),regenerate='See REPRODUCE.md; original972 generated inputs remain read-only; retention seeds973010000+i.'))

def note():
 rows=read(R/'CELL_TABLE.json')['rows'];ret=read(R/'RETENTION.json')['rows'];rc=read(R/'RECOUNT.json');c=read(R/'CONTROLS.json');replay=read(R/'REPLAY.json');long=read(R/'LONG_REPORT.json')['rows'];m=read(R/'TIE_FREEZE.json')['m'];now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds()/60;machine=used()/60;counts=collections.Counter(x['label']for x in rows);rungs={k:sum(z['rungs'][k]['exact']for z in rows)for k in['1x','0x','0.5x','2x']};allcalls=[json.loads(s)for s in(R/'CALLS.jsonl').read_text().splitlines()];wrong=[z for z in allcalls if z['kind']=='wrong'];nulls=[z for z in allcalls if z['kind']=='null'];pur=[]
 for mm in[0,3,6]:
  vs=[next(x for x in p['margins']if x['m']==mm)for p in ret];a=sum(v['true']for v in vs);b=sum(v['pairs']for v in vs);pur.append(f'|{mm}|{a}/{b}|{100*a/b:.6f}%|{sum(v["true"]==v["pairs"]for v in vs)}/8|')
 cells=[]
 for z in rows:
  cells.append(f"|{z['rule']}|A{z['A']}|{z['without_ties']}|{z['label']}|{z['rungs']['1x']['statuses']}|{z['rungs']['0x']['statuses']}|{z['node_ratio_sum']:.4f}|")
 ls=[]
 for z in long:ls.append(f"|{z['rule']}|A{z['A']}|{z['plant']}|{z['call']['status']}|{z['call']['seconds']:.3f}|{z['call']['stats']['nodes']}|{z['call']['grade']['correct']}|")
 tot=rc['totals'];impure=sum(z['pilot_impure_plants']for z in rows)
 text=f'''# Map-tied free naming — step973, November3,2026

No readable Eye text appeared. **No Eye packet was read or hashed, no owner gate
ran and no Eye search ran.** Readable public-book windows appear only in saved
synthetic recovery witnesses. The requested ciphertext-derived equality rule is
**TIES_IMPURE**, even at the frozen **m={m}**.

Start **{START.isoformat()}**. Report checkpoint **{now.isoformat()}**:
**{awake:.3f} measured awake minutes /240**, **{machine:.3f} conservatively charged
machine minutes /200**. UTC elapsed is awake time under the supplied never-sleep
Mac contract. No power/event logs are used. One serial numerical worker, all
library thread limits1; no subagents, long-job submission or other-process action.
Cells stop starting at3h15; all stage clocks and machine charges are retained in
CLOCK.jsonl and MACHINE.jsonl. Compile, controls, failed comparator invocation,
replay, every search and recount are charged.

## Ciphertext-only ties and retention

[ENGINE_SPEC.md](../results/map_tied_naming_973_20261103/ENGINE_SPEC.md) specifies
the exact extension. `T(ciphertext)` runs the pinned759 detector through one
code path and trims m characters from **both ends of every reported hit**. It
uses no planted coordinates, plaintext, crib or rule to select hits. All aligned
position pairs are retained. Equality components root at the earliest position
in time-major/body-minor visit order. Phase A checks known endpoints for
consistency; Phase B enforces the representative letter at each later position,
including first-occurrence labels. Every hit is independently checked by959's
exhaustive-start detector. Reported pairs are not assumed independent evidence.

Eight new plants, seeds973010000–973010007, use972's corrected conditioned-book
construction and independent legal keys. They are development-only and are not
reused in the ladder or a gate. RETENTION_FREEZE predates their generation.

|Symmetric trim m|True derived pairs|Pooled purity|Plants with100% purity|
|---|---|---|---|
'''+ '\n'.join(pur)+f'''

No tested margin is100% on all8, so the requested fallback freezes m=6 and
TIES_IMPURE. Its4false pairs occur in2retention plants. This is an observed
failure of the plaintext-equality assumption at detected maximal isomorphs,
not an engine bug, evidence against the cipher rules, or a universal purity
estimate. The pilot also has{impure}/24plants with at least one false derived
tie. True plaintext excluded by an impure tie is separately recorded; an empty
search under that predicate cannot exclude the underlying cipher model.

## Engine controls and preservation

The engine passes **{c['exact_sets']} reduced exact key/naming/text-set comparisons**,
**{c['trials']} explicit tuples**, true and deliberately false ties, both with
and without crib-covered endpoints, and **3/3 injected faults**. Reduced decks
are N11/A3 and N13/A4, binary six-digit actions and three permutable naming
sites; these controls do not prove all83! full-size cases. False ties lose the
planted truth exactly as expected. Four original972 pilot plants replay at1x
and2x with the **same statuses and ordered witnesses**. Exhaustive node totals
also agree. A first replay comparator demanded equal wall-capped node totals;
that inappropriate comparator was corrected and all8calls rerun. No numerical
wrong control remained and no engine source change was needed. A stale replay
comment called the old1xresults empty; COMMENT_CORRECTION records that all four
are UNKNOWN. Executable checks and receipts were correct; frozen bytes remain
preserved. A pilot-runner
syntax typo was fixed before its freeze and before any tied pilot call.

All129 initially pinned historical files remain byte-identical. The972 engine,
plants, pilot freeze, menu, outputs and draft are read-only. The only writes are
owned973 paths and authorized ledger/map housekeeping. No973research edit changed the protected964/965/970/
971campaign files. Ordinary fast-forward integration installed the other lanes'
published commits without executing their code; GIT_INTEGRATION records the heads.
AGENTS.md, private fixture, historical Eye answer, game/saves,
login, system/power settings and other processes were untouched. No public
research was posted and no package or global software was installed.

## Frozen tied crib ladder

The24original972plants are reused for an attributable development comparison,
not described as fresh validation. Rungs run in order **1x,0x,0.5x,2x**. One-x
is24/24/24/5/9/5/20/20/20 =151known letters. Every call keeps972's30s truth,
5s wrong-crib,10s structural-null,200million-node and16-witness caps. Selection
is deterministic DFS and uses no language score. Capped calls stay UNKNOWN.
Each witness is a full legal key/naming, satisfies all supplied ties/cribs,
and exactly re-encrypts all nine messages.

Each plant uses its exact20original972wrong-menu entries and2original structural
nulls. T is recomputed from each null's own ciphertext. Primary controls use1x;
0x uses both structural nulls without cribs, since a wrong-menu crib has no
meaning in a crib-free call. Half-x/2x companion controls are run only when both
truth censuses are already exhaustive and all witnesses reach98%, using the
same20menu entries and2nulls. These rules are frozen before the pilot. Wrong
cribs:{len(wrong)}calls,{sum(z['status']=='EMPTY'for z in wrong)}exhaustive empty,
{sum(not z['exhaustive']for z in wrong)}capped,{sum(z['grade']['witnesses']for z in wrong)}keys.
Structural nulls:{len(nulls)}calls,{sum(z['status']=='EMPTY'for z in nulls)}exhaustive empty,
{sum(not z['exhaustive']for z in nulls)}capped,{sum(z['grade']['witnesses']for z in nulls)}keys.

|Rule|Alphabet|Without ties (972)|With frozen ties (973)|1x statuses|0x statuses|1x executed-node ratio973/972|
|---|---|---|---|---|---|---|
'''+ '\n'.join(cells)+f'''

Node ratios are executed work under equal time/node caps, **not completion
speedups**. A faster or cheaper per-node implementation can execute more nodes
before the same timeout. Per-plant numerators and denominators are retained in
CELL_TABLE.json. Final cell counts:{dict(counts)}. Selected exact synthetic
witnesses:1x **{rungs['1x']}/24**,0x **{rungs['0x']}/24**,half-x **{rungs['0.5x']}/24**,
2x **{rungs['2x']}/24**. An exact witness in a capped census does not qualify a
cell. TIES_LOOSE includes witnessed ambiguity/control keys or an exhaustive
1xtrue-plant rejection under the known-impure tie predicate; it is not a cipher
family exclusion. TIES_TOO_SHORT requires a completed2xtruth/control certificate.
TIES_TOO_SLOW denotes unresolved capped1xrecovery, not proved impossibility.

## Report-only longer truth calls

One300second call was made on the first still-UNKNOWN1xplant of each applicable
cell. The200million-node limit remains unchanged. These calls price work only;
they cannot upgrade a30second pilot or earn gate credit.

|Rule|Alphabet|Plant|Status|Seconds|Nodes|Correct counts|
|---|---|---|---|---|---|---|
'''+ '\n'.join(ls)+f'''

DRAFT_STATUS.json records whether a973draft was justified. No request is
submitted. **972's40-hour H3/A27 draft is not superseded**: the tied rule's
false equalities prevent treating it as a sound replacement for the untied
protocol. This task does not establish that a long untied run is needed or
promising. The single best next step is to correct the tie assumption before
spending a long budget on it.

## Gates, Eye access and independent closeout

**Stage3:0gates,0passes,0failures. Stage4:0Eye-parent nulls,0Eye runs,0candidates.**
No1x/0xcell is tight, so the task explicitly skips both stages. No new gate books
were acquired, no Eye freeze is published and no Eye packet was read, hashed,
parsed or fit. There is no missing-data blocker: the synthetic work completed;
the explicit no-tight branch is the reason later stages do not run. The owner's
98% plus proven-equivalence rule is unchanged, with0newgate credit or Tier2.

The independent recount passes **{tot['search_censuses']} owned production censuses**,
**{tot['physical_witnesses']} full-size witness reencry​ptions**, **{tot['physical_characters']}
witness characters**, plus{tot['reduced_censuses']} reduced exact-set censuses and
{tot['untied_replay_censuses']}untied saved replays. It reconstructs all24source
packets and checks the independent959 detector on all72pilot-parent/null packets.
Every saved seal, status, node total, accuracy, equality and crib predicate is
recounted. DECISION_RECOUNT independently reconciles all12labels, node ratios and
zero-run receipts. The first recount reached final hash checks, then caught its
own closeout additions in an accidentally broad pre-pilot file list. The exact
pinned original was restored by matching its SHA256, the extra checks moved to
a separate post-pilot script, and the entire independent recount rerun. All
production bytes were unchanged; AUDIT_CORRECTION records this repair and a
conservative100second charge for the failed audit. Historical and frozen hashes
now pass. No new recovery call is made by
the recount. Generated books, inputs, outputs, binaries and logs stay ignored
with a committed size/SHAmanifest and regeneration commands.

Lane1 folds every published pending handoff at start and close, preserving
original claims and limits. new1328 records this tied test; new1327 records972's
long-run NEXT with its updated status. The shared five-sentence daily summary,
ledger, existing free-naming map node, map tests and staged artifact budget are
updated before commit/push. AGENTS.md gains no section.

NEXT: Develop a ciphertext-only passage-tie rule that retains every planted truth
on fresh synthetic keys before repeating the1x free-naming power test.
'''
 (ROOT/'notes/MAP_TIED_FREE_NAMING_20261103.md').write_text(text.replace('\u200b',''))
 write(R/'CLOSE.json',dict(utc=now.isoformat(),awake_minutes=awake,machine_minutes=machine,cells=dict(counts),gates=0,eye_runs=0,eye_access=False,readable_eye=False,draft972_superseded=False))

def ledger():
 rows=read(R/'CELL_TABLE.json')['rows'];path=ROOT/'notes/IDEAS.md';text=path.read_text();summary='''## Daily summary — November3,2026 (UTC), step973

We tested whether repeated-looking passages supply enough extra letter matches to recover a fully shuffled symbol deck from short openings.
The engine passed exact small examples and replayed the earlier results, but the passage rule still asserted some false letter matches after trimming six letters from each end.
None of the twelve normal-opening or no-opening tests qualified for the fresh recovery gate needed before an Eye search.
The artificial examples, matching shuffled controls and capped searches are recorded with their limits, and no Eye text was read or decoded.
The next task is to make the passage rule retain the real plaintext on fresh artificial examples before spending more time on recovery.

''';text=summary+text
 text+='\n\n## Step973 — Map-tied free naming (new1328)\n\n|Date / tier / ID|Hypothesis and frozen test|Outcome|Limits and evidence|\n|---|---|---|---|\n'
 for r in rows:
  text+=f"|2026-11-03 /Tier1 /973-{r['rule']}-A{r['A']}|Ciphertext-only m=6 tied equality components; original972two plants,1x/0x/half-x/2x, matched original decoys/nulls, unchanged caps.|{r['label']}; prior{r['without_ties']};1xexact{r['rungs']['1x']['exact']}/2,0xexact{r['rungs']['0x']['exact']}/2; executed-node ratio{r['node_ratio_sum']:.4f}.|TIES_IMPURE:4140/4144 true retention pairs; caps UNKNOWN, ratios not speedups;0gates/0Eye. [Report](MAP_TIED_FREE_NAMING_20261103.md).|\n"
 text+='|2026-11-03 /Tier1 /new1328|Use detector-derived repeated passages as exact plaintext ties to tighten free naming.|TIES_IMPURE; frozen m=6;4140/4144 true pairs on8fresh plants;48reduced exact comparisons,3faults,4untied plant replays pass.|No family exclusion or new gate credit; next needs a truth-retaining tie rule. [Recount](../results/map_tied_naming_973_20261103/RECOUNT.json).|\n'
 text+='|2026-11-03 /Tier1 /new1327 (972 NEXT)|Complete H3/A27 untied1x census under a newly frozen long budget.|DEFERRED;972draft preserved unsubmitted, not superseded by known-impure973ties; no job submission.|973does not establish that the long run is needed; prioritize fixing ciphertext-only ties first. [Draft status](../results/map_tied_naming_973_20261103/DRAFT_STATUS.json).|\n'
 path.write_text(text)
 # Amend the existing node rather than inventing another calibration branch.
 p=ROOT/'data/research-map.json';data=read(p);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib');node['observed']+=' Step973: ciphertext-only symmetric6trim still TIES_IMPURE,4140/4144true pairs on8fresh plants;48tiny exact-set checks and3faults pass,4untied972plants replay both rungs. '+str(read(R/'CELL_TABLE.json')['counts'])+';0owner gates/0Eye access.';node['limits']+=' Detected ciphertext isomorphs do not guarantee plaintext equalities; rejection by a false tie is not a cipher exclusion. Capped node ratios are executed work, not recovery speedups.';node['next']='First develop a ciphertext-only passage rule that retains all fresh planted truths, then repeat the1x power pilot;972untied long draft remains unsubmitted.';node['revisitWhen']='A new synthetic-only tie rule passes fresh truth retention and tight1x/0xpilot controls, or a separately frozen untied long budget is explicitly directed.';node['evidence']+=[dict(path='notes/MAP_TIED_FREE_NAMING_20261103.md',label='Step973 tied pilot, impurity and limits'),dict(path='results/map_tied_naming_973_20261103/RECOUNT.json',label='Independent973 census and physical replay')];data['updated']='2026-11-03';write(p,data)
if __name__=='__main__':
 if not(R/'GATES.json').exists():close_branch()
 write(R/'FOLD_CLOSE.json',fold_close());note();ledger();manifest();clock('stage5_close_checkpoint')

print('ENTRY802 ledger-delivery',flush=True)
import faulthandler
faulthandler.enable()
import datetime,hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];sys.path.insert(0,str(D))
from audit802 import clock,save
print('READY802 ledger-delivery',flush=True)
clock('before-ledger-delivery')
final=json.loads((D/'FINAL_LABEL.json').read_text());assert final['label']=='CONTROL_ORDER_MISSED'
f=json.loads((D/'FULL.json').read_text());r=json.loads((D/'EMPTY_REBUILD.json').read_text());assert r['status']=='PASS'
pilot=json.loads((D/'PILOT.json').read_text());pre=json.loads((D/'PREFLIGHT.json').read_text());proof=json.loads((D/'PROOF_LOCATOR_COVERAGE.json').read_text());assert proof['obligations']==21
collections=[json.loads(x) for x in (D/'COLLECTION.jsonl').read_text().splitlines()]
full_run=next(x for x in collections if x['name']=='stage-full');rebuild_run=next(x for x in collections if x['name']=='stage-rebuild')
next_task='Repeat the scoped proof audit in a fresh executor with an enforced generator-only input allowlist until the independent seal.'
followups=[
 ('U1','Repeat the scoped proof audit in a fresh executor with a generator/probability-only input allowlist until the independent seal, then reproduce the proof, controls and rebuild.','The required independent-audit cadence remains unmet.'),
 ('U2','Specify a separately versioned original-source compiler for larger fork times and block lengths, preserving the unchanged small-N compiler.','The N83 source is outside the historical source method’s asserted domain.'),
 ('U3','Design a checked certificate boundary for the finite one-hot lowering using already available tools.','Python/SAT execution and mathematical review remain trusted; no checked UNSAT certificate is claimed.'),
 ('U4','Predeclare isolated independent-bank uniqueness, independence and origin fault witnesses, preserving redundant-clause distinctions.','The current R missing-tail and joint prefix/background mutants are deliberately scoped, not isolated tests of every redundant restriction.'),
 ('U5','Derive normalized probability weights for the original generator separately from positive support, including all motif/edit mixtures.','This audit proves support and checks exact positivity; it does not prove general-N normalized weights.')]

note=f'''# Delayed tableau and original nine-body source proof — step802, lane1

No readable Eye text appeared or was sought. **CONTROL_ORDER_MISSED** is the whole-task label: part of an older encoder (`methods_template795.py`, lines1–100, including `compact_class`) was displayed before the independent specification/checker seal. This error cannot be cured by later controls. **This run does not replace step799’s missed independent-audit cadence**, and neither799 nor795 is regraded.

Within the explicitly stated implementation domains, the mathematical subresult is **ALGEBRAIC_EQUIVALENCE** for mechanics, original source support and every compiler primitive actually used. All21 obligations have both-direction arguments and code locators. There is no historical scientific mismatch or verified historical fault. The main and independent rebuild passed every frozen count; these facts remain useful with the ordering qualification intact.

## Specification, seal and legal theorem domain

Conservative start: **2026-11-01T06:29:40Z**. The independent source specification, literal last-writer membership checker and gather/push interpreters were SHA-sealed at **06:32:10Z**,150seconds after start. The delayed historical encoder and historical source method were first read after that seal, but the earlier compact-encoder exposure violates the required broader independence rule. `INDEPENDENT_SEAL.json` and `PREPARATION_REPAIRS.json` preserve the distinction.

The independent source law comes from the manifest-named model518 generator/probability definitions. It retains all nine exact body lengths, all36 exact prefix/fork conditions, every edit child/token choice, full motif min/max/start ranges, overlapping placements, last-writer order and the exceptional edited coordinate. Positive support is separated from probability weights; there is no substitution-count cutoff. The checker enumerates all latent geometry/edit choices and eliminates noise/hidden tokens in both directions. The historical minimum-motif reduction is justified in both directions using full tail support, rather than silently replacing the source.

This is the declared full-support abstraction formalized by the exact-rational probability definitions. It does not assert reachability under a particular finite seeded random generator or equality of seeded and idealized probability weights.

The actual lowered mechanical theorem is **N4–999,2<=A<=floor(N/2),k2,d>=0,R/I**, lawful banks, labelled reset decks and finite nonempty bodies. R uses its entire rail, even when A is smaller; I retains every independent bank and cyclic origin. The proof covers disjoint within-pool swaps, U=S∘T, emit-before-update, blank queues, the actual bank modulus, d0, resets and the terminal unobserved update. FIFO and gather/push identities themselves are algebraic for arbitrary finite sizes; the historical CNF emitter’s fewer-than1000-values assertion and IR sentinel remain explicit implementation limits.

The unchanged historical source theorem covers the original valid small-N parameter family: **N6–9 or N11–18,A3..floor(N/2)**, fork clocks1..5, one-symbol edit blocks, offsets>=motif_max and nonempty starts for EVERY permitted motif length. No opening geometry is invented. Original N10 has an empty maximum-motif placement range and was rejected as an unsealed preparation input; that entire attempt is retired. N11/A3,A4 retains all original nine bodies and137 symbols. **The historical source method does not encode N83**, because it asserts maximum opening5. The independent broader source specification is not a claim of a corresponding historical N83 compiler. A final review corrected the draft’s unqualified mechanical-domain wording in `PROOF_DISCHARGE.md`; the sealed draft remains unchanged.

## Preflight, finite sensitivity and timing

All new required pipeline controls preceded the frozen pilot: five owned-child lifecycle controls; constructor, source checker, actual historical constraints, two physical interpretations, JSON/finalizer/renderer/parser and separate validator; positive, zero and distinct low-positive source fixtures; wrong delay/composition, missing R-bank tail, joint relaxed prefix/background, edited-position and cap-as-UNSAT faults. The four integrated real fixtures supplied **{pre['actual_variables']:,} variables/{pre['actual_constraints']:,} constraints**, with2 admissions and2 source rejections. All **nine final labels** traversed the actual serialized reporting path with those counts. Lost-count and cap-promotion consumers were rejected. The relaxed-prefix mutant drops the complete early prefix/background component; it is not an isolated claim that an otherwise redundant prefix clause is independently necessary.

The frozen local domain has two alphabet sizes3/4, I moduli3/4 and R modulus5, delays0/1/3, and these exact counts:

|Component|Complete count|
|---|---:|
|Primitive external assignments|1,220|
|Unoptimized/optimized compiler comparisons on those assignments|2,440|
|Motif exemption assignments|300|
|Reachable queue transitions|998|
|Full queue output/index constraint assignments|19,514|
|Ordered bank tuples|5,376|
|Admitted ordered banks|148|
|Serialized literal local rows|7,894|

Every applicable declared fault is detected through the reporting rule: nine local faults have14–984 distinguishing assignments, plus three mechanical, two source and two report-consumer mutants. These are finite instrument-sensitivity counts, **not population power** or source/cipher rates. Unused compiler primitives (maximum, forbidden tables and restricted-growth machinery) are excluded from the theorem; all seven constraint kinds actually used are covered.

The pilot passed: **{next(x['wall_seconds'] for x in collections if x['name']=='stage-pilot'):.3f} whole-launch wall seconds**, cold/warm tables **{pilot['cold_tables_seconds']:.3f}/{pilot['warm_tables_seconds']:.3f}s**, with byte-identical tables. Extraction/build and real supplied-fixture costs enter the frozen forecast. Factor2 plus the1800-second delivery reserve gives **{pilot['factor2_forecast_with_delivery']:.3f}s**, versus **{pilot['remaining_seconds']:.3f}s** remaining. No domain was shrunk after the pilot;799’s unaffordable full census was never launched.

## Full bounded verification and independent closeout

The frozen supplied-key product is N11 × A3/4 × R/I × d0/1/3. Each cell has two deterministic positive texts, plus motif-zero/prefix-zero texts checked with source enabled and disabled. There are **72 checks/9,864 synthetic symbols**, **259,926 variables/303,330 constraints**, **48 admissions/24 source-required rejections**, and zero mechanical, source or lowering mismatches. The48 source-zero checks comprise24 texts under both source settings. Source=False admission of those texts proves that fixed bindings and positive-source support are different relations; it never counts as source-positive admission. Supplied-key admission corroborates the proof and is not itself a universal equivalence argument.

The first full pass consumed **{full_run['inclusive_cpu_seconds']:.3f} inclusive CPU/{full_run['wall_seconds']:.3f} wall seconds**. A fresh empty-storage rebuild used separately expressed parameter, text/key construction, source-membership and physical interpreters and consumed **{rebuild_run['inclusive_cpu_seconds']:.3f} CPU/{rebuild_run['wall_seconds']:.3f} wall seconds**. All tables, fixture witnesses, summaries and rendered/parsed report files are byte-identical. A third, separately expressed local checker verifies every table’s exact input-domain coverage and semantics. The separate report validator recomputes counts directly from the actual fixture records. All21 proof locators, source/code seals and historical manifest pins pass.

The mathematical proof is reviewed prose plus executable finite checks, with Python and the SAT library as trusted execution boundaries. No proof-assistant or checked UNSAT-certificate claim is made. The source compiler outside its stated domain remains outside the theorem; no finite-to-N11/N83 inference, new recovery cohort, unknown-key solver benchmark, family points, recovered bits, gate credit or actual-message run follows.

## Runtime, preservation and delivery

All Python scientific/lifecycle launches used the absolute owner interpreter through byte-identical754 -I -S -B bootstrap, non-login pipes, entry marker/faulthandler and own task-local temp/cache. One serial numerical worker and one-thread libraries were used. wait4 CPU is already seconds; no raw Mach ticks are mislabelled. The final rusage/process-clock unit check agrees within the recorded tolerance. Runtime hardening repeated the five controls before pilot: **two intentional90-second stalls across the two batches, zero production stalls, zero relaunches**. Interruption is forwarded only through newly created handles, and every own descendant is collected before replacement. The initial failed AST setup’s log was overwritten before unique-attempt naming was added; its failed exit/CPU receipt and the precise unavailable-log limitation are retained, never rewritten as a success.

A filename-only inventory initially ranged over the exact named lane2 generated directory; no historical packet, evaluator, answer or solver-output content/hash was opened. All scientific copies are manifest-authenticated, unchanged and read only. No raw Eye/private fixture/historical answer, game/Steam/login/acquisition/install/contact/external research post, unrelated-process intervention, system/power change or power/event log was used. No other lane’s results changed. Ready pending handoffs are folded documentarily without waiting; their qualifications are preserved. AGENTS is unchanged. The shared IDEAS summary/rows, short README and existing stateful map node are updated, followed by map tests, staged artifact-budget validation and low-thread Git delivery.

Compact receipts and full proof: [results/delayed_tableau_source_proof_20261101](../results/delayed_tableau_source_proof_20261101/). Scientific bulk is ignored with committed hashes/sizes and regeneration commands. CLOCK.jsonl records before/after stage checkpoints and the final delivery checkpoint within the original3-hour awake cap.

## Ranked unbuilt follow-ups

'''
for rank,(identity,task,why) in enumerate(followups,1):note+=f'{rank}. **UNBUILT:** {task} {why}\n'
note+='\nNEXT: '+next_task+'\n'
(ROOT/'notes/DELAYED_TABLEAU_SOURCE_PROOF_20261101.md').write_text(note)

ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();anchor='<!-- delayed-encoding-redteam step799 -->';assert anchor in old
old=old[old.index(anchor):]
folds=[]
for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
    content=path.read_text()
    heading=content.splitlines()[0].upper() if content.splitlines() else ''
    if heading.startswith('DRAFT') or heading.startswith('# DRAFT') or heading in ('NOT_READY','STATUS: NOT_READY'):
        folds.append(dict(path=str(path.relative_to(ROOT)),status='not-ready-preserved'));continue
    old+='\n\n### Administrative fold: '+path.name+'\n\n'+content.rstrip()+'\n'
    folds.append(dict(path=str(path.relative_to(ROOT)),status='folded-documentarily',sha256=hashlib.sha256(content.encode()).hexdigest(),bytes=len(content.encode())));path.unlink()
summary='''On November 1, no readable Eye text appeared, and the puzzle remains unsolved.
We proved how the delayed card rules and the original nine-message source rules match their older encodings within their stated limits.
The synthetic checks passed, and an independent rebuild reproduced every table and fixture.
An older encoder was opened before the independent checker was sealed, so this run does not count as the required independent audit.
The next task is a fresh independent audit with a strict input list enforced before the seal.
'''
section='''
<!-- delayed-tableau-source-proof step802 -->
## Step802 — compositional delayed tableau and original nine-body source proof

|Date / Tier / ID|Hypothesis and test|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /802-law|Prove original k2 mechanics, nine-body source support and used one-hot lowering in both directions.|UNCLEAR whole-task / CONTROL_ORDER_MISSED: compact_class exposed before06:32:10UTC independent seal.21 algebraic obligations discharged within explicit domains; actual CNF N4–999,k2,d>=0; source original valid N6–9/11–18,A>=3. No N83 historical source theorem, no799 cadence replacement or795 regrade. [Report](DELAYED_TABLEAU_SOURCE_PROOF_20261101.md).|
|2026-11-01 / Tier1 /802-preflight|Actual constructor/checker/constraints/JSON/finalizer/renderer/parser/separate validator before pilot.|Four real fixtures14121variables/16630constraints;2admit/2reject;9labels. Five lifecycle controls repeated after readiness hardening; all handles collected;2intentional stalls total,0production stalls/relaunches. Positive/zero/low-positive, wrong delay/composition, missing rail tail, early-prefix/background, edited-position, cap/lost-count mutants detected;0late new pipeline controls. Seal-order failure remains.|
|2026-11-01 / Tier1 /802-local|Complete frozen primitive/queue/bank/exemption domains with two alphabets and both moduli.|1220primitive assignments/2440base-optimized comparisons,300motif assignments,998queue transitions/19514CNF assignments,5376ordered bank tuples/148admitted;7894literal rows.9local faults distinguished14–984times; finite sensitivity only, not population power.|
|2026-11-01 / Tier1 /802-pilot|Cold/warm extraction/build/full local tables and supplied-key costs, factor2 plus delivery.|PASS9.363wall seconds; cold/warm.505/.461s, identical tables. Forecast3007.052s versus9655.660s remaining,1800sreserve; no shrink/full799 census or unknown-key search.|
|2026-11-01 / Tier1 /802-bounded|N11/A3,4/R,I/d0,1,3 supplied-key nine-body fixtures, source-zero bindings and independent rebuild.|72checks/9864synthetic symbols;259926variables/303330constraints;48admit/24source-required rejects;0mismatches. All science/report files byte-identical in empty storage; separate local semantics/coverage and report recount pass. Source=False bindings are not source admission. No readable Eye text, family points, key bits, recovery/gate credit or actual-message run.|
'''
for rank,(identity,task,why) in enumerate(followups,1):section+=f'|2026-11-01 / Tier1 /802-{identity}|{task}|UNBUILT rank{rank}; {why}|\n'
ideas.write_text(summary+section+'\n'+old)
save('HANDOFFS.json',dict(folds=folds,waited_for_other_lanes=False,scientific_replay_of_handoffs=False))

readme='''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step802](notes/DELAYED_TABLEAU_SOURCE_PROOF_20261101.md) gives a compositional proof of delayed mechanics, the original nine-body small-N source support and the compiler primitives actually used, within explicit implementation limits.

**CONTROL_ORDER_MISSED.** An older encoder was opened before the independent checker seal. All 72 supplied-key synthetic checks and the independent empty-storage rebuild pass; 21 proof obligations and 7,894 local rows are covered. This run cannot replace step799’s missed independent-audit cadence. The historical source compiler does not cover N83. Zero family, key-bit or recovery credit;795 and799 remain unchanged.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Repeat the scoped audit in a fresh executor with an enforced input allowlist until the independent seal.
'''
(ROOT/'README.md').write_text(readme)
map_path=ROOT/'data/research-map.json';data=json.loads(map_path.read_text());node=next(n for n in data['nodes'] if n['id']=='stateful')
if 'Step802' not in node['observed']:
    node['observed']+=' Step802 compositional proof: CONTROL_ORDER_MISSED for pre-seal compact encoder exposure;21 soundness/completeness obligations have algebraic arguments within actual CNF N4–999,k2,d>=0 and original valid small-N nine-body source domains.72supplied-key checks/9864symbols,48admit/24source-required rejects,0mismatches;7894local rows and19514queue-CNF assignments. PilotPASS9.363s; factor2forecast3007.052s versus9655.660s remaining. Empty-storage rebuild and separate local/report checkers agree exactly.'
    node['limits']+=' Step802 does not replace799’s missed independent-audit cadence or regrade795. Historical source asserts maximum opening5 and does not encode N83; actual lowering requires domains<1000, with theorem N4–999. Source support and fixed/source=False bindings are different relations. Python/SAT execution and mathematical review remain trusted; no checked UNSAT certificate, unknown-key benchmark, source population power, readable Eye text, family points, recovered bits or recovery credit.'
node['next']=next_task+' Keep stopped unknown-key recovery searches stopped until new owner direction.'
for path,label in [('notes/DELAYED_TABLEAU_SOURCE_PROOF_20261101.md','Step802 scoped compositional proof and ordering qualification'),('results/delayed_tableau_source_proof_20261101/FINAL_LABEL.json','CONTROL_ORDER_MISSED; separate mechanical/source/lowering coverage'),('results/delayed_tableau_source_proof_20261101/PROOF_DISCHARGE.md','Actual compiler/source theorem domains and trusted boundary')]:
    if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=label))
map_path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
clock('after-ledger-delivery')

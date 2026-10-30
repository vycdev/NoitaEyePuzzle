"""Publish compact step510 receipts and lane1 ledger administration."""
import sys
sys.dont_write_bytecode=True
import importlib.util,json,platform
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('step510',ROOT/'scripts/w1_e2_coset_packed_gen_decision_20261030.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
NOTE=ROOT/'notes/W1_E2_COSET_PACKED_GEN_DECISION_20261030.md'
NEXT='Develop and power-test a shared-action state-path consistency check on fresh synthetic passages that already admit a global coset completion; keep all Eye inputs sealed.'

def fold_pending():
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();folded=[];skipped=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        if any('step'+str(n)+'_' in p.name for n in (496,504,501,502,503)):
            skipped.append(p.name);continue
        body=p.read_text();h=s.sha(p)
        marker='step510 fold sha256:'+h
        assert marker not in old,'duplicate fold'
        old+='\n\n<!-- '+marker+' path:'+str(p.relative_to(ROOT))+' -->\n\n## Step510 received administrative handoff: '+p.name+'\n\n'+body
        folded.append({'path':str(p.relative_to(ROOT)),'sha256':h,'bytes':p.stat().st_size});p.unlink()
    ledger.write_text(old)
    return {'folded':folded,'skipped_named_running_paths':skipped}

def main():
    s.clock('publication start');s.check_frozen();ctrl=s.read('CONTROLS.json');pilot=s.read('PILOT.json');main=s.read('MAIN.json');target=s.read('TARGET.json');audit=s.read('INDEPENDENT_AUDIT.json')
    fold=fold_pending();s.save('LEDGER_FOLD.json',fold)
    s.save('ENVIRONMENT.json',{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
      'workers':1,'CP_SAT_workers':1,'Node_V8_pool':1,'Node_UV_pool':1,'numerical_thread_environment':1,
      'priority':'nice +10 attempted once; sandbox returned setpriority Operation not permitted; continued single-worker',
      'package_installations':False,'other_process_intervention':False})
    p=pilot['summary'];m=main['summary'];t=target['statuses'];ps=target['p_add_one'];verdict=target['verdict']
    rows=[]
    for name,group in [('pilot '+a,z) for a,z in p.items()]+[(a,z) for a,z in m.items()]:
        rows.append('|'+name+'|'+'|'.join(f"{group[k]['SAT']}/{group[k]['n']}; U={group[k]['UNKNOWN']}" for k in ('componentwise','G83','GEN'))+'|')
    pr=[]
    for a,z in ps.items():pr.append('|'+a+'|'+'|'.join(f'{z[k]:.9f}' if k in z else 'not applicable' for k in ('componentwise','G83','GEN'))+'|'+target['arm_verdicts'][a]+'|')
    # Language-stratified diagnostics were not selection criteria.
    bulk=[json.loads(l) for l in (s.GEN/'MAIN_ROWS.jsonl').read_text().splitlines()]
    language={a:{lang:{k:sum(r[k]=='SAT' for r in bulk if r['arm']==a and r['language']==lang) for k in ('componentwise','G83','GEN')} for lang in ('en','fi')} for a in m}
    s.save('LANGUAGE_DIAGNOSTIC.json',{'posthoc_descriptive_only':True,'SAT_counts':language})
    timing={}
    for stage in ('PILOT','MAIN'):
        rr=[json.loads(l) for l in (s.GEN/(stage+'_ROWS.jsonl')).read_text().splitlines()]
        timing[stage]={k:{'total':sum(r['seconds'][k] for r in rr),'max':max(r['seconds'][k] for r in rr)} for k in ('componentwise','G83','GEN')}
    timing['TARGET']=target['seconds'];s.save('TIMING.json',timing)
    note=f'''# W1→E2 cycle-packed GEN decision — step 510

**{verdict}. No readable unknown text appeared or was sought.** The Eye results are componentwise **{t['componentwise']}** (necessary survival only), G83 **{t['G83']}**, GEN **{t['GEN']}**. Every SAT completion replays all four original maps exactly; no completion was used to decode a body. Main add-one p-values are G83 **{ps['K0_L3'].get('G83','not applicable')}**, GEN **{ps['K0_L3'].get('GEN','not applicable')}**; sensitivity values are **{ps['K0_L2'].get('G83','not applicable')}**, **{ps['K0_L2'].get('GEN','not applicable')}**. Both arms give **{verdict}**. This is a finite coset compatibility decision conditional on these passages and the frozen null, not plaintext recovery, cipher identification, a family exclusion, SIGNAL, or owner recovery-gate credit.

## Scope, sequence and preservation

Start **{s.START}**, four-hour measured-awake cap. UTC elapsed is charged conservatively on the owner-described never-sleeping Mac. [CLOCK](../results/w1_e2_coset_packed_gen_decision_20261030/CLOCK.jsonl) records a check before each stage and a checkpoint after each. Stage0 completed within20minutes. [SCOPE](../results/w1_e2_coset_packed_gen_decision_20261030/SCOPE.json) and the ordered [verdict table](../results/w1_e2_coset_packed_gen_decision_20261030/VERDICT_TABLE.json) were written before any new solve. All12 inherited source/receipt pins and the654-byte arrow payload hash matched. The payload SHA-256 is `{s.read('PINS.json')['arrow_seal']['sha256']}`. Stage0 hashed its bytes without decoding them. Stage4 read and decoded this seal exactly once; the exclusive TARGET_OPEN marker prevents a second call. No MAPS.json reader was rerun, no other Eye map was read, and no arrow values were printed. The original step210 reader, its pins and the step483 seal remain unchanged. As step483 already documented, these passages were historically exposed; this is no claim of a previously unseen target.

The original geometry, offsets k=(-5,1,2,8), map sizes20/21/22/20, shared25-character core and3/2-character prefixes are unchanged. [GEOMETRY](../results/w1_e2_coset_packed_gen_decision_20261030/GEOMETRY.json) copies only the inherited metadata. Owned paths are listed in SCOPE. No write was made to483 or to the five named running-step paths. All new temporary/cache/bulk writes are under this step's ignored generated directory. AGENTS.md did not grow. No private fixture, historical answer, raw Eye body, game/saves/login, download/installation, contact/external post, unrelated-process intervention, settings or power/event logs were accessed.

## Exact cycle-packing theorem and implementation

Use distinct vertex roles s(x), the physical site labelled x, and o(z), the physical preimage h^(-1)(z). The arrow x→z in map i imposes o(z)=g^(k_i)(s(x)). Each edge therefore joins positions in the same cycle of g; following a path proves that every connected component lies within one g-cycle. This does not require different components to occupy different cycles, nor does the repeated numeral in s(x) and o(x) equate those roles.

Choose a spanning tree in each bipartite component and lift its edge increments to integer potentials a(v), with root potential0. For every edge u→v of increment k, the closure residual is a(u)+k−a(v). Let D be the gcd of the absolute residuals, including D=0 when every residual is zero. A cycle length L satisfies every edge precisely when L divides D (every positive L divides0). The coordinate of each vertex is then a(v)+shift modulo L. Local admissibility also requires distinct site vertices to have distinct residues and distinct output vertices to have distinct residues; cross-role coincidence is permitted. These conditions are precomputed for every L=1..N.

The exact search fixes a deterministic component order. It assigns each component either to an already occupied cycle of admissible length L, enumerating every legal shift, or to a new cycle with every admissible L consistent with the total site budget. Occupancy is stored as two bitmasks, one for sites and one for output preimages. A placement is allowed precisely when its corresponding masks do not intersect the masks already in that cycle. The sum of occupied cycle lengths may not exceed N. Remaining sites are filled by singleton cycles, which is equivalent to choosing a full partition of N: any entirely unconstrained cycles can be replaced by singleton cycles without affecting any arrow. G83 uses483's unchanged independently validated packing solver, and a verified G83 witness is also an immediate GEN witness.

**Soundness.** Allocate the chosen cycle coordinate slots, fill all unused slots with the unused site labels, and define g as successor in each cycle. Assign h at the coordinate of o(z) to z. Separate site/output injectivity makes these assignments well-defined and injective; fill the remaining h images arbitrarily. Each edge then has exactly the required displacement, hence h(g^(k_i)(x))=z for every original arrow. Explicit independent permutation-power replay is required before any SAT result is accepted.

**Completeness.** Any legal h,g pair supplies a cycle length, coordinate and shift for every component. Its lengths pass closure and local injectivity, and its placements pass the two mask checks. The search enumerates those choices. Each cycle's origin may be rotated so the first assigned component has shift0. Cycles are named in first-use order, removing permutations of equal-length cycle labels. Existing cycles with identical length and occupancy are equivalent for all future components and visited once. These symmetry reductions preserve at least one representative of every completion. Thus exhausted search is UNSAT; a deadline is UNKNOWN. There is no cap on cycle lengths or number of occupied cycles beyond N.

## Solver gate and power pilot

[CONTROLS](../results/w1_e2_coset_packed_gen_decision_20261030/CONTROLS.json): **{ctrl['total']} cases,0 mismatches**, including all36 N3 and576 N4 h,g plants with the inherited partial domains; all1,296 complete N3 four-map tuples;200 inherited seeded N5/N6 plants/random injections; and the N3 strict-improvement supplement. Both inherited G83 routes agree with exhaustive truth. Direct GEN finished and agreed in **{ctrl['direct_GEN_finished']}** cases, and all SAT witnesses replay. The strict supplement has per-component83-analogue survival (L=3) but G3 UNSAT and GEN SAT, establishing the distinction between local survival and a global completion. Ten finalizer tests cover both refutations, UNKNOWN, G83-only fallback and new p cutoffs. The old483 finalizer is reused through a threshold adapter for definite SAT branches; the newly ordered protocol governs refutation and UNKNOWN precedence.

The [solver freeze](../results/w1_e2_coset_packed_gen_decision_20261030/SOLVER_FREEZE.json) preceded fresh pilot generation. Namespace510000000 supplies K0 seeds510000000..031, POS83 seeds510010000..031 and POSGEN seeds510020000..031. Every search has120seconds and one worker. GEN passed all64 applicable positive plants and had **0/96 UNKNOWN**; POS83 G83 passed **32/32**, so both deciders are powered. POSGEN need not satisfy G83, because arbitrary permutations can have several cycles.

|Arm|Componentwise survival|G83 SAT|GEN SAT|
|---|---|---|---|
{chr(10).join(rows)}

The largest fresh-pilot GEN time was **{max(z['seconds']['GEN']['max'] for z in p.values()):.6f}s**, versus the inherited direct solver's120-second timeouts; largest G83 time was **{max(z['seconds']['G83']['max'] for z in p.values()):.6f}s**. Each instance's measured timing and witnesses are retained in ignored PILOT_ROWS/MAIN_ROWS; compact totals are in [TIMING](../results/w1_e2_coset_packed_gen_decision_20261030/TIMING.json). The new solver's failure mode remains UNKNOWN at its cap, even though none occurred here.

The [independent audit](../results/w1_e2_coset_packed_gen_decision_20261030/INDEPENDENT_AUDIT.json) regenerated{audit['K0_exact_packet_replays']} K0 packets exactly and independently replayed{audit['physical_characters']} synthetic characters in both directions, rebuilding every action from its raw eight-swap tape. All64 positive packets regenerated exactly. Fresh direct GEN comparisons use a separate0.1-second search cap; all96 calls were UNKNOWN, so they supply no additional direct-comparison evidence. These diagnostic timeouts change no frozen score. The substantive direct comparison is the2,109 finished small controls.

## Main null, sensitivity and single Eye result

The prospective [main protocol](../results/w1_e2_coset_packed_gen_decision_20261030/MAIN_PROTOCOL.json) fixed256 K0 level3 cases at510100000 and64 level2 cases at510200000, each alternating English/Finnish50/50. The RA12 eight-swap key factory, source loader, geometry extraction and no-double/re-encryption checks are483's original code. The wrapper compiles that exact pinned source at its original filename; level3 is unchanged, and level2 replaces only the one literal TC level. No generator settings were chosen using the target. As inherited, TC uses m16,c=.015673386, public-book windows, and rejection until the specified geometry and map sizes hold. Attempts total **{main['attempts']['K0_L3']}** at level3 and **{main['attempts']['K0_L2']}** at level2. This conditions on a modified natural-text geometry and size prior, not all possible Eye sources, keys or the full nine-message opening structure. The source books are inherited, not fresh independent books.

[FREEZE](../results/w1_e2_coset_packed_gen_decision_20261030/FREEZE.json), containing the null survival rates, all source/solver/input pins, pilot outcome and verdict rules, was written before Stage4. Every null was scored by componentwise,G83,GEN; all finished. Global SAT implies componentwise survival, and the reported joint counts verify this per packet rather than multiplying marginal rates. The componentwise column is a necessary screen, not an independently certified h,g completion. It adds no new independent evidence when a global completion is SAT.

The single authorized Eye results are **componentwise {t['componentwise']}, G83 {t['G83']}, GEN {t['GEN']}**. Witnesses are saved only in an ignored sealed receipt, hashed in [TARGET](../results/w1_e2_coset_packed_gen_decision_20261030/TARGET.json), and were never applied to any body. For a SAT result, p=(1+joint-null-SAT)/(N+1); sensitivity uses65 rather than257.

|Null arm|Componentwise p (descriptive)|G83 p|GEN p|Arm verdict|
|---|---|---|---|---|
{chr(10).join(pr)}

Ordered verdicts: GEN UNSAT refutes GEN; otherwise G83 UNSAT with GEN SAT/unpowered refutes G83; powered SAT with p≤.01 is SURPRISING, .01<p≤.05 is WEAK, p>.05 or unresolved UNKNOWN is UNINFORMATIVE. If arm verdicts flip, final strength is WEAK at most. Both arms here are **{verdict}**. Null UNKNOWN counts are0, so requested SAT-count p and the conservative SAT+UNKNOWN bounds coincide. These conditional Monte Carlo ranks do not assert that the frozen null is the true Eye-generating law.

## Delivery

Safe pending rows are folded verbatim with hashes in [LEDGER_FOLD](../results/w1_e2_coset_packed_gen_decision_20261030/LEDGER_FOLD.json); named running-step paths are excluded if present. The daily summary contains five plain-English sentences. The existing saved-map research node is updated rather than adding a duplicate calibration node. Reproduction commands, dependencies, seeds and one-use target restrictions are in [REPRODUCE](../results/w1_e2_coset_packed_gen_decision_20261030/REPRODUCE.md). Generated bulk is ignored and inventoried by size/SHA-256. One-worker pools were fixed throughout; nice+10 was denied once by the sandbox and no escalation was attempted. Required map/artifact checks and Git delivery are recorded separately. All historical sources, receipts and owner recovery-gate provisions remain intact.

NEXT: {NEXT}
'''
    NOTE.write_text(note)
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    top=f'''On October 30, 2026, we built a faster exact checker for whether four published Eye passages can share two hidden rearrangement rules.
It agreed with all 2,109 small examples whose answers were known exactly.
It then found valid rules for all 64 made-up positive examples, with no unfinished results.
The real passages passed both global checks, but comparable examples from the reference cipher passed often enough that neither the main comparison nor the sensitivity check was surprising.
No readable unknown text appeared, and no message body was decoded.

## Step510 W1→E2 packed GEN decision — October30,2026

|Date / Tier / ID|Hypothesis and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 /510-controls|Exact component cycle-length/shift packing with separate all-different site/output preimages.|PASS2,109 controls,0 mismatches;2,109 direct GEN finishes agree; N3 strict supplement G3 UNSAT/GEN SAT; every SAT witness replayed.|
|2026-10-30 / Tier1 /510-power|Fresh namespace510000000;32 K0/32 POS83/32 POSGEN;120s,one worker.|BOTH powered. K0 component/G83/GEN=4/1/4; POS83=32/32/32; POSGEN=32/10/32. UNKNOWN0/96 GEN; max GEN{max(z['seconds']['GEN']['max'] for z in p.values()):.6f}s.|
|2026-10-30 / Tier1 /510-null|Freeze256 level3 and64 level2 K0 sets, EN/FI50/50, inherited geometry and RA12/TC factory.|L3 component/G83/GEN=24/15/24 of256; L2=9/6/9 of64; all UNKNOWN0. Geometry/size-conditioned inherited-book prior, not universal cipher/source law.|
|2026-10-30 / Tier1 /510-eye|Open only sealed four maps once after FREEZE; no body decode.|**{verdict}:** component {t['componentwise']} (necessary survival), G83 {t['G83']}, GEN {t['GEN']}; main pG83={ps['K0_L3'].get('G83')},pGEN={ps['K0_L3'].get('GEN')}; sensitivity={ps['K0_L2'].get('G83')}/{ps['K0_L2'].get('GEN')}. Witnesses replay all arrows. No readable text, recovery credit, SIGNAL or family exclusion. [Report](W1_E2_COSET_PACKED_GEN_DECISION_20261030.md).|

NEXT: {NEXT}

## Previous daily summary retained

'''
    ledger.write_text(top+old)
    dp=ROOT/'data/research-map.json';data=json.loads(dp.read_text())
    node=next(n for n in data['nodes'] if any(e['path']=='notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md' for e in n.get('evidence',[])))
    node['observed']+=f" Step510: cycle-packed GEN passes2,109 controls; fresh POS83/POSGEN GEN32/32 each,0 UNKNOWN. Eye G83/GEN SAT with exact arrow replay. Main K0 G83/GEN15/24 of256, sensitivity6/9 of64; p=.062257/.097276 and.107692/.153846; UNINFORMATIVE."
    node['limits']+=' Step510 supersedes only the previously unrun global decision: four sealed maps consumed once, no body decode or cipher identification. Conditional geometry/size/book/key null does not establish a universal source law; componentwise survival is necessary only.'
    node['next']=NEXT;node['evidence'].append({'path':'notes/W1_E2_COSET_PACKED_GEN_DECISION_20261030.md','label':'Step510 exact packed GEN, powered frozen main and sensitivity decision'})
    dp.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    (s.OUT/'REPRODUCE.md').write_text('''# Synthetic-only reproduction

Preserve all original receipts. Never rerun stage4 or open TARGET_WITNESSES to decode a body.
No installation is needed. Use /Users/vycdev/eyeloop/venv/bin/python -B and Node with
one worker and OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1,
UV_THREADPOOL_SIZE=1, Node --v8-pool-size=1. Full inherited book paths and hashes are in
results/fingerprint_catalogue_20261029/PROTOCOL.json; the source loader validates them.
Python/ortools/scipy/numpy versions are recorded in ENVIRONMENT.json.

Original sequence:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage0
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage1
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage2
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_gen_decision_20261030.py stage3
/Users/vycdev/eyeloop/venv/bin/python -B scripts/w1_e2_coset_packed_audit_20261030.py
```

Stage4 was a one-use authorized call and is deliberately omitted from reproduction commands.
To reproduce the synthetic stages, import the module under a new name, redirect OUT/GEN to a
new ignored directory, create it, set START to current UTC, copy the frozen SCOPE/GEOMETRY/
PINS/VERDICT_TABLE there, and call stage1,stage2,stage3 in that order. Do not call stage0
in the original directory. The generator reads only original GEOMETRY metadata and public
source dependencies, never Eye arrows. The step510 audit helper uses fixed original paths;
reproduce its comparisons by importing its component functions, not by invoking it against
historical receipts. Fresh direct comparisons have a0.1-second search cap and retain UNKNOWN.
Do not run the closeout helper in reproduction: it edits the ledger and research map.

Seeds: K0 pilot510000000/32, POS83 510010000/32, POSGEN510020000/32;
main510100000/256 level3, sensitivity510200000/64 level2, alternating en/fi.
All fresh primary solver caps120seconds. Runtime can vary; UNKNOWN never becomes UNSAT.
''')
    import importlib.metadata
    env=s.read('ENVIRONMENT.json');env['versions']={p:importlib.metadata.version(p) for p in ('numpy','scipy','ortools')};s.save('ENVIRONMENT.json',env)
    manifest=[]
    for f in sorted(s.GEN.iterdir()):
        if f.is_file():manifest.append({'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':s.sha(f)})
    s.save('MANIFEST.json',{'generated':manifest,'regeneration':'REPRODUCE.md; target witnesses are one-use sealed evidence, not reproduction inputs'})
    s.clock('publication checkpoint');print(json.dumps({'verdict':verdict,'folded':len(fold['folded']),'note':str(NOTE.relative_to(ROOT))}),flush=True)
if __name__=='__main__':main()

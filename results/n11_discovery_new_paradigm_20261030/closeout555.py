"""Seal audit, compact task report and lane1 handoff; no new search."""
import json,statistics,sys
from pathlib import Path
import common555 as c
c.install();c.history()

def load(name):return json.loads((c.ROOT/name).read_text())
def manifest():
    generated=[]
    for p in sorted((c.ROOT/'generated').rglob('*')):
        if p.is_file():generated.append(dict(path=str(p.relative_to(c.ROOT)),bytes=p.stat().st_size,sha256=c.digest(p)))
    c.save('GENERATED_MANIFEST.json',dict(files=generated,total_bytes=sum(x['bytes'] for x in generated),
        regeneration='See REPRODUCE.md; stage0_555.py, clang++ -std=c++17 -O3 actions555.cpp -o generated/actions555, pilot555.py; discovery555.py only on POWER_PASS; closeout555.py --manifest-only after closeout stdout is closed.'))
    return generated

def main():
    before=c.clock('closeout_before');reg=load('REGRESSION.json');tiny=load('TINY_CONTROLS.json')
    pilot=load('POWER_PILOT.json');n11=load('N11_DISCOVERY.json');freeze=load('FREEZE.json')
    assert reg['status']=='PASS' and tiny['status']=='PASS'
    pins=[]
    for name,want in freeze['files'].items():
        got=c.digest(c.ROOT/name);pins.append(dict(path=name,expected=want,actual=got,match=got==want))
    assert all(r['match'] for r in pins)
    assert c.digest(c.ROOT/'REGRESSION.json')==freeze['baseline_sha256']
    assert c.digest(c.ROOT/'generated/actions555')==freeze['binary_sha256']
    assert c.digest(c.ROOT/'discovery555.py')==load('N11_CONDITIONAL_PROTOCOL.json')['code_sha256']
    for row in load('SOURCE_MANIFEST.json')['rows']:
        assert c.digest(Path(row['path']))==row['expected']
    from solver270 import physical,legal
    from source_probability import probability
    subsets=[]
    for tag in (555000000,555000001):
        full=load(f'generated/solver/P2_{tag}.output.json')
        if not full['complete']:continue
        fullset={tuple(r['plaintext']) for r in full['classes']}
        row=next(r for r in pilot['rows'] if r['mode']=='P2' and r['tag']==tag)
        assert row['planted_class_found'],('complete catalogue excludes planted witness',tag)
        for mode in ('P1','517'):
            partial=load(f'generated/solver/{mode}_{tag}.output.json')
            assert {tuple(r['plaintext']) for r in partial['classes']}<=fullset
            subsets.append(dict(tag=tag,method=mode,partial_classes=len(partial['classes']),subset=True))
    records=[];witnesses=0
    for row in reg['rows']:
        records.append((row['tag'],f'baseline_tiny{row["tag"]}'))
    for row in tiny['rows']+pilot['rows']+n11.get('rows',[]):
        if row.get('output_sha256'):
            name=f'{row["mode"]}_{row["tag"]}'
            assert c.digest(c.ROOT/f'generated/solver/{name}.output.json')==row['output_sha256']
            records.append((row['tag'],name))
    for tag,stem in records:
        packet=load(f'generated/solver/packet{tag}.input.json');out=load(f'generated/solver/{stem}.output.json')
        for record in out['classes']:
            text=c.history().split(record['plaintext'],packet['params']['lengths']);key=record['key']
            assert tuple(record['plaintext'])==c.canon(record['plaintext'])
            assert legal(key) and physical(key,text)==packet['ciphertext']
            assert c.history().old.encode(key,text)==packet['ciphertext']
            assert c.history().old.decode(key,packet['ciphertext'])==text
            assert str(probability(packet['params'],text))==record['source']
            witnesses+=1
    for row in reg['packets']:
        assert c.digest(c.ROOT/f'generated/solver/packet{row["tag"]}.input.json')==row['expected']
    for tag,want in load('FRESH_N9_INPUT_SEAL.json')['packets'].items():
        assert c.digest(c.ROOT/f'generated/solver/packet{tag}.input.json')==want
    c.save('AUDIT.json',dict(status='PASS',frozen_code_pins=pins,old_source_pins=len(load('SOURCE_MANIFEST.json')['rows']),
        complete_tiny_catalogues=36,physical_source_witnesses=witnesses,output_records=len(records),N9_partial_subsets=subsets,
        independent_replay='solver270 inverse-card scatter plus historical forward encode/decode; exact Fraction source',
        checkpoint=c.clock('audit_checkpoint')))
    generated=manifest()
    base=statistics.median(r['wall_seconds'] for r in reg['rows']);med={m:statistics.median(r['whole_wall_seconds'] for r in tiny['rows'] if r['mode']==m) for m in ('P1','P2')}
    verdict=n11['verdict'];stop=not pilot['passing']
    nxt=('Independently audit P2’s sealed N9 catalogue and completeness proof, with no new solver-discovery runs before step566.' if stop else
        'Run the N13 synthetic discovery rung before drafting a frozen recovery gate.' if verdict=='DISCOVERY_PASS_N11' else
        'Record the measured discovery scaling curve and keep the N11 solver-discovery line at rest through step565.')
    lines=[f'# N11 discovery by new paradigms — step555', '',f'**Verdict: {verdict}.** No readable unknown text appeared. All inputs are anonymous synthetic symbols; no Eye input was read, hashed or fitted. This changes no scoreboard weight and earns no owner recovery-gate credit.','',
        'Owner/orchestrator Tier1, lane4. Conservative start **2026-10-30T07:00:00Z**, four-hour monotonic awake cap. One numerical worker at a time; all numerical thread pools1. The sandbox denies lowering process priority. All new writes, temporary files, compiler products and caches stay in this clone’s ignored generated/ area or its new task files. No install, download, external research post, other-process intervention, game/private input or settings access occurred. Lane1-owned ledger, README, AGENTS and research-map files were not edited.','',
        '## Baseline and design','',
        f'**50/50 source/freeze pins**, **12/12 tiny packet/reference/output pins**, and **2/2 N11 development input pins** match517. Regenerated exhaustive reference TSVs reproduce the historical byte hashes. All12 replayed517 catalogues compare exactly after JSON round-trip and sorted canonical dumps. Catalogue identity includes every canonical plaintext, exact source Fraction and completion; arbitrary witness choice, runtime fields and list order are excluded. Full historical outputs are separately authenticated byte-for-byte. Stage0 took **{reg["stage_seconds"]:.3f}s**. [Regression](../results/n11_discovery_new_paradigm_20261030/REGRESSION.json).','',
        'P1 enumerates distinct effective actions Uj=U0(T0⁻¹Tj), intersects compatible common-factor sets, and uses paired-state next-read equations to force reader-site entries. It tests source-motif isomorph kernels only under guaranteed or explicitly enumerated equal-word premises. P2 expands the finite inverse-card constraints into one-hot CNF with canonical first appearances, unused-reader ordering and invertible card-label normalization. One persistent Glucose instance retains learned clauses across read refinements and canonical-class blocks. Both construct legal full witnesses and independently replay every accepted class. [Design, soundness and completeness](../results/n11_discovery_new_paradigm_20261030/DESIGN.md).','',
        'The initial DESIGN preceded new-paradigm timing. Development on control000 corrected the OR-Tools container-slicing adapter and selected the fixed min(2N+1,body length) SAT read horizon. All code, design, binary, budgets and fresh seeds were frozen before the binding tiny suite and before fresh N9 generation. The original seven-read development SAT probe exercised six refinements in the same solver instance. No fresh packet was used for tuning.','',
        '## Exact tiny controls','',
        '**P1:12/12; P2:12/12** exact complete catalogues, each with28 positive class occurrences. Fixture463000006 has15 legal classes;008/009 each have zero and final INFEASIBLE. P1 final INFEASIBLE denotes complete exhaustive search with no remaining unlisted class; P2 denotes SAT UNSAT after canonical-class blocks. No independently checked UNSAT proof certificate is claimed. All accepted keys physically re-encrypt with both implementations. These are discovery class catalogues, not posterior weights or complete key-fibre catalogues.','',
        '|Tiny median wall time|517|P1|P2|','|---|---:|---:|---:|',
        f'|Seconds|{base:.6f}|{med["P1"]:.6f}|{med["P2"]:.6f}|',
        f'|Descriptive speedup versus517|1|{base/med["P1"]:.3f}×|{base/med["P2"]:.3f}×|','',
        'P1/P2 timings include new interpreter startup; the baseline’s stage0 proposal-pipeline times reuse its interpreter. This conservatively disadvantages the new methods on tiny controls. All N9 comparisons use the same fresh-process whole-pipeline scope. [Controls](../results/n11_discovery_new_paradigm_20261030/TINY_CONTROLS.json).','',
        '## Frozen fresh N9 power pilot','',
        'Tags555000000/001 use the unchanged scale4 source: N9,A3,m2,L476; the tiny controls use A3,m1,L99 at N6/N7. Each method receives300 seconds per packet, including construction, replay and startup. Native allowances are298 seconds. Input-only outputs are sealed before planted grading. Completion requires exhaustion/UNSAT after class blocks. A cap is UNKNOWN, never an empty catalogue. The gate requires both complete new N9 catalogues and at least5× median whole-pipeline speedup, after all12 exact controls. Capped baseline completion times provide lower bounds only; capped new methods establish no speedup.','',
        '|Packet|Method|Seconds|Classes|Complete|Plant found|Peak MiB|','|---|---|---:|---:|---|---|---:|']
    for r in pilot['rows']:
        mem=f'{r["peak_memory_bytes"]/2**20:.1f}' if r.get('peak_memory_bytes') is not None else 'unavailable'
        lines.append(f'|{r["tag"]}|{r["mode"]}|{r["whole_wall_seconds"]:.3f}|{r["classes"]}|{r["complete"]}|{r["planted_class_found"]}|{mem}|')
    lines+=['','|Method|N9 median seconds|Established speedup|Elapsed-time ratio only|Gate|','|---|---:|---|---:|---|']
    for mode,s in pilot['summary'].items():
        speed=f'{s["speedup"]:.3f}×'+(' lower bound' if s['speedup_is_lower_bound'] else '') if s['speedup'] is not None else 'unestablished (incomplete)'
        lines.append(f'|{mode}|{s["median_wall_seconds"]:.3f}|{speed}|{s["capped_elapsed_ratio"]:.3f}×|{"PASS" if s["passes"] else "FAIL"}|')
    lines+=['','P2 bundles a new SAT solver, symmetry handling and initial read horizon; the race does not isolate the causal contribution of any single component.','', '[Power pilot and per-packet receipts](../results/n11_discovery_new_paradigm_20261030/POWER_PILOT.json). Single serial timing draws on a shared machine are not population runtime estimates. Tiny speedups do not establish N11 scaling.','', '## N11 outcomes','']
    if stop:
        lines+=['The power gate fails. All four N11 discovery packets are **NOT RUN**:425200002,425200006,555000002,555000003. The two historical inputs were hash-reproduced in stage0; neither fresh N11 input is generated. There are no N11 class counts, planted-discovery results, completion times or memory measurements to report from this task. This stage is rule-blocked by the required power stop, not an implementation blocker. The solver-discovery line rests through **step565 inclusive** (at least ten following steps).']
    else:
        lines+=['|Packet|Method|Seconds|Classes|Complete|Plant found|Peak MiB|','|---|---|---:|---:|---|---|---:|']
        for r in n11['rows']:
            if r.get('status')=='NOT RUN':lines.append(f'|{r["tag"]}|{r["mode"]}|NOT RUN|—|—|—|—|');continue
            mem=f'{r["peak_memory_bytes"]/2**20:.1f}' if r.get('peak_memory_bytes') is not None else 'unavailable'
            lines.append(f'|{r["tag"]}|{r["mode"]}|{r["whole_wall_seconds"]:.3f}|{r["classes"]}|{r["complete"]}|{r["planted_class_found"]}|{mem}|')
    done=c.clock('research_closeout_checkpoint')
    lines+=['', '[N11 stage receipt](../results/n11_discovery_new_paradigm_20261030/N11_DISCOVERY.json). Timed failure supplies no model exclusion, cipher SIGNAL, language-prior result, plaintext recovery or gate credit. The owner98% plus proven-equivalence recovery gate remains unchanged.','',
        '## Preservation and delivery','',f'The final scientific audit replays **{witnesses} persisted positive witnesses** and rechecks all historical and task freeze pins. Bulk catalogues, raw enumerations, logs, models and binaries remain ignored with SHA256/size receipts. [Audit](../results/n11_discovery_new_paradigm_20261030/AUDIT.json), [manifest](../results/n11_discovery_new_paradigm_20261030/GENERATED_MANIFEST.json), [reproduction](../results/n11_discovery_new_paradigm_20261030/REPRODUCE.md).','',
        f'Research closeout checkpoint: **{done["utc"]}**, **{done["awake_seconds"]:.3f} awake seconds** from the conservative start; Git delivery remains inside the same four-hour cap. Staged artifact-budget and delivery status are recorded in DELIVERY_CHECKS.json. Lane1 receives only this task’s pending handoff; no research-map build is run here.','',f'NEXT: {nxt}','']
    note=c.REPO/'notes/N11_DISCOVERY_NEW_PARADIGM_20261030.md';note.write_text('\n'.join(lines))
    pending=c.REPO/'notes/pending/step555_IDEAS_ROWS.md'
    pending.write_text(f'''# Step555 Tier1 handoff

We built two synthetic discovery methods and both exactly matched all twelve tiny controls; P2 completed the two fresh N9 catalogues with102 and303 classes and both planted classes included. Its median speedup lower bound is2.182×, below the required5× release threshold, so the verdict is {verdict}, all N11 runs are withheld and the discovery line rests through step565; no readable text or Eye-input work occurred.

|Tier|Hypothesis / test|Result and numbers|Scope / evidence|
|---|---|---|---|
|1 /555-regression|Step517 can be replayed without changing its catalogue.|PASS:50 source/freeze pins,12 exact tiny packet/reference/output comparisons,2 N11 input hashes;28 positive class occurrences.|Canonical JSON round-trip comparisons; full historical files separately hash-authenticated.|
|1 /555-P1|Isomorph-forced relative-action enumeration eliminates the unknown-shuffle discovery bottleneck.|Tiny12/12 exact; median{med['P1']:.6f}s, descriptive{base/med['P1']:.3f}× versus517. N9 complete{pilot['summary']['P1']['N9_complete']}/2; power pass={pilot['summary']['P1']['passes']}.|Direct effective-action/common-factor enumeration; no posterior weights or Eye fit.|
|1 /555-P2|Symmetry breaking and persistent learned SAT clauses improve action discovery.|Tiny12/12 exact; median{med['P2']:.6f}s, descriptive{base/med['P2']:.3f}× versus517. N9 complete{pilot['summary']['P2']['N9_complete']}/2;102/303 classes, both plants included;2.182× speedup lower bound, below5×.|Exact CNF, physical replay, canonical class blocks; retained one SAT instance across refinements.|
|1 /555-stop|Only >=5× median N9 gain releases N11 discovery.|{verdict}; N11 status={n11['status']}. No scoreboard weight, cipher SIGNAL, family exclusion or recovery-gate credit.|[Report](../N11_DISCOVERY_NEW_PARADIGM_20261030.md); [pilot](../../results/n11_discovery_new_paradigm_20261030/POWER_PILOT.json).|

NEXT: {nxt}
''')
    print(json.dumps(dict(verdict=verdict,witnesses=witnesses,generated_bytes=sum(x['bytes'] for x in generated),checkpoint=done)))

if __name__=='__main__':
    if '--manifest-only' in sys.argv:manifest()
    else:main()

"""Publish step 483 after its fixed pilot, preserving all historic records."""
import importlib.util, json, hashlib, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('step483',ROOT/'scripts/w1_e2_coset_global_completion_20261030.py')
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
OUT=s.OUT;GEN=s.GEN
NOTE=ROOT/'notes/W1_E2_COSET_GLOBAL_COMPLETION_20261030.md'
NEXT='Develop an exact GEN solver that packs cycle components, and validate it before a fresh power pilot.'
def main():
    pilot=json.loads((OUT/'PILOT.json').read_text()); controls=json.loads((OUT/'CONTROLS.json').read_text())
    audit=json.loads((OUT/'INDEPENDENT_AUDIT.json').read_text())
    verdict=s.finalizer(model_valid=controls['passed'],power_pass=pilot['passed'])
    assert verdict in ('POWER_FAIL','MODEL_INVALID'), 'This closeout only handles a binding pre-target stop.'
    s.clock('closeout before publication')
    s.save('FREEZE.json',{'status':'NOT_RELEASED','reason':verdict,'main_protocol_frozen':False,
      'pilot_protocol':'32 K0,32 SUPPORT,32 POS83,32 POSGEN; 120-second search caps, one worker; fixed namespace483000000; main only after >=31/32 applicable positives, K0 joint upper95<.5 and >=90% finished',
      'pilot_seed_blocks':{'K0':483000100,'SUPPORT':483100100,'POS83':483010000,'POSGEN':483020000},
      'source_sha256':{str(p.relative_to(ROOT)):s.sha(p) for p in [ROOT/'scripts/w1_e2_coset_global_completion_20261030.py',ROOT/'scripts/w1_e2_coset_global_generators_20261030.cjs',ROOT/'results/coset_finite_cycle_certificates_20261029/finite210.py',ROOT/'results/coset_finite_cycle_certificates_20261029/run210.py',ROOT/'results/marathon22_s2_late_returns_20261030/encoders.cjs',ROOT/'results/marathon18_late_resync_20261029/encoders.cjs',ROOT/'results/key_source_two_lever_corner_20261030/tc109.cjs',ROOT/'scripts/passage_map_group_structure_20261029.cjs']},
      'sequencing':'No main freeze or main draws after failed pilot. Pilot source/seed rules preceded its draw in task/code; this receipt is a post-pilot inventory, not a prospective freeze.'})
    s.save('MAIN.json',{'status':'NOT_RUN','reason':verdict,'cases':0,'requested_counts':{'K0_EN':128,'K0_FI':128,'SUPPORT':128,'POS83':64,'POSGEN':64}})
    s.save('TARGET.json',{'verdict':verdict,'G83':'NOT_RUN','GEN':'NOT_RUN','seconds':{'G83':None,'GEN':None},
      'reason':'Binding synthetic power gate; no Stage4 sealed-arrow open, completion, witness or decode.',
      'stage0_published_map_decodes':1,'stage4_arrow_opens':0,'decoded_bodies':0,'readable_unknown_text':False})
    rows=[json.loads(line) for line in (GEN/'PILOT_ROWS.jsonl').read_text().splitlines()]
    timings={}
    for test in ('componentwise','G83','GEN'):
        a=sorted(r['seconds'][test] for r in rows)
        timings[test]={'minimum':a[0],'median':(a[len(a)//2-1]+a[len(a)//2])/2,'maximum':a[-1],'total':sum(a)}
    s.save('TIMING.json',timings)
    s.save('PRIORITY.json',{'requested_nice':10,'result':'nice: setpriority: Operation not permitted; command continued normally in sandbox',
      'workers':1,'CP_SAT_num_search_workers':1,'numerical_thread_env':1,'Node_v8_pool':1,'Node_uv_pool':1,'other_process_intervention':False})
    import platform,importlib.metadata
    s.save('ENVIRONMENT.json',{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
      'versions':{name:importlib.metadata.version(name) for name in ('numpy','scipy','ortools')},
      'installation_performed':False})
    summary=pilot['summary'];table=[]
    for arm in ('K0','SUPPORT','POS83','POSGEN'):
        z=summary[arm];cells=[]
        for test in ('componentwise','G83','GEN'):
            t=z[test];cells.append(f"{t['pass']}/{t['n']} [{t['CP95'][0]:.4f},{t['CP95'][1]:.4f}]; U={t['unknown']}")
        table.append('|'+arm+'|'+'|'.join(cells)+'|')
    geometry=json.loads((OUT/'GEOMETRY.json').read_text());grows=[]
    for p in geometry['passages']:
        grows.append(f"|{p['id']}|[{p['start']},{p['end']})|[{p['other_start']},{p['other_end']})|{p['offset']:+d}|{p['length']}|{p['distinct']}|")
    kth=summary['K0']['joint'];pos=summary['POSGEN']['GEN']
    note=f'''# W1→E2 global coset completion — step 483

**{verdict}. No readable unknown text appeared or was sought.** Both Eye solves are **NOT RUN** and the Stage4 arrow seal remains unopened. The exact solver controls pass, but the general-permutation positive pilot recovers only **{pos['pass']}/32** SAT completions, with **{pos['unknown']} UNKNOWN**, below the mandatory31/32. A timeout on a verified plant is a search failure, never a refutation. Main calibration is blocked by this binding power gate, not missing data, missing implementation, or the three-hour limit.

The pilot's K0 componentwise survival is **{summary['K0']['componentwise']['pass']}/32**, compared with32/32 in each positive arm. Thus componentwise survival alone already separates these particular planted prior draws. It does **not** authorize a calibrated Eye-surprise verdict after the failed gate. The historical step210 Eye survival remains unresolved; no new h,g completion, ciphertext decoding, family exclusion, SIGNAL, or owner recovery-gate credit is claimed.

## Input geometry and seal

Start **2026-10-30T04:24:49+00:00**, cap10,800 measured awake seconds. UTC elapsed is charged conservatively on the owner-described never-sleeping Mac. [CLOCK](../results/w1_e2_coset_global_completion_20261030/CLOCK.jsonl) records stage starts, case starts and checkpoints. Stage0 completed within its20-minute allowance. The original step210 bounded reader decoded canonical records1–4 exactly once, after verifying its three historical pins. An AST wrapper changed only its final return from maps to records. No other MAPS record was decoded. Arrows were written to an ignored sealed file, whose hash is in [ARROW_SEAL](../results/w1_e2_coset_global_completion_20261030/ARROW_SEAL.json); no arrow values were printed or used in solver work.

MAPS SHA-256: `{geometry['pins']['MAPS.json']}`. The original reader/code and support generator are pinned in [GEOMETRY](../results/w1_e2_coset_global_completion_20261030/GEOMETRY.json). Coordinates are zero-based c1, the original c index minus one, with exclusive ends; historical detector cuts are24 for both bodies.

|Record|W1|E2|Offset|Length|Domain/range size|
|---|---|---|---:|---:|---:|
{chr(10).join(grows)}

W1 overlaps: records1/3 and2/4 each share25 positions. E2 overlaps:1/2 and3/4 each share25 positions. All other within-side passage pairs are disjoint. Equal-plaintext planting therefore requires a25-character core copied into W1[31:56],W1[61:86],E2[36:61],E2[71:96], with common three- and two-character prefixes. This geometric dependence is retained rather than treating the four maps as unrelated injections.

Input limitation: an initial80-line preview of the allowed frozen DETECTOR_REPLAY receipt exposed six arrows of the unrelated A passage (E4/W4). It exposed none of the four W1/E2 maps. This is disclosed in ARROW_SEAL; the target was historically exposed, so no claim of previously unexposed Eye data is made. No raw Eye file or private fixture was read or hashed.

## Exact models and independent controls

Let k=(-5,1,2,8), with right-to-left composition. G83 introduces site coordinates p(x) and coordinates q(z)=p(h^(-1)(z)), each injective within its own role. Every original arrow is exactly q(z)-p(x)=k_i modulo83. The primary implementation first solves these equalities in a bipartite site/output graph. Within each connected component all coordinates differ by fixed residues. CP-SAT packs component shifts with separate global all-different constraints for all sites and all output preimages. This enforces cross-component h injectivity and distinct g-cycle positions simultaneously.

Soundness: fill unused site coordinates, define g as successor on the83 coordinates, and set h at the site occupying q(z) to z. Separate injectivity guarantees that h completes to a permutation. Every original arrow then holds. Completeness: any legal h and83-cycle g induces exactly these p,q values and component shifts. Fixing one shift to zero only chooses the cycle origin. A second independent encoding uses per-arrow modular equations directly, without the component graph. Both routes independently solve every control; witnesses are replayed by explicit permutation powers.

GEN uses all-different arrays g,g²,g⁴,g⁸,g⁵,g⁻⁵,h. Element constraints enforce g²(x)=g(g(x)),g⁴(x)=g²(g²(x)),g⁸(x)=g⁴(g⁴(x)),g⁵(x)=g⁴(g(x)), and g⁻⁵(g⁵(x))=x. Original arrows constrain h(g^k_i(x))=z. These equalities are sound and complete for every permutation, including all cycle types. The production decider first applies step210's necessary obstruction, then accepts any independently verified G83 witness as a GEN witness, otherwise uses this unrestricted encoding. UNKNOWN is preserved.

[CONTROLS](../results/w1_e2_coset_global_completion_20261030/CONTROLS.json): **2,108 cases, zero mismatches**. All36 h,g pairs atN3 and576 atN4 use predetermined alternating full/N−1 domains, with truth catalogues built by exhaustive h,g enumeration. All1,296 complete four-map tuples atN3 are checked against full enumeration. Another200 seeded randomN5/N6 cases use brute-force g enumeration and exact injective completion of h; this elimination of h is equivalent to checking all h. Each case exercises both G83 routes and direct GEN. Every SAT witness is checked on its original arrows. All eight requested final verdict branches pass the same finalizer used here; no target result is invented.

A post-pilot synthetic supplement exhibits strict global improvement: atN3, maps(empty,{{0:0,1:1}},{{0:1,2:2}},empty) have both relation components admitting3, but both independent global cycle encodings prove UNSAT while unrestricted GEN returns verified SAT. The same finalizer gives the synthetic G83-only refutation branch. This supplement does not regrade or rescue the failed pilot. [Independent audit](../results/w1_e2_coset_global_completion_20261030/INDEPENDENT_AUDIT.json) also regenerates32 K0 packets exactly and independently replays all7,008 characters with the inverse face-location machine, rebuilding raw actions from the eight-swap tapes, plus64 exact positive packet regenerations.

## Geometry-matched generators and pilot

K0 reuses the canonical fixed-reader codec from465/474, the exact RA12 eight-swap key factory, and the same TC base prior(m16,level3,c=.015673386). English/Finnish public-book windows are sampled, the equality geometry is planted, and independent source/key draws are rejected until the four map sizes are20/21/22/20. There are16EN+16FI accepted sets, **1,418 attempts**, and **7,008** independently decoded/re-encrypted accepted characters. This is a geometry-and-size-conditioned modified-natural-source prior, not an unconditional English/Finnish or Eye source claim. All four maps are extracted from ciphertext by positional relabelling; every planted span, injection and no-double property is checked.

POS83 and POSGEN use random h and respectively a random83-cycle or arbitrary random permutation g. Their deck charts are I,g⁶ on W1 and h∘g,h∘g⁸ on E2. Placing the same core and prefixes in these charts gives exactly the four declared coset restrictions and passage overlaps. Every planted full h,g witness is verified before solving, and extracted sizes and no-double conditions match. These are segment-chart coset positives, not a claim of one common letter-action cipher across segment boundaries.

SUPPORT reuses the pinned passage-map step's fixed-support pairing kernel verbatim on the fresh matched K0 prototypes. Every domain, range, and cross-support set intersection is preserved exactly for that prototype. Target support labels are never opened. Independent pairing shuffles can break positional overlap relations; this arm is therefore a support-matched map null, not a guaranteed realizable four-passage ciphertext null. This limitation of the requested inherited control cannot be concealed as complete geometric matching; K0 and both positives supply the actual geometric passage calibration.

The post-pilot necessary core-closure audit passes32/32 in each physical K0/positive arm and **{audit['post_pilot_geometric_core_closure_audit']['SUPPORT']['necessary_core_closure']}/32** in SUPPORT. The audit is descriptive and does not change the frozen solver scores. Calibration conditions on these four passages and map sizes; it does not reproduce the entire nine-body opening tree or condition on every accidental target support intersection.

Pilot namespace483000000; seeds and source inventory are in [FREEZE](../results/w1_e2_coset_global_completion_20261030/FREEZE.json). That file is a post-pilot inventory, **not** a prospective main freeze. The planned main freeze was never released. Each arm has32 cases. Search caps are120 seconds, one CP-SAT worker; small model-building/verification overhead is included in the measured times. Arbitrary-permutation positives are required to pass GEN; only POS83 is required to pass G83 as well. Treating POSGEN G83 failures as solver failures would be mathematically wrong.

|Arm|Componentwise survival [exact95% CI]; UNKNOWN|Global G83 [exact95% CI]; UNKNOWN|Global GEN [exact95% CI]; UNKNOWN|
|---|---|---|---|
{chr(10).join(table)}

Componentwise survival means step210 has no general obstruction, not a SAT certificate. Binomial intervals use exact two-sided Clopper–Pearson bounds on verified SAT/survival counts; UNKNOWN is separately reported and never relabelled UNSAT. K0 joint(componentwise AND G83) is **{kth['pass']}/32**, with one-sided95% upper bound **{pilot['K0_joint_one_sided_upper95']:.6f}**. Individual G83/GEN solves finished in **{pilot['finished_fraction']:.2%}** of calls; **87.5%** of map sets finished both global solves. The applicable-positive rule {'passes' if pilot['positive_gate'] else 'fails'}; all criteria must pass, so the verdict is {verdict}.

Total pilot solve/check time: componentwise **{timings['componentwise']['total']:.3f}s**, G83 **{timings['G83']['total']:.3f}s**, GEN **{timings['GEN']['total']:.3f}s**. Maximum per-case measured G83/GEN times are **{timings['G83']['maximum']:.6f}s / {timings['GEN']['maximum']:.6f}s**. See [TIMING](../results/w1_e2_coset_global_completion_20261030/TIMING.json) and [PILOT](../results/w1_e2_coset_global_completion_20261030/PILOT.json). Main counts are0 for every arm; no fresh main draws or target one-sided p-value are available. The add-one target formula is not applied to a pilot after a failed power gate.

## Preservation and reproduction

[MAIN](../results/w1_e2_coset_global_completion_20261030/MAIN.json) and [TARGET](../results/w1_e2_coset_global_completion_20261030/TARGET.json) give the exact binding stop. [REPRODUCE](../results/w1_e2_coset_global_completion_20261030/REPRODUCE.md) supplies synthetic-only commands and dependency/source pins. Bulk map packets and rows remain ignored with compact hashes. No body was decoded with a completion; the only decoded characters were synthetic K0 verification text. No readable unknown text, fitted Eye key, recovery-gate credit, gate change, game/saves/login, download/installation, external contact/post, other-process intervention, system/power setting change or event-log access occurred.

The sandbox denied the requested nice+10 priority; the single worker continued with numerical and CP-SAT pools fixed to1. No privilege escalation or alternate process intervention was attempted. All writes are repository-local. AGENTS.md and all historical inputs/receipts are preserved. Lane1 ledger maintenance skips the explicitly prohibited running-step469/471 pending files; other safe pending rows are folded verbatim, with hashes, when present. This named input prohibition is the reason for that housekeeping exception.

NEXT: {NEXT}
'''
    NOTE.write_text(note)
    fold=[];skipped=[];pending=ROOT/'notes/pending';ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text()
    for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
        if any('step'+str(n)+'_' in p.name for n in (482,475,469,471,473)):
            skipped.append(p.name);continue
        body=p.read_text();digest=s.sha(p)
        old+=f'\n\n<!-- step483 fold sha256:{digest} path:notes/pending/{p.name} -->\n\n## Step483 received administrative handoff: {p.name}\n\n'+body
        fold.append({'path':str(p.relative_to(ROOT)),'sha256':digest,'bytes':p.stat().st_size});p.unlink()
    s.save('LEDGER_FOLD.json',{'folded':fold,'skipped_prohibited_running_paths':skipped,'reason':'Explicit task prohibition takes precedence over general pending-fold housekeeping.'})
    top=f'''On October 30, 2026, we tested whether four published passages can share one pair of hidden rearrangement rules.
The checker agreed with all 2,108 small examples whose answers could be counted exactly.
In the pilot, the older check accepted {summary['K0']['componentwise']['pass']} of 32 examples from the reference cipher and all 32 examples in each of two positive groups.
The broader solver found rules for only {pos['pass']} of 32 known valid examples, so its required power test failed and the larger study and Eye checks were stopped.
No readable unknown text appeared, and the next task is a faster complete checker tested on fresh made-up messages.

## Step483 W1→E2 global coset completion — October30,2026

|Date / Tier / ID|Hypothesis and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 /483-controls|Global G83 packing and unrestricted permutation-power GEN must agree with brute force.|PASS2,108 cases,0 mismatches; all SAT witnesses verified;8 finalizer branches.|
|2026-10-30 / Tier1 /483-pilot|Geometry-matched K0 versus coset positives;32 each,120s caps; require>=31 applicable positives, K0 joint upper95<.5 and>=90% finished.|**{verdict}:** K0 component/G83/GEN={summary['K0']['componentwise']['pass']}/{summary['K0']['G83']['pass']}/{summary['K0']['GEN']['pass']} of32; SUPPORT={summary['SUPPORT']['componentwise']['pass']}/{summary['SUPPORT']['G83']['pass']}/{summary['SUPPORT']['GEN']['pass']}; POS83={summary['POS83']['componentwise']['pass']}/{summary['POS83']['G83']['pass']}/{summary['POS83']['GEN']['pass']}; POSGEN={summary['POSGEN']['componentwise']['pass']}/{summary['POSGEN']['G83']['pass']}/{pos['pass']}, GEN UNKNOWN{pos['unknown']}. Support shuffle preserves prototype supports but can break geometric relations.|
|2026-10-30 / Tier1 /483-stop|Only a passing synthetic pilot releases main calibration and the sealed four maps.|Main0 cases; Eye G83/GEN NOT RUN; no Stage4 arrow opening or decode. Pilot-only component separation is conditional, not a validated Eye-surprise verdict, exclusion, SIGNAL or recovery credit. [Report](W1_E2_COSET_GLOBAL_COMPLETION_20261030.md).|

NEXT: {NEXT}

## Previous daily summary retained

'''
    ledger.write_text(top+old)
    data_path=ROOT/'data/research-map.json';data=json.loads(data_path.read_text());nodes=data['nodes']
    # Update the saved-map method rather than create a duplicate calibration node.
    node=next(n for n in nodes if any(e['path']=='notes/PASSAGE_MAP_GROUP_STRUCTURE_20261029.md' for e in n.get('evidence',[])))
    node['observed']+=f" Step483: exact global coset encodings pass2,108 controls; matched pilot {verdict}, POSGEN GEN{pos['pass']}/32 with{pos['unknown']} UNKNOWN. Eye global completions remain untested."
    node['limits']+=' Step483 componentwise K0 separation is pilot-only; the required GEN-positive power gate fails and no target completion is authorized. Fixed-support shuffles need not realize the overlap geometry.'
    node['next']=NEXT
    node['evidence'].append({'path':'notes/W1_E2_COSET_GLOBAL_COMPLETION_20261030.md','label':'Step483 global coset controls and failed matched power pilot'})
    data_path.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Synthetic reproduction only

Do not rerun stage0 or open the sealed arrows. Preserve the original receipts.
Use the venv Python3.12 (numpy/scipy/ortools) and Node, with one worker and
OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=NUMEXPR_NUM_THREADS=1,
UV_THREADPOOL_SIZE=1, Node --v8-pool-size=1. No installation is needed.

The source pins in FREEZE.json are a post-pilot inventory. All public book pins
and paths are in results/fingerprint_catalogue_20261029/PROTOCOL.json; the frozen
repetition_structure loader validates them. Existing public corpora must be
present under the main clone as in the original factories. Read only those
exact book paths and the source dependency closure of the pinned modules.

To reproduce without changing historical receipts, import the task module,
redirect OUT/GEN to a new ignored generated subdirectory, copy only GEOMETRY,
and give the reproduction its own clock. From repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B - <<'PY'
import importlib.util, shutil
from datetime import datetime,timezone
from pathlib import Path
p=Path('scripts/w1_e2_coset_global_completion_20261030.py').resolve()
spec=importlib.util.spec_from_file_location('replay483',p)
s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
original=s.OUT
s.OUT=original/'generated/reproduce';s.GEN=s.OUT/'generated'
s.GEN.mkdir(parents=True,exist_ok=False)
s.START=datetime.now(timezone.utc).isoformat()
shutil.copyfile(original/'GEOMETRY.json',s.OUT/'GEOMETRY.json')
s.stage1()
# JS uses the production GEOMETRY metadata only, never production arrows.
s.stage2generate()
s.stage2()
PY
```

Compare exact arm statuses, input hashes, and counts. Runtime/capped search can
vary by machine or solver version. The general-positive timeout must not become
UNSAT. Do not invoke the closeout helper during reproduction: it updates ledgers.
The exact commands originally run were stage0,stage1,stage2generate,stage2 via
scripts/w1_e2_coset_global_completion_20261030.py, then
scripts/w1_e2_coset_global_audit_20261030.py and the closeout helper.
The delivery helper folds permitted incoming handoffs after a rebase.
Stage0 is a historically consumed one-use read, not a reproduction instruction.
''')
    files=[p for p in GEN.iterdir() if p.is_file() and p.name!='ARROWS_SEALED.json']
    s.save('MANIFEST.json',{'generated':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':s.sha(p)} for p in files],
      'arrow_seal':'See original ARROW_SEAL.json; not reopened or rehashed at closeout.'})
    s.clock('publication checkpoint')
    print(json.dumps({'verdict':verdict,'summary':summary,'timing':timings,'pending_skipped':skipped},indent=2))
if __name__=='__main__':main()

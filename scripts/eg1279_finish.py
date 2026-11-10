"""Compact EYEGEOM receipts and the solver-lane hand-off."""
from eg1279_common import *
import csv

def fmt(x):return f'{x:.2f}'.rstrip('0').rstrip('.')
def triple(x):return '/'.join(map(fmt,x))
def run():
    clock('closeout_before');assert read(R/'REPLAY.json')['passed']
    m=read(R/'MEASUREMENTS.json');p=read(R/'PROTOCOL.json');comparison=read(R/'COMPARISON.json');dev=read(R/'DEV_MANIFEST.json')
    arms=m['arms'];records=m['records'];narrow=[a for a in arms if a['law']!='C0nd']
    inside={k:sum(a['statistics'][k][0]<=v<=a['statistics'][k][2] for a in narrow) for k,v in p['eye_values'].items()}
    edit_counts={law:{str(i):sum(r['law']==law and r['edit_minimum']==i for r in records) for i in range(3)} for law in LAWS}
    overlap=[dict(check_case=a['case'],main_language=b['language'],main_model=b['model'],main_law=b['law'],main_index=b['index']) for a in read(R/'STAGE2.json')['roundtrips'] for b in records if all(a[k]==b[k] for k in ('seed','language','model','law'))]
    with (R/'SPREADS.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['language','model','law','statistic','n','q05','median','q95','Eye','Eye_inside_90pct_spread'])
        for a in arms:
            for k,v in p['eye_values'].items():
                z=a['statistics'][k];w.writerow([a['language'],a['model'],a['law'],k,20,*z,v,z[0]<=v<=z[2]])
    summary=dict(main_plants=320,narrow_plants=240,control_plants=80,checks=10,dev_plants=4,total_known_key_roundtrips=334,distinct_packets=334-len(overlap),smoke_main_overlap=overlap,overlap_scope='Two supplied-key smoke cases recur in main; all320 main packets are distinct, with no held-out smoke-control or recovery-gate claim. Protocol and statistics frozen before both smoke checks and main.',independent_physical_characters=334*sum(L),no_double_roundtrips=334,capped_optimizations=0,
        free_classes=dict(S3=651,U_separate=540),eye_inside_narrow_arm_spreads=inside,narrow_arms=12,
        all_six_scalar_spreads_cover_eye=[{k:a[k] for k in ('language','model','law')} for a in arms if all(a['statistics'][k][0]<=v<=a['statistics'][k][2] for k,v in p['eye_values'].items())],
        all18_planted_parents_detected=dict(narrow=sum(r['law']!='C0nd' and r['planted_found']==18 for r in records),control=sum(r['law']=='C0nd' and r['planted_found']==18 for r in records)),edit_minimum_counts=edit_counts,
        mismatches=comparison['mismatches'],control_response_statistics=[k for k,v in comparison['decisions'].items() if v['law_response_arms']],dev_manifest=pin(R/'DEV_MANIFEST.json'),generator=pin(ROOT/'scripts/eg1279_generator.py'))
    dump('SUMMARY',summary)
    inventory=read(R/'PINS.json')
    for path in ('scripts/pq1274_sources.py','scripts/rw1264_sources.py','scripts/ec1267_handoff.py','data/derived/messages.json'):
        inventory.append(dict(**pin(ROOT/path),commit=subprocess.check_output(['git','log','-1','--format=%H','--',path],text=True).strip()))
    dump('INVENTORY',dict(reused=inventory,method='Pure predecessor definitions copied into task-owned priors; exact1267 minimizer/native oracle copied; discover() copied from core751. No historical runtime imported; no historical input/output modified. Key laws match1262; source-tree T uses1274 q3/4.'))
    inherited=read(ROOT/'results/overlap_1251_20261110/PINS.json')['pins'][0]
    assert inherited['path']=='data/derived/messages.json' and pin(ROOT/inherited['path'])['sha256']==inherited['sha256']
    dump('INPUT_SCOPE',dict(recorded_at_closeout=True,eye_input=pin(ROOT/'data/derived/messages.json'),matches_preexisting1251_pin=True,eye_read_scope='Owner-requested replay of already exposed18 S3 windows,min2,12/80,59 adjacent witnesses; geometry extraction only. Zero unexamined Eye prediction, decoder or key fit.',geometry_inputs=[v for v in inventory if v['path'].startswith('results/')],source_audit_scope='Only source/reservation/novelty metadata at a pinned git revision, excluding scratch/raw/truth/generated paths; no historical answer artifacts.',owned_paths=['scripts/eg1279_*','generated/eg1279/','results/eyegeom_1279_20261110/','notes/EYEGEOM_20261110.md','notes/pending/step1279_IDEAS_ROWS.md','notes/EYE_FACTS.md fact46 and solver constraint']))
    files=sorted(path for path in G.rglob('*') if path.is_file() and path!=G/'finish.log')
    dump('BULK_MANIFEST',dict(files=[pin(path) for path in files],ignored_root='generated/eg1279',excluded_active_logs=['generated/eg1279/finish.log'],scope='Public source captures, audit, locally generated puzzle plants and sealed supplied-key answers; no Eye plaintext.'))
    recipe=f'''# EYEGEOM1279 frozen practice recipe

This is a copies-only practice generator, not a recovery-gate pass or an Eye decoder. Use one selected repaired S3 source hypothesis. Its nominal source geometry is exact; its observed repeat census is variable. Do not supply the planted branch, plaintext, edits, seed, or key to a solver.

Frozen entry point: `scripts/eg1279_generator.py` SHA-256 `{summary['generator']['sha256']}`. The complete dependency SHA-256 list is in [PROTOCOL.json](PROTOCOL.json); verify every `code_pins` entry and `EYE_GEOMETRY.json` against that protocol. `eg1279_priors.py` contains pure predecessor definitions, and the task-owned native detector is `eg1279_detect.cpp`. `eg1279_model.py`/`eg1279_oracle.cpp` implement the measured necessary edit minimum; they are not a key solver.

## Fresh gate cases for lanes1–2

1. Before sampling, freeze the solver, model/framing, law (normally L1249), P or T(q=3/4), budget, inputs, matched null construction, readable-null criterion, and owner success rule. Preserve the standing98% plus proven-equivalence rule: at least3/4 fresh plants reach98%; every remaining difference is certified ciphertext-equivalent under a legal key, the key re-encrypts every message exactly, and matched nulls produce no readable text. A model with unique plaintext needs exact recovery. This practice run grants no Eye-run permission.
2. Reserve at least two NEW public narrative works per language, before plants. Audit the latest committed source/reservation metadata by provider ID, normalized title, linked PG/Runeberg aliases and WS ID. Do not reuse this step's four works, the dev set, or any earlier gate/source books. Save raw and prose-body captures only under the local clone's ignored generated directory, and commit hashes/URLs in a new source manifest. The `SOURCES.json` schema needs `books:[{{language:"en"|"fi",id,title,body:{{path,bytes,sha256}},...}}]`. Paths are relative to the repository; the body hash is enforced. English/Finnish both use A27 accent-folded a–z plus space, exactly as1274. No author/translation independence is implied by the alias audit.
3. Choose never-used source seeds, disjoint from main `1279000000000..1279110000019`, checks `1279100000000..1279100000009`, and dev `1279200000000..1279200000003`. Alternate book index0/1. Independently freeze those seeds before producing any plants. The generator derives the law-specific key seed deterministically; do not tune or reject plants to match Eye statistics.
4. Compile the frozen detector, with TMPDIR and CLANG_MODULE_CACHE_PATH inside `generated/eg1279/`, using `clang++ -O3 -std=c++17 -dynamiclib scripts/eg1279_detect.cpp -o generated/eg1279/detect.dylib`. Then invoke the single generator entry point:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/eg1279_generator.py \\
  --seed 1280000000000 --language en --law L1249 --model T --book-index 0 \\
  --sources generated/eg1279/fresh_sources.json \\
  --solver-out "$PWD/generated/eg1279/fresh_case1.json" \\
  --answer-out "$PWD/generated/eg1279/answers/fresh_case1.json"
```

The shown seed is an example, not a reservation. Pass absolute output paths (as above) because the frozen CLI prints repository-relative hash receipts from absolute paths. The answer path must be inside this clone's `generated/eg1279/`. Freeze the four fresh cases and nulls in a separate gate manifest; seal solver outputs before revealing answers. Commit only answer SHA-256s. Never use the practice dev answers for gate scoring.

## Exact construction and solver exposure

One shared reset deck,83 random card names, readers3a, nine body lengths/order and prefix tree from `EYE_GEOMETRY.json`. P redraws independent prose at every child of every split. T retains the first child and independently changes later-child suffix letters with probability3/4, always to a different letter; fork letters are forced distinct. Project all full-copy equality components simultaneously from their lexicographically first prose cells, retain the fixed background, then change(6,70)/(7,83) to different letters. Every retained equality is checked, as is every nominal copy offset's edited/unedited status. No sequential overwrite, detector conditioning, planted-window resampling or key fit occurs. P/T describe pre-projection sources; this is artificial copied prose, not a natural full passage.

The exact1262 priors are L1249 (uniform even defect<=2 endpoints), W4/W8 (exact support4/8 derangements), T0 identity and common+1 rotation; C0nd uses free full moves. All laws enforce all729 no-double pairs. Card labels/reset are uniform and shared across messages. The generator physically re-encrypts and known-key decrypts its synthetic output; it never loads the Eyes.

Solver packets contain only ciphertext, public n/a/readers/body order, measured opening lengths and core751-detected windows. They contain zero crib letters, planted windows, edit cells or seeds. A detected isomorph is not authenticated as a plaintext copy. Do not automatically give copies-only solvers the generator's nominal branch. The four dev packets are EN×2/FI×2 under L1249/T. The [manifest](DEV_MANIFEST.json) SHA-256 is `{summary['dev_manifest']['sha256']}`; its four answer hashes are committed and answers remain ignored.

## Reproduce this measurement

Run `eg1279_setup.py` for compilation and prerequisite/geometry replay, then `eg1279_sources.py` for public source reservation, `eg1279_run.py freeze`, `eg1279_run.py main`, `eg1279_replay.py`, and `eg1279_finish.py`. A live source reservation may choose different works as the shared ledger grows; exact reproduction uses the captured book bodies matching committed hashes, regenerable from the recorded public URLs when unchanged. The setup recomputes the same geometry and Stage0 counts. Main uses20 plants per law/language/model, one process and single-thread native calls. Every UTC second is charged against the original2.5-hour cap in historical scripts; for a later independent reproduction, copy the runner and set a new start before freezing, without altering generator/law/statistics. No long job is requested.
'''
    (R/'RECIPE.md').write_text(recipe)
    table=[]
    for a in arms:
        z=a['statistics'];table.append(f"|{a['language'].upper()} {a['model']} {a['law']}|{triple(z['planted_found'])}; {triple(z['spurious_extra'])}|{triple(z['edit_minimum'])}|{triple(z['primary'])}|{triple(z['adjacent'])}|")
    note=f'''# EYEGEOM — step1279, lane3

**No new mismatch meets the frozen rule. The selected S3 geometry leaves651 free hidden-letter classes; its plants reproduce the measured Eye values in some narrow-law arms, while repeat detection often misses planted windows.** No readable Eye text appeared; no Eye key fit or decoder ran. The benchmark and four copies-only dev packets are frozen.

Stage0 independently reruns the pinned builders/detectors: all18 S3 windows; exact necessary edit minimum2 and selected cells(6,70)/(7,83);1274 primary12/80;1277 adjacent witnesses59. [File/commit inventory](../results/eyegeom_1279_20261110/INVENTORY.json), [replay](../results/eyegeom_1279_20261110/STAGE0.json).

Of1,027 positions, openings remove109 degrees of freedom (918 classes), fixed background adds17, and repaired copies add250: **651 classes**,153 nonsingleton classes covering529 positions,498 singletons, zero named letters. Separately the selected U branch removes141+346, leaving **540 classes**; never combine branches. Three tiny hand geometries pass independent reachability checks. Counts are conditional equality variables, not alphabet size, entropy or authenticated source text. [Geometry](../results/eyegeom_1279_20261110/EYE_GEOMETRY.json), [controls](../results/eyegeom_1279_20261110/STAGE1.json).

P uses independent prose outside the projected structure; T uses1274's tree at q=3/4 before projection. Full copy components are projected simultaneously, then the two edit cells change to different letters; background stays fixed. Both models preserve the exact opening tree. Four unused alias-checked works are EN *Round Robin*/*What happened to Tad* and FI *Italialaisen tytär*/*Japanilainen kummitusjuttu*. [Source hashes/aliases](../results/eyegeom_1279_20261110/SOURCES.json), [audit](../results/eyegeom_1279_20261110/ALIAS_CHECK.json). This is artificial copied prose, not an unedited book passage.

The [protocol](../results/eyegeom_1279_20261110/PROTOCOL.json) froze four statistic families,20 plants per law/language/model (320 total), and type7 empirical5%/median/95% spreads before plants. A mismatch requires the Eye outside **every** narrow arm's90% spread and at least one matched C0nd/narrow disjoint-spread response. These are finite descriptive spreads, not calibrated p-values or family verdicts. Only primary has a control response (8 arms); no scalar is outside every narrow arm.

Each entry below is **5%/median/95%**. “Found;extra” matches a detected hit to a nominal parent by body pair/offset and>=24-cell overlap; one hit can cover several overlapping parents. All16 arms' total-window counts and exact unrounded spreads beside Eye values are in [SPREADS.csv](../results/eyegeom_1279_20261110/SPREADS.csv).

|Arm|Found; extra|Edit minimum|Primary|Adjacent|
|---|---|---|---|---|
|**Eye**|**18; 0**|**2**|**12/80**|**59**|
'''+ '\n'.join(table)+f'''

Edit minimum2 lies inside12/12 narrow-arm spreads; primary12 inside8/12; adjacent59 inside10/12; all18 parents found inside5/12; zero extras inside12/12. Only FI/P/L1249 and FI/P/W4 cover all six reported scalar values in their marginal spreads; this is not a joint-fit test. All18 parents are found in20/240 narrow plants and0/80 controls. Narrow-arm found medians10.5–13.5 and extra medians1–2 warn solver lanes to expect missing/spurious detections. Exact minima0/1/2 occur L1249=2/33/45, W4=3/24/53, W8=1/11/68, C0nd=0/0/80; all320 optimizations finish, with no caps. No new hard solver cut follows. [Decisions](../results/eyegeom_1279_20261110/COMPARISON.json), [summary](../results/eyegeom_1279_20261110/SUMMARY.json).

Ten initial,320 main and4 dev supplied-key round trips/physical re-encryptions pass (343,018 character checks), with no doubles. Two smoke cases recur in main (332 distinct packets total); all320 main cases are distinct, and smoke tests are not held-out calibration. Independent checks replay all primary/adjacent counts,96 quantile triples, four complete signature-based detector scans and all four dev seeds/answer hashes. A replay-only tuple/list JSON comparison was corrected; frozen generator, plants and measurements were unchanged. [Verification](../results/eyegeom_1279_20261110/REPLAY.json).

**Solver hand-off:** [four dev ciphertext packets](../results/eyegeom_1279_20261110/DEV_MANIFEST.json) expose only ciphertext and computable openings/windows, no known letters or planted truth. Answer files stay in ignored `generated/eg1279/answers/`; manifest SHA-256 **{summary['dev_manifest']['sha256']}**. [RECIPE](../results/eyegeom_1279_20261110/RECIPE.md) gives the frozen generator hash, fresh-book/new-seed gate procedure and sealing rule. No gate pass or Eye-run authorization is claimed; the98%+proven-equivalence owner gate remains unchanged.

Start **2026-11-10T20:58:07Z**; every UTC second charged against9,000s, stage/arm checkpoints in [CLOCK](../results/eyegeom_1279_20261110/CLOCK.jsonl). One compute worker; compilation/source helpers sequential and reaped. All task writes/bulk/cache remain repository-local; no long job, shared ledger/map edit, game/private fixture/account access or external post. [Bulk hashes](../results/eyegeom_1279_20261110/BULK_MANIFEST.json).

NEXT: Run the copies-only L1249 solver rung on fresh EYEGEOM plants using detected windows and openings alone, with P/T controls.
'''
    (ROOT/'notes/EYEGEOM_20261110.md').write_text(note)
    pending='''# Step1279 — Tier1 rows for lane1

The frozen Eye-geometry practice generator leaves651 hidden-letter classes under the selected S3 branch (540 for the separate U branch), and supplies four sealed copies-only dev packets. Across320 plants no measured statistic meets the frozen mismatch rule, but only20/240 narrow plants detect all18 planted parents, so solver tests must retain missing and spurious detections.

| Idea | Expected observation | Test/control | Result and numerical scope |
|---|---|---|---|
| EYEGEOM1279: copy geometry alone determines hidden letters | Count opening/background/copy equality rank before language or key fitting | Exact selected S3/U partitions;3 tiny reachability controls;18-window/min2/12-of80/59 prerequisite replay | UNCLEAR for text recovery: S3 free651=1027−109−17−250; U separately540=1027−141−346; zero named letters. |
| EYEGEOM1279: eye-shaped sources reproduce measured facts under narrow laws | Eye falls in the measured reference spreads | Frozen20/law/language/model;L1249/W4/W8 and C0nd;P/T(q3/4);all320 independent physical/known-key round trips | No new mismatch: min2 in12/12, primary12 in8/12, adjacent59 in10/12 narrow spreads. Only primary responds to law by disjoint spreads (8 matched arms); no family verdict. |
| EYEGEOM1279: nominal copies yield complete solver-detected geometry | Recover18 planted parent windows without hidden truth | Same frozen core751 detector on Eyes/plants;4 independent signature scans;no detection resampling | UNCLEAR:20/240 narrow plants find all18;0/80 C0nd;median found10.5–13.5,extra1–2. Four L1249/T dev packets contain ciphertext/computable openings/windows only;answers ignored,hashes committed. |

Sources: [EYEGEOM](../EYEGEOM_20261110.md), [geometry](../../results/eyegeom_1279_20261110/EYE_GEOMETRY.json), [comparison](../../results/eyegeom_1279_20261110/COMPARISON.json), [recipe/dev manifest](../../results/eyegeom_1279_20261110/RECIPE.md). Fact46 and its solver constraint were added. No readable Eye text, key fit, decoder, gate credit, new SIGNAL or long job.

NEXT: Run the copies-only L1249 solver rung on fresh EYEGEOM plants using detected windows and openings alone, with P/T controls.
'''
    (ROOT/'notes/pending/step1279_IDEAS_ROWS.md').write_text(pending)
    dump('CLOSEOUT',dict(research_complete=True,stages_complete=[0,1,2,3,4],all_replay_passed=True,statistics_frozen=True,mismatches=[],eye_decoder=False,eye_key_fit=False,readable_eye_text=False,long_job=False,summary=summary,clock=clock('closeout_checkpoint')))
if __name__=='__main__':run()

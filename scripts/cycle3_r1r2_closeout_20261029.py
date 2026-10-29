"""Close out only the predeclared all-orderings failed pilot; no research continuation."""
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, statistics, subprocess
from pathlib import Path
from cycle3_r1r2_run_20261029 import ROOT,DATA,OUT,GEN,put,pin,clock,verify
NEXT='Develop cross-body action-domain propagation that groups ciphertext-equivalent first-use cycles, and validate it against exhaustive tiny synthetic cases before another full-size pilot.'
def main():
    p=verify();r=json.loads((OUT/'PILOT_RESULTS.json').read_text());assert not r['pilot_pass'];assert (OUT/'NOT_RUN.json').exists()
    now=clock('before closeout stage');rows=r['rows'];ph=pin(OUT/'PROTOCOL.json')['sha256']
    baseline=json.loads((OUT/'PRESERVATION.json').read_text())['baseline'];preserve=[]
    for q in json.loads((OUT/'PRESERVATION.json').read_text())['files']:
        assert pin(ROOT/q['path'])==q;preserve.append(q)
    source=json.loads((OUT/'PILOT_PLANTS.json').read_text());imported=[];public=[]
    for raw in source['reads']:
        path=Path(raw)
        if path.is_relative_to(ROOT/'scripts'):
            rel=str(path.relative_to(ROOT))
            if rel.startswith('scripts/cycle3_r1r2_'):continue
            raw_old=subprocess.check_output(['git','show',baseline+':'+rel],cwd=ROOT)
            assert path.read_bytes()==raw_old;imported.append(pin(path))
    for book in p['source']['books']:
        path=DATA/book['path'];b=path.read_bytes();assert len(b)==book['bytes'] and hashlib.sha256(b).hexdigest()==book['sha256'];public.append(dict(book=book['book'],path=book['path'],bytes=len(b),sha256=book['sha256']))
    put('SOURCE_AUDIT.json',dict(guarded_generation=True,public_book_pins=public,imported_code_matches_baseline=imported,historical_pins_preserved=preserve,Eye_inputs_opened=0,Eye_maps_opened=0,private_fixture_access=0,answer_files='Only fresh task evaluator answers after all four solver outputs sealed; no historical planted answer files opened.',isolation='Separate directories only, no OS access barrier; not a formally blinded owner gate.',clock=clock('source audit checkpoint')))
    lines=[]
    for q in rows:
        domains=q.get('initial_legal_domains',[])
        lines.append(f"| {q['id']} | {q['order']} | {q['status']} | {q['seconds']:.6f} | {q['nodes']:,} | {q.get('max_events',0)} | {q.get('max_action_depth',0)} | {q.get('max_bound_deck_entries',0)} | {q['used_letters']} | {min(domains) if domains else 'NA'}–{max(domains) if domains else 'NA'} |")
    median=statistics.median(q['seconds'] for q in rows);total_nodes=sum(q['nodes'] for q in rows);candidates=sum(q.get('candidate_tests',0) for q in rows)
    diag='The chronological search repeatedly commits to almost indistinguishable early cycles before later repeated-card observations can reject them; V1 adds cross-body frontiers, but their immediate candidate sets still leave a very large search tree. Tractability would require propagating constraints through unknown repeated actions or grouping actions by their observed card-path effect, so whole classes of candidates can be eliminated without enumerating every physical cycle.'
    report=f'''# Cycle3 R1/R2 ladder — October 29, 2026

**No readable plaintext was recovered by this run.** Both preregistered R1 orderings fail the pilot: **default 0/2, V1 0/2** key-consistent qualifying plants. All four searches time out without a key, so action recovery and held-out accuracy are unavailable rather than zero. The explicit pilot STOP prevents the main dose study, completion tiebreak and R2; none of their plants is generated. This bounded failure is UNKNOWN for model exclusion, with zero owner-recovery-gate credit and no Eye input access.

## Frozen scope and corrected criteria

Owner/orchestrator Tier1, conservative UTC start **2026-10-29T04:38:20Z**, hard cap 10,800 measured awake seconds including delivery. The Mac never sleeps; the controller charges the greater of UTC elapsed and monotonic elapsed plus its initial charge. Closeout research checkpoint: **{now['awake_seconds']:.3f}s**; final delivery checkpoints are in [CLOCK.jsonl](../results/cycle3_r1r2_ladder_20261029/CLOCK.jsonl). [Protocol](../results/cycle3_r1r2_ladder_20261029/PROTOCOL.json) SHA256 **`{ph}`**, frozen before either fresh plant at **{p['frozen_utc']}**. No solver, seed or success-rule changes follow the freeze.

The owner's new task corrects step 71's all-position98% stop: a plant must return a legal key re-encrypting every known character, recover at least 90% of used-letter actions exactly or by independently replay-checked single-action replacement equivalence on the known packet, and score at least 98% on determined held-out positions. At least 3/4 passes at a dose is a rung pass. The pilot instead needs at least 1/2 key-consistent plants with 90% action recovery under either ordering. All used-letter denominators are reported below; no partial search assignment earns action-recovery credit.

Deck determination is conditional on the selected readers/actions: reconstruct the initial-slot/card bindings forced by known characters and count continuation positions whose emitted card is in those bound labels. It does not claim global uniqueness across all unknown-action keys. A zero denominator never passes; invalid/incomplete continuations count uncovered positions wrong. Overall continuation accuracy and unseen deck entries would also be reported if a key existed. These definitions permit a correct solver to pass despite genuinely unseen deck entries.

Dose 200 is bodies 1/2 (98+102) with body 3's 117-character ciphertext-only continuation. Dose 400 is exactly bodies 1/2/3 plus the first 83 characters of body 4 (98+102+117+83); the unused 18 characters of body 4 are excluded, and body 5's 136 characters form the ciphertext-only continuation. This uses the explicitly allowed truncation, rather than changing 400 to 418. The native solver receives those known bodies and the continuation ciphertext, using only alphabet membership for unknown characters, as step 71 did.

Fresh trial namespace 15,000,000 is disjoint from steps 66–71. Pilot trials are {', '.join(str(x['trial'])+' ('+str(x['book'])+')' for x in p['cases']['pilot'])}, one English Gutenberg 1400 and one Finnish 11940, without outcome-based resampling. Main and R2 trials are frozen but never generated. Unchanged step 68 `E.eyeVariant`, `P.makeKey`, source normalization, manufactured opening tree, nominal 12% edits, motif law and cycle3 key prior apply. Both full nine-body plants independently roundtrip **2,054 characters** before export; no unused body is exported to the native solver. [Plant and exact read receipts](../results/cycle3_r1r2_ladder_20261029/PILOT_PLANTS.json).

## Solver and finite verification

The preserved step 71 C++ card tracker supplies the physical transition **D_new[p]=D_old[(T_a(p)+1) mod83]**, initial-slot/card partial bijection, reset handling, reader constraints and legal identity/oriented3-cycle actions. Default order is unchanged chronological DFS, identity first then lexicographic oriented3-cycles. Numeric coordinates use S(p)=p+1 and phi(card0)=0 for supplied readers; the frozen, unrun R2 uses its first-used-reader=0 rotation quotient.

V1 propagates all reachable known-body prefixes until their first unknown action, without crossing any other unknown action. For each reachable first-use letter it enumerates legal actions, checks all reachable-prefix deck bindings, and selects the smallest surviving candidate set; ties prefer more bound slots and then the lowest letter. Cross-body prefix propagation is necessary to expose a choice of first-use variables; V1 is restricted to supplied readers. Value order, legal model and first-complete-packet-witness selection are unchanged. V1 probe work is counted separately from DFS nodes, because node counts are not comparable work units across the two orderings.

Both orderings agree with **64/64 independent tiny exhaustive checks** (32 packets, two orderings), including damaged SAT/UNSAT packets and physical replay of every returned witness. The finite oracle enumerates all legal identity/oriented3-cycle action pairs at N=5 with readers 0/2 and independently infers deck consistency. [Development receipt](../results/cycle3_r1r2_ladder_20261029/DEVELOPMENT.json). An initial 64-check receipt before instrumentation is preserved separately; final instrumentation-only rebuild passes the same controls. These checks validate small exactness, not full-size speed.

## Stage 1 pilot and mandatory stop

| Plant | Ordering | Status | Seconds | DFS nodes | Maximum packet events reached | Maximum action depth | Maximum bound deck entries | Used letters | Initial legal candidates per letter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
{chr(10).join(lines)}

**Pilot pass counts: default 0/2; V1 0/2.** Median cap-time is **{median:.6f}s** across the four solves (default **{r['median_seconds']['default']:.6f}s**, V1 **{r['median_seconds']['V1']:.6f}s**). Total DFS nodes **{total_nodes:,}**, plus **{candidates:,}** V1 candidate-propagation probes. No first consistent key is reached. Maximum action depth counts simultaneously guessed actions, not proved or recovered letters; the number of certified recovered actions is unavailable for every timeout. Full per-letter first-use evaluation and candidate counts are in [sealed outputs](../results/cycle3_r1r2_ladder_20261029/PILOT_SEAL.json) and [evaluated results](../results/cycle3_r1r2_ladder_20261029/PILOT_RESULTS.json).

There are exactly **1+2*C(83,3)=183,763** raw first-use action choices. The table's legal-domain ranges exactly count which choices satisfy the supplied reader bank's no-double constraints before text propagation, independently for each letter. Default attempted-legal counts are a censored prefix of its lexicographic lists, so their averages are not unbiased branch-factor estimates. V1 records surviving candidate counts for completed probes, but its evaluation counts also include the final interrupted probe; ratios in the JSON are downward censored and conditional on visited states. Neither metric estimates an independent branching process or complete search-tree size. The initial legal branch factors are 181,576 for every English letter and 181,333 for every Finnish letter: 98.81% and 98.68% of the raw actions survive reader legality. The known text uses 25 English and 26 Finnish letters. Default event depth is a chronological offset; V1 event depth sums reachable known prefixes across reset bodies, so those depth columns measure different progress.

**Two-sentence diagnosis:** {diag}

All four output files are SHA256-sealed before evaluation opens either fresh evaluator answer. Returned keys would be independently replayed; here none is returned. Answers and solver packets occupy separate directories within an isolated checkout, without OS access restrictions; this is not a formally blinded owner recovery gate. No heuristic or source is retuned from these answers.

## Stages 2–4 not run

| Stage | Result | Pass/accuracy/time |
| --- | --- | --- |
| R1 main 200 | NOT_RUN; 0 plants generated | no 3/4 count, action recovery or median time |
| R1 main 400 | NOT_RUN; 0 plants generated | no 3/4 count, action recovery or median time |
| Four main wrong-plaintext controls 400 | NOT_RUN | UNSAT 0 tested; timeout 0 tested, not a 0% false-accept estimate |
| R0 companion and completion tiebreak | NOT_RUN | before/after accuracy unavailable |
| R2 nothing supplied | NOT_RUN | R1 passing 400 prerequisite unmet |

The frozen tiebreak is an add-one conditional character trigram: English 1342+5186; Finnish 13691/13920/36190/7000/45046, excluding both plant books. No model is trained and no completion is selected after the pilot stop. The frozen completion method enumerates residual assignments when k!<=1,000,000; otherwise it uses beam 64 in ascending free-slot order, valid-decryption prefix scoring with a fixed invalid-tail penalty, and a deterministic deck tie-break. Only legal fully decoding final completions would count. A wrong-key random-completion score percentile is specified only if a consistent wrong-plaintext key exists; no such key is fabricated. [NOT_RUN receipt](../results/cycle3_r1r2_ladder_20261029/NOT_RUN.json).

## Preservation, power and delivery

Maximum concurrency is four single-thread native children plus a waiting Python controller; compile, source generation and finite-control stages are separate. Numerical/V8 pools are limited to 1. Child processes are waited/terminated in `finally`, with cap+10s external watchdogs. The executor's inherited background priority is preserved: an attempted own-process os.nice(10) call was sandbox-denied before setup/plant generation, and removed before freeze. A pre-freeze C++ name collision with `std::variant` was corrected and all final controls passed; neither development issue touched research inputs. No global installs, public fetches, outside-repository writes, unrelated-process intervention, persistent/system/power changes, game/saves/login access, private fixture/historical answer access, contact or external research posting occurs.

No Eye message or puzzle map is opened, searched, hashed or fitted. All nine existing public-book pins and every imported historical script are verified against their pins/baseline. AGENTS.md is unchanged and no Completed section is added. [Source/preservation audit](../results/cycle3_r1r2_ladder_20261029/SOURCE_AUDIT.json). New bulk answers, packets, native binary and logs remain ignored under this task's generated directory, with a [size/hash manifest](../results/cycle3_r1r2_ladder_20261029/GENERATED_MANIFEST.json). No helper process survives.

Pending idea rows are folded if present and deleted only after incorporation; the daily summary has five full plain-English sentences. The existing `fingerprint-catalogue` research-map node is updated with this bounded UNKNOWN rather than a new family exclusion. Required map build/test, staged artifact-budget, commit and push results are recorded in CHECKS.json and delivery checkpoints. [Reproduction](../results/cycle3_r1r2_ladder_20261029/REPRODUCE.md).

NEXT: {NEXT}
'''
    (ROOT/'notes/CYCLE3_R1R2_LADDER_20261029.md').write_text(report)
    ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();pending=[]
    for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):pending.append(dict(path=str(f.relative_to(ROOT)),text=f.read_text()))
    summary='''On October 29, 2026, we tested whether a deck-cipher solver could infer its card moves from artificial English and Finnish passages.
Both search orders ran for five minutes on each of two tests and found no complete key.
The small exact checks passed, but the full searches still faced a huge number of possible card moves.
The required early stop left the longer study, language scoring and search without supplied reading positions untested.
No readable text appeared, no Eye data was used, and the next task is to rule out groups of card moves together before another large test.
'''
    section=f'''
## Cycle3 R1/R2 pilot — October 29, 2026

Owner/orchestrator Tier1; synthetic only; amended determined-position criteria and mandatory pilot stop; no Eye access, readable output, owner-gate credit or Tier2. [Report](CYCLE3_R1R2_LADDER_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / C3L-native | Default and constrained-first order preserve exact card constraints. | 32 tiny exhaustive packets times2 orders; supplied-key full replay on2fresh plants. | NOTHING / no discrepancy:64/64 exact oracles;2054full-size characters replay. | Tiny exactness does not establish practical R1 power. |
| 2026-10-29 / Tier1 / C3L-R1-pilot | Supplied readers allow at least 1/2 keys with 90% observed-equivalent action recovery at400known characters. | Fresh1EN/1FI, both default and V1,300seconds per solve; all4outputs sealed before evaluation. | NOTHING for pilot:default 0/2,V1 0/2;4timeouts;median{median:.6f}s;{total_nodes}DFS nodes;{candidates}V1 candidate probes. | No complete key; action recovery/accuracy unavailable; bounded search failure remains UNKNOWN for family exclusion. |
| 2026-10-29 / Tier1 / C3L-ladder | Passing pilot permits200/400 main, trigram completion and reader-unknown R2. | Preregistered3/4 dose criterion; R2 only after R1passes400. | UNCLEAR / NOT_RUN:main,tiebreak,R0,R2,wrong-main;0further plants generated. | Explicit all-orderings pilot STOP; no accuracy-before/after or rung success rate invented. |

NEXT: {NEXT}
'''
    ledger.write_text(summary+section+''.join('\n'+q['text']+'\n' for q in pending)+body)
    for q in pending:(ROOT/q['path']).unlink()
    put('HOUSEKEEPING.json',dict(pending_rows_folded=[q['path'] for q in pending],daily_summary_sentences=5,AGENTS_completed_sections_added=0))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(q for q in data['nodes'] if q['id']=='fingerprint-catalogue')
    node['title']='Cycle3 unknown-action pilot stops both search orders'
    node['description']+=' Fresh R1 pilot applies corrected conditional-deck accuracy criteria and a supplied-reader action-recovery threshold.'
    node['entryCondition']+=' Step72 owner direction permits fresh unknown-action pilot after amending the prior R0 stop; synthetic only.'
    node['rule']+=' New pilot:400known characters,oneEN/oneFI,default/V1each300s;advance if either order>=1/2key-consistent with>=90%used-action recovery;otherwise stop all study stages. Main>=3/4requires>=98%determined-position accuracy;R2only after400pass.'
    node['observed']+=f' Step72 R1:default 0/2,V1 0/2;all4timeout,no keys;median{median:.6f}s;{total_nodes}DFS nodes;{candidates}V1candidate tests. Tiny final64/64oracles pass;2054supplied-key chars replay. No main,tiebreak,R0companion orR2plants generated.'
    node['limits']+=' Unknown-action search remains computationally unresolved; guessed action depth is not recovery. No readable output, Eye reads/fits or owner-gate credit. Tiebreak accuracy is unavailable, not zero.'
    node['next']=NEXT;node['revisitWhen']='A new synthetic cross-body domain propagator or observed-effect quotient demonstrates material pruning on exact tiny cases before another full-size pilot; no same-solver budget extension.'
    node['evidence'] += [dict(path='notes/CYCLE3_R1R2_LADDER_20261029.md',label='Fresh R1 pilot, exact candidate counts and mandatory ladder stop'),dict(path='results/cycle3_r1r2_ladder_20261029/PILOT_RESULTS.json',label='Sealed two-ordering pilot outcomes'),dict(path='results/cycle3_r1r2_ladder_20261029/PROTOCOL.json',label='Frozen corrected definitions and conditional stages')]
    mp.write_text(json.dumps(data,ensure_ascii=True,indent=2)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Reproduce the bounded R1 pilot

Use a disposable checkout at baseline02f1c16d plus this commit, with fresh task output directories. Compact writers refuse to overwrite receipts. No Eye data or private fixture is needed. Python3.12, Node24 and Apple clang++ C++17; no extra dependency. Put the nine pinned public books at the exact protocol paths under NOITA_DATA_ROOT, which may point to an existing local research checkout. Existing public inputs matched all pins; no network regeneration was needed.

```sh
export PYTHONDONTWRITEBYTECODE=1
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export TMPDIR="$PWD/results/cycle3_r1r2_ladder_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p "$TMPDIR"
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_prepare_20261029.py
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py compile
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py development
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py freeze
node --v8-pool-size=1 scripts/cycle3_r1r2_plants_20261029.cjs pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py pilot
/Users/vycdev/eyeloop/venv/bin/python scripts/cycle3_r1r2_run_20261029.py evaluate
```

For a later replay, change the replay START before freezing, record that as a separate protocol, preserve seeds/model/budgets, and regenerate/check the native source with the preparation script. Stop if both orderings0/2. Do not generate main/R2/tiebreak plants after that stop. The closeout script updates shared ledger/map and should run only in a disposable checkout; it is not part of solver selection. Generated answers and keys are hashed only after all outputs are sealed; separate directories are not access-controlled blinding.
''')
    manifest=[pin(f) for f in sorted(GEN.rglob('*')) if f.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(q['bytes'] for q in manifest),regeneration='REPRODUCE.md',clock=clock('closeout checkpoint')))
    print(json.dumps(dict(report_written=True,generated_files=len(manifest),clock=clock('documentation checkpoint'))))
if __name__=='__main__':main()

"""Integrate the stopped R0 experiment; does not run or retune a solver."""
import sys
sys.dont_write_bytecode=True
import hashlib,json,math,subprocess
from cycle3_propagation_run_20261029 import ROOT,OUT,GEN,put,pin,clock,verify_freeze,canon,decode
NEXT='Freeze a public-corpus language scorer for selecting among R0 deck completions, then validate it on fresh synthetic plants.'
def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,row))+' |' for row in rows])
def main():
    stamp=clock('before closeout');protocol=verify_freeze();r0=json.loads((OUT/'R0_RESULTS.json').read_text());debug=json.loads((OUT/'R0_DEBUG.json').read_text());s0=json.loads((OUT/'STAGE0.json').read_text());wrong=json.loads((OUT/'R0_WRONG_RESULTS.json').read_text());dev=json.loads((OUT/'DEVELOPMENT.json').read_text());stop=json.loads((OUT/'NOT_RUN.json').read_text());assert stop['R1']=='NOT_RUN'
    support=[]
    for spec in protocol['cases']['pilot']:
        ans=json.loads((GEN/'evaluator'/f"{spec['id']}.json").read_text());key=json.loads((GEN/'outputs'/f"R0_{spec['id']}.json").read_text())['key'];pt=decode(key,ans['ciphertext'][2]);unused=set(range(ans['A']))-set(sum(ans['plaintext'][:2],[]));target=ans['plaintext'][2];indices=[i for i,a in enumerate(target) if a not in unused]
        support.append(dict(id=spec['id'],heldout_characters=len(target),unused_letter_characters=len(target)-len(indices),unused_letter_errors=sum(a!=b and b in unused for a,b in zip(pt,target)),used_letter_correct=sum(pt[i]==target[i] for i in indices),used_letter_characters=len(indices),used_letter_accuracy=sum(pt[i]==target[i] for i in indices)/len(indices),undetermined_action_characters=0,qualification='All actions are supplied in R0, including actions unused by the known text. These figures describe support, never replace overall98% grading.'))
    put('R0_SUPPORT.json',dict(rows=support,post_answer=True))
    # Pin exactly the files actually opened by guarded synthetic source generation.
    actual=set()
    for stage in ('STAGE0','PILOT'):actual.update(json.loads((OUT/f'{stage}_PLANTS.json').read_text())['reads'])
    baseline=json.loads((OUT/'PRESERVATION.json').read_text());source=[]
    for p in baseline['files']:assert pin(ROOT/p['path'])==p
    for path in sorted(actual):
        if path=='results/cycle3_propagation_solver_20261029/PROTOCOL.json':continue
        entry=pin(ROOT/path)
        if path.startswith('scripts/') and not path.startswith('scripts/cycle3_propagation_'):
            blob=subprocess.check_output(['git','show',baseline['baseline']+':'+path],cwd=ROOT)
            assert hashlib.sha256(blob).hexdigest()==entry['sha256'];entry['baseline_unchanged']=True
        source.append(entry)
    put('SOURCE_AUDIT.json',dict(actual_guarded_reads=source,baseline=baseline['baseline'],historical_preservation=True,AGENTS_unchanged=True,eye_message_reads=0,eye_map_reads=0,eye_hashes=0,private_fixture_reads=0,source_note='The historical loader verifies all nine existing public book pins; only1400/11940 provide the trial source draws. No downloads or installations.'))
    sat=sum(x['status']=='SAT' for x in dev['rows']);unsat=len(dev['rows'])-sat
    st=table(['Plant','All entries touched / unary forced','Oracle path pinned / free','Certified conditional key bits','Ideal-prior99.9999% key-count bound'],[[q['id'],f"{q['physical_touched']} / {q['numeric_entries_forced_without_slot_gauge']}",f"{q['oracle_path_plus_heads_entries']} / {q['oracle_free_touched_entries']}",f"{q['oracle_conditional_log2_completions']:.3f}",f"{q['prior_counting_bound_log2']:.3f}"] for q in s0['rows']])
    rt=table(['Plant','Seconds','Known re-encryption','Held-out correct /117','Accuracy','>=98%'],[[q['id'],f"{q['seconds']:.6f}",'200/200',f"{d['heldout_correct']}/117",f"{100*q['heldout_accuracy']:.2f}%",str(q['success'])] for q,d in zip(r0['rows'],debug['rows'])])
    dt=table(['Plant','Known / unknown initial deck entries','Exact training deck completions','Local valid keys / different texts, at least','Unused-letter held-out chars / undetermined-action chars'],[[q['id'],f"{q['known_deck_entries']} / {q['unknown_deck_entries']}",q['exact_training_deck_completions'],f"{q['certified_feasible_keys_at_least']} / {q['certified_distinct_heldout_texts_at_least']}",f"{x['unused_letter_characters']} / 0"] for q,x in zip(debug['rows'],support)])
    cp=[json.loads(x) for x in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    ct=table(['Checkpoint','UTC','Measured elapsed seconds'],[[x['stage'],x['utc'],f"{x['awake_seconds']:.3f}"] for x in cp if 'checkpoint' in x['stage']])
    ph=(OUT/'PROTOCOL.sha256').read_text().split()[0]
    note=f'''# Cycle3 propagation solver — October 29, 2026

**One synthetic English held-out body was recovered exactly with all readers and actions supplied. No Eye data was read or fitted.** The supplied-component R0 search returns legal keys in4/4 plants, but the stated >=98% held-out target passes only1/4. The owner/orchestrator's R0 stop-and-debug rule therefore stops R1, R2 and Stage2. A valid completion and a high-accuracy plaintext prediction are different results.

## Scope, freeze and stop interpretation

Owner/orchestrator Tier1, UTC start **2026-10-29T04:19:32Z**, hard cap10,800 measured awake seconds, including closeout. This report checkpoint charges{stamp['awake_seconds']:.3f}s. The never-sleep Mac charges the greater of UTC elapsed and monotonic elapsed plus the initial charge. All stage checks/checkpoints are in [CLOCK.jsonl](../results/cycle3_propagation_solver_20261029/CLOCK.jsonl).

The [protocol](../results/cycle3_propagation_solver_20261029/PROTOCOL.json) was frozen at2026-10-29T04:26:37Z before any plants: SHA256 `{ph}`. Its code hashes, deterministic enumeration, seeds, caps, inputs, wrong controls and first-witness selection remain unchanged. A pre-plant interpretation separated R0's4/4 consistency sanity check from the >=98% rung score. **The user says the accuracy target applies throughout; that stricter instruction takes precedence.** We apply the stop at1/4 and do not use consistency4/4 to advance. This correction is explicit in [NOT_RUN](../results/cycle3_propagation_solver_20261029/NOT_RUN.json). No results are selected again or regraded after seeing answers.

Fresh trials use namespace14,000,000, disjoint from steps66–70. [Stage0 plants](../results/cycle3_propagation_solver_20261029/STAGE0_PLANTS.json) and [pilot plants](../results/cycle3_propagation_solver_20261029/PILOT_PLANTS.json) list exact trials, books and hashes. Source is unchanged step68 `E.eyeVariant` with its nine-body lengths98/102/117/101/136/123/118/119/113, nominal12% edits, motif p=.6/cap30 and lags30/35; `P.makeKey` is unchanged. The two EN draws use Gutenberg1400; two FI use11940. These are two books, not four independent corpora. Existing source loaders verify all nine public book pins; no missing source required regeneration.

The native solver receives bodies1/2 as200 known characters and body3 as117 ciphertext-only characters. Bodies4–9 are not exported to it. Alphabet-only constraints from the held-out ciphertext are used, so held-out accuracy means unknown-plaintext prediction, not an unused-ciphertext holdout. All outputs are hashed before automated plaintext comparison. Evaluator/solver directories are separate but not protected by OS permissions; this is not a formally blinded owner recovery gate. Reader/action exports are deliberate supplied-component inputs in R0; the native binary receives no complete planted deck.

## Stage0: full_xgak identifiability count

Stage0 finishes at426.542 measured seconds, well inside its30-minute cap. Four fresh full-shape plants independently roundtrip4,108 characters. No key search is run. Full_xgak emits **after** its per-letter deck permutation, from slot0. Its legal heads P[a](0) are distinct/nonzero; the full per-letter tails are otherwise free. This differs from cycle3's emit-before-update convention.

{st}

The basic no-search forward pass updates85,241 card-position domains per plant. Every used action physically touches all83 entries. With no coordinate/deck hint, its unary entry domains force **zero numeric permutation entries**. Position conjugations fixing slot0 preserve the observations, so numeric forcing without a gauge is not a gauge-independent measure of information. This pass is weak: zero forced entries does **not** mean every independent domain completion satisfies all observations.

For a certified per-packet lower bound, a separate **answer-aware stronger-oracle diagnostic** holds fixed each emitted card's complete path from reset through its last emission, and every legal head. Let u_a be the unpinned entries of inverse P[a]. Every independent bijection between its residual domain/range preserves those paths, giving exactly **product(u_a!) completions conditional on the oracle paths**. No numeric path is asserted to have been inferred by the unknown propagator. One altered legal key per case is physically replayed against all1,027 supplied characters; the residual factorial counts are therefore certified lower bounds on the larger observation-compatible class. These are same-plaintext keys, not decryption or original-key recovery. [Full counts and replay](../results/cycle3_propagation_solver_20261029/STAGE0.json).

The requested ciphertext-only constraint estimate is **5,006.665 bits at H=1.5**, or **4,493.165 bits at H=2.0**, from1027(log2(83)-H). The certified per-case residual lower bounds **21.206–546.288 bits do not exceed either estimate**. They do not upper-bound the unknown full completion count.

For context, ideal legal key space after the fixed-slot0 gauge is **83 × (82!/(82-A)!) × (82!)^A**, or11,174.209 EN /12,414.046 FI bits. All four texts have918 distinct nonempty reset-prefix nodes. Hence the ciphertext outcome count for a fixed plaintext is at most83^r ×82^(918-r), where r is the number of distinct first letters:5,836.250 bits here. A counting theorem gives, under **ideal uniform legal keys**, probability at most delta that a key lands in a fiber smaller than delta·K/M. At delta=10^-6 this gives **5,318.027 EN /6,557.864 FI residual key bits**, exceeding both constraint estimates; union failure bound is4×10^-6 for four ideal draws. This is a probabilistic population statement, not a certified lower bound for these seeded packets or a claim of random independence from a finite PRNG.

**Verdict: ciphertext-only plaintext ambiguity under the specified natural-text source law is not proved by this count.** The certified lower bounds fall below the estimates; the larger prior bounds concern keys encrypting the *same* plaintext. Even a rigorous surplus of such nuisance keys does not imply that two different source-valid plaintexts explain a particular ciphertext. H is an assumed entropy rate, not a verified support/cardinality law for these manufactured texts. A direct different-plaintext witness or a bound on plaintext classes would be needed. The broad named-alphabet model also has trivial renaming ambiguities, but those do not settle the language-constrained question. No full_xgak exclusion or recovery gate follows.

## Purpose-built cycle3 solver and finite controls

The C++ solver maintains a deck of83 distinct initial-slot names and a partial bijection from initial slots to emitted card labels. Every observed character binds exactly one slot/card pair; conflicting row or inverse-column bindings reject immediately. An update is exactly **D_new[p]=D_old[(T_a(p)+1) mod83]**; equivalently, a physical card advances by inverse T_a after shifting minus1. Bodies reset to the same initial deck; all observations share the bijection.

At a letter's first action use, chronological DFS branches over identity, then both orientations of every3-subset, in fixed order. Legal reader/action conditions are checked. Unknown readers branch in ascending position order, with distinct/nonadjacent bank constraints and the R2 rotation quotient fixing the first used reader at0. Unknown held-out letters branch only over the alphabet; there is no corpus scorer. The first complete legal key is selected; remaining unused actions use identity and unused initial deck entries complete by ascending matching. Every candidate leaf must explain the complete supplied packet. Native timeout checks every1,024 nodes; each solve is single-threaded.

The [development oracle](../results/cycle3_propagation_solver_20261029/DEVELOPMENT.json) independently enumerates **all legal identity/oriented3-cycle action pairs at N=5, readers0/2**, and infers initial deck consistency without using the native search. All24 fresh constructed packets agree: {sat} SAT and{unsat} UNSAT. Returned keys physically replay exactly. These tiny controls exercise first-use action branching; R0's actual plants supply every action. R1/R2 search performance is unmeasured.

## Stage1: R0 results and stop

{rt}

R0 consistency is4/4, with median **0.001302s**, range0.000984–0.265871s. Four selected keys re-encrypt all800 known characters, then validly decrypt and re-encrypt468 held-out characters. Overall held-out accuracy is **450/468=96.15%**; median per-plant accuracy96.58%. Only EN1 has>=98%, giving **1/4 and no passing rung**. The native search reaches all317 packet events and has321–220,160 nodes; propagation rates are251,246–828,057 exact deck updates/s. Full-key independent replay controls pass4/4 across all4,108 original plant characters.

The strict >=98% target fails even though R0 supplies all action choices. Debugging confirms the physical convention, gauge, readers and every action are correct. Every selected/planted initial-deck discrepancy lies in a position unobserved by the200-character crib.

{dt}

The initial-deck completion counts are **exact for the training observations with supplied readers/actions**: k unseen deck positions permit k! assignments of the unseen labels. The selected-key local-swap diagnostic enumerates only swaps of those unobserved positions, plus the planted and selected keys. Its feasible-key/text counts are certified lower bounds, never exhaustive global counts or fresh selected recoveries. Three cases explicitly admit7/10/8 distinct compatible held-out texts; the exact EN1 case's local neighborhood finds only one text, without proving uniqueness. Every saved alternative is legal and exactly re-encrypts all three supplied ciphertext bodies. [Debug receipt](../results/cycle3_propagation_solver_20261029/R0_DEBUG.json).

Previously unused letters occur in **1/0/2/2 held-out characters**. All their actions are nevertheless supplied in R0, so **zero held-out characters rely on an undetermined action**. Previously unseen ciphertext labels occur11/5/19/4 times. Of18 held-out errors,17 occur at those labels and one occurs after the changed trajectory reaches an already-seen label. These are reported as support/identification limitations, not solver timeouts or a failure to re-encrypt. The accuracy after removing unused-letter positions is separately recorded in [R0_SUPPORT](../results/cycle3_propagation_solver_20261029/R0_SUPPORT.json); it does not replace the task's overall98% success rule.

### Wrong-plaintext controls and continuation

All **8/8 wrong-passage controls are UNSAT**, false consistency **0/8=0%**, median0.000027s, maximum0.000061s. Each plant has two different source passages from the same named public book with fresh edit draws; ciphertext/readers/actions remain fixed. These are diagnostic controls on the failed R0 rung, not evidence about an unknown-action rung or random-cipher readable-null rejection. [Sealed control outputs](../results/cycle3_propagation_solver_20261029/R0_WRONG_SEAL.json), [control audit](../results/cycle3_propagation_solver_20261029/R0_WRONG_RESULTS.json).

| Rung / stage | >=98% successes | Median solve time | Held-out accuracy |
| --- | --- | --- | --- |
| R0 supplied readers/actions | 1/4; consistency4/4 | 0.001302s | 91.45–100%; pooled96.15% |
| R1 readers supplied | NOT_RUN | unavailable | unavailable |
| R2 all unknown | NOT_RUN | unavailable | unavailable |
| Stage2 full shape and dose curve | NOT_RUN;0 plants generated | unavailable | no working dose established |

No R1 failure rate, nodes, depth or propagation speed is invented: the earlier R0 stop prevents that measurement. No15-minute cap is spent on an unauthorized continuation, and no Stage2/dose plants are generated. The owner's98% plus certified-equivalence recovery gate remains unchanged. This synthetic supplied-component experiment supplies **zero owner-gate credit**, no new cipher SIGNAL/Tier2 promotion and no authorization to fit the eyes.

## Checkpoints and closeout

{ct}

At most four native single-thread children run concurrently, with a waiting controller; source generation/build stages are separate. Numerical/V8 pool limits are1; no helper process survives. All task outputs, compiler temporary files and caches stay under the repository's ignored task generated directory. No installs, network fetches, game/saves/login access, contact, external research posts, unrelated-process intervention, system/power changes or power/event-log access occur. The forbidden private fixture and historical Eye answer artifacts are not read, hashed or searched; no Eye message/map file is opened or hashed. AGENTS.md is unchanged, with no new Completed section.

Pending idea rows are folded if present; this run finds none. The daily ledger summary has five full plain-English sentences. Existing map node `fingerprint-catalogue` is updated, preserving historical results. Required research-map tests and staged artifact-budget checks are recorded in CHECKS.json. Compact scripts/protocols/receipts are committed; bulk keys, texts, native binary, packets and logs are ignored and [hash-manifested](../results/cycle3_propagation_solver_20261029/GENERATED_MANIFEST.json). [Source/preservation audit](../results/cycle3_propagation_solver_20261029/SOURCE_AUDIT.json), [reproduction](../results/cycle3_propagation_solver_20261029/REPRODUCE.md).

NEXT: {NEXT}
'''
    (ROOT/'notes/CYCLE3_PROPAGATION_SOLVER_20261029.md').write_text(note)
    pending=[dict(path=str(p.relative_to(ROOT)),text=p.read_text()) for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))]
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();body=old[old.index('\n## '):]
    summary='''On October 29, 2026, we built a faster solver for an artificial deck cipher and tested it using public English and Finnish books.
It found valid keys in all four tests when every reading position and card move was supplied, but only one test recovered at least 98 percent of the unseen text.
Unseen deck entries allowed several different texts to fit exactly, so the required first check stopped the harder searches.
Eight wrong-text controls were rejected, and the larger cipher's key counts did not prove that its text was unrecoverable.
Only artificial text became readable, no Eye data was used, and the next task is to rank the compatible deck completions on fresh tests.
'''
    section=f'''
## Cycle3 propagation solver — October 29, 2026

Owner/orchestrator Tier1; synthetic-only; strict R0 stop-and-debug obeyed; readable supplied-component synthetic text only, no Eye access/fit, owner-gate credit or Tier2. [Report](CYCLE3_PROPAGATION_SOLVER_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / C3P-xgak | Eye-length full_xgak key counts establish plaintext ambiguity. | 4 fresh1027-character plants; no-search unary forward pass and oracle-path completion certificate. | UNCLEAR:0 numeric entries forced; certified residual21.206/258.556 EN,490.394/546.288 FI bits; prior bounds5318.027/6557.864 exceed constraint4493.165–5006.665. | Oracle counts preserve same plaintext; ideal-prior probabilistic bounds do not prove different source-valid plaintexts. |
| 2026-10-29 / Tier1 / C3P-native | First-use exact propagation returns only legal consistent keys. | C++ deck/label bijection;24 tiny finite exhaustive controls;4 full supplied-key replays. | NOTHING / no implementation discrepancy:24/24 oracles agree;4/4 physical keys replay4108chars. | Tiny action branching verified; R1/R2 runtime unmeasured. |
| 2026-10-29 / Tier1 / C3P-R0 | Supplied readers/actions permit4/4>=98% held-out recovery within10s. | 4 fresh2EN/2FI;200known plus117ciphertext-only; first legal key sealed. | NOTHING at required target:1/4>=98%,4/4reencrypt;median.001302s;112/117/107/114correct;8wrong UNSAT,0/8false consistency. |7–19unknown deck entries;exact training5040–19!completions;three cases7/10/8 distinct legal held-out texts;not a search timeout. |
| 2026-10-29 / Tier1 / C3P-ladder | Unknown-action rungs support full shape and dose curve. | R0 stop then R1/R2/Stage2 conditional gates. | UNCLEAR / NOT_RUN:R1/R2,full,doses;no working dose. | User's throughout98% target overrides pre-plant consistency-only sanity interpretation;no owner-gate credit or Eye run. |

NEXT: {NEXT}
'''
    ledger.write_text(summary+section+''.join('\n'+p['text']+'\n' for p in pending)+body)
    for p in pending:(ROOT/p['path']).unlink()
    put('HOUSEKEEPING.json',dict(pending_rows_folded=[p['path'] for p in pending],daily_summary_sentences=5,AGENTS_completed_sections_added=0))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(q for q in data['nodes'] if q['id']=='fingerprint-catalogue')
    node['title']='Cycle3 supplied-action recovery stops at ambiguous deck completions'
    node['description']+=' Custom-propagation follow-up tests legal equivalent keys and held-out plaintext, with a strict supplied-action sanity stop.'
    node['entryCondition']+=' Custom propagation: owner authorizes synthetic-only full-XGAK counting and ordered R0/R1/R2 ladder, no Eye messages/maps.'
    node['rule']+=' Custom follow-up: target legal re-encryption and>=98% heldout,never original-key equality;R0must4/4 before harder rungs;later rung>=3/4;freeze before fresh plants.'
    node['observed']+=' Custom cycle3:24/24 tiny oracles;R0 legal keys4/4 in.000984–.265871s,median.001302s,but>=98%only1/4,heldout450/468=96.15%;8wrong controlsUNSAT. Training leaves7–19deck entries free;three cases have>=7/10/8different valid heldout texts. R0stop/debug obeyed;R1/R2/Stage2/dosesNOT_RUN. Full-XGAK4fresh plants:no numeric unary forcing;certified conditional residual21.206–546.288bits,versus4493.165–5006.665constraint;ideal-prior residual5318.027EN/6557.864FIbitsisnot a plaintext ambiguity certificate.'
    node['limits']+=' Current supplied-action completions recover readable synthetic text only;zero Eye reads/fit. Spare same-plaintext keys do not prove multiple source-valid plaintexts. Pre-plant R0 consistency-only interpretation is overridden by stricter user98%throughout target;no harder-rung metrics or owner-gate credit.'
    node['next']=NEXT;node['revisitWhen']='A frozen first-witness or selection method passes fresh R0 supplied-action>=98% controls before unknown-action/full-shape tests; no retuning or regrading revealed plants.'
    node['evidence'] += [dict(path='notes/CYCLE3_PROPAGATION_SOLVER_20261029.md',label='Custom solver, R0 stop and corrected identifiability interpretation'),dict(path='results/cycle3_propagation_solver_20261029/R0_RESULTS.json',label='Sealed first-witness R0 outcomes'),dict(path='results/cycle3_propagation_solver_20261029/R0_DEBUG.json',label='Exact deck-completion counts and differing-plaintext certificates'),dict(path='results/cycle3_propagation_solver_20261029/STAGE0.json',label='No-search full-XGAK domains and qualified key-bit counts')]
    mp.write_text(json.dumps(data,ensure_ascii=True,indent=2)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Reproduce the stopped synthetic ladder

Use a disposable fresh output directory/checkout: compact writers refuse to overwrite receipts. All inputs are existing pinned public Gutenberg books; no Eye data is required. Python3.12, Node24, Apple clang++ with C++17; no extra package is used.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/cycle3_propagation_solver_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p "$TMPDIR"
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py compile
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py development
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py freeze
node --v8-pool-size=1 scripts/cycle3_propagation_plants_20261029.cjs stage0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py stage0
node --v8-pool-size=1 scripts/cycle3_propagation_plants_20261029.cjs pilot
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py run R0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py evaluate R0
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py run R0 wrong
~/eyeloop/venv/bin/python scripts/cycle3_propagation_run_20261029.py evaluate R0 wrong
~/eyeloop/venv/bin/python scripts/cycle3_propagation_debug_20261029.py
```

Adjust START for a new replay before freezing, record that replay separately, and preserve model/settings/seeds. Stop at the R0 accuracy failure. Do not run R1/R2 or generate Stage2 plants. The debug script is post-answer diagnostics, not fresh selection. The closeout script changes shared ledger/map and should run only in a disposable checkout for reproduction. New future plants require a new protocol and owner/orchestrator direction.
''')
    manifest=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(p['bytes'] for p in manifest),scope='Only owned task generated directory enumerated. No results-wide or scratch search.'))
    put('CLOSEOUT_RESEARCH.json',dict(clock=clock('closeout artifacts checkpoint'),R0_stop=True,readable_synthetic_only=True,readable_eye_text=False,owner_gate_credit=0,workers=4,subagents=0,remaining='Required map tests, staged artifact budget,commit,push',next=NEXT))
    print(json.dumps(dict(note='notes/CYCLE3_PROPAGATION_SOLVER_20261029.md',R0_successes=r0['successes'],continuation='STOP',clock=clock('report checkpoint'))))
if __name__=='__main__':main()

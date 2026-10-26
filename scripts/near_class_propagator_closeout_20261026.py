"""Summarize only this task's compact receipts; preserve all historical artifacts."""
import argparse
import json
import math
from pathlib import Path
import statistics
import sys
sys.dont_write_bytecode=True
import near_class_propagator_20261026 as c

NEXT = 'Build composed per-letter action tables with permutation matching and conflict learning, starting with fresh supplied-Q/read synthetic controls.'
LINK = '../results/near_class_propagator_20261026/'
def sig(x):return f'{x:,}' if x<10**12 else f'{x:.4e}'
def table(header,rows):return '\n'.join(['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows])

def report():
    full=c.read(c.OUT/'BENCHMARK_FULL.json')['rows'];partial=c.read(c.OUT/'BENCHMARK_PARTIAL.json')['rows']
    wrong=c.read(c.OUT/'WRONG_CRIBS.json')['rows'];lm=c.read(c.OUT/'TOKEN_ORACLE_RESULTS.json')['rows']
    bounds=c.read(c.OUT/'CONSISTENT_KEY_BOUNDS.json')['rows'];probes=c.read(c.OUT/'COMPONENT_AND_RENAMING_PROBES.json')['rows']
    controls=[r for r in c.read(c.OUT/'REVALIDATION_v2.json')['rows'] if r['case'].startswith('control')]+[r for r in probes if r.get('mask')==7]
    fast=[r['awake_seconds'] for r in controls];conflict=[r for r in wrong if r['kind']=='reset_conflict'];plausible=[r for r in wrong if r['kind']=='wrong']
    cm=[r['awake_seconds'] for r in conflict];exact=sum(r['exact_plaintext'] for r in full);sat=sum(r['status']=='SAT' for r in full)
    grid=[]
    for level in ['opening',32,64,96]:
        pp=[r for r in partial if r['level']==level];ll=[r for r in lm if r['level']==level];bb=[r for r in bounds if r['level']==level]
        grid.append(dict(level=level,known_positions=bb[0]['known_positions'],sat_keys=sum(r['status']=='SAT' for r in pp),exact=sum(r['exact_plaintext'] for r in pp),
            unknown=sum(r['status']=='UNKNOWN' for r in pp),awake_seconds=sum(r['awake_seconds'] for r in pp),
            key_lower_bound_min=str(min(int(r['full_ciphertext_consistent_keys_at_least']) for r in bb)),key_lower_bound_max=str(max(int(r['full_ciphertext_consistent_keys_at_least']) for r in bb)),
            oracle_exact=sum(r['exact_plaintext'] for r in ll),oracle_awake_seconds=sum(r['awake_seconds'] for r in ll)))
    finish=c.clock('Research complete; before documentation/checks')
    charged=[]
    for path in sorted((c.GEN/'solver').glob('*.out.json')):
        v=c.read(path)
        if 'propagator_calls' in v:charged.append(v['awake_seconds'])
    summary=dict(start_utc=c.START,clock=finish,supplied_full_size_controls=len(controls),supplied_key_seconds_min=min(fast),supplied_key_seconds_max=max(fast),
         known_plaintext_cases=8,known_plaintext_sat=sat,known_plaintext_exact=exact,known_plaintext_awake_seconds=sum(r['awake_seconds'] for r in full),
         known_plaintext_nodes=sum(r['nodes'] for r in full),partial_grid=grid,wrong_plausible_unsat=sum(r['status']=='UNSAT' for r in plausible),wrong_plausible_unknown=sum(r['status']=='UNKNOWN' for r in plausible),
         reset_conflicts_unsat=sum(r['status']=='UNSAT' for r in conflict),reset_conflict_seconds_min=min(cm),reset_conflict_seconds_max=max(cm),reset_conflict_seconds_median=statistics.median(cm),
         all_native_runs=len(charged),sum_native_awake_elapsed_charges=sum(charged),
         token_oracle_awake_elapsed_charges=sum(r['awake_seconds'] for r in lm),
         viability='Not demonstrated; no actual-input attack or gate launched.',gate_credit=0,eye_reads_or_hashes=0,next=NEXT)
    c.put(c.OUT/'SUMMARY.json',summary)
    ft=table(['Case','Alphabet','Result','Awake seconds','Search nodes'],[[r['id'],27 if r['id'].startswith('en') else 30,r['status'],f"{r['awake_seconds']:.3f}",f"{r['nodes']:,}"] for r in full])
    gt=table(['Known characters per body','Known positions','Full keys / 8','Exact continuation / 8','Total awake seconds','Token-oracle exact / 8'],[[g['level'],g['known_positions'],g['sat_keys'],g['exact'],f"{g['awake_seconds']:.3f}",g['oracle_exact']] for g in grid])
    bt=table(['Crib width','Smallest certified key lower bound','Largest certified key lower bound'],[[g['level'],sig(int(g['key_lower_bound_min'])),sig(int(g['key_lower_bound_max']))] for g in grid])
    ot=table(['Case','Read names absent after opening','Distinct full plaintexts, at least','Full-ciphertext-consistent keys, at least'],[[r['id'],r['unanchored_letters'],sig(int(r['distinct_full_plaintexts_at_least'])),sig(int(r['full_ciphertext_consistent_keys_at_least']))] for r in bounds if r['level']=='opening'])
    pt=table(['Supplied components','English result / seconds','Finnish result / seconds'],[[{1:'Common Q',6:'Reads and swaps',3:'Common Q and reads'}[mask]]+[next(f"{r['status']} / {r['awake_seconds']:.3f}" for r in probes if r.get('mask')==mask and r['id']==ident) for ident in ['en_01','fi_01']] for mask in [1,6,3]])
    text=f'''# Near-class direct propagator — October 26, 2026

**Supplied-key propagation is fast; unknown-key recovery is still not demonstrated.** All {len(controls)} full-size supplied-key controls pass in **{min(fast):.3f}–{max(fast):.3f} awake seconds** each. The eight fresh complete-plaintext cases recover **{sat}/8 legal keys** and **{exact}/8 exact plaintexts** at 240 seconds per case. The opening/32/64/96 partial grids recover {', '.join(str(g['sat_keys'])+'/8' for g in grid)} complete keys at 120 seconds per case. These are solver timeouts, not cipher exclusions or zero consistent-key counts. No Eye input is read, hashed or fitted, and no recovery-gate credit is earned.

## Scope, timing and freshness

Start **{c.START}**; cap **14,400 measured awake elapsed seconds**, including preparation, orchestration and closeout. UTC and Windows `QueryUnbiasedInterruptTime` are sampled before and after each stage/case. Temporary execution-state wake requests reset on exit. Four native/controller workloads overlap during part of the run; native limits measure awake elapsed time under this shared load, not per-worker CPU. No power/event logs are consulted. Research completion uses {finish['active_seconds']:.3f} awake seconds, with {finish['sleep_gap_seconds']:.3f} seconds UTC-minus-awake gap at that checkpoint. Final closeout timing is in CLOSEOUT_CHECKS.json. [Scope]({LINK}SCOPE.json), [clock]({LINK}CLOCK.jsonl).

The source, binary, budgets, fresh seed and success rules are frozen **before generating the eight benchmark cases**. There are four English and four Finnish cases, new source/key draws from the same public development books as the previous task, with the unchanged all-template character/.12 Poisson substitution source law. This tests new draws under that law, not new-book generalization. Solver inputs contain only ciphertext and explicitly supplied plaintext; evaluator keys/continuations are in separate task-owned storage and never read by the native solver. Outputs are sealed before each evaluation. This exploratory diagnostic is not an all-case-blind recovery gate; no gate is claimed. Independent seed replay reproduces every new key/plaintext and all 40 solver packets byte-for-byte, plus the four RNG-coupled English wrong-crib packets. [Protocol]({LINK}PROTOCOL.json), [input commitments]({LINK}INPUTS.json), [regeneration audit]({LINK}INPUT_REGENERATION_AUDIT.json), [seals]({LINK}seals/).

Bodies have lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, totaling 1,027 characters, in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. These are declared geometry constants; no Eye file is used. c0 is excluded. Every body resets to the same initial absorbed deck; output precedes update.

## Direct inverse-action solver

The exact model is:

```
D = identity                    # the one initial-deck / slot-coordinate gauge
output = D[read[a]]
Dnext[p] = D[S(T_a(p))]
Q = inverse(S)
position_next = T_a(Q(position))
```

There are 83 cards, 27 English or 30 Finnish letters, distinct read sites, an unknown common permutation Q, and an identity or single unordered transposition per letter. No extra read-coordinate fixing or planted hints are used in unknown-key runs. The common shuffle maps the read bank outside itself; each letter's inverse action on its own read site must also lie outside the complete read bank, enforcing the model's universal no-adjacent-repeat restriction. The .5 swap activity is the generation prior, not an exact half-active key constraint.

The [C++ solver](../scripts/near_class_propagator_20261026.cpp) stores 83-bit position domains and partial permutation cells. A prefix trie memoizes shared state/card paths. Union-find merges each known output position with its letter's read cell before solving. Each transition has direct Q lookup and transposition lookup constraints, with support filtering in both directions. A forced output excludes its value from impossible preimage cells; a forced input intersects the selected table cell. Singleton and complete-permutation hidden-single propagation handle Q; singleton exclusions handle distinct reads and tracked card positions in each shared state.

The transposition propagator computes exactly the identity/single-swap options compatible with all its current row domains, enforces involution, and removes unsupported cells. At most two rows can exclude their own diagonal. Zero supported swaps/identity, empty cells, duplicate forced permutation values and unequal-cell collisions are conflicts. Branching chooses a smallest non-singleton **key cell**, with constraint degree breaking ties, then tries its lowest value versus exclusion. Domain changes are trailed for backtracking. There is no conflict learning, matching-based Hall pruning, repair penalty or language term.

**Partial-plaintext limitation:** only known-prefix trajectories propagate before a full key is assigned. Every complete-key leaf then decodes **all** ciphertext, rejecting missing reads or a crib mismatch. Thus any SAT result is a full legal witness; this is a weaker search than propagating the latent suffix at every node. It must not be described as an efficient general latent-letter propagator. Prefix solutions are never substituted for full-ciphertext keys. [Model audit]({LINK}SOURCE_AND_MODEL_AUDIT.json).

## Supplied-key prerequisite and correctness

The two pre-benchmark full-size controls pass in approximately 0.16 seconds each with the final frozen solver, before unknown-key generation begins. Eight additional fresh benchmark witnesses also pass, for **{len(controls)} full-size controls / {len(controls)*1027:,} characters / {len(controls)*9} bodies**, all within {max(fast):.3f} seconds per case. Every supplied ciphertext and complete decoded plaintext agrees with independent Python physical-deck replay. The former full-key equality bottleneck is removed. This does not demonstrate unknown-key recovery. [Prerequisite]({LINK}SUPPLIED_KEY_CONTROLS.json), [final-source revalidation]({LINK}REVALIDATION_v2.json), [eight fresh witnesses]({LINK}COMPONENT_AND_RENAMING_PROBES.json).

Twelve tiny unknown-key cases match an independently enumerated physical oracle. A further 24-case audit examines every legal four-card/two-letter key per case, including twelve random no-double ciphertexts with consistent distinct reset anchors. It gives twelve SAT and twelve UNSAT outcomes, all matching the propagator. Partial cases also exercise rejection of complete prefix-compatible keys that cannot decode their suffix. These finite controls validate implementation behavior; they do not extrapolate recovery power to 83 cards. [Tiny controls]({LINK}TINY_EXHAUSTIVE_CONTROLS.json), [24-case exhaustive audit]({LINK}RANDOM_TINY_EXHAUSTIVE_AUDIT.json).

A separate [domain audit]({LINK}FULL_SIZE_DOMAIN_AUDIT.json) explicitly enumerates every identity/single swap against 512 random partial row-domain systems at 4, 6, 64 and 83 cards. Feasibility and every supported output cell agree with the frozen transposition propagator. This checks broad domains and the 64-bit boundary, which supplied-key controls alone do not exercise.

The initial geometry transcription omitted one of 36 pair counts; its source assertion failed before a control input was created, and it was corrected before any benchmark. A pre-freeze inverse-singleton enhancement receives new controls under unique names. Exact old/frozen source bytes and build hashes are retained; the pre-enhancement task binary was replaced, not a historical artifact. [Development log]({LINK}DEVELOPMENT_LOG.json).

## Eight fresh complete-plaintext cases

{ft}

Total **{sum(r['awake_seconds'] for r in full):.3f} native awake seconds**, **{sum(r['nodes'] for r in full):,} search nodes**, {sat} recovered legal keys. All 1,027 plaintext letters and ciphertext labels are supplied in every case. The absence of a found key does not dispute the supplied-key existence witnesses. These runs establish a practical search limit for this particular propagator and branching rule. [Results]({LINK}BENCHMARK_FULL.json).

Two cases receive three component-oracle probes each to separate evaluation from search. Each has a 30-second cap and grants true components of the fresh key; these are easier diagnoses, not recovery credit:

{pt}

Fast evaluation alone therefore does not solve inference of the missing permutation/swap components. The current factorized lookup propagation and chronological backtracking still leave a large search tree. An action-table formulation with stronger cross-cell inference and learned conflicts is the next concrete solver direction; simply launching a larger crib bank is not supported by these results.

A separate post-answer development probe changes only swap-cell value ordering to prefer the diagonal, motivated by the sparse-swap prior. Its two supplied-key controls remain fast; its English/Finnish known-plaintext probes both time out at 60 seconds. The original frozen source/binary are unchanged. These reused cases are development diagnoses with no fresh-validation or gate credit, and are not added to the eight-case benchmark. The exact source transformation, source/binary pins and outcomes are in [development protocol]({LINK}IDENTITY_ORDER_DEVELOPMENT_PROTOCOL.json) and [results]({LINK}IDENTITY_ORDER_DEVELOPMENT_RESULTS.json).

## Partial cribs and language continuation

The real-length opening geometry supplies 24/24/24/5/9/5/20/20/20 known characters: 151 positions, only 42 distinct shared-prefix events. Uniform widths 32, 64 and 96 mean that many **total known characters per body**, not additional characters after the opening; they supply 288, 576 and 864 positions.

{gt}

No exact continuation from the actual key solver is demonstrated. When it supplies no full key, language-based extension is not reached. No supplied/evaluator key is inserted into the recovery path. Actual total numbers of consistent keys remain **UNKNOWN**. All search results and per-case times are in [partial benchmark]({LINK}BENCHMARK_PARTIAL.json).

Independently of search, full-ciphertext-consistent lower bounds can be certified with the evaluator witness. Fix Q and the read bank; trace every required card through every full known output, and enumerate all identity/single swaps agreeing at every demanded position and satisfying legality. Their Cartesian product preserves every full output. Permuting letters absent from the crib, and their corresponding reads/actions, gives disjoint additional key families. If u names are unanchored and v of them appear later, this gives u! key permutations and u!/(u-v)! distinct complete texts. This counts explicit legal factor tuples after D=id, not probabilities or unique effective ciphers.

{bt}

Opening detail:

{ot}

The same-plaintext invisible-swap subfamily is present even with complete known plaintext. Each bound and several independently replayed simultaneous witnesses are in [consistent-key bounds]({LINK}CONSISTENT_KEY_BOUNDS.json). Larger **prefix-only** swap counts are explicitly separate; they are not full-ciphertext counts. Exact exhaustiveness is available only in tiny controls, not full-size cases.

The separate language test grants the **entire correct abstract token sequence**, hiding only names absent from the supplied cribs. It reuses the frozen noisy character-four-gram model and unchanged 24 × 2,400 name-swap search. All 32 outputs are sealed before any are scored. Exact rates are **{', '.join(str(g['oracle_exact'])+'/8' for g in grid)}** at opening/32/64/96 widths. Total oracle awake time is {sum(r['awake_seconds'] for r in lm):.3f} seconds. Every oracle output has an evaluator-constructed legal re-encryption, but none is a recovered cipher key. This stronger-oracle test cannot fill in a failed key search or satisfy the owner's gate. The failure at opening lengths persists despite much more information than an actual attack would have. [Protocol]({LINK}TOKEN_ORACLE_PROTOCOL.json), [all sealed]({LINK}TOKEN_ORACLE_ALL_SEALED.json), [results]({LINK}TOKEN_ORACLE_RESULTS.json).

## Wrong-crib discrimination

Eight deliberate reset conflicts are all UNSAT in **{min(cm):.4f}–{max(cm):.4f} seconds**, median **{statistics.median(cm):.4f} seconds**, including construction and scheduling. The slowest observation is retained; timings are under shared system load. These contradict distinct reads at the identical reset state and are easy controls.

The eight plausible natural-language guesses preserve the required shared-opening geometry. English uses bounded distinct draws from its development source; Finnish uses an explicitly allowlisted different public Kalevala source because the development book has one opening root. **{summary['wrong_plausible_unsat']}/8 are rejected, {summary['wrong_plausible_unknown']}/8 remain UNKNOWN at 30 seconds.** A post-hoc equality-pattern audit finds that none is merely a whole-alphabet renaming of the planted crib. This establishes no population false-acceptance/rejection rate. [Source]({LINK}WRONG_SOURCE_ADDENDUM.json), [inputs]({LINK}WRONG_INPUTS.json), [renaming audit]({LINK}WRONG_RENAMING_AUDIT.json), [results]({LINK}WRONG_CRIBS.json).

Eight whole-alphabet renamings additionally have explicit full legal acceptance witnesses; the supplied-witness propagator confirms SAT. These adversarial controls are not a sample of plausible language. They show why an arbitrary wrong opening cannot always be rejected by cipher consistency. Their evaluator keys must not be counted as solver-recovered keys. [Witnesses]({LINK}COMPONENT_AND_RENAMING_PROBES.json).

## Viability, cost and the retained gate

**A crib-driven Eye attack is not currently demonstrated viable.** Supplied-key evaluation is now comfortably fast, but full known-plaintext recovery still fails, plausible wrong cribs still cannot be screened at the tested budget, and even the stronger token oracle fails all opening-only exact continuations. No Eye campaign, source-bank enumeration on Eye data, or new gate is launched.

Charging the observed 30-second plausible-crib budget means **8.3 worker-hours per 1,000 guesses**, or **34.7 worker-days per 100,000**, with no established rejection yield. At the 120-second partial-search limit those figures become 33.3 worker-hours / 138.9 worker-days; 240-second complete-plaintext attempts would cost 66.7 hours / 277.8 days. These are serialized charged-budget illustrations, not optimized lower bounds, extrapolated throughput under arbitrary parallelism, or an estimate of time to success. Candidate coverage, sufficient crib length and successful recovery cost remain unmeasured. The subsecond supplied-key control is verification throughput, not attack throughput.

Before a real attack can be considered, the next solver must first recover unknown full-size synthetic keys/complete plaintexts and support credible continuation from the information a real crib campaign would use. A later exact-plaintext gate must freeze model, framing, corpus/crib banks, solver, language model, budgets, source/null generation and success rule before generating four new planted cases and matched nulls. Seal all selected outputs before answers; require **at least 3/4 entire planted plaintexts exactly**, independently verified complete re-encryption and reserved predictions, and no valid readable null message. Equivalent decrypting keys count. Only a pass could authorize one actual-input run under the same frozen settings; this task expressly permits no Eye access even on success. These diagnostic results earn zero credit.

## Preservation and closeout

Historical source/receipt commitments are checked unchanged. Only exact allowlisted public corpora/models and this task's new synthetic answers are read. All task/temp/cache/binary/output writes remain repository-local under the ignored generated tree; no package is installed, globally or locally, and nothing is downloaded. No private fixture/historical answer, game/save/login/contact/external research post, unrelated-process intervention, persistent setting change or power/event-log access occurs. Requested commit/push is repository closeout. No new independent cipher SIGNAL or Tier 2 promotion follows. The retired suppression-counter task stays retired.

The [generated manifest]({LINK}GENERATED_MANIFEST.json) commits sizes/hashes, and [reproduction]({LINK}REPRODUCE.md) gives exact commands, local prerequisites and seeds. Map/tests, staged artifact budget, whitespace and historical-preservation checks are recorded in [closeout checks]({LINK}CLOSEOUT_CHECKS.json). [Summary]({LINK}SUMMARY.json).

**NEXT:** {NEXT}
'''
    path=c.ROOT/'notes/NEAR_CLASS_PROPAGATOR_20261026.md'
    with path.open('x',encoding='utf8',newline='\n') as f:f.write(text)
    print(json.dumps(summary),flush=True)

def manifest():
    c.clock('Before generated manifest / historical preservation')
    old=c.read(c.OUT/'SCOPE.json')['historical_pins'];checks=[]
    for x in old:
        actual=c.pin(c.ROOT/x['path']);assert actual==x,x['path'];checks.append(actual)
    c.put(c.OUT/'PRESERVATION.json',dict(status='PASS',historical_pins=checks,clock=c.clock('Historical preservation checkpoint')))
    # Only this newly owned generated tree is recursively inventoried.
    files=[c.pin(p) for p in sorted(c.GEN.rglob('*')) if p.is_file()]
    c.put(c.OUT/'GENERATED_MANIFEST.json',dict(files=files,total_files=len(files),total_bytes=sum(x['bytes'] for x in files),scope='Only newly owned task generated tree; no historical bulk directory traversal',clock=c.clock('Manifest checkpoint')))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['report','manifest']);args=p.parse_args();globals()[args.stage]()

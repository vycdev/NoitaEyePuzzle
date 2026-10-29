"""Write a failed-pilot report and integrate its Tier1 record. No new experiment."""
import sys
sys.dont_write_bytecode=True
import hashlib
import json
from pathlib import Path
import subprocess
from known_plaintext_ladder_run_20261029 import ROOT, OUT, GEN, pin, put, clock

NEXT='Recover cycle3 perturbations on fresh full-size known-plaintext plants with the common cycle and read bank supplied, targeting legal equivalent keys.'


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+
                     ['| '+' | '.join(map(str,r))+' |' for r in rows])


def main():
    now=clock('before closeout stage')
    pilot=json.loads((OUT/'PILOT.json').read_text());assert pilot['stop']
    protocol=json.loads((OUT/'PROTOCOL.json').read_text());plants=json.loads((OUT/'PLANTS.json').read_text())
    rows=pilot['rows'];ph=(OUT/'PROTOCOL.sha256').read_text().split()[0]
    pilot_table=table(['Family / source','Known / bodies','Unknown-key result','Seconds (build)','Exact gauge key / replay','Fixed-key model control'],[
        [r['id'], '200 / 2',r['status'],f"{r['seconds']:.3f} ({r['build_seconds']:.3f})",
         f"{int(r['success'])} / {int(r['reencrypts'])}",f"{'SAT' if r['fixed_key_control'] else 'UNKNOWN'} in {r['fixed_key_seconds']:.3f}s"] for r in rows])
    freedom=table(['Family / source','Unused names','Certified key lower bound after gauge','log2 lower bound'],[
        [r['id'],', '.join(r['ambiguity']['unused_names']),
         f"({('82!' if r['family']=='full_xgak' else r['ambiguity']['choices_per_unused_letter'])})^{len(r['ambiguity']['unused_letters'])}",
         f"{r['ambiguity']['log2_key_lower_bound']:.3f}"] for r in rows])
    clocks=[json.loads(x) for x in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    checkpoints=table(['Checkpoint','UTC','Measured seconds from start'],[[r['stage'],r['utc'],f"{r['awake_seconds']:.3f}"]
        for r in clocks if 'checkpoint' in r['stage'] or r['stage']=='stage1 protocol frozen'])
    note=f'''# Known-plaintext ladder — October 29, 2026

**No readable text was recovered. Both exact-key pilots fail: cycle3 0/2, full XGAK 0/2.** All four unknown-key searches time out at approximately 180 seconds without a complete witness. The explicit stage-1 stop rule therefore prevents the full-size, dose-curve and equality-uplift stages. No Eye message or Eye map file was opened, hashed or fitted.

The short plants also have a genuine identification problem under the task's **exact key up to the declared gauge** rule: English leaves three letter actions unused and Finnish leaves seven unused. Independently replayed alternatives prove many legal keys outside the position-label gauge fit the same complete supplied plaintext and ciphertext. This does **not** make plaintext-equivalent completion impossible, exclude either family, or change the owner's **98% plus certified equivalence** rule. No unknown solver returned even one such completion in this pilot.

## Scope, freeze and clock

Owner/orchestrator Tier1, start **2026-10-29T03:57:37Z**, hard cap **10,800 measured awake seconds including delivery**. This closeout checkpoint charges **{now['awake_seconds']:.3f} seconds**. The never-sleep Mac charges the greater of UTC elapsed and monotonic elapsed plus the initial charge. Checkpoints are explicit and resumable; see [clock journal](../results/known_plaintext_ladder_20261029/CLOCK.jsonl).

The final pre-plant [protocol](../results/known_plaintext_ladder_20261029/PROTOCOL.json) SHA-256 is **`{ph}`**. It fixes the encoders, source, gauge, solver code, selection, seeds, timeouts and stop rule. An initial guarded import was blocked before any plant was generated because a transitive module reads the named `selection_matched_families_20261028/PROTOCOL.json` configuration. Exactly that configuration path was added to the read allowlist; initial freeze files are preserved as `PREPLANT_V0_*`, with [amendment receipt](../results/known_plaintext_ladder_20261029/FREEZE_AMENDMENT.json). No model, seed or solver setting changed after generation.

Fresh source trials **13,000,005 EN / 13,000,008 FI**, paired across the two families, are disjoint from steps 66–69. Keys use the unchanged `P.makeKey(cell,A,trial+3000000)` formula and separate family mechanical indices. The unchanged step-68 `E.eyeVariant` generator supplies the exact source law: shared-opening manufactured tree, nominal 12% substitutions, R1 p=.6 motif capped at30, lags30/35 in bodies1/2, other memberships retained. The pilot takes its **first two bodies, lengths98/102**, for200 known characters per plant; source generation retains the original nine-body geometry before this crop. All four roundtrips, all 800 characters, opening24 and no-double checks pass. EN is pinned Gutenberg1400 and FI11940; helper loaders verify all nine existing public book pins. Two source draws and fresh keys are not independent corpora. [Plants and actual reads](../results/known_plaintext_ladder_20261029/PLANTS.json).

Unknown solvers read only the explicit ciphertext/complete-known-text packet and alphabet size. Separate supplied-key controls read their own generated answer; they are implementation controls, never recovery. Every unknown output is hashed in [PILOT_SEAL](../results/known_plaintext_ladder_20261029/PILOT_SEAL.json) before automated answer comparison and the ambiguity audit. Answer files are sibling generated directories without OS isolation; no formal blind owner gate is claimed. No language scorer, source-corpus lookup, detector edges or key hints enter the unknown solve.

## Exact laws, key spaces and gauges

Let D map83 physical slots to the fixed ciphertext labels0..82. Every body starts from the same D. Letter names remain fixed, c0 is omitted, and the intended full shape is9 bodies /1,027 characters. Neither model has an unknown per-message reset or fitted framing. The encoder support and canonical gauges were fixed in code before planting; the numerical support sizes below were calculated during the pilot and changed no solving settings.

**Cycle3** is exactly `cycle83_cycle3_50`. Distinct readers R have no adjacent sites on a common83-cycle S, equivalently S(R) is disjoint from R. Each letter has one fixed T[a], independently inactive with probability.5 or an oriented3-cycle with probability.5, redrawn only until the no-double rule holds. Its complete action is **U[a](p)=S(T[a](p))**. Emit **D[r[a]] before** D becomes D composed with U[a]. No number of active letters is supplied to the solver. Legal3-cycles require U[a](R) to exclude r[a]; identity is legal by the base bank construction. There are no additional cuts, steps, classes or mechanical parameters.

Common position relabeling h is the known **83! gauge**: D'[p]=D[h(p)], r'[a]=h^-1(r[a]), S'=h^-1 S h and T'[a]=h^-1 T[a] h. Fixed labels and letter names are not renamed. Canonicalization chooses **S(p)=p+1 mod83** and the initial position of card0 equal to0, removing the remaining ring rotation. Card motion is then q=p−1 followed by T[a]^-1(q); this matches the historical composition order.

For A letters and M=83−A, the raw structural key-tuple support is

`83! × (83)_A × (M−1)! × (M)_A × [1 + 2 choose(83,3) − 81A]^A`.

Here `(n)_k` is a falling factorial. For a fixed reader bank, order the M nonread sites cyclically, then inject the A named readers into distinct gaps; this gives `(M−1)! (M)_A` legal S. Of183,762 oriented3-cycles, exactly81A map some reader to S^-1(r[a]) and are illegal. After dividing by the83! gauge, the support is approximately **2^1025.638 EN /2^1089.076 FI**. Activity is a mixture prior, so these support counts are not Shannon entropies or counts of distinct cipher functions.

**Full XGAK** is exactly `nonabelian_letter_permutations`, calling `R.key('full_xgak',...)`. It has a random D, one arbitrary83-permutation P[a] for each letter, and distinct heads **q[a]=P[a](0) in1..82**. Each tail is an independent permutation of the other82 slots. Update **D←D composed with P[a], then emit D[0]**. Distinct nonzero heads ensure injective letter output and no doubles. There is no common-cycle restriction, class partition or extra mechanical parameter. It must not be substituted with the earlier supplied-class SAT law in the XGAK audit.

Its raw support is **83! × (82)_A × (82!)^A**. The known slot gauge fixes the distinguished slot0, so it is **82!**, not83!. Canonical D swaps card0 with the unknown card initially at slot0; every other card has its own index. Actions conjugate by that same slot relabeling. After gauge, support is approximately **2^11174.209 EN /2^12414.046 FI**. [Exact formulas and numerical receipt](../results/known_plaintext_ladder_20261029/KEY_SPACES.json). These gauges do not assert that all finite-data or all-word equivalences have been enumerated.

## Stage1: sound model, pilot and residual freedom

The single-thread Z3 model tracks each observed card from reset through its last observation. Cycle3 uses distinct initial positions, legal independent readers and identity/oriented3-cycle actions in the canonical ring. XGAK uses complete inverse-permutation functions with all83 values bounded and distinct, distinct nonzero heads and the fixed-zero canonical deck. Observations constrain exact card positions; there is no truncated-distance or prefix-only anchoring relaxation. The inverse-action formulation preserves every common-reset observation and permits exactly the declared law. A SAT model would be materialized as a complete key and checked independently by moving each physical card, rather than reusing the historical deck-array implementation.

Two development known-key packets, one per family, pass SAT and independent physical replay; both fixed-key contradictory resets are UNSAT. An extra **unknown-key** cycle3 reset-conflict diagnostic caps at15.189s; it does not supply a contradiction certificate, and its XGAK companion was not run after that diagnostic stopped. [Development controls](../results/known_plaintext_ladder_20261029/MODEL_CONTROLS.json), [unresolved diagnostic](../results/known_plaintext_ladder_20261029/UNKNOWN_MODEL_CONTROLS.json). This weak propagation is a solver limitation.

{pilot_table}

The full pilot supplied-key model controls are **3/4 SAT**, with one Finnish XGAK UNKNOWN at60.170s. All **4/4 original generated physical keys** independently replay all800 characters; three returned control keys also independently replay. The fourth control timeout is not UNSAT, a false generated key or a recovery result. Both unknown-key family pilots are **0/2 exact gauge keys and0/2 complete re-encrypting witnesses**. [All results, independent audit and compact replacement-action certificates](../results/known_plaintext_ladder_20261029/PILOT.json).

The tiny-to-full character ratio is1027/200=5.135. No successful tiny solve exists from which to establish the required **≤600s full-shape projection**. Merely multiplying the180s caps gives924.3s, but that is not a valid runtime lower bound or forecast: more observations can help propagation and solver cost is nonlinear. The correct outcome is **projection UNKNOWN; pilot fails**.

{freedom}

The bounds are certified, not exhaustive feasible-key totals. Hold the complete deck, readers/base cycle where applicable, and all used-letter actions fixed. For each unused cycle3 letter, identity or any oriented3-cycle supported wholly outside the read bank is legal: **55,441 EN /46,853 FI choices per unused letter**. For each unused XGAK letter, its original head plus any tail gives **82! choices**. No unused action is invoked, so all choices reproduce every supplied character. Equal complete decks with distinct labels force a possible gauge map h to be identity; a changed named action is therefore outside the declared gauge. Each case saves one explicit changed legal action and independently re-encrypts all200 characters. These answer-aware witnesses diagnose non-identification; they are **not solutions found by the unknown-key solver**, withheld predictions or plaintext-recovery credit. Other used-letter entries may also be free; no exhaustive global freedom count is claimed.

## Stages2–4: not run

| Family | Full-shape known-plaintext recovery | Residual freedom / time | Smallest successful crib |
| --- | --- | --- | --- |
| cycle3 | NOT_RUN;0 full plants evaluated | unavailable | not established |
| full XGAK | NOT_RUN;0 full plants evaluated | unavailable | not established |

| Family | Supplied prefixes | ≥98% plus certified equivalence | Pooled accuracy / feasible completions / time | Wrong natural cribs |
| --- | --- | --- | --- | --- |
| cycle3 | openings /32 /64 /96 | NOT_RUN at every level | unavailable | NOT_RUN; rejection rate unavailable |
| full XGAK | openings /32 /64 /96 | NOT_RUN at every level | unavailable | NOT_RUN; rejection rate unavailable |

**Equality uplift: NOT_RUN for both families**, including the random-wrong-equality control. No level reaches6/8 because no dose level was run. The initial protocol records only a conditional dose plan; no completed frozen suffix solver, wrong-crib sample or detector constraint system is claimed. There is **no smallest tested crib that works**, rather than evidence that every listed crib fails. [Stop receipt](../results/known_plaintext_ladder_20261029/NOT_RUN.json).

The strict pilot target was exact key recovery under a predeclared gauge. The owner's broader plaintext-equivalence rule remains active and unchanged: ≥98% correct text, every difference inside a certified ciphertext-equivalence class, exact all-message re-encryption, matched clean nulls and a fresh sealed success rule. Same-plaintext unused-key alternatives are harmless for that rule, but cannot be silently added to the narrower pilot's declared position gauge after seeing the plants. Neither a key-completion success nor the owner recovery gate was achieved. No cipher SIGNAL, Tier2 promotion or Eye-run authorization follows.

## Checkpoints, housekeeping and reproduction

{checkpoints}

At most two single-thread solver children run concurrently. Controllers wait on their own children and stop them on exceptions; V8 pool and numerical library thread limits are1. There are no subagents, installs, network fetches, global writes, game/saves/login access, contact, external research post, unrelated-process intervention, settings or power/event-log access. Temp/cache/bulk artifacts remain in task `generated/`. No private fixture or historical Eye answer is searched, read or hashed. AGENTS.md has no new Completed section. Pending idea rows are folded if present; this run finds none. Ledger and map integration, required checks, staged artifact budget and publication are recorded in closeout receipts.

Compact scripts, protocols and receipts are committed. Bulk keys, texts, logs and selected-output files remain ignored and hash-manifested. [Reproduction](../results/known_plaintext_ladder_20261029/REPRODUCE.md), [bulk manifest](../results/known_plaintext_ladder_20261029/GENERATED_MANIFEST.json), [preservation and source audit](../results/known_plaintext_ladder_20261029/SOURCE_AUDIT.json). No historical source or result was rewritten or regraded.

NEXT: {NEXT}
'''
    (ROOT/'notes/KNOWN_PLAINTEXT_LADDER_20261029.md').write_text(note)
    pending=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        pending.append(dict(path=str(p.relative_to(ROOT)),text=p.read_text()))
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();body=old[old.index('\n## '):]
    summary='''On October 29, 2026, we tested whether two artificial deck ciphers could reveal their keys when all the text was supplied.
Neither cipher recovered a complete key in either of its two short tests, with each search limited to three minutes.
The short English texts left three letters unused, and the Finnish texts left seven unused, allowing many different keys to fit perfectly.
We stopped before the longer tests, and no readable text was recovered or Eye data used.
The next task is to recover one cipher's small disturbances with its common cycle and reading positions supplied.
'''
    section=f'''
## Known-plaintext ladder — October 29, 2026

Owner/orchestrator Tier1; synthetic-only exact-key power pilot; both families fail and explicit STOP obeyed. No Eye reads/fit, readable recovery, owner-gate credit or Tier2. [Report](KNOWN_PLAINTEXT_LADDER_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier1 / KPL-laws | Exact historical cycle3 and full-XGAK laws admit a correctly gauged known-text model. | Canonical moving-card models; two development fixed-key and contradictory-reset controls;4 fresh supplied-key checks. | UNCLEAR for practical solving: development2 SAT/2 UNSAT; fresh3/4 SAT,FI XGAK60s UNKNOWN;all4 physical keys replay800/800. | Unknown-key reset diagnostic also caps15.189s; no supplied-class SAT substitution or relaxation credit. |
| 2026-10-29 / Tier1 / KPL-cycle3 | Complete text permits exact gauge-key recovery in2/2 short plants with <=600s full projection. | Two fresh EN/FI200-character,2-body plants;exact law;180s/key. | UNCLEAR / pilot FAIL:0/2 keys,0/2 complete witnesses;both UNKNOWN at180.7s;projection unavailable. |3/7 unused actions give>=2^45.717 /2^108.610 gauge-inequivalent keys;post-answer exact certificates,not recovered keys;no family exclusion. |
| 2026-10-29 / Tier1 / KPL-xgak | Full per-letter permutations can be recovered with complete short plaintext. | Same source draws,independent keys;exact post-update-slot0 law;180s/key. | UNCLEAR / pilot FAIL:0/2 keys,0/2 complete witnesses;all UNKNOWN;full/dose/uplift not run. |Unused tails alone give(82!)^3 /(82!)^7 alternatives;global freedom larger/unknown;98% owner gate unchanged. |
| 2026-10-29 / Tier1 / KPL-dose | Longer cribs and retractable equality edges support certified plaintext completion. |Conditional opening/32/64/96 ladder and3 wrong cribs per level. | UNCLEAR / NOT_RUN:0 full-size cases;no crib threshold,accuracy,rejection rate or equality uplift measured. |Both pilot failures trigger owner-directed stop;unavailable is not0/8 or0%rejection. |

NEXT: {NEXT}
'''
    # Use measured values rather than rounded placeholders in the compact ledger.
    c3=[r for r in rows if r['family']=='cycle3']
    section=section.replace('2^45.717 /2^108.610',f"2^{c3[0]['ambiguity']['log2_key_lower_bound']:.3f} /2^{c3[1]['ambiguity']['log2_key_lower_bound']:.3f}")
    ledger.write_text(summary+section+''.join('\n'+p['text']+'\n' for p in pending)+body)
    for p in pending:(ROOT/p['path']).unlink()
    put('HOUSEKEEPING.json',dict(pending_rows_folded=[p['path'] for p in pending],daily_summary_sentences=5,AGENTS_completed_sections_added=0))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text())
    node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['title']='Known-plaintext cycle3 and XGAK pilots stop without recovered keys'
    node['description']+=' Known-plaintext follow-up tests the two retained exact encoders on fresh short synthetic plants before any full-shape crib ladder.'
    node['entryCondition']+=' Known-plaintext follow-up: owner authorizes fresh synthetic pilot/full/crib ladder, with no Eye message or map access.'
    node['rule']+=' Known-plaintext follow-up: require2/2 exact planted keys up to the frozen positional gauge and<=600s projected full-shape solve per family; stop if both fail. The owner98% plus certified-equivalence gate stays unchanged.'
    node['observed']+=' Known-plaintext pilot:cycle3 0/2,full XGAK0/2 complete keys/witnesses at180s;all UNKNOWN. Fresh fixed-key model controls3/4 SAT,1 UNKNOWN;independent physical replay4/4,800characters. Unused EN3/FI7 actions yield explicit gauge-inequivalent same-plaintext keys;cycle3 bounds2^45.718/2^108.610 and XGAK(82!)^3/(82!)^7. Full-size/dose/wrong-crib/equality stages NOT_RUN.'
    node['observed']=node['observed'].replace('2^45.718/2^108.610',f"2^{c3[0]['ambiguity']['log2_key_lower_bound']:.3f}/2^{c3[1]['ambiguity']['log2_key_lower_bound']:.3f}")
    node['limits']+=' Exact original keys beyond a positional gauge are not identifiable from these short plants because unused actions never occur. This is compatible with plaintext-equivalent completion, but no such unknown-key completion was found;no runtime extrapolation,minimum crib,wrong-crib rejection rate or uplift is established. No Eye input or owner-gate credit.'
    node['next']=NEXT
    node['revisitWhen']='A materially stronger cycle3 legal-completion method passes fresh supplied-component controls, followed by a frozen full unknown-key synthetic ladder; do not rerun revealed seeds or count arbitrary unused entries as original-key recovery.'
    node['evidence'] += [dict(path='notes/KNOWN_PLAINTEXT_LADDER_20261029.md',label='Exact-law key spaces, gauges, failed pilot and unrun ladder'),
                         dict(path='results/known_plaintext_ladder_20261029/PILOT.json',label='Sealed outcomes, physical replay and gauge-inequivalent alternative-action certificates')]
    mp.write_text(json.dumps(data,ensure_ascii=True,indent=2)+'\n')
    # Only actual named public source/code/config reads are audited.
    src=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    source_audit=[]
    for b in src:
        actual=pin(ROOT/b['path']);assert actual['sha256']==b['sha256']
        source_audit.append(dict(**actual,expected_sha256=b['sha256'],unchanged_pin=True))
    preserved=json.loads((OUT/'PRESERVATION.json').read_text())
    for b in preserved['files']:assert pin(ROOT/b['path'])==b
    put('SOURCE_AUDIT.json',dict(public_books=source_audit,preservation_pass=True,
        historical_and_AGENTS_files=len(preserved['files']),actual_reads=plants['reads'],eye_message_or_map_reads=0))
    manifest=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,bytes=sum(p['bytes'] for p in manifest),
                                    note='Only this task generated directory is enumerated; no scratch/results-wide search.'))
    reproduce='''# Reproduce the synthetic pilot

Use a fresh checkout/output directory; the frozen writers deliberately refuse to overwrite existing receipts.
Python3.12.15, z3-solver5.3.2, Node24.21.0; no install was needed. Existing nine public source files must match the pins in the historical fingerprint protocol. No Eye data is required.

```sh
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/results/known_plaintext_ladder_20261029/generated/tmp"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
mkdir -p results/known_plaintext_ladder_20261029/generated/{tmp,inputs,evaluator,outputs,logs}
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py freeze
node --v8-pool-size=1 scripts/known_plaintext_ladder_20261029.cjs
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py fixed
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_run_20261029.py unknown
~/eyeloop/venv/bin/python scripts/known_plaintext_ladder_audit_20261029.py
```

The controller verifies frozen code hashes and resumes completed per-case outputs without rerunning them. For a later replay, adjust the clock start before freezing in the fresh output directory; preserve the recorded protocol/settings and report that replay separately. The initial development controls use F.key(cycle83_cycle3_50,3,rng991) and R.key(full_xgak,3,rng992), with plaintexts [0,1,2,0] and [0,1,2,1]. Fixed-key contradiction controls replace the second plaintext by the first and alter its final ciphertext by+1 mod83; each call has20s. The extra unknown-cycle contradiction uses the same constructed packet with no fixed key and15s; its observed result is UNKNOWN.

After both pilots fail, stop. The closeout writer needs existing MODEL_CONTROLS.json, UNKNOWN_MODEL_CONTROLS.json and KEY_SPACES.json to preserve the original development receipts; those are committed. Replaying closeout edits the ledger/map and should occur only in a disposable checkout. Do not treat development controls, planted-key ambiguity certificates or supplied plaintext as unknown-key recovery.
'''
    (OUT/'REPRODUCE.md').write_text(reproduce)
    put('CLOSEOUT_RESEARCH.json',dict(clock=clock('closeout research checkpoint'),pilot_stop=True,
        no_eye_data=True,readable_recovered_text=False,owner_gate_credit=0,pending_folded=len(pending),
        remaining='Research map tests, staged artifact budget, commit and push',next=NEXT))
    print(json.dumps(dict(note='notes/KNOWN_PLAINTEXT_LADDER_20261029.md',stop=True,clock=clock('closeout artifacts checkpoint'))),flush=True)


if __name__=='__main__':main()

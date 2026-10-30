"""Post-stop narrative/manifest exporter. Does not reopen historical payloads."""
import datetime as dt
import hashlib
import json
import platform
import sys
from pathlib import Path
sys.dont_write_bytecode=True
import factory as F
import pipeline as P
OWN=Path(__file__).resolve().parent
NOTE=F.ROOT/'notes/K0_CANONICAL_FACTORY_PYTHON_REDTEAM_20261030.md'
PENDING=F.ROOT/'notes/pending/step410_IDEAS_ROWS.md'

def main():
    P.clock('delivery before note/pending/manifest export')
    dev=json.loads((OWN/'DEVELOPMENT_FINAL.json').read_bytes())
    sup=json.loads((OWN/'SUPPLEMENT.json').read_bytes())
    trace=json.loads((OWN/'SERIALIZATION_DISCREPANCY.json').read_bytes())
    freeze=json.loads((OWN/'TRANSPORT_FREEZE.json').read_bytes())
    seal=json.loads((OWN/'generated/pilot/SEAL.json').read_bytes());P.save(OWN/'PILOT_PRODUCT_SEAL.json',seal)
    generated=P.inventory(OWN/'generated')
    P.save(OWN/'GENERATED_MANIFEST.json',dict(actual_file_count=len(generated),total_bytes=sum(z['bytes'] for z in generated),files=generated,scope='All actual owned ignored files; no other-clone inventory search',reproduction='REPRODUCE.md; frozen final development and sealed pilot products are deterministic, transient earlier preparation products are preserved as failure/provenance evidence.'))
    code=[]
    for p in sorted(OWN.iterdir()):
        if p.suffix in ('.py','.cjs'):code.append(dict(path=p.name,**P.digest(p)))
    P.save(OWN/'DELIVERY_PINS.json',dict(implementation=code,python=platform.python_version(),factory_mechanical_laws_unchanged_since_first_freeze=True,transport_only_amendment_disclosed=True))
    elapsed=(P.now()-P.START).total_seconds()
    P.save(OWN/'FINISH.json',dict(status='DISCREPANCY',utc=P.now().isoformat(),charged_awake_seconds=elapsed,hard_cap_seconds=14400,delivery_reserve_seconds=1200,remaining_seconds=14400-elapsed,physical_matched_groups=1,requested_groups=8,whole_pipeline_matched_groups=0,historical_scores_compared=0,remaining_stages_blocked_by='Binding first-mismatch stop; no after-comparison serialization change or remaining-ID advance',worker_processes=1,numerical_threads=1,helper_processes_left_running=0))
    text=f'''# Canonical K0 Python factory red team — step410, October30,2026

**DISCREPANCY at the frozen serialized companion-field check. No unknown readable text appeared or was sought.** The first English pilot's plaintext tokens, complete named key and ciphertext match exactly, including canonical bytes of the four predetermined physical fields. The next comparison, source profile `Q`, is semantically equal but fails the frozen Python JSON byte rule: `Q.rate[1]` is Python float `0.0`, while the saved JS JSON parses as integer `0`. The first canonical byte divergence is offset **218**. This is an observed serialization disagreement, **not a demonstrated scientific source/key/cipher disagreement**. The stop is retained without changing serialization or regrading the exposed case.

**Coverage: 1/8 physical groups matched; 0/8 complete pipeline comparisons passed.** Two pilot groups were independently generated and sealed. The Finnish pilot was not compared after the first EN stop; the six other historical IDs were not generated. Historical detector, E8/S2, joint/floor, median and summary comparison was **not reached**. Stage4 and the eight-case Stage5 rebuild are **NOT RUN because the first-mismatch rule forbids advancement**, not because of missing data, an unbuilt solver or elapsed time. The feasibility gate after a passing pilot was therefore not evaluated.

Start **2026-10-30T01:24:17Z**; delivery export at **{P.now().isoformat()}**, about **{elapsed:.1f} seconds** of conservatively charged UTC/awake time, within the14,400-second cap with1,200 seconds reserved. One serial computational worker and numerical/Node pools of one were used; no helper remains running. Detailed stage starts/checkpoints are in CLOCK.jsonl.

## Reconstructed mechanical contract

Fresh Python `factory.py` implements book normalization, unsigned32/JS imul-style Mulberry32 arithmetic, SHA256/little-endian tagged seeds, insertion-order JSON producer digests, A/copied-motif source construction, TB3 whole-plan rejection, the level3 m16/c=.015673386 parent, ordered RA12 eight-swap replacement, K0 tapes and read banks, and independent deck and face-location machines. It never invokes producer JS/Node to generate source, keys or ciphertext, and never uses saved arrays as generators. The laws themselves are shared specifications, not independently invented mechanisms.

|Layer|Frozen stream/operation|
|---|---|
|Natural background, manufactured tree and12% substitutions|Mulberry32 seed202610292314+300000000+107*trial|
|Copied motif and optional memberships|202610290103+500000000+137*trial; includes discarded body1/2 membership/position draws|
|Forced duplicate motif positions|202610290201+700000000+151*trial; body1 lag30/body2 lag35|
|TB3 fork edits|SHA256 JSON [271000000,"source","TB3",trial];3 symbols after each selected fork child; complete-plan opening-tree rejection|
|Inherited read factory|202610290543+400000000+109*trial; full cyclebase and discarded inherited action draws reconstructed|
|TC109 parent|SHA256 JSON [109000000,"key",16,3,trial]; level3, c=.015673386; full named parent metadata retained|
|RA12 eight-swap core|SHA256 JSON [271000000,"core8",trial]; ordered, potentially overlapping swaps; legal-bank rejection|
|K0|H=0; fixed injective readers; actions retained; tapes copied from core_pairs; emit before gather pull; identical reset for every body|

Historical salts109/271 and EDIT_NAMESPACE=271000000 were retained. Development IDs410000000–410000008 cover all nine pinned books. Historical order remains398100006,398100000,398100007,398100001,398100008,398100002,398100015,398100003. Only the first two were generated; there was no source intervention, other source arm, own null, source repair, structured-key search or corrected-window run.

CONTRACT.json contains exact code/book pins, normalized book lengths/digests, literal named-import enumeration, the active factory route, serialization and comparison fields. Named JS imports were enumerated from the explicit pinned specification files; lazy imports outside that list were recorded but not opened or executed. Only the nine literal public books pinned in398 INPUTS were loaded, including historical generated/sources book paths. No adjacent answers were opened. Other-clone reads were confined to the producer's named code/metadata, literal books and permitted selected NAT carrier rows; all writes are lane5-local.

## Complete-route development before historical comparisons

The final disjoint route runs source→key→physical encoder→serialized packet→SHARED measurement→regenerating validator→comparator→report, then reconstructs everything in an empty owned destination. Both final development destinations contain **{dev['empty_rebuild']['actual_files']} actual files**, with identical inventories and deterministic products. The final measured complete development/rehearsal segment took **{dev['elapsed_seconds']:.3f}s**. Repeated runs use the same development IDs and earn no extra fresh-case count.

- **1,152** RNG words, **10,368** below-boundary/overflow cases,5 imul cases and3 tagged seed/JSON-byte cases agree with a standalone JS arithmetic oracle. This oracle executes no producer factory.
- All nine books were checked with raw UTF8 decoding, CR/LF/BOM handling and language-specific normalization. Their **31** actual non-ASCII codepoints also pass standalone JS/Python uppercase comparisons. No Node book/source factory was used.
- **7,560** tiny deck/location cases agree through full states, encode/decode and reset; these selected actions have0 active guards. **7,587** full production-bank letter pairs pass. Every development group checks all36 exact plaintext/ciphertext prefix lengths, fork arity≥3 and full-bank legality.
- The nine development plants exercise3 rejected source plans,1,654 parent-key rejections and3,152 eight-swap core rejections. These are stream events, not independent statistical samples.
- Missing, duplicate, wrong-ID, wrong-order and rehashed source/key/cipher/score faults are rejected. A separately rehashed legal deck change with physical re-encryption is also rejected by regeneration from the pinned factory. Physical and reporter instruments detect both injected output and ordering errors, including on the sealed pilot.
- E8 .227/above/undefined, S2 54/55/80/81, all six floor boundaries, closure cap70, UNKNOWN/no-pass and global triangle-conflict veto are exercised. Seven artificial count fixtures traverse serialization, exact recount/comparison and the real prose renderer; they are measurement-only instruments, not source-law draws.
- A brute maximal-window detector independently agrees on two development packets. The selected canonical detector itself remains shared.

## Freezes, disclosed preparation failures and first divergence

The initial pipeline freeze was at01:37:43UTC. The pilot factory/validation/seal took **3.603s**. An initial carrier selector stopped INCOMPLETE with zero selected rows: its regex had been made unanchored during preparation, but the call still used start-only `match`. No historical source/key/cipher/score field had been JSON-decoded at that stop. The receipt and original sealed products remain preserved.

A **reader-only** amendment uses regex search, with no change to frozen source, key, machine, measurement, comparator or report code. It traversed two complete disjoint development routes and matched **{freeze['rebuild']['actual_files']} actual files** per empty destination before the first scientific comparison. TRANSPORT_FREEZE.json pins the amendment; PIPELINE_FREEZE.json and its original implementation pins remain unchanged. This is a disclosed transport amendment, not a claim that the initial end-to-end freeze was flawless.

The earlier supplemental legal-key corruption instrument also failed once because its altered ciphertext retained old detector arrows. The fixture was redetected before scoring, before the first pipeline freeze; both the failure products and PREPARATION_REPAIRS.json are retained. This changed no factory law.

The resumed pilot stopped after **4.205s**, on the first EN `Q` comparison. SERIALIZATION_DISCREPANCY.json preserves the exact field, byte windows, types, hashes and successful physical prefix. The complete physical projection is **{trace['physical_projection_bytes']} bytes**. Its source tokens, named key and ciphertext are not the mismatch. There are **{trace['numeric_representation_differences']}** equal-valued numeric type/spelling differences within Q under the frozen Python JSON format. No numeric serializer was changed after this exposure.

|Historical case/layer|Result|
|---|---|
|398100006 trial, plaintext, full key, ciphertext|4/4 canonical field matches; physical group1/8|
|398100006 book/source/key hashes, histograms, gap and source_attempts|Matched before Q|
|398100006 Q|Semantically equal; frozen canonical-byte DISCREPANCY at rate[1],0.0 versus0|
|398100006 H and score projection, E8/S2/joint/floors|Not reached|
|398100000 FI pilot historical comparison|Not run after EN stop|
|Remaining six fixed baselines|Not generated or compared|
|All-eight medians, summary and second historical empty rebuild|Not run; binding stop|

The frozen generic pilot `report.md` renders both generated rows with its overall DISCREPANCY label because it has no completed comparison rows. That is a report-level label, not evidence that the FI fields disagree. The table above and SERIALIZATION_DISCREPANCY.json give the precise first-case scope. Whole-record packet bytes are never claimed to match: only the documented predetermined physical projection was compared byte-for-byte, and only for the first EN case.

## Measurement limits and retained historical outcome

SHARED components are the pinned marathon8b canonical detector definitions, evaluated in a require-free VM with lcp only;172 counters.py; and368/382 graph.py with cap70 and tri-state reduction. Task-local adapters never import study.py or run a helper with a producer destination. Reusing these components would limit even a successful score replay to finite consistency, not independently validated measurement definitions. Here historical scoring comparison was not reached at all.

The sealed Python pilot's **uncompared** EN/FI measurements are E8 .2857142857142857/.36792452830188677, S2 126/106 and joint False/False. These are our own generated-packet scores, not historical score matches. The published eight-NAT E8 median **.37840670859538783** remains398's original **FAILED_CONTROL** outcome. It was not independently recomputed here, and nothing in this audit rescues398 or authorizes a new source main.

No Eye array or Eye hash, unknown-key fit, recovery/gate attempt, model weights, private fixture, forbidden running377/384/394/402/406/407/408 output, game/save/login, corpus download, external contact/post, system/power setting, power/event log or other-process intervention was accessed. No installs were needed. AGENTS.md, shared ledgers/maps/scripts and historical receipts remain unchanged; the98%-plus-proven-equivalence gate is unchanged and untested. Repository commit/push is the authorized delivery.

Compact receipts and exact commands are under results/k0_canonical_factory_python_redteam_20261030/. Generated bulk stays ignored; GENERATED_MANIFEST.json counts the actual file list and hashes every owned bulk file. Development/factory replay is deterministic; initial failure products are preserved, not silently replaced.

NEXT: Develop and freeze JS-compatible canonical numeric serialization on disjoint fixtures before a newly directed eight-baseline replay.
'''
    NOTE.write_text(text)
    PENDING.parent.mkdir(parents=True,exist_ok=True)
    PENDING.write_text('''Step410 independently reconstructed the canonical A+BE3, level3 parent, RA12 eight-swap and K0 factories in Python and passed complete development/rebuild routes. The first EN pilot matched all four physical fields, then the frozen Q byte comparison stopped on0.0 versus0; no historical E8/S2/joint comparison or remaining-ID advance occurred, and398 remains FAILED_CONTROL.

|ID|Tier|Idea / finite test|Result|Status|Evidence|
|---|---|---|---|---|---|
|S410-FACTORY|1|Fresh Python canonical source/key/physical reconstruction; nine disjoint book-spanning development IDs and two sealed historical pilots|Nine development routes/rebuilds pass; first EN physical fields4/4 match,1/8 requested physical groups;0/8 complete pipeline comparisons; FI and six remaining IDs uncredited|UNCLEAR; no SIGNAL or gate credit|notes/K0_CANONICAL_FACTORY_PYTHON_REDTEAM_20261030.md; results/k0_canonical_factory_python_redteam_20261030/CONTRACT.json|
|S410-JSON|1|Frozen canonical JSON companion comparison and injected-corruption reporter|Q.rate[1] float0.0 versus integer0, byte218, despite semantic equality; serialization DISCREPANCY retained; historical H/score/E8/S2/joint/median comparison not reached; no after-exposure regrading|UNCLEAR; implementation serialization issue, no scientific family disagreement established|results/k0_canonical_factory_python_redteam_20261030/SERIALIZATION_DISCREPANCY.json; RESULT.json|

NEXT: Develop and freeze JS-compatible canonical numeric serialization on disjoint fixtures before a newly directed eight-baseline replay.
''')
    (OWN/'REPRODUCE.md').write_text('''# Reproduce the retained step410 stop

Python3.12.15 from `/Users/vycdev/eyeloop/venv/bin/python`; Node is available on PATH. No installation is required. One computational worker and numerical/Node pools of one are enforced. Public books are read only at the nine exact producer paths in CONTRACT.json; no corpus downloads or saved source/key arrays are used as generators.

From the repository root, choose a NEW nonexistent output name:

```sh
PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/reproduce_stopped.py stopped_replay_1
```

This reconstructs the nine fixed development IDs twice in empty owned directories, requires the frozen16-file development inventories/products to match, and regenerates only the two existing pilot IDs. It requires all13 pre-seal pilot product pins to match. It then compares only the first EN historical packet and requires the same Q serialization stop BEFORE any historical detector/score comparison. It never generates the six unrun historical IDs or any null/other source arm. Expect DISCREPANCY with expected_stop=true, physical_matched=1 and out_of_requested=8. That is successful reproduction of the stopped audit, not successful completion of the requested eight-group audit.

The original execution sequence, with repository-local temporary/cache paths and threads1, was:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/contract.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/development.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/supplement.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/development.py development_final
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/run.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/run.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/transport_rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/resume.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/discrepancy_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/k0_canonical_factory_python_redteam_20261030/deliver.py
```

These archived controllers refuse to overwrite owned destinations. Do not run their full-eight replay branches: the pilot did not pass, and the owner first-mismatch stop forbids advancing or repairing the exposed case. The safe command above reproduces only the authorized stopped scope. Earlier failed preparation directories are hashed provenance, not extra successful controls. The original helper versions were under construction; the final frozen development and pilot product pins are the deterministic replay targets.

Factory/machine/scorer/comparator/renderer pins in PIPELINE_FREEZE.json remain unchanged. TRANSPORT_FREEZE.json separately records the disclosed reader-only amendment after a zero-row transport abort and BEFORE source/key/cipher/score field comparison. No serializer change was made after the Q mismatch. `study.py` is never imported. Shared detector/scorer dependencies are explicitly named and pinned in CONTRACT.json. GENERATED_MANIFEST.json hashes actual owned ignored files; final note and pending rows are generated from compact receipts by deliver.py without reopening historical payloads.
''')
    P.clock('delivery note/pending/manifest checkpoint')
    print(json.dumps(dict(status='DISCREPANCY',generated_files=len(generated),generated_bytes=sum(z['bytes'] for z in generated),note=str(NOTE),elapsed_seconds=elapsed)))
if __name__=='__main__':main()

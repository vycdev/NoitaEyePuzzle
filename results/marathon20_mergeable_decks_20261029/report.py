from common import *
def main():
    clock('6 before report and lane4 handoff')
    cat=read('CATALOG.json');gate=read('KILL_GATE_CORRECTED.json');cov=read('COVARIANCE_CORRECTED.json');prob=read('TOY_PROBABILITIES.json');screen=read('SCREEN.json')['cells'];audit=read('INDEPENDENT_AUDIT.json')
    cg=screen['CG8'];lf=screen['LF4'];mechanical=read('MECHANICAL_AUDIT.json')
    final=dict(verdict='PARTIAL',scope='Descriptive screen only; no advanced arm, no confirmatory primary test or main.',reason='CG8 makes5/16 packet13-runs versus0/16 LF4 and retains all floors, but only3/10 card items. Frozen selection requires>=8/10.',built=12,scoped_new=cat['scoped_new'],killed_covariance=10,killed_zero_probability=1,killed_screen_card=1,advanced=0,pilot='NOT RUN: frozen selection gate has zero eligible arms.',main='NOT RUN: frozen selection gate has zero eligible arms.',main_counts={a:None for a in ['CG8','LF4','K0','CG8_NULL','LF4_NULL','K0_NULL']},screen_run13={a:v['run13'] for a,v in screen.items()},screen_mask={a:v['mask'] for a,v in screen.items()},readable_eye_text=False,recovery_gate_credit=0)
    save('FINAL_VERDICT.json',final)
    table=[]
    for x in cat['ideas']:
        c=next(z for z in cov if z['id']==x['id']);p=next(z for z in prob if z['id']==x['id']);q=gate['details'][x['id']]
        table.append(f"|{x['id']} / {'new' if x['scoped_new'] else 'extension'}|{x['law']}|{q['reason']} ({q['conflicts']:,} visited conflicts)|{p['cells'][-1]['mask']['probability']:.12g}|")
    rows=[]
    for a,v in screen.items():
        rows.append(f"|{a}|{'/'.join(str(n) for n in v['six_floors'].values())}|{v['coverage_count']}/10|{v['E8']['median']:.6g}|{v['S2']['median']:g}|{v['b']['median']:.6g}|{v['C6']['median']:.6g}|{v['run13']}/16|{v['mask']}/16|{v['Lmax']}|")
    cgtoy=next(x for x in prob if x['id']=='CG8');toys=[]
    for z in cgtoy['cells']:
        m=Fraction(int(z['mask']['numerator']),int(z['mask']['denominator']));r=Fraction(int(z['run13']['numerator']),int(z['run13']['denominator']))
        toys.append(f"|{z['N']}/{z['A']}|{m} ({float(m):.12g})|{r} ({float(r):.12g})|")
    itemrows=[]
    for k,z in cg['coverage_items'].items():itemrows.append(f"|{k}|{z['eye']:.9g}|[{z['central95'][0]:.9g}, {z['central95'][1]:.9g}]|{'yes' if z['inside'] else 'no'}|")
    text=f'''# Marathon20: mergeable persistent decks — October29,2026

**PARTIAL at the synthetic screen; no readable Eye text appeared or was sought.** CG8 makes13-runs in **5/16 packets**, versus **0/16** matched LF4 and K0, while keeping all six floors. Its card coverage falls to **3/10**, below the frozen8/10 advancement rule; LF4 covers10/10. No arm makes the full24=,4≠,4=,4≠,13= mask. **No arm advances, so the16-group power pilot and64-group main are not run. Their counts are unavailable, not zero.** No confirmatory primary p-value, CANDIDATE, Eye fit, SIGNAL, Tier2 or recovery credit follows.

Twelve mechanisms were built, seven scoped new; ten fail exact covariance, one fails the exact forced-mask/run test, and the remaining one fails the screen card. The operative screen stop is preserved in VERDICT.json as NONE for advancement; FINAL_VERDICT.json records PARTIAL for the requested descriptive runs-versus-card classification. These are different scopes of the same stopped experiment.

## Frozen scope and source

Owner/orchestrator step317, lane4; namespace317000000–317999999. Conservative start **2026-10-29T21:15:08Z**,14,400-second measured-awake cap. START/CLOCK anchor monotonic and UTC and charge the larger elapsed duration on the owner-described nonsleeping Mac. The first explicit stage1 checkpoint is at371.785 charged seconds and includes initial discovery. Stage2 starts at478.714 and its corrected checkpoint is675.692 seconds; the screen closes at749.174; independent audit finishes at906.427. Closeout remains within the same cap; DELIVERY.json records the final checkpoint.

One serial computational worker and numerical pools1 throughout; Node uses --single-threaded --v8-pool-size=1. The own-process nice+10 request was denied by the sandbox, so priority was inherited. No setting change or helper persists. Public nine-book inputs match their historical SHA256 pins. Source295/271 A+BE3, book normalization, opening tree, nine body lengths and base key trials are unchanged. Source EDIT_NAMESPACE remains271000000. The16 screen IDs are drawn prospectively from317100000 with8EN/8FI; LF4, K0 and CG8 share each exact plaintext and base key. A task-local source copy changes only a hardcoded lane1 helper path to this repository; TC109 and the304 block-null algorithm are copied unchanged. Original helpers remain read-only.

The catalogue and original idea seal precede all toy outcomes. TOY_PROTOCOL_SEAL fixes the concrete finite-group analogues and exact probability definitions before toy computation. The production STUDY_SEAL precedes all full-size draws. The selection rule is **zero doubles, every floor≥2/16, ≥8/10 separate central95 card containments, then most packet13-runs, catalogue order for ties, at most2 arms**. The main would require64 fresh groups,32EN/32FI; exact one-sided paired discordance test against LF4, Holm over selected arms at.01; six floors≥7/64,10/10 card coverage,≥5% packet13 rate and null specificity for CANDIDATE. No threshold was fitted to these results.

## Ideas and mechanical laws

Four reasoning personas, all absent from the inherited Marathons1–19 inventory: **{'; '.join(cat['personas'])}**. These are perspectives used by one executor, with no subagents. Novelty means concrete transition laws relative to the reviewed IDEAS/map and linked198/283/295/304 work, not worldwide novelty. CATALOG/OVERLAP retain nearest closed rows and preregistered13-run predictions. SC3, RK0 and the named LF4/support extensions receive no new-principle credit.

All twelve emit through an A-site injective bank, optionally the Latin LF4 map of the current candidate letter, with the previous face exchanged with a nonreader before emission. The decoder reconstructs this bank from known state and then applies the decoded letter's update. Canonicalisation happens after emission, so it need not be invertible as a state map for the plaintext channel to remain decodable. Every additional rank, window, class and island is derived from existing key material; the second routing deck starts at identity. **Added key bits=0** for every arm; additional mutable state is not counted as key entropy.

|Arm / novelty|Exact persistent update|Corrected kill gate|N9/A4 exact full-mask probability|
|---|---|---|---:|
{chr(10).join(table)}

Between declared canonicalisation/re-key events the permutation deck persists. CG8 and IS8 have fixed right actions: they cannot merge an unequal deck pair on a common tick, but unequal actions can cancel a difference. IS8 restricts that difference to a12-site island. CG8 collapses three of four letter classes to common S while retaining actual TC8 actions for the fourth. Neither is a fresh plain TC1, rank-output MTF/MTB, healing107 or sparse283 chart rerun.

## Exact kill gate and its limits

The local commuting test exhausts every relative label permutation and every next input at N6/A2,N7/A3,N9/A4: **17,616,960 cells**. The live-injection test then compares the actual emitted common template after every ordered pair of reachable length2 prefixes. Its fixed32-letter common template is `(t*t+floor(t/3)+t) mod A`; direct readers have burn-in0 and LF4 has the preregistered3. All720 relative label permutations are explicitly enumerated at N6. For the four fixed-action arms, global face-renaming symmetry makes each N7/N9 prefix pair represent exactly N! identical equality-kernel outcomes. The corrected total is **373,360,320 symmetry-weighted templates**, not that many separately executed simulations. The only advancing arm, CG8, has0 conflicts in all its93,317,040 weighted templates. Its direct no-double guard is independently certified universally inactive for the declared tiny keys, so common right-action covariance holds for arbitrary common continuations there.

Ten mechanisms have nonzero visited-arrow conflicts. DD4 is instructive: its global face-relabelling commuting test passes with matching routing decks, but different reachable routing decks split the common-word maps. IS8 likewise passes the one-tick test with compatible previous faces, yet fails reachable-prefix continuations at A3/A4. A local transport check alone would incorrectly admit it.

An initial harness applied a three-output burn-in to direct readers and used only local N7/N9 checks. Before any full-size draw this was corrected to burn-in0 for direct readers and the exact symmetry-reduced prefix census for fixed actions. Initial COVARIANCE/KILL_GATE receipts remain preserved and uncredited; COVARIANCE_CORRECTED/KILL_GATE_CORRECTED govern advancement. This correction kills IS8 before screening. No planted cohort, threshold or score was reselected. The later audit also fixes a JSON histogram integer/string-key comparison in the verifier; the preserved failure log and unchanged stream hashes distinguish serialization from scientific disagreement.

The probability law is304's killed pair-state transfer product. For the full49 mask, equal-output blocks use uniform common input letters and the two forced four-input mismatch blocks use uniform ordered distinct letters. The separate run endpoint uses four forced unequal inputs with no output filtering, followed by13 common inputs whose emissions must all agree. The full13 is retained in the tiny model. Integer numerators and denominators are recorded for every cell. **36 full-mask and36 run probabilities** agree with a separately coded inverse-location DP. Independent recursive brute force checks the scaled2=,1≠,1=,1≠,3= eight-tick mask on all256 binary paths per arm,3,072 complete paths total.

CG8 is the sole survivor:

|N/A|Exact full49 mask probability|Exact four-mismatch-then13-run probability|
|---|---:|---:|
{chr(10).join(toys)}

The A2/A3 CG toys have no fourth-class letter and therefore deliberately degenerate to common-action encoders; their probability1 is not a realistic TC8 estimate. The N9/A4 fixture contains the active fourth class. Its finite group and paired read/nonreader shuffle are low-order analogues fixed before computation, not the83-site natural-source/random-key prior. Positive toy probability proves conditional possibility only. CG8L has exactly0 mask/run probability in all three cells and is killed; no family-wide impossibility follows. Tiny SC3 and RK0 coincide on the chosen S3 action subgroup, despite differing at full size; they are not independent evidence.

A separate reachable N9/A4 witness has unequal input pairs(0,3),(0,3), then common(1,1): deck support goes **2→0→0** and complete state equality arrives on the common tick. Thus CG8 genuinely permits cancellation, beyond merely showing a legal artificial starting state. Full probability receipts retain every arm, including positive mask probabilities of covariance-killed mechanisms.

## Six floors, card and long runs

All screen packet/score streams were closed and SHA256-sealed before aggregation. Runs search all36 aligned body pairs through the entire suffix after their first divergence, rather than stopping at lag64. This is a packet event, not36 independent trials. The full-mask endpoint is the literal E1/W1 first49 equality pattern. Published targets are comparison constants only; no Eye arrays, hashes, keys or fits are accessed.

Floor order: passages/extras/max offsets/closures/noncommuting/triangle agreements. Each count must reach2/16.

|Arm|Six floor hits|Card|Median E8|Median S2|Median b|Median C6|Packets with13-run|Mask packets|Max run|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

Every arm has0 doubles. CG8's floors15/16/16/15/15/6 pass, but all six canonical scalar targets fail its central95 ranges and F_late also fails. The three admitted targets are F_early, log-rate slope and early/flat ratio. The full item table is:

|Item|Published reference|CG8 empirical central95|Contains?|
|---|---:|---|---|
{chr(10).join(itemrows)}

These ranges are finite conditional predictive empirical ranges, not confidence intervals or proof of multivariate agreement. S2 is not one of the ten coverage items; its346 median versus LF4's46 is a separate amplitude warning. CG8 lowers E8 versus K0 in16/16 pairs; LF4 in15/16. These post-stop descriptive signs do not replace the unrun primary13-run test.

Five CG8 packets contain eight qualifying aligned spans, lengths13–20. Supplied-key replay shows **all eight spans have exactly equal persistent decks throughout**, as well as equal supplied plaintext throughout. These runs exploit unequal letters that use the same update and leave the decks equal; they do not demonstrate healing from a previously nonzero deck discrepancy in this cohort. The tiny cancellation witness is separate. No mask appears in any of96 original/null packets.

Matched nulls preserve every original detected isomorph block under a feasible common label permutation, exact body histograms, opening/fork symbols and no doubles; residual positions shuffle independently with2048 feasible transposition proposals. No uniform-mixing claim is made. CG8 nulls have0/16 thirteen-runs and only5/10 coverage. Their lower run rate is descriptive, not a confirmatory specificity result. Floors and ten-item containment alone do not imply readable plaintext.

## Binding stop, pilot and main

CG8's3/10 is below the frozen8/10 selection gate. **Selected arms=0.** The rule forbids the next stage; this is the precise blocker, not missing code, a missing input or a timeout. The fresh16-group power pilot and sealed64-group main remain **not run** for CG8, LF4, K0 and all matched nulls. No main13-run/mask count can be reported and no main primary p-value exists.

As a separately labelled post-stop analytic design diagnostic, a single-arm exact paired test at.01 needs at least7 arm-only events even when LF4 has0 events. Independent10% Bernoulli packet plants at n64 achieve that with probability **0.460961156472**, below the preregistered80% power threshold. This is an exact best-case count-instrument calculation, not a pilot or cipher plant; it changes no selection or verdict. A hypothetical continuation therefore would also need a newly authorized larger design rather than a silent main-size change.

## Verification, theory and preservation

All **48 original packets /49,296 characters** independently decode and physically re-encrypt; all48 nulls preserve the required invariants. All **96 packets /98,592 characters** pass separate return/run counts. Exact regeneration produces identical packet bytes, nulls, scores and decisions. A post-screen mechanical audit additionally checks all12 full-size mechanisms on both supplied EN/FI source packets: **24,648 independent inverse-location re-encrypted characters** and24,648 complete all-letter injective/no-double bank checks. All pass. This audit supplies implementation verification, not screen credit for killed arms. Runtime input closure lists45 explicit files, all in this repository; no source download or install was needed.

The obstruction has a simple scope. On a deck-only state space with full face-relabelling covariance, any update F must satisfy F(σD)=σF(D). Setting σ=D D0^-1 gives F(D)=D U for fixed U, hence injectivity. Non-injective rank-based canonicalisation against a fixed key reference breaks that unrestricted symmetry. Additional registers or routing decks can admit conditional symmetries; their actual reachable pair states must still pass the live-injection criterion. This is not a theorem excluding all mergeable ciphers. It explains why these proposed erasures often make returns but lose stable local maps.

Only this task's result directory, this report and notes/pending/step317_IDEAS_ROWS.md are written. Shared IDEAS/README/AGENTS/map files and other pending handoffs are untouched; no research-map build is run. No private fixture read/hash/search, broad scratch search, historical Eye answer, game/save/login, external post/contact, other-process intervention, global installation, persistent setting or power/event-log access occurs. The98% plus proven-equivalence recovery gate remains unchanged and untested.

Compact receipts: [protocol](../results/marathon20_mergeable_decks_20261029/PROTOCOL.json), [catalogue](../results/marathon20_mergeable_decks_20261029/CATALOG.json), [corrected kill gate](../results/marathon20_mergeable_decks_20261029/KILL_GATE_CORRECTED.json), [exact probabilities](../results/marathon20_mergeable_decks_20261029/TOY_PROBABILITIES.json), [screen](../results/marathon20_mergeable_decks_20261029/SCREEN.json), [final verdict](../results/marathon20_mergeable_decks_20261029/FINAL_VERDICT.json), [independent audit](../results/marathon20_mergeable_decks_20261029/INDEPENDENT_AUDIT.json), [reproduction](../results/marathon20_mergeable_decks_20261029/REPRODUCE.md) and [bulk manifest](../results/marathon20_mergeable_decks_20261029/GENERATED_MANIFEST.json). Artifact-budget and delivery checks are in CHECKS/DELIVERY.

NEXT: Screen a frozen class-gated TC8 action family for restored card flatness while retaining CG8's13-runs, on fresh matched synthetic sources.
'''
    (ROOT/'notes/MARATHON20_MERGEABLE_DECKS_20261029.md').write_text(text)
    ledger=['# Step317 — Marathon20 mergeable persistent decks','',
      'CG8 produced13-runs in5 of16 synthetic packets and kept all six structure floors, but only3 of10 card items were covered. Twelve mechanisms were built, seven scoped new; ten failed covariance and one failed the exact mask/run gate, leaving no arm eligible for a pilot or main and no readable Eye text.','',
      '|Date / tier / ID|Hypothesis and fixed test|Outcome and scope|','|---|---|---|']
    for x in cat['ideas']:
        z=gate['details'][x['id']]
        result='PARTIAL screen:5/16 run13,0/16 mask,3/10 coverage;floors15/16/16/15/15/6;not advanced.' if x['id']=='CG8' else f"NOTHING in fixed tiny analogue: {z['reason']};{z['conflicts']:,} visited conflicts. No family exclusion."
        ledger.append(f"|2026-10-29 /Tier1 /317-{x['id']}|{x['law']} N6/A2,N7/A3,N9/A4 exact gates;zero added key bits.|{result} [Report](../MARATHON20_MERGEABLE_DECKS_20261029.md).|")
    ledger+=['|2026-10-29 /Tier1 /317-audit|Sealed16 balanced matched groups, original+block-null;independent physical replay.|PASS48 originals/49,296 characters;96 total packets/98,592 characters;all12 full-size mechanical controls24,648 characters;byte-identical regeneration. Synthetic only, no gate credit.|',
      '|2026-10-29 /Tier1 /317-stop|Frozen eligibility:all floors≥2,zero doubles,≥8/10 card;no eligible arm.|Pilot/main NOT RUN by binding selection rule;no main counts or significance. Post-stop exact best-case10% plant power at n64 is.460961,not a pilot result.|','',
      'NEXT: Screen a frozen class-gated TC8 action family for restored card flatness while retaining CG8\'s13-runs, on fresh matched synthetic sources.']
    (ROOT/'notes/pending/step317_IDEAS_ROWS.md').write_text('\n'.join(ledger)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Reproduction

Run from the repository root, with Python /Users/vycdev/eyeloop/venv/bin/python and PYTHONDONTWRITEBYTECODE=1. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, VECLIB_MAXIMUM_THREADS, NUMEXPR_NUM_THREADS and UV_THREADPOOL_SIZE to1; task common.py does this for its children. TMPDIR and XDG_CACHE_HOME resolve under the owned generated directory. Use one serial process only.

`python results/marathon20_mergeable_decks_20261029/audit.py` verifies the retained study seals, all mechanical controls, same-ID replay bytes and all counters without fresh source draws. It reuses an existing replay stream only after comparing it byte-for-byte to the original. Original generated inputs must be present; GENERATED_MANIFEST pins them.

For exact deterministic toys, run `node --single-threaded --v8-pool-size=1 results/marathon20_mergeable_decks_20261029/toy.cjs covariance results/marathon20_mergeable_decks_20261029/generated/covariance_replay.json` and the same command with mode `probabilities` and a separate output path. Compare parsed results with COVARIANCE_CORRECTED.json and TOY_PROBABILITIES.json, respectively. The old COVARIANCE.json is deliberately the uncredited initial harness result.

A clean full study replay should use a separate copy of this task directory beneath results, a new START anchor, empty generated storage and freshly regenerated owned seals, preserving the same frozen trial IDs and source/key laws. Do not overwrite retained originals, change thresholds or draw pilot/main after the screen stop. Source copies resolve read-only shared helpers relative to this repository; all nine public book pins must match BOOK_PINS. No private fixtures, Eye arrays or historical answers are needed.

The original study controller implements all downstream stages, but a faithful replay stops with no eligible arm. The scientific result is PARTIAL at screen scope; VERDICT.json operational NONE means no advancement, and FINAL_VERDICT.json makes the scope explicit.
''')
    # Hash bulk artifacts, never stage them.
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()],ignored=True))
    clock('6 report and lane4 handoff checkpoint')
if __name__=='__main__':main()

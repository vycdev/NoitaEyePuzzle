# W1→E2 global coset completion — step 483

**POWER_FAIL. No readable unknown text appeared or was sought.** Both Eye solves are **NOT RUN** and the Stage4 arrow seal remains unopened. The exact solver controls pass, but the general-permutation positive pilot recovers only **16/32** SAT completions, with **16 UNKNOWN**, below the mandatory31/32. A timeout on a verified plant is a search failure, never a refutation. Main calibration is blocked by this binding power gate, not missing data, missing implementation, or the three-hour limit.

The pilot's K0 componentwise survival is **1/32**, compared with32/32 in each positive arm. Thus componentwise survival alone already separates these particular planted prior draws. It does **not** authorize a calibrated Eye-surprise verdict after the failed gate. The historical step210 Eye survival remains unresolved; no new h,g completion, ciphertext decoding, family exclusion, SIGNAL, or owner recovery-gate credit is claimed.

## Input geometry and seal

Start **2026-10-30T04:24:49+00:00**, cap10,800 measured awake seconds. UTC elapsed is charged conservatively on the owner-described never-sleeping Mac. [CLOCK](../results/w1_e2_coset_global_completion_20261030/CLOCK.jsonl) records stage starts, case starts and checkpoints. Stage0 completed within its20-minute allowance. The original step210 bounded reader decoded canonical records1–4 exactly once, after verifying its three historical pins. An AST wrapper changed only its final return from maps to records. No other MAPS record was decoded. Arrows were written to an ignored sealed file, whose hash is in [ARROW_SEAL](../results/w1_e2_coset_global_completion_20261030/ARROW_SEAL.json); no arrow values were printed or used in solver work.

MAPS SHA-256: `e8ba8dbac7293e7adb1cb81c9c04c9e79966b3791e0d281429eddf9c83f132cc`. The original reader/code and support generator are pinned in [GEOMETRY](../results/w1_e2_coset_global_completion_20261030/GEOMETRY.json). Coordinates are zero-based c1, the original c index minus one, with exclusive ends; historical detector cuts are24 for both bodies.

|Record|W1|E2|Offset|Length|Domain/range size|
|---|---|---|---:|---:|---:|
|1|[61,86)|[36,61)|-25|25|20|
|2|[28,56)|[33,61)|+5|28|21|
|3|[59,86)|[69,96)|+10|27|22|
|4|[31,56)|[71,96)|+40|25|20|

W1 overlaps: records1/3 and2/4 each share25 positions. E2 overlaps:1/2 and3/4 each share25 positions. All other within-side passage pairs are disjoint. Equal-plaintext planting therefore requires a25-character core copied into W1[31:56],W1[61:86],E2[36:61],E2[71:96], with common three- and two-character prefixes. This geometric dependence is retained rather than treating the four maps as unrelated injections.

Input limitation: an initial80-line preview of the allowed frozen DETECTOR_REPLAY receipt exposed six arrows of the unrelated A passage (E4/W4). It exposed none of the four W1/E2 maps. This is disclosed in ARROW_SEAL; the target was historically exposed, so no claim of previously unexposed Eye data is made. No raw Eye file or private fixture was read or hashed.

## Exact models and independent controls

Let k=(-5,1,2,8), with right-to-left composition. G83 introduces site coordinates p(x) and coordinates q(z)=p(h^(-1)(z)), each injective within its own role. Every original arrow is exactly q(z)-p(x)=k_i modulo83. The primary implementation first solves these equalities in a bipartite site/output graph. Within each connected component all coordinates differ by fixed residues. CP-SAT packs component shifts with separate global all-different constraints for all sites and all output preimages. This enforces cross-component h injectivity and distinct g-cycle positions simultaneously.

Soundness: fill unused site coordinates, define g as successor on the83 coordinates, and set h at the site occupying q(z) to z. Separate injectivity guarantees that h completes to a permutation. Every original arrow then holds. Completeness: any legal h and83-cycle g induces exactly these p,q values and component shifts. Fixing one shift to zero only chooses the cycle origin. A second independent encoding uses per-arrow modular equations directly, without the component graph. Both routes independently solve every control; witnesses are replayed by explicit permutation powers.

GEN uses all-different arrays g,g²,g⁴,g⁸,g⁵,g⁻⁵,h. Element constraints enforce g²(x)=g(g(x)),g⁴(x)=g²(g²(x)),g⁸(x)=g⁴(g⁴(x)),g⁵(x)=g⁴(g(x)), and g⁻⁵(g⁵(x))=x. Original arrows constrain h(g^k_i(x))=z. These equalities are sound and complete for every permutation, including all cycle types. The production decider first applies step210's necessary obstruction, then accepts any independently verified G83 witness as a GEN witness, otherwise uses this unrestricted encoding. UNKNOWN is preserved.

[CONTROLS](../results/w1_e2_coset_global_completion_20261030/CONTROLS.json): **2,108 cases, zero mismatches**. All36 h,g pairs atN3 and576 atN4 use predetermined alternating full/N−1 domains, with truth catalogues built by exhaustive h,g enumeration. All1,296 complete four-map tuples atN3 are checked against full enumeration. Another200 seeded randomN5/N6 cases use brute-force g enumeration and exact injective completion of h; this elimination of h is equivalent to checking all h. Each case exercises both G83 routes and direct GEN. Every SAT witness is checked on its original arrows. All eight requested final verdict branches pass the same finalizer used here; no target result is invented.

A post-pilot synthetic supplement exhibits strict global improvement: atN3, maps(empty,{0:0,1:1},{0:1,2:2},empty) have both relation components admitting3, but both independent global cycle encodings prove UNSAT while unrestricted GEN returns verified SAT. The same finalizer gives the synthetic G83-only refutation branch. This supplement does not regrade or rescue the failed pilot. [Independent audit](../results/w1_e2_coset_global_completion_20261030/INDEPENDENT_AUDIT.json) also regenerates32 K0 packets exactly and independently replays all7,008 characters with the inverse face-location machine, rebuilding raw actions from the eight-swap tapes, plus64 exact positive packet regenerations.

## Geometry-matched generators and pilot

K0 reuses the canonical fixed-reader codec from465/474, the exact RA12 eight-swap key factory, and the same TC base prior(m16,level3,c=.015673386). English/Finnish public-book windows are sampled, the equality geometry is planted, and independent source/key draws are rejected until the four map sizes are20/21/22/20. There are16EN+16FI accepted sets, **1,418 attempts**, and **7,008** independently decoded/re-encrypted accepted characters. This is a geometry-and-size-conditioned modified-natural-source prior, not an unconditional English/Finnish or Eye source claim. All four maps are extracted from ciphertext by positional relabelling; every planted span, injection and no-double property is checked.

POS83 and POSGEN use random h and respectively a random83-cycle or arbitrary random permutation g. Their deck charts are I,g⁶ on W1 and h∘g,h∘g⁸ on E2. Placing the same core and prefixes in these charts gives exactly the four declared coset restrictions and passage overlaps. Every planted full h,g witness is verified before solving, and extracted sizes and no-double conditions match. These are segment-chart coset positives, not a claim of one common letter-action cipher across segment boundaries.

SUPPORT reuses the pinned passage-map step's fixed-support pairing kernel verbatim on the fresh matched K0 prototypes. Every domain, range, and cross-support set intersection is preserved exactly for that prototype. Target support labels are never opened. Independent pairing shuffles can break positional overlap relations; this arm is therefore a support-matched map null, not a guaranteed realizable four-passage ciphertext null. This limitation of the requested inherited control cannot be concealed as complete geometric matching; K0 and both positives supply the actual geometric passage calibration.

The post-pilot necessary core-closure audit passes32/32 in each physical K0/positive arm and **0/32** in SUPPORT. The audit is descriptive and does not change the frozen solver scores. Calibration conditions on these four passages and map sizes; it does not reproduce the entire nine-body opening tree or condition on every accidental target support intersection.

Pilot namespace483000000; seeds and source inventory are in [FREEZE](../results/w1_e2_coset_global_completion_20261030/FREEZE.json). That file is a post-pilot inventory, **not** a prospective main freeze. The planned main freeze was never released. Each arm has32 cases. Search caps are120 seconds, one CP-SAT worker; small model-building/verification overhead is included in the measured times. Arbitrary-permutation positives are required to pass GEN; only POS83 is required to pass G83 as well. Treating POSGEN G83 failures as solver failures would be mathematically wrong.

|Arm|Componentwise survival [exact95% CI]; UNKNOWN|Global G83 [exact95% CI]; UNKNOWN|Global GEN [exact95% CI]; UNKNOWN|
|---|---|---|---|
|K0|1/32 [0.0008,0.1622]; U=0|1/32 [0.0008,0.1622]; U=0|1/32 [0.0008,0.1622]; U=0|
|SUPPORT|0/32 [0.0000,0.1089]; U=0|0/32 [0.0000,0.1089]; U=0|0/32 [0.0000,0.1089]; U=0|
|POS83|32/32 [0.8911,1.0000]; U=0|32/32 [0.8911,1.0000]; U=0|32/32 [0.8911,1.0000]; U=0|
|POSGEN|32/32 [0.8911,1.0000]; U=0|16/32 [0.3189,0.6811]; U=0|16/32 [0.3189,0.6811]; U=16|

Componentwise survival means step210 has no general obstruction, not a SAT certificate. Binomial intervals use exact two-sided Clopper–Pearson bounds on verified SAT/survival counts; UNKNOWN is separately reported and never relabelled UNSAT. K0 joint(componentwise AND G83) is **1/32**, with one-sided95% upper bound **0.139849**. Individual G83/GEN solves finished in **93.75%** of calls; **87.5%** of map sets finished both global solves. The applicable-positive rule fails; all criteria must pass, so the verdict is POWER_FAIL.

Total pilot solve/check time: componentwise **1.329s**, G83 **0.058s**, GEN **1921.104s**. Maximum per-case measured G83/GEN times are **0.002600s / 120.178781s**. See [TIMING](../results/w1_e2_coset_global_completion_20261030/TIMING.json) and [PILOT](../results/w1_e2_coset_global_completion_20261030/PILOT.json). Main counts are0 for every arm; no fresh main draws or target one-sided p-value are available. The add-one target formula is not applied to a pilot after a failed power gate.

## Preservation and reproduction

[MAIN](../results/w1_e2_coset_global_completion_20261030/MAIN.json) and [TARGET](../results/w1_e2_coset_global_completion_20261030/TARGET.json) give the exact binding stop. [REPRODUCE](../results/w1_e2_coset_global_completion_20261030/REPRODUCE.md) supplies synthetic-only commands and dependency/source pins. Bulk map packets and rows remain ignored with compact hashes. No body was decoded with a completion; the only decoded characters were synthetic K0 verification text. No readable unknown text, fitted Eye key, recovery-gate credit, gate change, game/saves/login, download/installation, external contact/post, other-process intervention, system/power setting change or event-log access occurred.

The sandbox denied the requested nice+10 priority; the single worker continued with numerical and CP-SAT pools fixed to1. No privilege escalation or alternate process intervention was attempted. All writes are repository-local. AGENTS.md and all historical inputs/receipts are preserved. Lane1 ledger maintenance skips the explicitly prohibited running-step469/471 pending files; other safe pending rows are folded verbatim, with hashes, when present. This named input prohibition is the reason for that housekeeping exception.



Delivery rebase administration: **22** incoming permitted handoffs were folded verbatim into IDEAS with SHA-256 receipts. Explicitly prohibited pending files469/471/473/475/482 remain unopened and untouched. This is administrative only and changes no step483 result. [Receipt](../results/w1_e2_coset_global_completion_20261030/DELIVERY_REBASE.json).

NEXT: Develop an exact GEN solver that packs cycle components, and validate it before a fresh power pilot.

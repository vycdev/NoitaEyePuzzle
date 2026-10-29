"""Render task report/pending handoff from final compact receipts."""
import json
import math
import re
from fractions import Fraction
from common import ROOT,REPO,clock,save

def read(name):return json.loads((ROOT/name).read_text())
def interval(pair,d=3):
    factor=10**d
    return f'{math.floor(pair[0]*factor)/factor:.{d}f}–{math.ceil(pair[1]*factor)/factor:.{d}f}'
def percent(x):return f'{100*x:.2f}%'

def polish(text):
    # Human prose only: preserve exact Markdown targets and inline identifiers.
    pieces=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\))',text)
    prefixes='the|The|all|All|at|in|with|by|to|of|from|for|an|No|not|than|within|over|before|after|length|size|scale|clock|fork|prefix|step|Tier|matches|checks|probability|exactly|factor|independent|Bayes|reach|contains|is|represent|represents|needs|exceeds|forecasting|lane|namespace|cap|fresh|historical'
    for i,s in enumerate(pieces):
        if s.startswith('`') or s.startswith('['):continue
        s=re.sub(r'\b('+prefixes+r')(?=(?:\d|N\d))',r'\1 ',s)
        s=re.sub(r'\bN(?=\d)','N=',s)
        s=re.sub(r'(?<=\d)(?=(?:bits|bit\b|million|seconds|positions|characters|draws|way\b))',' ',s)
        s=re.sub(r'(?<=[A-Za-z])\.(?=\d)',' .',s)
        s=re.sub(r"('s)(?=\d)",r'\1 ',s)
        s=re.sub(r'(?<=[A-Za-z]),(?=\d)',', ',s)
        s=s.replace('A2^S','A 2^S').replace('A27/F41/m16','A=27/F=41/m=16').replace('lengthL','length L').replace('×54','× 54')
        pieces[i]=s
    return ''.join(pieces)

def main():
    clock('documentation_before')
    scaling=read('SCALING.json');post=read('POSTERIOR_SUMMARY.json');summary=read('SUMMARY.json')
    klbounds=read('POSTERIOR_KL_BOUNDS.json');post['cells']=klbounds['cells']
    large=read('SYNTHETIC_N83_BOUNDS.json')
    tc={n:read(f'TC_PREFIX_N{n}.json') for n in (5,7)}
    binary=read('BINARY_EXACT.json');witness=read('POSTERIOR_WITNESSES.json')
    mask=read('MASK_PREFIX_EXACT.json');walk=read('WALK_MARGINALS.json')
    masktable=[]
    for n in (5,7,9,11):
        c=mask['cells'][str(n)];w=walk['cells'][str(n)]
        masktable.append(f"| {n}{'*' if n==5 else ''} | {float(Fraction(c['G_same'])):.9f} | {float(Fraction(c['G_different'])):.9f} | {c['metrics']['I']:.9f} | {w['binary_root_return_information']['I']:.9f} |")
    first_tested=[]
    for n in (5,7):
        candidates=[c for c in post['cells'] if c['N']==n and c['witnessed_attainment']]
        if candidates:
            c=min(candidates,key=lambda c:c['scale'])
            length=next(r['L'] for r in scaling['refined_cells'] if r['N']==n and r['scale']==c['scale'])
            first_tested.append(f"N{n}{'*' if n==5 else ''}: {length} characters ({c['witnessed_attainment']}/{c['m']} concentrated packets)")
        else:first_tested.append(f'N{n}: none at tested lengths')
    det=[]
    for r in scaling['refined_cells']:
        det.append(f"| {r['N']}{'*' if r['N']==5 else ''} | {r['scale']} | {r['L']} | {interval(r['I_full_bits'])} | {interval(r['I_mask_bits'])} |")
    exact=[]
    for n in (5,7):
        for model,data,chars in [('181 binary',binary[f'binary_N{n}_Q']['metrics'],8),
                                 ('TC prefix',tc[n]['observations']['Q']['metrics'],27)]:
            maskmetric=(binary[f'binary_N{n}_M']['metrics'] if model=='181 binary' else tc[n]['observations']['M']['metrics'])
            exact.append(f"| {n}{'*' if n==5 and model=='TC prefix' else ''} | {model} | {chars} | {data['I']:.9f} | {maskmetric['I']:.9f} | {percent(data['Bayes'])} | {data['max_posterior']:.9f} |")
    sampled=[]
    for c in post['cells']:
        L=next(r['L'] for r in scaling['refined_cells'] if r['N']==c['N'] and r['scale']==c['scale'])
        sampled.append(f"| {c['N']}{'*' if c['N']==5 else ''} | {L} | {c['m']} | {c['H_conditional']['mean']:.6f} | {interval(c['MI_full_bits'])} | {c['Bayes_class']['mean']:.4f} [{interval(c['Bayes_class']['interval'])}] | {interval(c['Bayes_98ball'])} | {c['witnessed_attainment']}/{c['m']} | {c['witnessed_nonattainment']}/{c['m']} |")
    ktable=[]
    for n,v in scaling['key_penalties'].items():
        ktable.append(f"| {n}{'*' if n=='5' else ''} | {v['count']:,} | {v['bits']:.6f} | 1/{v['count']} to1 |")
    rates='; '.join(f"N{n}: {row['exact_fixed_N_asymptotic_bits_per_character']:.6f}" for n,row in scaling['source_rates'].items())
    fits=[]
    for n,v in summary['heuristic_residual_entropy_fits'].items():
        fit=v['fit_Hconditional_c_plus_d_over_L']
        fits.append(f"N={n}: c={fit['intercept']:.6f}, d={fit['slope']:.6f}, R²={fit['R_squared']:.4f}")
    ext=scaling['extrapolation_1027'];cp=summary['checkpoint']
    text=f'''# Full-partition information and scaling — step197

**Full partitions carry substantial information in the reduced source, but the N=11 98% recovery question remains unresolved.** At the original N=11 length137, certified full-partition information is **46.465–125.693 bits**; the return-mask interval is **{interval([mask['cells']['11']['metrics']['I']-1e-8,125.69236680064122])} bits**. These intervals do not prove a positive full-minus-mask gap at that length. The exact short-prefix gap is measured separately below. No readable text appeared: all texts are anonymous synthetic symbols. No Eye ciphertext was read, hashed or fitted.

Owner/orchestrator Tier1, lane5, namespace197000000. Conservative UTC start **2026-10-29T16:43:18Z**, hard cap12600 monotonic awake seconds,1200-second delivery reserve, one active worker/thread. Scientific closeout checkpoint **{cp['utc']}**, **{cp['awake_seconds']:.3f} seconds**; documentation/Git delivery remain charged to the same cap. The Mac is owner-described as non-sleeping; no power/event logs were inspected. [Clock](../results/full_partition_scaling_20261029/CLOCK.jsonl), [protocol](../results/full_partition_scaling_20261029/PROTOCOL.json), [initial seal](../results/full_partition_scaling_20261029/FREEZE.json).

## Model and observation contract

The source is the unchanged step142 generator used by157: a uniform anonymous base, distinct fork letters, independent12% post-opening substitutions, four copies of a shared motif, five BE overwrites, and rejection to the specified nine-body opening tree. The **actual nonuniform TC sampler** supplies the key prior, including per-letter no-double rejection. This differs from157's uniform-over-legal-factorized fitting prior. S/factorization/source multiplicities are summed; physical witnesses are never treated as equally weighted plaintext classes.

N=7,9,11 use `params(N)` unchanged. **Literal N=5 is undefined:** it requests A=3 readers in F of size2. The frozen scaling extension uses `f=max(a,N//2)`, so N=5 has F size3/G size2. Every N=5 TC result is marked*. The historical181 binary N=5 regression remains its original separate model. This distinction prevents an invented four-N comparison under a nonexistent generator.

At each N, multiply all nine base body lengths by1,2,4, keeping alphabet, forks, motif lengths/offsets, block length and mechanics fixed. This preserves the complete opening tree; short-prefix pilots are projections of that source, not substitute full generators. All bodies reset to one common deck. Lift an independent uniform reset-label permutation before its coordinate absorption. The181 sufficiency theorem then gives the same posterior from named ciphertext C and its global equality partition Q. The nonuniform mechanical/source prior does not invalidate that theorem's conditional-uniform-deck premise.

Q includes every within/cross-body and cross-clock equality and inequality in body-major order. M includes public opening metadata and every same-clock return strictly after first mismatch. Pair bits are not independent samples. P is the plaintext class under **one global anonymous letter permutation**. Observed-C equivalent but differently aligned texts remain different distance alternatives: quotienting the whole observed compatibility fiber would make the target observation-dependent and trivialize character recovery. Every candidate's legal key and exact re-encryption supply its observed-C equivalence certificate.

For total lengthL, the accuracy ball has radius floor(.02L) in globally aligned Hamming distance. We report both its Bayes success and whether its posterior mass can reach.98 for a particular observation. Neither equals the owner's fresh3/4 recovery gate, which also needs nulls and the frozen actual-input model. This study supplies **no gate credit or actual-input authorization**.

## Regression and exact feasibility pilots

181's `make(5)` and `analyze` reproduce every integer plaintext posterior, observation statistic and information increment. The reproduced extra Q-over-M information is **1.171704409 bits for plaintext** and **0.417216294 bits for actions**. The cyclic coordinate gauge has exactly N! members per orbit; its N=5 aggregate matches all historical posterior numerators. [Regression](../results/full_partition_scaling_20261029/REGRESSION.json).

| N | Model | Characters | I(P;Q) bits | I(P;M) bits | Bayes class success Q | Largest Q posterior |
|---:|---|---:|---:|---:|---:|---:|
{chr(10).join(exact)}

The actual TC N=7 prefix census accounts for **7,225,344 legal S/action tuples ×54 source classes =390,168,576 cases**. Action-word queries and independent explicit-deck updates produce byte-identical integer coefficient files. N=5* similarly checks304,560 cases. Fraction aggregation retains the exact nonuniform TC S/action weights, with total probability exactly1. All60 N=7 full-prefix partitions support all54 plaintext classes; Bayesian information arises from different weights even with no class eliminated. [N7 exact posterior tables/CI](../results/full_partition_scaling_20261029/TC_PREFIX_N7.json), [N5*](../results/full_partition_scaling_20261029/TC_PREFIX_N5.json).

The bound pilot uses finite-support empirical entropy intervals: entropy's downward bias is at most log2(1+(S−1)/m), and changing one draw changes empirical entropy by at most h2(1/m). McDiarmid supplies concentration. A2^S union/Hoeffding bound controls joint-law total variation; Bayes decision value is1-Lipschitz in that distance. The pilots represent2^28 iid draws by multinomial counts from their exact laws; exact float-probability TV rounding is charged to failure probability. **All eight Q/M pilots pass** endpoint tolerances.05bit for MI and.005 for Bayes success, including the actual TC N=7 prefix. These are validation draws, not268million newly encrypted packets. Exact arithmetic refers to the declared mathematical probabilities C=.015673386 and epsilon=.12; Monte Carlo coverage uses the usual ideal-iid interpretation of seeded draws. No rejection cap was hit. [Method](../results/full_partition_scaling_20261029/confidence.py), [binding decision](../results/full_partition_scaling_20261029/PILOT_DECISION.json).

At the measured N7 primary rate, even prefix3 N9 needs **897,112,538,691,840 cases**, forecasting23,649 hours. N11 needs3,300,511,542,321,892,147,200 cases, forecasting8.70×10^10 hours. These are forecasts for this exact pipeline, not universal complexity lower bounds. Full-source positive plaintext-class support already exceeds2^90.93/2^84.59/2^87.76/2^137.42 at N5*/7/9/11 for one fixed key. Support is not substituted for Shannon entropy. [Forecast](../results/full_partition_scaling_20261029/ENUMERATION_FORECAST.json).

## An exact scalable return-mask marginal

The first return cancels both the common prefix action and common shuffle:

`U_a0(U_b(r_d))=U_a0(U_c(r_e)) iff T_b(r_d)=T_c(r_e)`.

Given q_b=S⁻¹(r_b), q_c=S⁻¹(r_c), the two T actions are independent draws conditioned on q not belonging to T(R). Their one-point marginals suffice. The exact preimage-pair law is determined by K~Binomial(min(f,g),C), the number of S crossing pairs. Reader exchangeability leaves only G_same and G_different, the overlaps for equal/different next source tokens. At prefix3 the return category identifies which of three distinct right tokens matches the left token, or none. Its likelihood depends only on that source match category.

| N | G_same | G_different | Exact I(P_prefix;M_prefix), bits | Information in one return bit, bits |
|---:|---:|---:|---:|---:|
{chr(10).join(masktable)}

This independently reproduces **all216 rational joint cells at N5*/N7**, rather than only an MI tolerance, then computes N9/N11 exactly without a full-key census. These are valid lower bounds for the full-length M information at every scale. [Exact marginal](../results/full_partition_scaling_20261029/MASK_PREFIX_EXACT.json), [code/proof](../results/full_partition_scaling_20261029/mask_exact.py).

A second exact implementation tracks one and two marked reader images under the weighted transposition walk. The identity `P(Td=v,q notin T(R))=P(Td=v)−sum_(e in R) P(Td=v,Te=q)` supplies the conditioned marginals. Class-summed transitions need O(mN²) integer operations; all one-/two-particle masses and marginals normalize exactly. At every small N its whole kernel matches direct factor-word enumeration, and both G values match the first implementation exactly. This is an analytic finite-state calculation, not importance sampling or a fitted key. [Marked-reader method](../results/full_partition_scaling_20261029/walk_marginals.py), [checks](../results/full_partition_scaling_20261029/WALK_MARGINALS.json).

## Certified full-length information bounds

Let T be motif length/placements and the BE child choices surviving tree rejection. For these small-N parameters, the tree is accepted exactly when the first BE selects the left triple, the second either singleton, and the third its singleton; probability1/6. The other two child choices stay uniform3-way. Motifs start after opening clock5 and cannot repair a destroyed fork.

Given T, every motif token remains visible in at least three copies and all five BE tokens are visible. Untouched background columns are independent. Therefore H(text|T) is the sum of their exact column entropies plus(E[M]+5)log2(A). Global letter orbits are free (every text uses at least A−1 letters), so subtract log2(A!). This gives **H(P|T) ≤ H(P) ≤ H(P|T)+H(T)**. Composition counts use exact rational masses. Independent enumeration of all column vectors with80-digit logs matches20 column cells to **{read('SOURCE_ENTROPY_VALIDATION.json')['column_max_error']:.3g} bits**; all12 independent explicit motif-geometry averages agree within1e-8. [Source proof/code](../results/full_partition_scaling_20261029/source_bounds.py), [independent check](../results/full_partition_scaling_20261029/SOURCE_ENTROPY_VALIDATION.json).

For fixed canonical named q, every legal key decodes at most one plaintext class. After sorting readers by a global letter rename, count all legal `(S,U_0,…,U_(A−1))` descriptions. This overcounts physical encoders when S/factors collide, hence remains an upper bound K_N on the plaintext fiber. Thus H(P|Q)≤log2(K_N), I(P;Q)≥H(P)−log2(K_N), and class/accuracy-ball Bayes success is at least1/K_N. The post-pilot no-double support tightening is algebraic; it changes no model, samples or primary receipts.

| N | K_N upper support | log2 K_N | Full-Q Bayes class/ball bound, all three lengths |
|---:|---:|---:|---|
{chr(10).join(ktable)}

Here the exact no-double tuple count uses D_in and D_out, the numbers of exact-m transposition products moving a read-bank member out or keeping an outside member out. It sums A!(N−A)! binom(A,k)binom(N−A,k)D_in^(A−k)D_out^k overk, then multiplies by binom(N,A). Factorization duplicates are overcounted only for the support bound; posterior masses below sum them exactly.

The deterministic intervals below are outward-rounded. Mask lower bounds use the exact TC prefix MI by data processing at all four N values. These intervals do **not** establish a strict full-minus-mask information gap for the full-length source.

| N | Length scale | Total characters | I(P;Q), bits | I(P;M), bits |
|---:|---:|---:|---:|---:|
{chr(10).join(det)}

The2048 independent draws per cell re-encrypt **{summary['main_reencrypted_characters']:,} characters** in24,576 packets; independent backward replay checks{summary['main_backward_replay_characters']:,} positions. Every sampled P and Q is unique in every cell. Consequently naive empirical MI is exactly11bits and empirical class success1: a sparse-catalogue artifact. The finite-alphabet confidence intervals correctly become uninformative. The displayed deterministic bounds rely on the source/key proof, not that empirical point estimate. [Frozen main](../results/full_partition_scaling_20261029/MAIN.json), [tightened intervals](../results/full_partition_scaling_20261029/SCALING.json).

## Complete full-source N5*/N7 posteriors

The remaining-budget extension enumerates every sorted reader set containing first named output0, every S and every legal one-transposition action. The opening filter only discards necessarily zero-likelihood keys. All full physical decodes are grouped by plaintext class and exact TC weight type; a new rational source calculation sums every motif placement and allowed BE choice. Every positive likelihood matches157's independent vector scorer after its omitted normalizer6; maximum log discrepancy **{summary['source_vector_max_log_error']:.3g}**. Every coefficient witness re-encrypts, and selected outputs also re-encrypt the original planted named ciphertext after completing its label bijection. This supplies legal residual-equivalence certificates.

The excluded performance pilots froze128 packets per N5* cell and64 per N7 cell before fresh generation: **576 complete fresh posteriors**, four pilots excluded. The source-factor signature memoization was added only for performance: column partitions preserve every background/BE marginal; the equality pattern of bodies1/2 tails preserves all motif constraints. Exact Fraction replay over293 classes in four preserved cases produces identical posteriors. The original source, amendment and seals are preserved; sample counts, tags, selected outputs, prior, scoring and original4800-second extra deadline stay fixed. The extension finishes in **{post['extra_seconds']:.3f} charged seconds**, including pause/replay. The global clock is authoritative; a reused case's timing field can describe reload work when its original per-case timing had not reached a checkpoint. Zero-source classes have exhaustive latent-geometry certificates; every positive signature still receives independent vector replay. [Extension protocol](../results/full_partition_scaling_20261029/POSTERIOR_PROTOCOL.json), [memo proof/replay](../results/full_partition_scaling_20261029/MEMO_EQUIVALENCE.json), [amendment](../results/full_partition_scaling_20261029/POSTERIOR_MEMO_AMENDMENT.json).

For each q, maximize posterior mass over legal positive-source centers at radiusr for a lower bound on the optimal98%-accuracy ball. Any radiusr ball containing a supported point lies inside that point's2r ball, giving an upper bound that also permits zero-prior centers. Every per-q bound is exact rational arithmetic. Frozen Hoeffding/extrema intervals are preserved; an additional, explicitly charged Chernoff tightening uses `P(meanX>=x)<=exp(-m D_Ber(x||mu))` for bounded X, which follows by convex domination of its moment-generating function by a Bernoulli variable. Both methods' tail budgets are charged before taking intersections. The displayed six-cell MI/class/ball intervals have **{100*klbounds['simultaneous_coverage_lower']:.3f}% simultaneous coverage** under the iid synthetic law. This is a mathematical confidence refinement with no new cases, model, score, output or budget change. Packet-level attainment/nonattainment counts are exact descriptive certificates, not confidence intervals on their population rates. Original outputs are sealed before per-case planted grading, with process/dataflow withholding rather than permission-isolated blindness. [Chernoff proof/code](../results/full_partition_scaling_20261029/chernoff_bounds.py), [intervals and complete error allocation](../results/full_partition_scaling_20261029/POSTERIOR_KL_BOUNDS.json).

| N | Characters | Packets | Mean H(P given Q), bits | I(P;Q) confidence interval | Mean Bayes class [CI] | Bayes98%-ball interval | q with ball mass≥.98 | q with every ball mass<.98 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(sampled)}

N9/11 retain the support-only Bayes bounds above; their complete posterior enumeration is beyond the measured hard-cap forecast. For N5*/N7, data processing also gives `I(P;M) <= I(P;Q)` and Bayes class success from M at most Bayes class success from Q. Thus M's information upper endpoint can use the displayed Q confidence upper endpoint, and its class-success interval is from2^−(Llog2(A)−log2(A!)) to the displayed Q class-success upper endpoint. N9/11's M class-success upper endpoint remains1. The smallest numeric lower endpoint can underflow in JSON, so SCALING also records its log2 value. No full-mask posterior success point estimate is claimed.

The compact concentration witness is tag**{witness['attainment']['tag']}**, N{witness['attainment']['N']}{'*' if witness['attainment']['N']==5 else ''}, length{witness['attainment']['L']}, with{witness['attainment']['complete_positive_classes']} supported classes. The compact long ambiguity witness is tag**{witness['nonattainment']['tag']}**, N{witness['nonattainment']['N']}{'*' if witness['nonattainment']['N']==5 else ''}, length{witness['nonattainment']['L']}: its displayed legal texts differ at **{witness['nonattainment']['aligned_distance']} positions** after optimal global alignment, yet encrypt to the identical named q. The full posterior, rather than only the pair, certifies its ball upper bound. [Witnesses](../results/full_partition_scaling_20261029/POSTERIOR_WITNESSES.json).

## 98% attainability and length threshold

At prefix length2 (18 characters), Q and M are constant under universal no-double. The three source classes have masses1/A,1/A,(A−2)/A, so maximum posterior is1/3 at N5*/7/9 and1/2 at N11. At prefix3 (27 characters), radius is stillzero: exact N5*/N7 maximum posteriors are.055319024/.055303085. **No98%-mass accuracy ball is attainable in those exact short pilots.** At N11 prefix3, uniform192 source classes versus at most60 Q partitions also gives Bayes class success≤60/192=.3125; this prior-average bound alone does not exclude a rare concentrated q.

The smallest tested full lengths with a concentration witness are **{'; '.join(first_tested)}**. The tables also show exact nonconcentration counts at every tested scale. **Length alone does not guarantee concentration.** The global minimum between short projections and full generators has not been located; projecting a longer-source prior is not the same as shortening motif geometry. N9/11's98% posterior-ball attainability is **UNKNOWN at all three full lengths**, because certified bounds include both outcomes. Exact minimal-length/global N11 Bayes results are the unresolved part of the task, limited by the forecast enumerative cost under this run's hard cap, not a claimed information-theoretic impossibility.

## Scaling law and the1027-character extrapolation

For fixed N and proportional body-length growth, only finitely many motif/BE cells are overwritten; geometry entropy grows O(logL). The independent background column calculation gives

`H(P)=h_N L+O(logL)`, `0≤H(P|Q)≤B_N=log2 K_N`, hence `I(P;Q)/L→h_N`.

The exact fixed-N rates in bits per character are **{rates}**. This is a fixed-alphabet/source-prior statement. It does not imply posterior concentration: a constant number of residual bits can select far-apart plaintexts even while the retained information fraction tends to1.

The clearly heuristic budget model is `I_full≈max(0,H_source(N,L)−κ_N)`, with0≤κ_N≤B_N and potentially persistentκ_N. Fitting the four support penalties gives **B_N≈2.181326 Nlog2(N)−11.789629**, R²=.99135. This is a fit to support ceilings, not observed MI. A three-length exploratory `H(P|Q)≈c_N+d_N/L` fit to the fresh exact-posterior conditional means gives **{'; '.join(fits)}**. These three-point residual fits are not identified asymptotes. N9/11 residual entropies are not estimated, and A/m jump between these N values; neither fit supports an N83 prediction. [All fit coefficients and residuals](../results/full_partition_scaling_20261029/SCALING.json), [posterior fits](../results/full_partition_scaling_20261029/SUMMARY.json).

The recipe ceiling also gives `B_N <= log2(N!)+log2 binom(N,A)+A*m*log2 binom(N,2)`, so its permitted growth is O(NlogN+AmlogN), up to O(N²logN) when A and m grow proportionally to N. Combined with the fixed-N source-rate law, this supplies a conservative N-and-length information budget, not a necessary recovery-length threshold. Actual conditional entropy can be far below the support ceiling, as the N5*/N7 posteriors demonstrate.

Extending the frozen **N11** anonymous prior to1027 total characters in proportional reduced-body lengths gives full-partition information **{interval(ext['reduced_model_I_full_bits'])} bits**. This is a calculation for a hypothetical extended N11 source, not the83-site Eye corpus. N83 changes alphabet, swap count, block length and fork geometry. The calculation neither measures Eye information nor establishes98% recovery, readability, null cleanliness or a passing owner gate.

An exact support formula independently extends the key ceiling itself: if D_N is the exact-m transposition-product support and D_fixed=D_(N−1), then D_off=(D_N−D_fixed)/(N−1), D_in=(N−A)D_off and D_out=D_N−A D_off. It matches all four explicit small-N counts. At the **synthetic N83** parameters, the key support ceiling is **{large['key_support_bits']:.3f} bits**, while the conditional generator-latent entropy gives source entropy at most **{large['source_latent_entropy_upper_bits']:.3f} bits**. The inherited1027-length synthetic model therefore has only the full-Q interval **0–{math.ceil(large['source_latent_entropy_upper_bits']*1000)/1000:.3f} bits** from this argument. The small-N support-penalty fit would predict{large['small_N_penalty_fit_extrapolated_bits']:.3f} bits, underestimating that ceiling by a factor{large['exact_support_ceiling_divided_by_fit']:.3f}. This does not prove a large actual conditional entropy or recovery impossibility; it shows why the tiny-N fit cannot justify an83-site recovery claim. The latent bound does not subtract27!, since not every supported full text uses all27 symbols. [Synthetic large-N bounds](../results/full_partition_scaling_20261029/SYNTHETIC_N83_BOUNDS.json), [counting proof](../results/full_partition_scaling_20261029/large_N_bounds.py).

The marked-reader calculation also permits a theoretical **synthetic N83** local check, without any ciphertext: A27/F41/m16. Its one root-return bit contains **{walk['cells']['83']['binary_root_return_information']['I']:.9f} bits** about equality of two independent uniform next tokens. At that size the first three-symbol BE must choose the left root child, because choosing the right would erase the next fork; conditioning leaves these tokens uniform. This is a lower bound for that synthetic source's M information, not full-partition information or an Eye result. A prewritten local heuristic `I_bit≈beta*(G_same−G_different)*log2(A)/A`, fitted only to N5*/7/9/11, has beta={walk['local_heuristic_fit']['beta']:.6f}, predicts{walk['local_heuristic_fit']['extrapolated_N83']:.9f} at83 and errs by{100*walk['local_heuristic_fit']['relative_error']:.2f}%. It illustrates why a local return-bit scaling law cannot be substituted for the full plaintext information/recovery law. Local-bit information is never multiplied by the number of dependent returns.

## Preservation and delivery

No Eye ciphertext/content, private fixture, historical Eye answer, scratch/raw/truth file, game/save/login, external research source/post/contact, install, other clone, persistent setting, power or event log was accessed. Allowed generator framing constants and the user-provided1027 total are inherited model metadata. No shared README/IDEAS/AGENTS/map or other pending file is edited. Only the own posterior worker was interrupted and resumed; all helpers finish. An attempted own-worker process lookup returned no process list; interruption used its known exec session. Early default Python bytecode paths are disclosed and relocated into ignored task-generated storage; subsequent commands disable bytecode. Original native builds inherited the shell's temporary-directory setting, so transient compiler-intermediate placement was not audited; reproduction now pins TMPDIR under generated. All retained task data and executables are repository-local. [Preservation](../results/full_partition_scaling_20261029/PRESERVATION.json), [cache receipts](../results/full_partition_scaling_20261029/CACHE_HOUSEKEEPING.json), [reproduction](../results/full_partition_scaling_20261029/REPRODUCE.md).

Compact protocols/code/rational summaries/certificates are committed. Bulk exact coefficients, anonymous packet/posterior data and executables remain ignored with size/SHA-256 entries in GENERATED_MANIFEST.json. Exact regeneration commands and the original/adapted cohort rules are in REPRODUCE.md. Staged artifact-budget validation and Git delivery receipts accompany the run. [Lane1 handoff](pending/step197_IDEAS_ROWS.md).

NEXT: Compute the exact N11 prefix partition channel from joint reader trajectories, validating it against N7.
'''
    text=polish(text).replace('with1 supported classes','with one supported class').replace('with 1 supported classes','with one supported class')
    (REPO/'notes/FULL_PARTITION_SCALING_20261029.md').write_text(text)
    original={r['N']:r for r in scaling['refined_cells'] if r['scale']==1}
    info='; '.join(f"N{n}{'*' if n==5 else ''} {interval(original[n]['I_full_bits'])} bits" for n in (5,7,9,11))
    pending=f'''# Step197 Tier1 handoff — lane5

| Step | Question / frozen scope | Result | Status | Evidence |
|---|---|---|---|---|
|197.1|Full equality partitions versus return masks under actual reduced TC source/key prior; N5* boundary extension, N7/9/11, length scales1/2/4|Original-scale deterministic full information: {info}; exact N7 prefix Q/M1.034194930/.276120107 bits|UNCLEAR for N11 recovery; no cipher SIGNAL|[Report](../FULL_PARTITION_SCALING_20261029.md), [scaling](../../results/full_partition_scaling_20261029/SCALING.json)|
|197.2|Complete N5*/N7 full-source posteriors;576 fresh packets, all legal key/source masses summed; equivalence-certified98% balls|Both concentration and far-equivalent ambiguity certified; posterior tables give prior-average CI and packet-level verdicts; no matched nulls or owner-gate credit|UNCLEAR for transfer to N9/11 or Eyes|[Posterior summary](../../results/full_partition_scaling_20261029/POSTERIOR_SUMMARY.json), [witnesses](../../results/full_partition_scaling_20261029/POSTERIOR_WITNESSES.json)|
|197.3|Exact first-return marginal under TC prior via one-/two-marked-reader kernels; no ciphertext input|All small-N kernels and N5*/N7 mask joint cells match exact enumeration; synthetic N83 local information {walk['cells']['83']['binary_root_return_information']['I']:.9f}bits; tiny-N key-support fit underestimates83 ceiling by factor{large['exact_support_ceiling_divided_by_fit']:.3f}|Information result only; no cipher SIGNAL or Eye claim|[Exact mask channel](../../results/full_partition_scaling_20261029/MASK_PREFIX_EXACT.json), [marked-reader checks](../../results/full_partition_scaling_20261029/WALK_MARGINALS.json)|

Full partitions retain substantial source information, and exact small-model posteriors show that some ciphertexts concentrate while others leave distant plaintext alternatives.
N11's98% attainability and global minimum length remain unresolved; no readable text or Eye result appeared, and the fixed-N entropy-rate law does not establish recovery.

NEXT: Compute the exact N11 prefix partition channel from joint reader trajectories, validating it against N7.
'''
    path=REPO/'notes/pending/step197_IDEAS_ROWS.md';path.parent.mkdir(exist_ok=True);path.write_text(polish(pending))
    save('DOCUMENTATION_CHECKPOINT.json',clock('documentation_checkpoint'))
    print('Wrote task report and step197 pending handoff')

if __name__=='__main__':main()

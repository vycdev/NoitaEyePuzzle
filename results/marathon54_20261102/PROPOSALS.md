# Marathon 54: prospective observable catalogue

Written before simulation. Start 2026-11-02T11:52:26Z; deadline 15:52:26Z.
One executor uses four reasoning personas, not four agents or independent reviewers:
an ecologist, a network traffic analyst, a queueing engineer, and a knot theorist.
None is a Marathon 50–53 persona. Sixteen observables; **10 narrowly NEW recipes**,
six extensions. Novelty means the exact recipe was absent from the reviewed
IDEAS, research map and 887 battery, not a new mathematical concept. The nearest
prior is stated individually. Search receipts: NOVELTY_REVIEW.json.

Let x_b be each body after its fixed OPEN prefix [24,24,24,5,9,5,20,20,20].
An arc (s,t) joins consecutive occurrences of one face within x_b; retain only
arcs with t-s>=13. All empty means/ratios/correlations below are zero. Counts
include all nine bodies. No observable consists solely of gaps 2–12.

|ID/persona|Definition|Nearest prior; status|Mechanistic forecast|
|---|---|---|---|
|O01/ecologist|Mean number of distinct faces strictly inside retained arcs.|887 long-lag equality bins and FREQ_ENTROPY discard intervening distinctness; NEW.|K guard redirects and B2 reused reflections may change the diversity accumulated before a face returns; KW/SMALL.|
|O02/ecologist|Population CV squared of retained arc lengths, variance divided by squared mean.|Old first-return/hazard work and 887 long-gap bins; EXTENSION.|B2's short rule table can produce a mixture of unusually persistent and rapidly revisited faces; SMALL.|
|O03/knot theorist|Crossing arc pairs s<u<t<v, divided by all unordered retained arc pairs in the same body.|887 counts gaps but not arc intersection; no arc-crossing recipe found; NEW.|K's spare-site reuse can change interleaving of return histories; KW, smaller effect expected.|
|O04/knot theorist|Strictly nested retained arc pairs s<u<v<t, with the O03 denominator.|887 gaps and old repeat graphs, not nesting of consecutive returns; NEW.|Structured B2 action supports could retain nested groups of faces; SMALL.|
|O05/queueing engineer|Pearson correlation of log lengths of successive retained arcs of the same face, requiring the arcs share an endpoint.|Old first-return timing and 887 GUARD_G2_DISPERSION; NEW serial renewal recipe.|Repeated access to K's spare site and B2's reused row structure may correlate successive waiting times; KW/SMALL.|
|O06/network analyst|Number of repeated ordered trigrams within a suffix body, counting pairs of starts at least 13 apart.|Old digram/trigram and compression screens; EXTENSION, not new n-gram credit.|A text-independent deck should retain common transitions and repeated words much more strongly than I_ARC; positive control and SMALL.|
|O07/network analyst|Number of reversed ordered trigram pairs at starts at least 13 apart; the earlier trigram equals the reverse of the later.|Old reversed-word and graph tests; EXTENSION.|B2's reflection pair construction may create reversible local routes; SMALL.|
|O08/network analyst|For every pair of adjacent edges within one suffix body separated by at least13 starts, count identical directed edges minus reversed edges, divided by eligible edge pairs.|887 T_b is transition concentration without temporal orientation; NEW long-separated flow imbalance.|B2 reflection pairs may increase reversal relative to directed reuse; SMALL.|
|O09/network analyst|Trace(H^3)/max(1,trace(H^2))^(3/2), H the pooled symmetric adjacent-transition count matrix on suffixes, diagonal zero.|887 transition chi-square and map triangles, not transition-graph closed walks; EXTENSION spectral observable.|Repeated B2 rules may yield a more clustered transition graph; SMALL. This uses all graph edges, not only short-gap returns.|
|O10/ecologist|Largest eigenvalue divided by trace of Z Z^T, Z[b,c]=suffix count minus body length/83.|887 C6 sums cross-body covariance; NEW spectral shape of the body-frequency Gram matrix.|K guard acts on one spare site and can concentrate body covariance into one direction; KW.|
|O11/ecologist|Population variance of the 36 pairwise cosine similarities of rows of Z, zero norm cosine zero.|887 C6 and EW_b, not pairwise covariance heterogeneity; NEW.|K guard activity differs by body and can create heterogeneous shared-face signatures; KW.|
|O12/queueing engineer|Sum over faces and body pairs of min(r_bc,r_dc), where r_bc is the number of retained arcs of face c in body b.|887 long-lag bins and cross-body frequency correlation discard return-face identity; NEW.|A shared K spare site or B2 support may make the same faces recur in several bodies; KW/SMALL.|
|O13/queueing engineer|For each retained arc, test whether its outgoing ordered edge at t previously occurred in that body at a start <=t-13; report the fraction (omit t at body end).|887 transitions plus long-gap bins separately; NEW conditional outgoing-route reuse.|B2 reused reflections may preserve a returned face's outgoing route; SMALL.|
|O14/knot theorist|Collision count of restricted-growth equality patterns of disjoint length24 suffix windows; within a body require starts at least24 apart; require >=3 repeated positions in each pattern.|887 passages already detect long isomorphs; EXTENSION window multiplicity, not independent map evidence.|B2's small action catalogue may create repeated canonical local histories; SMALL.|
|O15/ecologist|Average over bodies and suffix prefix lengths m=13..n of distinct(x[:m])/m.|Old occupancy/first-return and 887 frequency quantiles; EXTENSION discovery curve.|B2 may explore the output palette less evenly over time; SMALL.|
|O16/queueing engineer|For lags13..82, g_d=sum_b count(x_b[t]=x_b[t+d]) divided by available positions; contrast mean g_d at d in{13,14,26,28,39,42,52,56,65,70,78} minus mean at the other lags.|887 coarse long-lag bins; NEW fixed 13/14 comb tied to B2 support sizes, not a scanned best period.|B2's 14/13 reflection supports may leave long-period return structure; SMALL.|

All definitions depend only on equality of faces, positions, body membership,
and matrices indexed by faces with label-symmetric operations. Under any common
permutation pi, arcs, trigram equality/reversal and restricted-growth patterns
are unchanged. H becomes P H P^T and Z becomes Z P^T; all traces, eigenvalues,
inner products and face-sums are unchanged. Thus every observable is invariant
under all 83! relabellings. Test 32 random full relabellings on 32 synthetic
packets, in addition to this proof, with 1e-10 relative numerical tolerance.

## Eye provenance and access declaration

**For each of O01–O16 the exact committed source receipt is
`data/derived/messages.json`**, the published nine-message data artifact whose
framing/read provenance is documented in the committed
`results/discriminator_ceiling_v3_20261029/EYE_READ.json` and its finalizer.
These new scalars are not claimed to exist in 887's scalar receipts. The owner
task permits a new computation after stage3 freeze if AGENTS permits the read.
AGENTS's “Protect inputs and concurrent work” requires an exact allowlist and
prior-exposure declaration; it does not prohibit this Tier1 statistic-only read.
Use one `git show HEAD:data/derived/messages.json` byte read **only if a pilot
passes and controls pass**, after FREEZE and the main seal. Hash those bytes,
log the commit/blob provenance, strip c0 exactly as the historical finalizer,
compute the frozen vector once, and save the scalar vector. Never read or hash
the working raw file, fit a key, optimize an Eye score, or decrypt an Eye text.
If no pilot passes, there is no Eye read/hash/computation/placement.

Eye-exposed choices: 83 faces; nine lengths; OPEN and first-fork topology;
887's negative battery result; inherited SB3L/FSL REAL geometry; published late
card and gap restrictions; B2's support sizes13/14. The new statistics and all
forecasts are chosen with these historical facts exposed. No new Eye scalar is
seen during proposal, controls, pilot or main.

## Frozen study and labels before simulation

Sources: 881's inherited REAL plan bank (read-only from lane2 when absent here)
for SB3L; verify its equality partition against the committed884 SB3L plan.
FSL uses the committed884 FSL companion REAL-site/fence plan used by887.
Public books, twelve-entry book rotation and fourgram sampler are exactly884/887.
REAL is a fixed plan bank, so fresh main draws mean fresh source letters/seeds,
not newly optimized geometry. No new Eye map/site read is needed.
Natural KW uses the committed879 tape sampler, G(3,3). Door replication uses
the requested AK03_A22/AW03_A22, G(0,3), A22 for both languages; translate EN
characters into the FI alphabet before FI folding, preserving spaces (unlike
passing EN integer indices directly to an FI-index decoder). This differs from
887's A23 EN companion and is disclosed. SMALL is896 B2 versus I_ARC; report
only K0P versus I_ARC. Each packet resets the same key for each of nine bodies.
CL1 is the committed884 text-independent action schedule, rotating naming3,
FIFO3; it is the positive control against I_ARC.

Stage2:256 train +256 held-out per arm/text. Null is I_ARC versus I_ARC, two
fresh independent key sets on exactly paired source plans/texts, no reseeding
after outcomes. Positive must have >=.90 held-out AUC on at least one observable
in each text. Every null observable/text must have signed held-out AUC in
[.45,.55]. An observed failure gives FAILED_CONTROL, never seed replacement.
Run the pilot for descriptive completeness even if a numerical control fails;
such results cannot authorize main/Eye access. Catch at least four operational
faults through the production label function: machine-tag leakage, train/test
overlap, relabel-dependent measurement, wrong committed Eye receipt.

Stage3:256 train +256 held-out/arm/text for natural KW, door KW, SMALL and
report-only K0P/I_ARC. Train-only Gaussian KDE, one common bandwidth
max(0.05*pooled training SD, 1.06*SD*(512)^(-1/5),1e-6); multiply by fixed1
(no tuning). LR=log2 density(positive arm)/density(negative arm), evaluated
with logsumexp. Positive arm is K, AK, B2 or K0P. Held-out AUC is the LR AUC,
not reversed after inspection; each arm separately must have >=60% correct
sign with magnitude>=2 bits, and AUC>=.75. No threshold/bandwidth tuning or
held-out density fitting. Report calibration bins and both arm-specific rates.
A feature qualifies KW only if both texts in both KW settings pass; SMALL
requires both texts. Text-specific passages are reported but do not substitute
for this replication rule. Stop main if no graded feature qualifies.

Freeze passing names, densities (all training scalars), bandwidths, hashes,
thresholds and labels in FREEZE.json. Stage4:1024 fresh independent packets
per arm/text in every passing contrast; two-sided Mann–Whitney p on frozen LR
scores, Holm over passing observable×contrast×text cells, alpha .05; main AUC
>=.75 and significance required. Use the trained density unchanged.

Eye placement uses disjoint halves of each main arm: reference-half KDE and
calibration-half leave-reference two-sided depth ranks (873 two-sample rule),
not an iid-uniform claim for shared-reference p values. Support is the central
99.5% empirical arm interval. LR point uses both held-out arms with common
bandwidth, 2000 packet bootstraps including a prespecified bandwidth multiplier
uniform on [.8,1.25]. For multiple passers, select the largest minimum pilot
arm power, ties by mean pilot AUC then ID, before main/Eye; others are reported.
Combine two texts by equal density mixture, never choose a favourable text.

Labels per contrast: FAILED_CONTROL takes precedence; BUILD_BLOCKED after
two genuine construction repair rounds; NO_SEPARATOR after the pilot/main
gate; else EYE_OUTSIDE_BOTH when beyond central99.5% of both arms, else
SEPARATOR_PLACES_EYE if LR95 excludes0 and |point|>=2 bits, otherwise
SEPARATOR_EYE_MIDDLE. KW needs replication in the door setting. Only a
successful decisive KW label permits the orchestrator's2-point movement;
SMALL changes no family weight, only B2 FAVOURED/DISFAVOURED. No recovery
gate credit, plaintext claim, or actual-input key fitting occurs.

# Mechanisms screened or re-screened during steps 100–192

This is a classification of preservation guarantees, **not a new screen or family
exclusion**. Repeated screens of the same law share a row; named variants are
listed explicitly. `P0` means common right actions give a fixed relabelling on
every equal word. `PH` means this is guaranteed on a new suffix after H shared
inputs. `C` means preservation requires additional state/phase compatibility or
can be interrupted by a named event. `U` means the general guarantee is absent
and no replacement guarantee is proved here. U is not a proof of short survival
for every key. `S` means the encoder preserves, but the source or recoder changes
which equal words reach it. Historical overall failures are not relabelled as
structure failures. No negative evidence is assigned to unexecuted variants.

The rules are: **E** output covariance, **T** transition covariance, **A** auxiliary
state/clock alignment, **W** equal and sufficiently long input words, and **G**
enough diverse overlapping maps for all six graph/count floors. G never follows
from E/T alone. References below are note basenames in `notes/`.

| Mechanism / occurrence in 100–192 | Guarantee | Rule requiring attention | Historical evidence / interpretation |
|---|---|---|---|
| Fixed-action m4/m8/m12/m16/m20/m24/m32/full, N1/N2 references; many audits | P0 | No E/T defect; W/G remain source dependent | Every action is fixed per letter; different action priors change return rates, not this proof. |
| C3, C3-12, C3-16 (100; re-screen107) | P0 | W/G only | Disjoint 3-cycle actions are fixed; action-shape replication is separate from preservation. |
| BR, AT, CC, BX (saved107; BX116) | P0 | W/G only | Fixed run rotations, adjacent matchings, commutators and block exchanges; CC's transition-concentration kill is not loss of equivariance. MARATHON9 / CUT_ENCODER_SCREEN. |
| LC (saved107) | U | T/E | Literal left face action conjugates the label relation; common site rotation/guard does not generally restore a fixed map. All six historical structure items fail. |
| CH8, CH9 (saved107; CH9 actual116) | C; chart memory aligns after1/2 letters | A/E: chart and cyclic phase, plus compatible previous faces | Once chart history aligns, the raw bank has a cyclic relabelling. Puncturing that bank also requires the previous faces to obey that same map; a1/2-letter unconditional output bound is not proved. Both retain six structure frequencies in their main cohorts. |
| RG (saved107) | C | A: regime parity at SPACE | If regimes agree, same U; distinct parities persist under common toggles. Historical structure passes; not a universal all-start guarantee. |
| PS (saved107, actual116) | C | A: bounded push/pop directive stack | Shared SPACE pops do not give a fixed H from an arbitrary mixed push/pop suffix; aligned stack plus phase is sufficient. Five of six structure items fail in116. |
| TA (saved107, actual116) | U | E/A: harmonic rounding of several relative phases | Differing phase vectors need not induce a fixed shift after the nonlinear harmonic sum. All six structure items fail in116. |
| RB (saved107, actual116) | C | A: tapped cumulative ring and phase | Overwrite does not erase the cumulative predecessor value; require tapped-shift differences constant. Empirical structure passes in116 despite no universal guarantee. |
| MB (101; saved107) | C | A: Markov schedule indexed by absolute tick | At different offsets schedules/regimes can differ. Same phase/tape and regime suffice; no full structure card was run on this cut arm. |
| SS size-switch (101; saved107) | C | A: SPACE-toggle regime | Equal inputs toggle both; different initial parity is not forgotten. Do not confuse this SS with107's unexecuted syndrome reset. |
| PV (101; saved107) | PH, H=1 | A: previous plaintext letter | After one common letter the same action table is selected; one-face guard is covariant. Overall corner failure is not a theorem of structure loss. |
| WP (101; saved107) | C | A: parity of word-position counter | A shared SPACE resets both counters; then common actions. No finite bound if the word never ends. |
| RC (101; saved107) | C | A: per-letter occurrence parity | Common occurrences preserve any initial parity difference; same parity vector suffices. |
| OA (101; saved107) | U | E/T: numeric parity of previous emitted face | General label permutations need not preserve parity; a parity-preserving relation is an exception. |
| HF (101; saved107) | C | E/A: periodic switch between deck and fixed homophone pools | One sigma must serve both output layers, counts and tick phase. Flatness/S2 fail historically; no new structure evaluation here. |
| PR, SR (101; saved107) | C | T: restore to a second fixed-labelled target | Must relate target deck and evolving deck by the same sigma; between incompatible restores common-action segments persist. SR actually retains all six structure floors. |
| MP (101; saved107) | C, then P0 after both activation events | A/T: body-specific tick25 perturbation | Different body starts/actions during activation can alter the map; afterward fixed common actions preserve the new relation. |
| TI (101; saved107) | C | A/E: alternating shared/private decks | Need compatible parity and one sigma for both decks; two unrelated private decks do not ensure it. |
| UR (101; saved107;125/127/149 references) | U | E: phase-seeded weighted bank | Shared phase difference does not imply covariance of separately reseeded label orderings. All six confirmed structure counts are zero. |
| Ha m16/m20 L1/L2/L3 (105; re-screen109) | U | T: state/face-dependent favourite anchoring | Selected emitted faces are restored to old read sites; generic sigma does not preserve the favourite-dependent choice. Structure conjunction lost already at L1. |
| Hb m16/m20 L1/L2/L3; zero-strength controls (105/110/119) | U at positive weight; P0 at zero | T: partners depend on current favourite occupancy | Weight changes physical update with state; all six Hb structure counts zero, also fresh119. Zero strength is exactly the fixed-action base. |
| TC m12/m16 L1/L2/L3, m24/m32 L1/L2/L3 (109/113/126/133/134/143/175) | P0 | W/G only | F/N-biased actions are sampled at key time, not chosen from emitted faces. Correctly ordered and qualified replications remain separate. |
| BE4 m8/m12/m16 L3/L6 (106); TC T0/TB3/TB6/TF/TM (121); rate mixture (146/167) | S + P0 | W/G: edits can interrupt copied motifs | Underlying encoder unchanged. TF fails several structure floors without violating the encoder theorem. TB3/TB6 preserve surviving equal words. |
| Fixed-source arm A/B/C/D/E comparisons, shifted/displaced/edited sources (100–106/131/137/138/161) | S + P0 for their fixed-action encoders | W/G | These are source laws/conditional analyses, not new state machines. Source dependence cannot be silently attributed to a transition defect. |
| EX16 (107; reference182/189) | C | T/A: rebuild from clock and expiring chronological history | H=16 aligns history, but arbitrary clock-deck relative maps need not commute with the changing rebuilt action product. |
| LD20 (107) | U | E/A: 20-bit shift state plus absolute-tick hash bank | State forgets in20 common letters; tick salt remains. Same tick after synchronization is a special case, not shifted preservation. |
| SW4 (107) | C | T/A: rotating restorations toward clock deck | Four sites/tick does not prove21-tick convergence or a fixed map; require compatible target relation and phase. |
| AS (107) | C | T: full reset to clock deck on SPACE | Reset can replace the old sigma; common-action intervals between resets preserve. An offset clock map need not commute with subsequent U_a. |
| DL (107) | U | E/A: switch between permanent and reconstructed banks | A single map must agree with both layers at the declared quarter-clock phase. |
| CF20 (107) | U | E/T: numeric emitted-face taps and clock hash | Equal plaintext does not force equal tap updates under a generic label map. Finite ciphertext memory is not plaintext synchronization. |
| W1, W3, B4, T1, O1, O3 (124; O3 replays135/151; references144/164/185/190) | P0 | W/G only | Geared rings, riffle, portal, interval exchange, butterfly and affine/projective mode actions are fixed per letter. Non-TC action priors already retain structure. |
| Four-site C0/C1/C2 (136; saved152) | P0 | W/G only | A shared core changes mixing/returns, not right-action covariance. All structure floors pass descriptively; original precheck remains incomplete. |
| Q4 (148;176 and saved190) | P0 | W/G only | FIFO is encoded in a fixed site permutation U_a; no explicit face-age ranking. |
| D4 (148 pilot only) | PH, H=4 | A: pending decoded-letter queue | Once pending letters agree, same delayed U and covariant one-face guard. All pilot structure floors passed; stopped for D66. |
| HG4 (148 pilot only) | C | A: four previously emitted faces | Label-equivariant on related extended states, but arbitrary four-face histories need not share one initial sigma. All pilot structure floors passed; stopped for D66. |
| TS4 (148;162/176 saved;159/178 incomplete dial) | PH, H=4 | A: four-letter reader frame | Fast frame aligns after four common inputs; slow deck can remain different. All998 tested copied suffixes preserve. |
| QM1, QM2, QM4, QM8 (156; QM8 saved173) | P0 | W/G only | Extra within-class mixes and FIFO are fixed at key time. QM8 pilot173 stopped for S2, not lost structure. |
| QTC (156 pilot only) | P0 | W/G only | Canonical FIFO restriction remains a fixed U_a. Pilot structure passed; paired D66 improvement failed. |
| TS H=2/3/6 (159 interrupted;178 no new draws) | PH for the specified law, H as named | A: reader history | Structural theorem does not supply missing fresh screen outcomes; H2/3/6 have no credited study result. |
| SD, MW (169) | U | E/A: alternating or voted registers reseed absolute-tick banks | Forgetting11/23 or20-bit register states does not yield a fixed output permutation across offsets. This run measures means8.956/8.993 characters. |
| ER (169) | C | T/A: one-quarter-site restoration to clock target | No guaranteed fixed map for arbitrary starts; mean11.698 exceeds the independent-bank approximation. All but triangle structure floors fail. |
| ER3 (171) | C | A: saturated workload chooses reader frame | After workloads coalesce, common frames can preserve; zero increments can postpone coalescence indefinitely. All six pilot structure floors actually pass; S2 stops it. |
| VR (171) | U | T/A: expired actions replaced throughout rebuilt past | Lifetime6..30 does not factor out the common clock. All six pilot structure floors fail. |
| WH2 (171) | C | T/A: accepted word/timer reset | Stable segments between accepted handoffs; changes of target relation can split maps. Only triangle floor fails in171. |
| MIN8 (171) | C | T/A: content-minimum-triggered clock reset | Eight-hash context can align; resetting changes relation unless target is compatible. Triangle and S2 fail; not all six structure items. |
| WH8 (180) | C | T: sparse eight-site handoff toward clock target | **All six structure floors pass**, triangles11/32; paired triangle capability p=.14453125 stops advancement. Not evidence that WH8 lost the six floors. |
| CR (182) | U | T/A: physical-slot-order clock reconstruction | Memory can match after16 at matching ring phase; noncommuting reordered actions and offset clock defeat generic covariance. All six structure counts zero. |
| PQ (182) | U | T/A: refresh/expiry-ordered clock reconstruction | Same lease list is insufficient to keep a fixed full bank map as it changes. Five counts0, extras1/32. |
| LR16 (189) | U | T/A: letter-addressed lease collision/reconstruction | Slot a mod16, expiry and clock are explicit paired state; no stable-map guarantee. All six counts below4/32; exploratory preparation retained. |
| TC verse/refrain at32/64/96 (186) | S + P0 | W/G: eight-token replacements interrupt old copies | Encoder remains unchanged fixed-action TC. Short repeated refrains do not automatically supply length>=24 nontrivial isomorphs; pilot six floors fail. |
| S01F (191) | U | E: fixed face-set penalty inside phased ranking | Cyclic label shifts need not preserve F membership or ordering. Original route covariance is lost; all six floors0/32. |
| B01 (saved107) | P0 | W/G only | Fixed per-letter product of place-notation rows; no equivariance defect. |
| B02 (saved107) | C | A: odd/even hunt-row phase and previous omission | Related hunt phases may admit a relabelling; arbitrary phases do not provide a universal word map. All six historical main floors fail. |
| T01 (saved107) | C | A: Morse-fed finite register; residual cyclic phase | A synchronized register and constant output-phase difference suffice. Historical main structure passes; this is not a new complete proof of a uniform burn-in bound. |
| T02 (saved107) | C | E/A: affine distributor counters | Require a single affine relative map for the entire punctured bank; no new numeric census here. |
| G01, G02 (saved107) | U | E/A: rejection-tape consumption or seeded RNG ordering | Common input steps alone do not make output order equivariant under a fixed label map. No universal exclusion or new main result. |
| J01, J02 (saved107) | U | E/A: state-dependent lift/popcount ranking | Different XOR register states can change equality structure of bank orders; any synchronized-state exceptions remain. |
| S01, S02 (saved107; original191 comparator) | C | A/E: lock/route state plus cyclic phase | When route ordering is synchronized, a constant cyclic phase difference is covariant, including previous exclusion. S01 grant/deny memory need not have a fixed three-tick global reset bound. |
| C01, C02 (saved107) | S/PH conditional on recoder state | W/A: original copied words can have different residual streams | C01 lag30 needs30 shared input letters; C02 needs aligned5-token cell phase and preceding predictor. Inner m8/full actions preserve the residual stream. |
| M08, M09, M01, U1-register1 (legacy context references) | C | A/E: chart/hash/word frame or affine state relation | Old context comparisons are not new100–192 encoders. Aligned charts/affine phases can preserve; M08/M09's hard doubles already invalidate those raw codecs. |
| T01-tracker/T_v2 (saved107;117/120/130 solver/power references) | U | E/A: voice ages/priority and tracker state | No all-start covariance proof from the priority model. Missing older ignored files were not regenerated; saved T_v2 references are conditional, not a new encoder screen here. |

Unexecuted proposals QA/CB/EC/SS-syndrome (150), the other14 ideas in124,
the other16 ideas in148, and the other16 ideas in171 are **not screened
mechanisms**. Their frozen catalogs remain proposals; no new encoders were built.
The discarded X01–X08 in101 similarly receive zero new coverage.

Steps whose primary work was counting, information, recovery, replays, ledgers
or statistics rather than a new encoder law are explicitly accounted for:
102–104,108,110–115,117–120,122–123,125–133,135,137–147,149–155,
157–158,160–168,170,172–179,181,183–185,188,190,192. Their relevant
reference encoders occur above; incomplete scientific stages remain incomplete.
Step187 is deliberately outside this task's ledger fold and has no locally
identified finished screen used here. Steps193 onward are excluded entirely.

The surviving non-TC class is much larger than one prior: any causal machine
whose reachable paired states obey the fixed-relabelling commuting equations,
including non-TC fixed permutation actions, synchronized-context cyclic/affine
banks, common group actions, and multi-state machines with compatible frames.
Sparse or synchronized interruptions are still logically open and must be
evaluated using the exact killed pair-state process and actual copy lengths.
Independent-looking hash banks lack that guarantee, but finitely poor saved
cohorts cannot exclude every key, source or unrelated cipher family.

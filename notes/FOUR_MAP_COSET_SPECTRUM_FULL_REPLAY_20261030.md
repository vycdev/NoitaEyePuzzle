# Four-map coset spectrum full replay — step 591

No readable text was sought or appeared. **FULL_SPECTRUM_AGREES**: all 83 original arrows and 13 components are accounted for; the general and single-83 necessary-condition verdicts are both **UNRESOLVED**. This authenticates and replicates the local screen, not a global completion, a fitted key, or a cipher-family exclusion. Step 510's separate global result remains unchanged.

For right-to-left Mᵢ = h g^kᵢ with k = (−5, 1, 2, 8), an original arrow joins site x to output role h⁻¹(z) with displacement kᵢ. Signed path sums impose modular closure; distinct sites must have distinct coordinates and distinct outputs must have distinct coordinates, while site and output roles can coincide. Separate components may share a cycle, so their sizes are never summed. The site-relation graph contracts shared-output links into site-to-site edges; the bipartite graph retains output vertices and singleton arrows. Their site memberships agree exactly here.

| Site labels | Output labels | Complete admissible d, 1–83 |
|---|---|---|
| 0, 13, 19, 21, 43, 62, 64, 73, 82 | 0, 23, 24, 26, 40, 49, 63, 65, 66, 78 | 15, 17, 22, 23, 28, 29, 30, 34, 35, 36, 37, 40–83 |
| 14, 15, 23, 25, 34, 77, 79 | 3, 8, 22, 45, 47, 77 | 9, 11, 15, 16, 17, 18, 22–83 |
| 30 | 4 | 1–83 |
| 57, 59 | 5, 10 | 4, 5, 8–83 |
| 47, 68 | 6, 41 | 4, 5, 8–83 |
| 17, 48, 70, 81 | 11, 57, 64, 80 | 9–83 |
| 44, 46 | 13, 72 | 4, 5, 8–83 |
| 1 | 15 | 1–83 |
| 26, 67 | 16, 42 | 4, 5, 8–83 |
| 9, 49 | 18, 31 | 4, 5, 8–83 |
| 20, 33 | 19, 30 | 4, 5, 8–83 |
| 36, 42 | 20, 29 | 4, 5, 8–83 |
| 6, 54 | 37, 56 | 4, 5, 8–83 |

The eliminated set is the complement in 1–83, explicitly listed along with all admissible lengths in [COMPLETE_SPECTRA.json](../results/four_map_coset_spectrum_full_replay_20261030/COMPLETE_SPECTRA.json). Every component admits 83. The missing singleton arrows are record 3 (zero-based map index 2, offset +10): site 1 → output 15 and site 30 → output 4. [PROJECTION.json](../results/four_map_coset_spectrum_full_replay_20261030/PROJECTION.json) preserves the exact four records and pins; sizes are 20/21/22/20. All 13 spectra match step 210; all 11 spectra reconstructible by step 530 match. A separately written path checker verifies all 91 step 210 elimination witnesses using the original arrows, signed edges and paths. Projection equality detects a deleted singleton, altered output, and reversed exponent; these are provenance checks, not a claim that every mutation changes a spectrum.

Before target access, the independent finite route checked 576 N=4 h,g pairs against 16 declared mask patterns: 9,216 positives, zero false general rejections, and zero single-cycle false rejections on the 2,304 cases with g restricted to a 4-cycle. For 512 deterministic partial tuples, complete h,g truth and direct literal-coordinate enumeration agreed with the applicable local checks, with zero false rejections and zero spectrum disagreements; 31 globally impossible tuples survived the general local test. The N=3 strict noncoset witness excludes all lengths ≤3. Controls cover role separation, singleton, shared cycle, zero/repeated exponents, signed paths and mutations. The initial large pilot used identity g and incorrectly asserted single-cycle survival; the one harness fix replaced it with an 83-cycle, and the entire control run passed. The serialized route pilot used an 83-arrow finite case for reader, projection, spectra, comparison, report and rebuild, plus a separate small serialized witness and path-mutation control. The doubled measured control-plus-pilot forecast with 20 minutes reserve was about 1,235 seconds, within the three-hour cap. [Controls](../results/four_map_coset_spectrum_full_replay_20261030/CONTROLS.json), [pilot](../results/four_map_coset_spectrum_full_replay_20261030/PILOT.json), and pre-target [seal](../results/four_map_coset_spectrum_full_replay_20261030/SEAL.json) record the scope.

All three step 210 protocol source hashes matched. A bounded reader skipped record 0 without decoding it and stopped after record 4; only those four map records were decoded. The target and finite checks were rerun in empty owned storage: projection, spectra and comparisons match byte for byte; finite numerical results match after excluding runtime fields; all witnesses were checked again. The first rebuild comparison mistakenly compared in-memory tuples with JSON arrays and failed; the fresh rerun compares parsed JSON instead, with no changes to scientific results. [Rebuild](../results/four_map_coset_spectrum_full_replay_20261030/REBUILD.json) and [manifest](../results/four_map_coset_spectrum_full_replay_20261030/MANIFEST.json) give details and commands. Timings and bytecode are nondeterministic; exact reproducibility applies to canonical scientific values, not runtime metadata.

Start 2026-10-30 08:05:50 UTC; checkpoints: control completion 08:07:37, pilot 08:07:52, seal 08:07:57, source/target 08:08:01, rebuild after 08:08:35 UTC. UTC elapsed conservatively counts as awake on the stated never-sleeping Mac. One worker; numerical pools limited to one. No raw body, unknown-key fit, decoding, null cohort, game, private fixture, external contact, or setting change. Recovery gate and weights remain unchanged.

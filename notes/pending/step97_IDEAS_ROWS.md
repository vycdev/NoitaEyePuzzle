# Step 97 Tier 1 rows — lane 2

| Tier | Candidate / scope | Result | Receipt |
| --- | --- | --- | --- |
| 1 | Step97 source-law sweep; exact preserved source/key/card/S2 imports | Eight historical byte replays PASS; B–E geometry retained | notes/B_S2_SOURCE_SWEEP_20261029.md; results/b_s2_source_sweep_20261029/ORACLES.json |
| 1 | Saved uniform arm-A corner, no new references | 92_m8: 0/256; 92_m16: 0/256; 94_m12: 0/256; 94_m16: 0/256; 94_m20: 1/256 | results/b_s2_source_sweep_20261029/ARM_A_CORNER.json |
| 1 | Binding power pilot, S2 m8>m16 each arm and b full<m8 in B | PASS; B p=4.14967e-22; C p=0.00480351; D p=7.76279e-19; E p=8.54884e-23; b p=2.45859e-09 | results/b_s2_source_sweep_20261029/PILOT.json |
| 1 | B_m12, 256 supplied-key plants | b tail 28/256; S2 165 [90–252]; corner 0/256; no FIT (scalar/S2); fails S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | C_m12, 256 supplied-key plants | b tail 4/256; S2 14 [6–40]; corner 4/256; no FIT (scalar/S2); fails b,T_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | D_m12, 256 supplied-key plants | b tail 8/256; S2 99 [50–175]; corner 0/256; no FIT (scalar/S2); fails T_b | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | E_m12, 256 supplied-key plants | b tail 255/256; S2 342 [278–452]; corner 0/256; no FIT (scalar/S2); fails flatness,b,T_b,EW_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | B_m16, 256 supplied-key plants | b tail 13/256; S2 112 [60–189]; corner 2/256; no FIT (structure); fails passages,extras,max_offsets,closures,noncommuting | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | C_m16, 256 supplied-key plants | b tail 3/256; S2 14 [5–38]; corner 3/256; no FIT (scalar/S2); fails b,T_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | D_m16, 256 supplied-key plants | b tail 3/256; S2 68 [31–115]; corner 1/256; no FIT (scalar/S2); fails b,T_b | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | E_m16, 256 supplied-key plants | b tail 254/256; S2 251 [188–341]; corner 0/256; no FIT (scalar/S2); fails b,T_b,EW_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | B_m8, 256 supplied-key plants | b tail 69/256; S2 258 [176–372]; corner 0/256; no FIT (scalar/S2); fails S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | C_m8, 256 supplied-key plants | b tail 5/256; S2 16 [6–43]; corner 5/256; no FIT (scalar/S2); fails b,T_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | D_m8, 256 supplied-key plants | b tail 11/256; S2 150 [89–221]; corner 0/256; no FIT (scalar/S2); fails T_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | E_m8, 256 supplied-key plants | b tail 256/256; S2 491 [381–572]; corner 0/256; no FIT (scalar/S2); fails flatness,b,T_b,T_bc,EW_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | B_m20, 256 supplied-key plants | b tail 9/256; S2 80 [36–134]; corner 3/256; no FIT (structure); fails passages,extras,max_offsets,closures,noncommuting,triangle_agreements | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | C_m20, 256 supplied-key plants | b tail 5/256; S2 14 [5–34]; corner 5/256; no FIT (scalar/S2); fails b,T_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | D_m20, 256 supplied-key plants | b tail 3/256; S2 54 [15–99]; corner 3/256; no FIT (scalar/S2); fails b,T_b | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | E_m20, 256 supplied-key plants | b tail 226/256; S2 193 [136–282]; corner 0/256; no FIT (scalar/S2); fails T_b,EW_b,S2 | results/b_s2_source_sweep_20261029/CELLS.json |
| 1 | Frozen source-law reading | TENSION ROBUST; conditional compatibility only, no recovery gate or new Eye evidence | notes/B_S2_SOURCE_SWEEP_20261029.md |

The 4,672-packet synthetic source-law sweep yields TENSION ROBUST; all eight historical byte replays, every packet physical check, twenty independent NumPy audits and eight fresh byte replays pass. The study measures which source changes move b and S2 together, produces no readable Eye plaintext, and changes no recovery gate or shared research ledger.

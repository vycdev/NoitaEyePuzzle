# Attempt 02 protocol

Task dimensions are fixed at N=83, eight independently reset bodies of lengths [98,102,117,101,136,123,118,119], total 914 events. Full event ranks are scored, including first occurrences. One common full initial permutation and depth k in 0..82 are searched. Moves swap any two permutation entries (thus may jointly change sides and order) or change k.

Objective for a candidate rank histogram h: let T_m be the sum of the m largest bin counts; overflow = 914 - T_m; score = overflow + 0.01 * number_of_occupied_rank_bins. A fit is declared only by exact support <= m (equivalent to zero overflow); the small support term breaks ties among fits. No rank/key/sides/palette/deck truth enters the search input. Each positive and its iid-uniform-label null use the same m (20 or 26), body lengths, and event count. Generated truth stays in separate `truth_case_*.json`; optimizer reads only `input_case_*.txt`. No resampling: case 00 has only 80/83 label coverage and is retained as generated.

Fresh seeds: positive/null m20 use 2026100811/2026100812; positive/null m26 use 2026100813/2026100814. Positive plants use one common shuffled deck, k=41, a palette of exactly m ranks including 0 and 82, with every palette rank exercised; nulls are iid uniform labels 0..82. Coverage is reported per body and globally.

Fixed search schedule: four independent restarts per case, each 25,000 iterations, deterministic restart seed 92000 + 100*restart + case index. At each step choose k uniformly in 0..82 with probability 1/5, otherwise swap two uniformly selected positions in the whole permutation. Annealing temperature follows the frozen C++ schedule. No wall-clock cutoff and no resampling. Each saved candidate must pass independent literal extraction of all 914 ranks and rank-trace reencryption. A miss is UNKNOWN.

Tiny control interpretation: the prior control's 564 count is a sum of literal event comparisons over many order configurations, not 564 unique events. Its note is corrected in attempt_01/ERRATUM.md. Attempt_02's independent verifier checks each candidate across exactly 914 events and recomputes the top-m overflow and support objective.

Execution uses C:/Program Files/LLVM/bin/clang++.exe -O3 -std=c++17. Sources, schedule, and both solver input and separate truth hashes are recorded in STARTED.json before any trial. Source fixes require a new attempt. This is calibration only; even a fit is not content recovery or actual-input evidence.

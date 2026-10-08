# Frozen protocol: attempt_01

Purpose: synthetic-only calibration of a native C++ search over the full initial deck and insertion depth, minimizing the number of distinct event ranks across all eight reset bodies. The search sees ciphertext labels and inventory cap only. It never reads positive-case planted deck, insertion depth, rank palette or rank traces.

Model: N=83; eight independently reset bodies, each length 914; one common initial permutation and insertion depth k in 1..81. Every event, including each body's first event, contributes to the rank histogram. Candidate moves either swap two entries of the full permutation (jointly changing side membership/order when crossing k) or replace k. Objective is distinct rank support. Four deterministic restarts, 25,000 iterations each, fixed seeds 91000..91003 plus case index. A fit is support <= m. No resampling. Search miss means UNKNOWN. A fit requires candidate rank extraction and re-encryption from the extracted ranks to reproduce all bodies literally.

Fresh positive plants: own generator only, Python random.Random seeds 2026100801 and 2026100803; inventory 20 and 26; k=41; endpoints 0 and 82 included in the planted rank palette and all palette ranks exercised; one random initial permutation, reset for all bodies. Corresponding iid-uniform-label nulls use seeds 2026100802 and 2026100804 and m=20. Coverage is measured and disclosed; no case is replaced.

Tiny controls: exhaustive literal encode/decode round trips at N=3..7, all interior k, 10 decks per (N,k), 29 events each. This is implementation sanity only.

Execution: clang++ at C:/Program Files/LLVM/bin/clang++.exe, -O3 -std=c++17. Runtime caps are the fixed iteration counts; no wall-clock early stop. Per restart output and aggregate status are recorded. The source and inputs listed in STARTED.json are immutable for this attempt; any fix belongs in a fresh attempt directory.

Interpretation: rank-support fit and planted deck/rank recovery are distinct. A fit is only a necessary compatibility result, not a natural-language decoder or evidence for an actual cipher. Planted recovery is scored up to deck reversal / rank complement mirror where applicable.

# PREFIXDFS — step1332, lane1

**First-use prefix pruning is too late for the requested eight-row search budget. Stage0 passes correctness and triggers the explicit power stop in both languages; no new readable decode appeared.** This is synthetic development, with no Eye read/hash/fit and no recovery-gate credit.

The seven-card DFS enumerates exactly **4 feasible tuples out of17,161**, matching exhaustive checking. A fresh replay independently checks86,483,957 brute card-naming trials and4,495,134 dependency checks. Starting with the true moves first, DFS returns both43-card true keys in26 row trials each, passing all766 supplied emissions; independent physical replay checks2,054 full-text characters. This is a supplied-key check, not unknown-move recovery.

Frozen order: increasing clock, then body0–8, with a global one-to-one origin/glyph map. Emit and check before branching on the first application of a new letter's move. Each catalogue contains every legal L1249 identity,3-cycle or double swap; row0 stays identity. For each language,200 seeded wrong rows replace one true prefix-used row while all others remain true. Delay counts processed emissions after that letter's first use. Quantiles below are conditional on detection:7 Finnish replacements of late letter2 survive every supplied emission and are censored; EN has0 censored. Prefix feasibility does not certify their unsupplied text.

|Language|Detected|Detected delay median|Detected delay90th percentile|Median surviving rows/used letter|Surviving range|
|---|---:|---:|---:|---:|---:|
|EN|200/200|37|108.9|13,776|1–371,666|
|FI|193/200|35|79.6|223,000|1–371,666|

Surviving legal rows through the next new letter's emission, **EN/FI by letter ID** (*absent from supplied prefixes): 1: 8,820/13,776*; 2: 371,666/223,000; 3: 13,776/13,776; 4: 371,666/370,831; 5: 620/13,776*; 6: 371,666/371,666*; 7: 370,831/371,666; 8: 13,776/13,552; 9: 642/325; 10: 13,776*/13,776; 11: 371,666/371,666; 12: 371,666/371,666; 13: 13,776/13,552; 14: 371,666/345,781; 15: 16/684; 16: 371,666*/371,666*; 17: 835/1; 18: 13,776/13,776; 19: 368,326/316,819; 20: 13,776/15; 21: 337,431/371,666; 22: 718/371,666*; 23: 13,776/13,776*; 24: 1/362,481; 25: 13,776/13,776*; 26: 371,666/371,666. EN has24 used variable letters, FI19. Legal catalogues have13,776 or371,666 rows. [Per-letter delays, sample counts, windows and denominators](../results/prefixdfs_1332_20261116/DETECTION_DEPTH.csv).

|Unknown rows|EN estimated row trials; seconds|FI estimated row trials; seconds|
|---|---:|---:|
|3|2.39e+08; 385s|4.45e+13; 7.64e+07s|
|8|1.49e+29; 8.27e+23s|2.42e+37; 1.37e+31s|
|14|2.03e+52; 7.46e+45s|4.24e+42; 4.13e+36s|
|26|5.33e+106; 1.26e+101s|3.85e+83; 4.17e+77s|

These are **heuristic multiplicative true-spine estimates**, not measured search times or lower bounds: multiply earlier window survivor counts and charge each later full catalogue sweep at its measured cost. Undamaged rows are fixed; absent rows are collapsed to one prefix-feasible completion. Fanouts under wrong ancestors can differ, and time to first readable solution is not established. Even dividing the k8 estimates by100 gives8.27e21s EN /1.37e29s FI, well beyond30,000s. Thus the requested Stage0 rule stops the experiment. The causal issue is visible directly: EN k8 retains371,666 /13,616 /12,075 choices at its first three boundaries, before later emissions can reject them.

|Language/damaged rows|First-use DFS|Random-order DFS control|1327 directed correct; certified|
|---|---|---|---|
|EN/3|not run|not run|148; no|
|EN/8|not run|not run|68; no|
|EN/14|not run|not run|49; no|
|FI/3|not run|not run|139; no|
|FI/8|not run|not run|75; no|
|FI/14|not run|not run|54; no|

Both DFS arms are **SKIPPED_POWER_RULE**, not observed failures. [1327 directed controls](CONFLICTREPAIR_20261116.md) are cited without rerunning. From-scratch development0/0, fresh0/0 and shuffled-text null0/0; no null readability claim or family exclusion follows.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1332|Exact first-use names-free prefix DFS|43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: prefix DFS Stage0 correct; k8 power stop EN/FI; basin0/0,random-order0/0,from-scratch0/0,fresh0/0,null0/0; recovery frontier unchanged|Stage0 stop;300s basin/1200s later calls unlaunched|

Start **2026-11-16T17:31:35Z**; report613.2s conservatively charged awake against10,800s. Initial disk35.36GiB; minimum recorded32.88GiB; no launch below6GiB. One single-thread native worker at a time, all timed/reaped. No venv edits/installs; writes remain repository-local, bulk/temp/cache under generated/pd1332. Historical pins, AGENTS and owner98%+equivalence gate unchanged. [Protocol, receipts and regeneration](../results/prefixdfs_1332_20261116/BULK_MANIFEST.json).

NEXT: Build exact propagation across two unresolved letter moves before branching, starting with the English eight-row first-use bottleneck and a tiny exhaustive oracle.

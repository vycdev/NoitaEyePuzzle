# Independent known-plaintext I_ARC record — step965, closed by step970

**KP_WALL_CONFIRMED.** None of the four full-plaintext calls found a puzzle key or a complete leaf. No unknown readable text appeared. This is a measured search limit, not an exclusion of I_ARC.

|Frozen call|Outcome|Seconds|Exhausted origins|Complete leaves|
|---|---|---:|---:|---:|
|K_962plant0|UNKNOWN_CAP|990.003|26/27|0|
|K_962plant1|UNKNOWN_CAP|990.006|26/27|0|
|K_fresh0|UNKNOWN_CAP|990.007|26/27|0|
|K_fresh1, resumed from scratch|UNKNOWN_CAP|990.009|26/27|0|

Step970 began at **2026-11-03T10:14:47Z**. Only K_fresh1 was rerun, with its unchanged input, seed965401003, 990-second cap and frozen binary. The previously interrupted log was preserved; the new log uses `.resume.log`. RESUME_FREEZE precedes the call; its output was sealed before this executor opened any answer. Historical outputs were not overwritten or regraded under different rules. Current resource charge includes only the new call and the separately recorded administration reserve, not the earlier step965 calls.

The supplied-action contrast is clear: with the entire plaintext and all true actions supplied, original R1 solves **2/2 in 0.861659 and 1.03327 seconds**. With the plaintext and 75% of labels supplied, R2 finds **0/2**; plaintext alone, R3, also finds **0/2**, both at the original180-second caps. Final V3 repeats R1 in0.802379/1.05029seconds and R2/R3 remain0/2 at60seconds. Intermediate V2 calls stop in10.33–34.90seconds and are preserved as engineering caps, not successful exhaustive searches. These comparisons implicate the unrestricted letter actions in this engine; they do not establish that readers or labels are easy for the unknown-plaintext problem.

Independent card-position replay agrees with both962 plants: **18 bodies, 2,054 characters**, legal keys and exact physical re-encryption. Six stored generating-key packets pass18/18 passage relations and36/36 forks each. All **39 sealed outputs** and their input commitments were recounted; all supplied-key witnesses replay exactly. There are **12 historical null calls**, four in each version, all UNSAT and none returning a key. The final eight V2/V3 null calls take1.71659–2.79677seconds. This corrects the prompt's rounded statement that all eight finished below2.5seconds; one final V3 null takes2.79677seconds. No formal eight-null recovery campaign is inferred from unrun input files.

Two generated source snapshots survive and were copied byte-for-byte to `scripts/kprt965_pilot_v1.cpp` and `scripts/kprt965_diagnostic_v2.cpp`; SOURCE_PROVENANCE records both SHA256 equalities. The final solver and original Python helper source files are absent. The unchanged final executable SHA256 is **e3aa27d45a98d94fabb2efd5b4d2e3bd4d4c14d6bd1db1ef103cd2cf203e409e**. Exact missing source bytes cannot be recovered under the task's summary-only access rule for the old executor log. The new resume wrapper and independent evaluator are explicitly new code; neither older snapshot is represented as the final source. Thus the binary result is completed, while exact final-source reproducibility remains limited by missing frozen data. No frozen solver setting was changed.

Compact receipts: [KP_RESULTS](../results/kp_redteam_965_20261103/KP_RESULTS.json), [PILOT_RUNGS](../results/kp_redteam_965_20261103/PILOT_RUNGS.json), [NULLS](../results/kp_redteam_965_20261103/NULLS.json), [SPEC_CHECK](../results/kp_redteam_965_20261103/SPEC_CHECK.json), [RECOUNT](../results/kp_redteam_965_20261103/RECOUNT.json), [SOURCE_PROVENANCE](../results/kp_redteam_965_20261103/SOURCE_PROVENANCE.json), [SHA_MANIFEST](../results/kp_redteam_965_20261103/SHA_MANIFEST.json).

Reproduce the recount with `~/eyeloop/venv/bin/python -B scripts/kprt965_recount.py`. The resumed call's exact command is in `scripts/kprt965_resume.py`; it deliberately refuses to overwrite its completed output. Ignored bulk data and executable bytes are committed by manifest, not redistributed. No Eye packet, private fixture, game data, long-job files or other process was accessed or changed.

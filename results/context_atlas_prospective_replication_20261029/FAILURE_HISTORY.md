# Development history

- The first fixture run failed because this run's manually transcribed score-file SHA-256 omitted `a2`. The actual digest agrees with the 214 pin. Corrected the transcription and reran the entire fixture suite: 32/32 pass.
- The first codec run failed after all trace/roundtrip checks because the harness unpacked a four-element cache tag as a pair. Corrected the harness and reran the complete suite: PASS.
- The initial authentication against 225's pre-census seal found the recorded post-seal change to `verify.py`. This is expected only in light of 225's OUTPUT_SEAL amendment; it is not silently treated as matching the original seal. The other 61 pinned items matched. No factory was imported.
- The first step 258 delivery stopped prematurely after these initial checks and was pushed as an incomplete report in commit `55b252b5`. The owner directed continuation; subsequent code, gates and cohorts were developed and run in this same task without treating the initial stop as an external blocker. Its historical commit remains intact.

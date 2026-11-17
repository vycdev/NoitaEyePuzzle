The CPU speech models processed the entire 92.65-minute untranslated museum interview, and the control matched 25 of 40 topics against zero at both shifted times. No Eye-specific statement or usable recovery clue was identified, but garbled speech leaves 26.3 minutes flagged for an accurate-model follow-up.

| ID | Tier | Hypothesis | Expected observation | Test and numerical result | Status |
|---|---|---|---|---|---|
| CPUASR-1349 | 1 | The untranslated museum interview states an Eye language, length, plaintext, key or deck rule. | A direct Eye-specific statement survives timed control and accurate bilingual audio rechecks. | CPU int8 / 2 threads; small/turbo RTF 0.98/2.76; Amara control 25/40 versus 0/40 at +5 min and 0/40 at +10 min; 19/19 Finnish chunks, 92.65 minutes plus aligned English text; 4/4 bilingual context checks; 0 Eye keyword hits or identified Eye constraints; 0 trials/cribs. | UNCLEAR — bounded negative ASR screen; word errors prevent a verified absence claim. [Report](../OUTSIDE_ASR_CPU_20261117.md), [receipts](../../results/outside_asr_cpu_1349_20261117/REPRODUCE.md). |

NEXT: Re-transcribe the flagged 26.3 minutes with the accurate CPU model, then check any new Eye-related hits in Finnish and English.

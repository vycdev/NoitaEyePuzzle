# Sealed 83-card practice with hidden letters · Step 1721

**The sealed panel was deferred at the four-hour time limit.** The six-case forecast needed 4 hours 38 minutes with the closeout reserve, about 41 minutes more than remained. All four plant grades and both shuffle outcomes are unmeasured. No new text was recovered. [Admission forecast](../results/sealedhidden83_1721_20261124/STAGE1_FORECAST.json)

The run started at 07:14:33 UTC with about 149 GiB free. A fresh 83-card practice puzzle and the archived step 1720 English witness each reproduced all nine messages exactly in forward, decode and reverse checks. Both had 960 supplied letters and 67 hidden letters. The archive also matched the recorded witness and text hashes. The checks took 3.71 CPU seconds and peaked at 165 MiB in the controller. No solver workers ran. [Replay checks](../results/sealedhidden83_1721_20261124/STAGE0.json)

| Forecast component | CPU seconds | Projected awake minutes on two workers |
| --- | ---: | ---: |
| All 96 proposal starts | 15,879.46 | 173.4 |
| Full reading allowance on six cases | 9,000 | 75.0 |
| Closeout reserve | — | 30.0 |
| Total | 24,879.46 | 278.4 |

The proposal estimate uses step 1720's actual 16-start costs of 2,778.62 CPU seconds for English and 2,514.53 for Finnish. Those costs are counted three times per language. The 28 newly timed step 1720 proposal workers took 1.31 awake seconds per CPU second, with a peak of 193 MiB. The reading estimate assumes both workers get a full CPU second each awake second. Drawing and sealing the packets would add to this forecast. [Step 1720 proposal timings](../results/hidden83_1720_20261124/STAGE2.json)

The planned test used two fresh plants and one matched shuffle per language. It called for all 16 starts at up to 420 CPU seconds each, selected by supplied-letter replay, then smoothing loss, then start index. The reading sequence was exact repair, one v2 reranking pass, another exact repair and the ranked search if still unresolved. Each repair had a 360-CPU-second cap within a 1,500-CPU-second total allowance. Planned hard child memory limits were 5 GiB generally and 4.5 GiB for ranked search. The pass rule required at least three plants at 98% or more correct, every difference certified by exact legal replay of all nine messages, and two silent shuffles. The time check stopped the run before a freeze push, a sealed draw or any search. [Planned settings](../results/sealedhidden83_1721_20261124/STAGE1_FORECAST.json)

The fresh control packet and its known key are retained in `generated/sealedhidden83_1721/`, about 54 KiB combined. The run produced no sealed packets, answers, decisions or selected proposals for the later ladder. [Closeout and retained files](../results/sealedhidden83_1721_20261124/CLOSEOUT.json)

Initial file discovery enumerated filenames across `results/`. Subsequent reads used exact paths, and the private fixture was untouched.

NEXT: Run the full six-case 960-letter panel in a five-and-a-half-hour awake window with the same solver budgets and hard memory limits.

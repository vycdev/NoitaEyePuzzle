# W028 — Measure false acceptance with hidden word cuts (Codex worker, GPT-6.2 Sol, 2026-12-03 08:43:07–08:49:43 UTC)

## Result

We compared known word cuts with score-maximizing cuts on English and Finnish Kalevala excerpts and matched letter shuffles.
Hiding cuts raised the raw scores of the shuffled strings. After separate calibration, each arm still accepted zero of 50 validation shuffles in each language.
Validation retention of natural text differed by four percentage points in English and zero in Finnish, so the comparison met the retention rule and missed the inflation rule in both languages.
The result applies to this scorer and the letter-shuffle control. Its behavior on wrong-key readings remains open.

## Test as fixed before running

Protocol recorded at 2026-12-03 08:44:36 UTC. Inputs are the local Gutenberg files `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`. I2249-8 is marked unrun in `notes/IDEAS.md`. The research-map entry `recency-lexical-selection-diagnostic` maximized over cuts when reranking 40 published candidates with known answers included. `notes/SALAD_JUDGE_20261105.md` tested other models against several salad generators and stopped at calibration. Neither tested the paired change in held-out false acceptance from hiding cuts under separately calibrated thresholds. Their scorers use different probability models, so this test implements the small shared unigram scorer directly.

Use the body between each book's Gutenberg START and END lines. Normalize NFC, uppercase, and take maximal runs of `A–ZÅÄÖ` as words in both books. Split at the last whole-word boundary at or before half the normalized letters. Train on all words before that split. Add one to each of the 29 character counts. The word vocabulary is the set of observed training words plus a reserved `UNK`, with add-one probabilities and no observed `UNK` events. For an unseen word of length ℓ use `P(UNK) × .2 × .8^(ℓ−1) × ∏ P(letter)`. A seen word uses its smoothed word probability. The geometric prior has mean five and the 20-letter parse limit does not renormalize it.

Scan forward from the split for the first 100 disjoint whole-word windows per book. Process runs of words no longer than 20 letters separately. For accepted window index `i` starting at zero, target `98 + ((17 × i) mod 39)` letters. From the current word, choose the whole-word endpoint in [98, 136] closest to the target, breaking ties toward the shorter window. Resume at the next word. If a run ends before another window fits, skip its remaining words and the long word that separated it from the next run. Report selected length and training vocabulary coverage, and any material skipped before the 100th window. Windows 1–50 calibrate and 51–100 validate in each book. For each window make one ordinary within-window letter shuffle with Python `random.Random`, using seed 280285186 for English and 280287000 for Finnish. The same shuffled letters are scored in both arms. The supplied-cut arm uses the original word lengths on the shuffled string, preserving the original cut positions.

The supplied arm sums token log probabilities on the supplied cuts. The hidden arm uses exact dynamic programming to maximize the same sum over all complete splits into 1–20-letter tokens, with a shorter final token preferred at each step when scores tie. Both scores use natural logs divided by letter count. The menu is two languages by two arms, with one contrast and one operating point fixed per language. Each arm's threshold is the 40th-highest of its 50 calibration natural-text scores. Accept scores at or above the threshold, report ties and actual retention, and carry the thresholds unchanged to validation. Shuffle scores do not set thresholds. Count the paired acceptance outcomes and report median raw score gain from optimized cuts for natural windows and salads. Read the highest hidden-scored validation salad and the lowest hidden-scored retained natural window in each language, in both parses, for illustration only. Use earliest index for score ties in those selections.

Award SIGNAL only if validation natural-text retention differs by at most 10 percentage points between arms and hidden-cut salad acceptance is at least 15 points higher in **both** languages. With 50 validation windows per class, those bounds are at most five retained texts apart and at least eight extra accepted salads. Award NOTHING if retention is comparable in both and neither meets the inflation bound. Award UNCLEAR for mixed language outcomes or noncomparable retention. Scores measure acceptance under this rule. This is a public-text control experiment with no Eye inputs or owner recovery-gate trial.

## What was run

Run `python3 scripts/work/W028/hidden_cuts.py` from the repository root. Python 3.9.6 completed the run in 4.07 seconds in one process. It scored 200 natural windows and 200 matched shuffles, each in both arms, for 800 scores. A 98-letter string permits about 1.58 × 10²⁹ complete hidden parses under the token limit, rising to 4.36 × 10⁴⁰ at 136 letters. The dynamic program scores the best parse without enumerating these layouts.

The implementation matched exhaustive split enumeration on all 126 binary strings of lengths one through six. It also checked the smoothing formula on hand-counted tokens, the cutoff on a tied fixture, and the 20-letter parse limit. Every shuffle preserved its source letter histogram and supplied cut lengths, and all 400 optimized scores equaled or exceeded their supplied-cut scores. A separate recount of the saved receipt reproduced all 800 accept/reject decisions and the validation pair counts. The receipt includes input hashes, thresholds, training and token coverage counts, and per-window scores. [Paired scores](../../results/work/W028/paired_scores.json)

| Book | Training words | Training letters | Training types | Calibration letters per window | Validation letters per window |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 71,107 | 321,521 | 6,658 | 98–135 | 98–136 |
| Finnish | 34,169 | 226,483 | 12,555 | 98–135 | 99–136 |

The selection skipped zero long words and zero short tails in the sampled portion of either book. None of the 200 shuffles reproduced its source string.

## Results

| Language | Cuts | Threshold (nats/letter) | Calibration natural retained | Calibration salads accepted | Validation natural retained | Validation salads accepted |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| English | Supplied | −2.062037 | 40/50 | 0/50 | 37/50 | 0/50 |
| English | Hidden | −1.897671 | 40/50 | 0/50 | 35/50 | 0/50 |
| Finnish | Supplied | −3.160206 | 40/50 | 0/50 | 34/50 | 0/50 |
| Finnish | Hidden | −2.602660 | 40/50 | 0/50 | 34/50 | 0/50 |

Each threshold had exactly one calibration natural window tied at the cutoff, with 39 above and ten below. No calibration salads or validation strings tied a cutoff. Among validation natural windows, English had 33 accepted by both arms, four by supplied cuts alone, two by hidden cuts alone, and 11 by neither. The Finnish counts were 31, three, three, and 13. Both arms rejected all 50 validation salads in each language. The hidden-minus-supplied change in salad acceptance was zero points in both languages, below the required 15 points.

| Validation book | Median gain, natural (nats/letter) | Median gain, salad (nats/letter) | Natural letters in dictionary tokens, supplied → hidden | Salad letters in dictionary tokens, supplied → hidden | Exact natural cuts |
| --- | ---: | ---: | --- | --- | ---: |
| English | +0.0520 | +2.0891 | 5,310 → 5,550 of 5,830 | 113 → 421 of 5,830 | 9/50 |
| Finnish | +0.4502 | +1.1874 | 3,003 → 4,059 of 5,835 | 29 → 353 of 5,835 | 1/50 |

The best hidden-cut salad in each language still fell below its threshold by 1.5967 nats per letter in English and 0.7917 in Finnish. I read both parses of these salads (English window 91 and Finnish window 58). Each hidden parse contained four dictionary tokens covering 11 letters amid incoherent letter runs. I also read both parses of the lowest-scoring retained natural windows (English 94 and Finnish 54). The English parse split `CREVICE` into `CREV ICE`, and the Finnish parse rendered `NOSTAJASI YLPEÄ YLENTÄJÄSI` as `NOSTA JA SIYLPEÄYLENTÄJÄSI`. The positive controls show that acceptance can survive incorrect boundaries. Eye data were outside the input set.

## Limits

There was one book per language, with training and validation drawn from different parts of the same book. The comparison covers one ordinary letter shuffle per window and one calibrated operating point. Preserved letter sequences, optimized wrong readings and cross-book transfer remain untested. The zero counts describe these sampled controls. No candidate plaintext or cipher key was tested.

## Next

Repeat with shuffles that preserve the directed letter-bigram counts and the first and last letters. Keep these cut and threshold rules fixed, and report how often the shuffle reproduces its source. About 45 minutes.

WORK_SUMMARY id=W028 verdict=NOTHING readable=no gate=none eye_data=no minutes=7

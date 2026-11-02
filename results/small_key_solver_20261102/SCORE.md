# Frozen whole-packet B2 score, step898

Frozen before pilot plant generation. Higher is better. The statistic is the sum of 1,000 conditional natural-log 4-gram probabilities (positions3 onward in each body), with the three-letter context reset per body. Every one of the1,027 characters must first decode at a legal reader; otherwise the key score is minus infinity. First-three characters in each body have constant omitted contributions. No per-window floor is used.

Training books: English Gutenberg1400/1342; Finnish11940/13920. Every natural plant comes from disjoint books1661/10481. Text is lowercased, non-alphabet runs become a single space; A27 uses a–z/space, A30 a–z/äöå/space. No Finnish folding. Backoff uses unigram add.1 and context mass10 recursively through order4.

Thresholds are the minimum whole-message score among256 calibration passages per language (book interval20–45%). False rejection is measured afterward on512 held-out passages per language (45–85%). Passage sampling overlaps within a book; these are empirical, book-conditional rates, not independent-population bounds. Plants use0–20%; gate plants85–100%. No training book is a plant book.

|A|Threshold|Held-out rejected/512|Observed FRR|
|---:|---:|---:|---:|
|27|-1877.481642739|0|0.000000|
|30|-1848.161203425|1|0.001953|

Exact pruning: all future log probabilities are <=0. A partial sum below the whole-message threshold cannot recover; prune only under that admissible bound. The initial four-output bank test is also exact. Calibration null searches disable score pruning to measure best below-threshold legal scores. Pilot plants and every gate record use the frozen threshold bound. Pilot nulls also disable score pruning to report exact best legal scores below the floor.

Reduced width: supply keyword positions0–3, enumerate positions4–5 plus all affine choices; generate only stable column orders compatible with the supplied symbols. Width-five positive controls completed below180 seconds, but the first NONE control took76 seconds because its six unique warmup tests left3,252 label candidates. Before pilot generation, width was reduced to two to make the full null calibration reachable under the60-minute aggregate cap. The one completed width-five null crossed the unchanged threshold and is preserved separately, with no credit in the fresh width-two calibration. Counts distinguish4,900,320 route/affine prefilter checks from complete keyword evaluations; nominal key tuples eliminated by a proof are not passed off as decoded keys per second.

|A|Null family|Count|Legal complete best keys|Best score|Above floor|Largest margin|
|---:|---|---:|---:|---:|---:|---:|
|27|NONE|256|256|-1404.1048581339207|256|473.3767846045796|
|27|759|256|0|−∞|0|−∞|
|27|UNIFORM|256|0|−∞|0|−∞|
|30|NONE|256|256|-1480.1773592406796|256|367.98384418408455|
|30|759|256|0|−∞|0|−∞|
|30|UNIFORM|256|0|−∞|0|−∞|

Nulls:512 per family (256 per alphabet),1,536 total. NONE uses the read-only881 NONE_0 synthetic geometry and the unchanged75932-sweep 4-gram Gibbs generator, encoded by fresh uniform B2 keys. Supplied symbols are its own generating word[0:4], a deliberately reachable control. The759 output kernel is copied unchanged, with896’s opening/fork masks and committed881 detector; it preserves per-body histograms and selected copy maps. Uniform strings have no adjacent repeats.759/uniform receive paired/random word[0:4]; all search choices match the pilot. NONE is valid B2 on a language-generated source, so a language-only score need not distinguish it from a plant: any threshold crossing still triggers the stipulated LANGUAGE_FAILS rule.

Choices with Eye facts exposed: model B2 and public bank,83-cycle, delayed3 interface, six-symbol word, lengths and A27/A30, nine reset bodies, inherited759 opening/detector thresholds, whole-message statistic, external public-book split, the measured width-five benchmark, resized width-two pilot and exact warmup filter. No raw Eye data was read or fitted. There is no family-weight movement.

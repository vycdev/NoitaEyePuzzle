# Step 2249 — verbatim quotations behind the note

Short excerpts only, each with the locus used in `notes/gather/GATHER_2249.md`. Ellipses mark omitted words;
nothing else is altered. Superscripts lost in PDF text extraction are restored in brackets.

## S2249-1 · Ganesan and Sherman, *An Empirical Study* (1994)

* §4.1, on the cross-over: "Even for the short string length n = 8 at critical level 0.001, [χ²] achieved a
  reasonably high power of over 0.79."
* §4.1, on saturation: "But for each critical level and for all sufficiently long strings (n ≥ 1024), all
  statistics performed indistinguishably with perfect power."
* §4.2, on the IC: "However, since the condition μx ≥ 5 is satisfied only when N ≥ 86, we do not recommend
  using a standard normal interpretation of IC* for short strings."
* §2, on the IC's null: "Good and his colleagues present experimental evidence that, when applied to uniform
  noise and when N ≪ m²/12 (for us, m²/12 = 27/12 ~ 61), the statistic IC* = N(N−1)IC/2 has an approximately
  Poisson distribution…" [the printed m² value is 27² = 729, so m²/12 ≈ 61]
* §3.4: "we work only with strings of three fixed lengths: 2⁴ = 16, 2⁷ = 128, 2¹⁰ = 1,024."
* §4.4: "our power calculations seem somewhat pessimistic in comparison to the experience of Baldwin and
  Sherman."
* §4.1 (the missing calibration): "We also computed observed powers for distinguishing 0th-order BCa from
  1st-order BCa (see Figure 16 and Table 4 from our technical report)."

## The 1993 guide (already credited, S2158-32), quoted as background only

* §2: "Unfortunately, Sinkov neither explains the theoretical underpinnings of this intuitive statistic,
  characterizes its distribution, nor gives a decision procedure for accepting or rejecting candidate
  plaintexts on the basis of their S1 values."

## S2249-2 · Cavnar and Trenkle (1994)

* §4.1: "The classification procedure works a little better for longer articles, but not quite as much as we
  expected."
* §4.1: "Overall, the system yielded its best performance at a profile length of 400 N-grams."
* §4.1: "In mixed language situations, this system, which used a forced choice selection, had no good
  mechanism for dealing with two language profiles with very similar distance measures…"

## S2249-3 · Vatanen, Väyrynen and Virpioja (2010)

* §6: "our experiments confirmed that the identification of short text segments is not a solved problem."
* §6: "With additive smoothing the accuracy has a peak at maximum n-gram length n = 3 and drops dramatically
  with longer n-grams."
* §3.2: "We do not restrict the test samples to whole words—they are chosen randomly regardless of the word
  boundaries."

## S2249-4 · Jauhiainen et al. (2019)

* §10.7: "Mandl et al. (2006) tested four different classification methods, and found that all have
  substantially lower accuracy when applied to texts of 25 characters compared with texts of 125 characters."
* §10.10: "classifiers without an 'unknown' facility are forced to pick a language for each document, and in
  the case of unseen languages, the choice may be arbitrary and unpredictable."
* §10.7: "Other research has shown that LI results do not trivially generalize across domains."
* §6.6: "the out-of-place method achieved an F-score of 95% for 35-character test documents."

## S2249-5 · Baldwin and Lui (2010)

* §7.3: "WIKIPEDIA shows a pseudo-logarithmic growth in Fµ (= Pµ = Rµ) as the test document size increases."
* §7.3: "the equivalent graph for EUROGOV displays a curious effect: Fµ drops off as the test documents get
  longer."
* §8: "the task becomes much harder for larger numbers of languages, shorter documents and greater class
  skew."

## S2249-6 · Jurafsky and Martin, ch. 3

* §3.3: "And the perplexity of two language models is only comparable if they use identical vocabularies."
* §3.2: "we only want to run our model on the test set once, or a very few number of times".
* §3.6.1: "The sharp change occurs because too much probability mass is moved to all the zeros."
* §3.6.2: add-k "still doesn't work well for language modeling, generating counts with poor variances and
  often inappropriate discounts (Gale and Church, 1994)."

## S2249-7 · Elworthy (1999)

* §2.1: "the low value for this language aL(l) is then compared against the high value aH(l′) for the next
  best language l′, and if aL(l) exceeds aH(l′) language l is output and the algorithm halts."
* §3: "The longest time to convergence was 153 shape tokens."
* §3.1: "The figures for the activation threshold were determined by experimenting on the data. An
  interesting area for further work would be to put this aspect of the procedure on a sounder theoretical
  basis".

## S2249-8 · Lui and Baldwin (2012)

* §5.3: "The size of the input text is known to play a significant role in the accuracy of automatic language
  identification, with accuracy decreasing on shorter input documents (Cavnar and Trenkle, 1994; Sibun and
  Reynar, 1996; Baldwin and Lui, 2010)."
* §5.3: "In our experiments, the accuracy of TextCat is much lower (0.654). This is because Carter et al.
  constrained TextCat to output only the set of 5 languages they considered."

## Continuation session quotations

* **S2249-9** §4.2: "The F1-score of 99.5 is achieved at 60 characters, while Brown's method achieved it at
  90 characters and the method of Vatanen et al. (2010) at more than 100 characters… The method of Vatanen et
  al. (2010) performs better than the HeLI method when the length of the mystery text is 20 characters or
  less." §3: "The test samples are of 19 different sizes ranging from 5 to 150 characters. Each language and
  size pair has 1,000 random (some can be identical) test samples. The full test set comprises of around 5.4
  [million samples]." §3 on contamination control: "every test corpus was divided into 30 character chunks and
  any lines including these chunks in the corresponding training corpus were removed."
* **S2249-9** Table 2 (characters needed for 100.0% recall, dash = not reached by 150): `Danish dan 150 – – – –
  100 –`; `T. Enets enh 150 80 – 70 – – 45`; `Tumbuka tum – – – 90 150 150 –`; `Votic vot – – – 150 – 100 –`.
* **S2249-10** §4.1: "the only clear breakdown happens at 10 utterances or characters per language"; "Having
  access to 100 characters performs on-par for 1,000 characters for most setups". §5.1: "Textcat obtains 94.5%
  of the performance of GLOT500, with only 0.01 % of the weights".
* **S2249-11** §3: "gibberish documents vary widely in their statistical properties, but are capable of
  replicating the properties of meaningful text across every variable tested (36 probable, 6 plausible)"; "a
  random forest … identified all five samples in our VMS corpus as more closely resembling gibberish than
  meaningful text, albeit with low confidence". §2: "randomized 200-word excerpts … mean value over 100
  iterations". Abstract: "our writing samples are too short to test whether the higher-level structure of VMS
  pages and quires could also be produced by gibberish."
* **S2249-13** §2: "for np = 0.1 and n = 100, using the normal distribution overestimates the significance of
  one or more occurrences by a factor of 40, while for np = 0.01, using the normal distribution overestimates
  the significance by about 4 × 10²⁰." §3: "-2 log λ will be χ² distributed with one degree of freedom"; the
  normal form "is a good approximation of -2 log λ when np(1 - p) is more than roughly 5".
* **S2249-14** §4.2: "Our overall accuracy is better than 90%, while the accuracy for individual languages
  varies between 100% and 75%, with an outlier of 44% for Czech/Slovak"; "nine of the ten classification errors
  are within that [Romance] language family"; "the only error in either language is the categorization of one
  Afrikaans document as Dutch".
* **S2249-15** §5: "Fast-DetectGPT achieves a recall of 87% for machine-generated texts with only 1%
  misclassification of human-written text"; "When the tolerance for false positives increases to 10%, the
  recall reaches 98%"; on truncation, "DetectGPT experiences an increase at the beginning followed by an
  unexpected decrease when the passage length exceeds 90 words".
* **S2249-16** Experiment I: "It becomes quite obvious that samples shorter than 5000 words provide a poor
  'guessing'… Below the size of 3000 words, the obtained results are simply disastrous." The critical point
  "could be found between 5000 and 10000 words per sample (and there was no significant difference between
  inflected and non-inflected languages)"; Latin prose "some 2500 words".
* Background (not counted): Zampieri et al. 2014, §1: "The best system obtained 95.7% average accuracy"; Porta
  and Sancho 2014, Table 1, cross-validated F by variety: en-GB 0.575, en-US 0.761; bs/hr/sr 0.909/0.932/0.941.

## Third session

### S2249-19 · Clark et al., *All That's "Human" Is Not Gold* (2021)

* §2.4: "evaluators choosing between human- and GPT3-generated text only guessed correctly 49.9% of the time".
* §2.4: "This remains the case regardless of text domain; we failed to find any evidence that evaluators'
  accuracy on any one domain for GPT3 differs from the overall GPT3 accuracy of ≈50%."
* §2.4: "the reasons evaluators gave for their answers often contradicted each other."
* §4: "none of our three training methods significantly improved evaluators' ability to detect
  machine-generated text reliably across text domains".

### S2249-20 · Guo et al., *On Calibration of Modern Neural Networks* (2017)

* §3, after Fig. 2: "During training, after the model is able to correctly classify (almost) all training
  samples, NLL can be further minimized by increasing the confidence of predictions."
* §1: "the average confidence of the ResNet is substantially higher than its accuracy."

### S2249-21 · McLaren et al., *Calibration Approaches for Language Detection* (2017)

* §4: "we focus on Cllr to measure both discriminative power and calibration performance, thus avoiding the
  need to define cost parameters and a detection threshold for a particular application."
* §5.1: "on the held-out BABEL dataset, BC did not maintain its gain over MC".
* §3 (opening): multi-class calibration "assumes exhaustive language detectors covering the entire language
  space of deployment".

### S2249-22 · Malmasi, *Open-Set Language Identification* (2017)

* Abstract: "Using a dataset of 10 languages from different writing systems, we train a One-Class Support
  Vector Machine using only a monolingual corpus for each language… we achieve an average F-score of $0.99$".
* §5: "The test set consists of the remaining 10% of the positive instances (3,200 sentences) as well as all
  instances from the other 9 classes (288,000 sentences)."

### S2249-23 · van Leeuwen and Brümmer (2007)

* §3.4: "The reference detector which does not process the input speech has Cllr = 1 and therefore extracts 0
  bits of information from every trial."
* §3.4: "In this case it is therefore detrimental to use the detector… because one could do better by just
  using the reference detector."
* §3.3: "The warping function should correct only the form (calibration) of the output, but not the content
  (discriminative ability) of the score."

### S2249-24 · Hendrycks and Gimpel (2017), background

* §1: "random Gaussian noise fed into an MNIST image classifier gives a 'prediction confidence' or predicted
  class probability of 91%".
* §1: "capturing prediction probability statistics about correct or in-sample examples is often sufficient for
  detecting whether an example is in error or abnormal, even though the prediction probability viewed in
  isolation can be misleading."

### S2249-25 · Angelopoulos and Bates (2022)

* §2: "although the guarantee always holds, the usefulness of the prediction sets is primarily determined by
  the score function."
* §4.4: "choosing a calibration set of size n = 1000 is sufficient for most purposes."

### S2249-26 · NIST SP 800-22 Rev. 1a

* §5: "for a level of 0.001, a sample should have at least 1000 sequences. Ideally, many distinct samples
  should be analyzed."
* §5: "If a sample of only 100 sequences is selected, it would be rare to observe a rejection."
* §4.2.1: the acceptable interval ".99 ± 3 √(.99(.01)/1000) = .99 ± 0.0094392".

### S2249-27 · Kirchenbauer et al. (2023)

* §4.1: "Suppose we choose to reject the null hypothesis if z > 4. In this case, the probability of a false
  positive is 3 × 10⁻⁵… we will detect any watermarked sequence with 16 or more tokens".
* §6: "the primary source of type-II errors is low entropy sequences".

### S2249-28 · McKay, Bar-Natan, Bar-Hillel and Kalai, *Solving the Bible Code Puzzle* (1999)

* §6: "the new set of appellations produces a 'significance level' of one in a million when tested in the
  initial 78,064 letters (the length of Genesis) of a Hebrew translation of Tolstoy's War and Peace, and
  produces an uninteresting result in Genesis."
* §12: "The solution to the puzzle lies in considering, not fitting of the tests to the data, but fitting of
  the data to the tests."
* §12: "our most telling evidence against the 'codes' is that we cannot find them."
* §3: "Using 200 million random permutations, we estimate the permutation ranks for P2 and P4 to be about
  1.9 × 10⁻⁶ and 6.8 × 10⁻⁷, respectively."

## Fourth session quotes (verbatim, from the objects above)

* **S2249-29** (MFL test, ch. 1): "For English take ETOANIRSHD that make up 73.9% of an average English text
  but only 10/26 ≈38.5% of a random text." … "Then (in the long run) we'll miss 2.4% of all true plaintexts …
  On the other hand we'll discard only 67.1% of all random strings and erroneously keep 32.9% of them." …
  "the predictive value of the decision 'English' is about 75% ≈976/1305. That means that if we pick up texts
  (of length 10) with a score of at least 5, then (in the long run) one out of four selected texts will be
  random." … "The power calculations for the tests—not the tests themselves!—relied on the independency of the
  letters in a string. This assumption is clearly false for natural languages." … "The empirical values amount
  to a power of 68% (instead of 67%) and a predictive value of 75% (75%)." … "she wants to bound the number of
  missed true plaintexts at a very low level—a missed plaintext renders the complete cryptanalysis obsolete."
* **S2249-30** (pygarble benchmark): "Its only junk is random lower-case strings, which are easier than real
  junk." … "The file has no clean rows, so it measures only the capture rate: the share of rows a method flags.
  It says nothing about false positives." … "Long documents are not measured." … "26.4 percent of the tweets
  carry mojibake from emoji decoded with the wrong encoding, and the dataset labels them clean."
* **S2249-31** (Nostril README): "A vexing result is that this system does more poorly on supposedly 'random'
  strings typed by a human. I hypothesize this is because those strings may be less random than they seem: if
  someone is asked to type junk at random on a QWERTY keyboard, they are likely to use a lot of characters from
  the home row (a-s-d-f-g-h-j-k-l), and those actually turn out to be rather common in English words." …
  "the algorithm does not perform well on very short text, and by default Nostril imposes a lower length limit
  of 6 characters".

## Fifth session (2026-12-02 09:26–09:56 UTC)

* **S2249-32** (Toftrup et al. 2021): "Following Apple, we trim strings to 50 characters per sample, with all
  samples starting at the beginning of a word, and remove special characters." … "Following Apple (2019), we
  evaluate on strings of 10 characters. We test all models on the same strings." … "The sizeable jump indicates
  that, even when the models are wrong, the correct answer is usually among the top three." …
  "There is intense confusion between highly similar languages. We observe three large clusters of confused
  languages: Romance (ca, es, fr, it, pt, ro), West Germanic (de, en, nl), and languages of Northern Europe
  (da, no, sv)." Table 1 (UD): LSTM acc@1 86.93, acc@3 96.07; langid.py 61.73 / 82.83. Table 2 (OpenSubtitles):
  LSTM 91.37 / 98.14; langid.py 53.47 / 76.30. Language list footnote 2 includes Finnish (fi), Estonian (et),
  Hungarian (hu).
* **S2249-33** (Apple 2019): "In a typical set-up, we design such an LID system for K=20 Latin script languages.
  The character inventory consists of around M=250 characters." … "We didn't gain any additional accuracy
  beyond the first 50 characters of a sequence." … "For such short strings of only 10-50 characters, past
  n-gram approaches based on cumulative frequency addition tend to fall short of accuracy requirements."
* **S2249-34** (Jauhiainen et al. 2022): "The annotation 'xxx' was also used if it was impossible to determine
  the language because the sentence contained only non-linguistic contents such as severe OCR errors or
  numbers." Table 4 (NLF development set): Finnish 88.71/97.43/92.86 without and 91.35/95.41/93.34 with dialect
  models; Unknown (xxx) 28.70 recall, 99.18 precision; German precision 45.59. Table 5 (Suomi24 development
  set): Finnish 95.95/99.66/97.77 and 98.27/99.23/98.75; Unknown 34.23/100.0. "Using the additional models for
  Finnish, the overall micro F1 score for the NLF test set was 87.11 and 97.60 for the Suomi24 test set."
  … "Of the 75 incorrectly identified Finnish sentences, eight were identified as Karelian, six as Ingrian,
  and five as Estonian." … "As the Ingrian training corpus contained only 582 words, any word seen in the
  Ingrian training corpus is also heavily scored as Ingrian in the mystery text." … "HeLI-OTS uses spaces in
  word tokenization and gives each word equal value, which leads to parts of words being treated as words and
  thus into erroneous identifications."

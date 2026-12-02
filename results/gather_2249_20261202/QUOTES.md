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

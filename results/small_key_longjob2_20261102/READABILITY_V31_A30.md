# Frozen Finnish READABILITY_V31_A30 — step918

# Finnish readability v3.1 design — declared before fresh calibration

Entered only after the A27 request was written at2026-11-02T16:05:14Z. A27 v3, GATE.md, every requested-job source/dependency and its ignored progress remain unchanged. This separate A30-only family may fail; no H/validation result changes a threshold or receives a second grading. Stage cap80awake minutes and15numerical machine minutes, within step918's4hours/50machine minutes.

Keep904 A30 four-gram floor and unigram+2*OOV ceiling unchanged. Retain917 body resets, closed-word edge-fragment convention, repeated-trigram cap and ascending-pair cap, recalibrating those two caps as max fresh C natural+.05 and+.10 respectively (ascending at most1). Replace A30's v3 whole-word-only order floor with a finite mixture of that same T-only whole-word LLR and a T-only morphological token-tag bigram LLR. For each tag mapping use exactly917's smoothed p(v), p(v|u), log ratio and per-pair average, on within-book T transitions, body reset and complete words. Mappings: suffix last2; suffix last3; hybrid last2 with exact T words having count>=20; hybrid last3 with exact T words having count>=20. Namespace tags as W:word and S:ending. Morphological smoothing alpha in{1,10,100}; whole-word alpha in{1,10,100}; mixture score=whole_word_llr+beta*morph_llr for beta in{0,.5,1,2,4}. These proxies encode sequence constraints over endings/function words; they do not claim linguistic parsing.

Add a closed numeral lexicon and cap the fraction of complete tokens classified numeric. The finite code-defined lexicon contains cardinal0..999 with ordinary Finnish concatenated tens/hundreds, ordinal1..99, explicit cardinal/ordinal roots for thousand/million, and inflections formed by appending the finite suffix list in finnish918.py to each lexicon entry. Include separately listed common irregular stems/case forms. No H word is ever added. Numeral cap in{.05,.10,.15,.20,.30}. The exact lexicon generation code and its generated set hash are frozen before H. This is a finite operational list, not a complete Finnish morphology claim.

Fresh C uses384 packets of each mandatory class on unchanged917 framing/generators: natural alternates902 C books13593,13580,12612; Gibbs NONE, WORD_SALAD, DICTIONARY, REFRAIN and NUMBERS use the unchanged T sources13662,13691. Seeds918800000+10000*class_index+i, with class order NATURAL,NONE,WORD_SALAD,DICTIONARY,REFRAIN,NUMBERS,MARKOV. No917 C windows are deliberately replayed; incidental overlap within books is possible. For each mixture derive a lower order threshold from sorted natural-C order statistic index floor(q*384), q in{0,.005,.01}, minus margin in{0,.05,.10,.25}. Combine all finite grid choices. Prefer candidates with at most7/384 natural rejections (<=2%), then minimum total mandatory adversary acceptance, then minimum natural rejection count, then widest margin, then beta smallest, mapping listed order, smoothing listed order, quantile smallest and numeral cap largest. If no candidate meets natural-C allowance, select fewest natural rejections first and record the calibration failure. Save the full grid under generated/ and its SHA256; commit compact counts/selected rule. No H/P tuning or book replacement.

Freeze READABILITY_V31_A30.md with SHA256, code/model/source pins and selected settings before any new H or validation scoring. H has512 each of natural,NONE,WORD_SALAD,DICTIONARY,REFRAIN,NUMBERS and report-only MARKOV, seeds918900000+10000*class_index+i. Natural alternates two preselected new public-domain downloads: Project Gutenberg13663 Papin rouva and10863 Juha, both Finnish prose by Juhani Aho. They are disjoint from T,C,917 H={11295,13140}, all A30 plant books={10492,13173}, and all A27 plants. Provision via public no-login Gutenberg plain-text URLs; pin raw and normalized hashes. If source generation cannot finish, record the exact construction error; do not replace the book based on outcomes. Other H classes use unchanged T-trained/structured generators and the same framing. All packets must satisfy the exact lengths, opening equalities and first-fork inequalities. Natural additionally retains917's no incidental24-copy rule.

Mandatory H limits are<=10/512 natural rejections (<=2%), <=1/512 accepted salad, exactly0/512 Gibbs, and <=1/512 each dictionary, refrain, numbers. Markov acceptance is report-only. Validation requires>=63/64 A30 plants retained. The supplied904 PRUNE_CONTROLS.json actually has64 total records split32A27+32A30, not64 A30 records. Build a documented64-A30 extension using exactly904's generator and indices0..63, force A30, seed904300000+i and P book[ (i//2)%2 ]; the32 odd indices replay its existing A30 ciphertext commitments exactly, and32 even indices fill the missing A30 half without inspecting outcomes. Report existing32 and added32 separately. Key sampling remains Random(seed+1000). Preserve the historical joint63/64 result without relabelling it A30-only. Independent physical encryption/decryption checks the64 source/key witnesses; this is scorer retention, not unknown-key search or owner-gate credit.

Label A30_RULE_READY only if every mandatory H limit AND64-A30 retention holds; otherwise A30_RULE_FAILS with failing classes and cause. The requested A27 job proceeds independently, and no A30 recovery job is requested here.

## Frozen A30 settings

{
  "base904": {
    "NONE_accepted": 0,
    "allowed_rejections": 0,
    "candidate": {
      "base": "unigram_cost",
      "gamma": 2.0,
      "name": "unigram_plus2_oov",
      "ratio": false
    },
    "natural_rejections": 0,
    "ngram_floor": -1987.1203090223626,
    "order": 0,
    "word_ceiling": 1860.125972130717
  },
  "numeral_lexicon_entries": 25220,
  "numeral_lexicon_sha256": "bfe9f63497b6c5b8478c063224d9700228d215dfb71f778f9e0f82b4df856001",
  "selected": {
    "accepted": {
      "DICTIONARY": 0,
      "NATURAL": 380,
      "NONE": 0,
      "NUMBERS": 0,
      "REFRAIN": 0,
      "WORD_SALAD": 0
    },
    "natural_rejected": 4,
    "rule": {
      "ascending_ceiling": 0.7201550387596899,
      "beta": 4.0,
      "margin": 0.25,
      "morph_alpha": 100.0,
      "numeric_cap": 0.3,
      "order_floor": -3.737260041482157,
      "quantile": 0.005,
      "repeat_ceiling": 0.07290076335877863,
      "tag_mode": "H3",
      "word_alpha": 1.0
    },
    "total_adversary_accepted": 0
  }
}

No H or validation scoring preceded this freeze. A27 is unchanged. Full calibration grid is ignored and hash-pinned in CALIBRATION_V31_A30.json.

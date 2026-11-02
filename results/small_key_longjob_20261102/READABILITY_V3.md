# Frozen READABILITY_V3 — step917

# Readability v3 design written before new calibration

Keep904's fixed per-alphabet four-gram floor and unigram+2*OOV ceiling. Add a T-only word-order likelihood ratio: for successive closed words u,v in the same body, p(v)=(count(v)+.1)/(N+.1*(V+1)), p(v|u)=(count(u,v)+alpha*p(v))/(count(u)+alpha). Sum log[p(v|u)/p(v)] and divide by the number of pairs. Candidate alpha=1,10,100; first word and body boundaries have no word-order term. Unknown words use the same .1 pseudocount. Also bound within-body repeated word-trigram fraction and lexicographically ascending adjacent-word fraction. These recognize refrains and ordered word lists without treating a high bigram score as proof of prose.

Calibration:384 fresh natural C,384 Gibbs NONE,384 unchanged904 salads,384 of each structured family per alphabet. For each alpha set word-order floor=min natural C mean minus safety margin from {0,.1,.25,.5}; repeated-trigram ceiling=max C natural fraction+.05, ascending-pair ceiling=max C natural fraction+.10 (at most1). Choose fewest total accepted mandatory adversaries, then fewest natural rejections, then largest safety margin, then alpha order. All candidate choices precede C. Keep the full calibration table. No adjustment after freezing.

Adversaries retain natural T-book short opening segments, and replace every terminal segment (74–114 characters) with: (1) an exact-length contiguous window from the sorted T lexicon; (2) one normalized T sentence of10–35 characters repeated (cyclic word rotation per body; rare short lexical lead if all sentence initials are excluded by sibling forks), then an exact-length salad tail; (3) words sampled from spelled-out zero through twenty (English/Finnish), then an exact-length salad tail. Short shared headings are needed for exact first-fork inequalities, and are recorded. Unchanged904 salad and Gibbs fill the entire plan. Report-only Markov samples use T empirical next-word transitions with unigram fallback and exact-length completion. All use the identical OPENINGS_ONLY tree and exact nine body lengths; no raw Eye input is accessed.

H:512 packets of each class per alphabet; natural H alternates the two held-out books. Mandatory gates: natural rejections<=10/512 (<=2%), salad<=1/512, Gibbs=0/512, each structured class<=1/512. Markov is report-only. Freeze READABILITY_V3.md and SHA256 before generating/scoring H or P. Evaluate all64 validation plants from904 after freeze; require>=63 retained. No pruning changes: v3 runs only on complete candidates surviving unchanged904, before final ranking; every accepted candidate must pass all v3 terms. Any gate failure stops job construction/request. This is a finite operational readability test, not a semantic guarantee.

## Frozen calibrated rules

{
  "base904": {
    "27": {
      "NONE_accepted": 0,
      "allowed_rejections": 0,
      "candidate": {
        "base": "unigram_cost",
        "gamma": 2.0,
        "name": "unigram_plus2_oov",
        "ratio": false
      },
      "natural_rejections": 0,
      "ngram_floor": -2007.5453470565105,
      "order": 0,
      "word_ceiling": 2076.646370214399
    },
    "30": {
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
    }
  },
  "word_order": {
    "27": {
      "alpha": 1.0,
      "ascending_ceiling": 0.6561797752808989,
      "llr_floor": -2.5039815487179156,
      "repeat_ceiling": 0.07380952380952381,
      "safety_margin": 0.25
    },
    "30": {
      "alpha": 1.0,
      "ascending_ceiling": 0.6909090909090909,
      "llr_floor": -2.5761521789367476,
      "repeat_ceiling": 0.13333333333333333,
      "safety_margin": 0.0
    }
  }
}

Final acceptance only; unchanged904 pruning. No H/P scored at this freeze.

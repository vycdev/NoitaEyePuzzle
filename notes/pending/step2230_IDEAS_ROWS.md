# Step 2230 · ledger rows for notes/IDEAS.md (lane 1 to fold in)

Lane 2, step 2230, 2026-12-01. Gathering only; nothing was run, measured, counted or fitted. Full
detail in [GATHER_2230](../gather/GATHER_2230.md). Twenty-two sources read (S2230-1..22; two are
abstract only), twenty-six information items (F2230-1..26, the twenty-sixth marked ‡ with its reason)
and six unrun ideas (I2230-1..6).

## Two-sentence plain-English summary

I read the academic literature on card-based cryptography — the protocols where people compute with a
real deck of cards — and it says the same thing everywhere: every move and every turned card is public,
the only secret is a shuffle that even the shuffler cannot track, and a step is proved correct only by
an extra check card or by a repeated cut-and-choose. The decks in that literature hold four to six
cards for one hidden bit, never eighty-three cards advanced one letter at a time, so this body of work
does not supply a decoder for the Eyes.

## Tier 1 rows

| Idea | Hypothesis | Expected observation | Test | Result | Numbers |
| --- | --- | --- | --- | --- | --- |
| I2230-1 · Anchor-glyph test | Card protocols need a separator or check card to restore a cyclic order after public moves (den Boer's cut; Niemi–Renvall's card 5; the virtual-player marker α) | The eyes' first glyph 66 is such an anchor; deleting it changes alignment no more than a random deletion; no other offset is fixed across all nine bodies | Fixed-offset glyph census at offsets 0–8 across the nine bodies, plus a matched random-deletion comparison | UNTESTED (gathering) | none — no Eye statistic computed |
| I2230-2 · Two-class adjacency | The founding trick and later checks are "same type consecutive"; a two-colour deck predicts a bipartition of the alphabet respected by every aligned window | No two-class assignment fits all 18 windows' repeated-label positions better than count-matched shuffles | Bipartite check over the published aligned pairs, with known-copy positives | UNTESTED (gathering) | none |
| I2230-3 · One-bit-per-run ceiling | Published committed decks output one bit per run and the largest standard deck used is 52; only the virtual-player model approaches one card per label | Distinct labels per 25–34 window sit far below any deck size a per-letter protocol would need | Descriptive distinct-label count per window, frozen and null-matched first | UNTESTED (gathering) | none |
| I2230-4 · Public-model card accounting | The public model needs two cards per input bit, so 83 cards is about 41 bits and a committed AND would output one bit per run | The recorded opening tree (109 equalities) is short relative to the private part and scales like log of the deck size | Compare recorded opening depth with simulated 4/6/8/83-card protocols matched on bodies and length | UNTESTED (gathering) | none |
| I2230-5 · Repetition certificate | Any physical certificate costs extra objects or K repetitions with soundness (1/2)^K or (1−1/(2n+9))^K | Fewer than 18 windows are exact same-offset repeats across bodies; the windows are relabelled copies, not repeated checks | Classify the 18 windows by identical-offset versus relabelled-only match | UNTESTED (gathering) | none |
| I2230-6 · Public identity row | In the virtual-player model a reveal shows identities but not ownership, and a marker restores order from a publicly known identity row | The 25–34-glyph windows are not consecutive blocks of any single 83-label order shared by all nine bodies | Reconstruct a common order from label co-occurrence and test each window against it with count-matched shuffles | UNTESTED (gathering) | none |

# Prefix reversal followed by a right rotation

This is a speculative finite family, with no authored attribution to the Eye encoder. Its necessary two-step return conditions do **not** exclude the Eye messages. No initial deck, plaintext codebook, or plaintext has been recovered.

The frozen rule on an arbitrary physical 83-card order is: emit the card at rank `p`, reverse physical positions `0..p`, then cyclically rotate the entire deck right by one position. The emitted card ends at physical position 1. Consequently rank 1 is forbidden after the first event when the ciphertext has no adjacent repeats; it remains allowed at the first event. The probe applies no initial cyclic rotation or card-zero coordinate gauge.

## Exact return law

For an old physical position `z`, the update is

```
z_next = ((p-z if z<=p else z)+1) mod N.
```

Immediately after emitting the card at event `i-2`, that card occupies position 1. Let `q=p_(i-1)`. The no-adjacent-repeat condition gives `q!=1`. If `q=0`, the old position 1 lies outside the reversed prefix and moves to position 2. If `q>=2`, its reflected position is `q-1` and the right rotation moves it to `q`. Thus, for every `i>=2`,

```
c_i=c_(i-2)  iff  p_i=G(p_(i-1)),
G(0)=2; G(q)=q for q>=2.
```

Both directions are exact because physical deck labels are distinct. A ciphertext nonreturn requires inequality with the same `G`, rather than simply inequality between successive ranks: ranks `0,0` produce a nonreturn, while ranks `0,2` produce a return.

## Finite rank screen

The 1,027 canonical body symbols have five observed two-step returns: west2 body positions 20/22, east3 26/28, and west3 25/27, 75/77, 93/95. Each contributes exactly two alternatives: the intermediate rank is zero and the next rank is two, or the two ranks are equal and at least two. Therefore 32 branches cover every possible assignment satisfying these five return relations.

Each normal branch unions the two action variables and removes ranks zero and one from that component. Each special branch forces ranks zero and two. The remaining 1,004 nonreturn rows use exact binary supports. A nonreturn whose two variables are already the same forces that variable to zero. Repeated occurrences use a snapshot for their application, with explicit pass and row identifiers in the proof log. Empty domains prove that branch impossible; nonempty domains remain a necessary relaxation.

Two policies are kept separate. The independent-reset policy assumes no registered plaintext correspondence and creates 1,027 action classes. The common-reset policy adds the 191 registered suffix-action columns and literal common ciphertext prefixes, giving 775 action classes. A literal common ciphertext prefix fixes the same inverse ranks under common reset and deterministic update. The registered suffix equalities are conditional plaintext assumptions; no ciphertext pattern is treated as an automatic crib. The first cipher column anchors the shared final `L-1` actions, so it is not itself an asserted equal action.

| Frozen rank family | Independent reset, no motifs | Common reset, 191 suffix columns |
| --- | ---: | ---: |
| All 83 physical ranks | 32/32 branches survive | 32/32 survive |
| ASCII32 uppercase plus space: `{0,33..58}` | 1/32 survives | 1/32 survives |

The ASCII family lacks rank two, so its 31 branches containing a special zero/two return reject directly. The all-normal branch survives. This is not evidence for ASCII plaintext.

For each policy and family, the artifact also stores an explicit assignment satisfying **all 1,009 necessary rows** and all assumed action equalities. Assign zero to every component outside the five normal return components, and give those five components distinct ranks. The all-ranks witness uses `{0,3,4,5,6,7}`; the ASCII witness uses `{0,33,34,35,36,37}`. Zero-to-zero and zero-to-these-colors are nonreturns; normal return endpoints share their color; differently colored endpoints are nonreturns. The producer verifies every original row. These are rank-capacity witnesses, not decoded text: they need not arise from any common 83-card deck.

## Calibration and reproducibility

The deterministic stdlib producer is `python scripts/prefix_right_probe.py`. It writes UTF-8 with explicit LF and requires no optional solver. Controls precede Eye branch evaluation:

- Every initial permutation and every length-three rank word for deck sizes 3, 4, and 5, with the first rank unrestricted and subsequent rank 1 omitted: 10,536 words and 31,608 physical emissions.
- All 1,088 pairs of rank-domain subsets, return/nonreturn choices, and same/distinct-variable cases for sizes 3 and 5, compared with direct Cartesian enumeration, including empty domains.
- 7,200 random physical events for sizes 11 and 83, compared with the independent absolute-position decoder and exact return law.
- Four actual nine-message 83-card plants, 4,108 emissions total, covering common and independent reset decks and both frozen rank families. All use the registered 191 suffix equalities, all 14 full cipher-window equality patterns match, and the three late window entry actions are distinct. Their initial decks, ranks, and ciphertext are saved for independent replay.

The planted true branch is supplied only as calibration supervision after actual encryption. Every true rank survives the filter. These are known-key physical controls, **not blind 83-card key recovery**. No Eye unknown-key solver or language fitting was attempted.

The result preserves every branch choice, domain-reduction trace, singleton component, domain-size count, and final-domain digest. The producer replays each log. Regeneration reconstructs all other domains from the canonical input and branch choices; stored nonempty results do not constitute complete deck models. Higher-order return conditions and actual key recovery remain untested for this family.

An independent read-only check, without importing the producer, rebuilt the four Eye action-class graphs from the raw corpus and pairwise common-prefix lengths, replayed all 128 branch cases and 826 recorded reductions with direct Cartesian binary supports, checked all four full rank-capacity witnesses, and physically replayed all 4,108 saved planted emissions. Every check passed.

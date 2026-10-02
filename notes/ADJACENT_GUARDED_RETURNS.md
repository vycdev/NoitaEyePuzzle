# Guarded consecutive-return domains

The completed guarded-return gate made **no additional reduction** on the first eight Eye bodies. All four rank sets that survived the earlier paired-return gate retain exactly the same nonempty domains. This is a verified finite nonimprovement result, with no new model exclusion, key, plaintext or all-nine solution.

## Declared refinement

The decoder emits the card at numerical rank `q`, rotates that rank to the top, then swaps slots 0 and 1. After a card A is emitted, A is at slot 1. For a consecutive return of A from body index `a` to `b`, the factor consumes ranks `a+1..b`; it forbids selecting A at intermediate events and requires selecting A at the final event. The omitted rank at `a` is not constrained by this factor.

The new factor also enforces every observed internal two-gap equality or inequality using the same selected ranks. With no adjacent output repeat, later rank 1 is impossible. A two-gap return then occurs exactly for `(p,q)=(0,0)` or `p,q>=2` with `p+q=N+1`. Equivalently the next rank selects the previous emitted card at `T_p(1)`. Tracking both A's position and the previous rank joins these guards to the A-return path. Other anonymous-card identities remain relaxed, so these supports are necessary conditions for a complete deck, not a full generating mechanism.

The frozen selection includes all **414 consecutive-return factors of gap at least 3**, without a gap cap, with **12447 internal guard occurrences** over **12861 return-rank occurrences**. The existing **898 two-gap factors**, **34 interleaving paired windows**, five numerical rank sets and deterministic schedule remain as before. The paired windows retain their original maximum union span 12. Each factor computes supports from one application snapshot, then intersects variable domains immediately; sweeps stop at the first empty domain or a fixed point.

The public trigram CSV's leading marker is removed from each selected body. The input is the first eight panels in the existing alternating order, totaling 914 events. The ninth body does not enter inference. No common reset, literal-prefix rank equality, repeated plaintext motif or source crib is assumed.

## Completed actual result

| Numerical rank set | Values before | Values after | New removals | Outcome |
| --- | ---: | ---: | ---: | --- |
| Contiguous English 27 | — | — | — | Already rejected by the old baseline; new gate skipped |
| Contiguous Finnish 30 | 25548 | 25548 | 0 | Nonempty incomplete domains |
| ASCII 32 uppercase and space | 24608 | 24608 | 0 | Nonempty incomplete domains |
| Raw ASCII uppercase and space modulo 83 | 23642 | 23642 | 0 | Nonempty incomplete domains |
| Arbitrary ranks 0..82 | 74956 | 74956 | 0 | Nonempty incomplete domains |

Each executed book takes one sweep with 1346 applications. The frozen independent post-verifier reproduced **all 5384 application support digests**, all final masks and the zero reductions, including every unchanged application. It did not import or rerun the producer in its post phase. Producer work counters were intentionally not independently verified. The sole actual producer run and independent post-verification both completed with terminal exit 0; neither is part of default replay.

The guarded factor can be strictly stronger in general. Two independent five-card fixtures, with patterns `A B C D A` and `A B C B A`, retain all their rank domains under separate single-return and two-gap factors and have no interleaving paired window. Joining the internal guard empties the return relation. Each fixture also has zero compatible literal paths over all 24 normalized complete decks. The default checker rebuilds these two small separations by materialized select/rotate/swap decks: 192 complete-deck/rank-word checks total. That establishes a genuine difference in capacity without implying additional pruning on the actual Eye input.

The earlier conditional literal-prefix join observation still applies. The 42 shared prefix classes, covering 131 occurrences, already have equal final domains across every executed book, and no new factor repeats a joined class internally. Because the audited fixed-point masks are unchanged, imposing those prefix joins cannot improve unary generalized arc consistency for this factor system. This is an inference about this domain procedure; joined propagation was not rerun, and no key or plaintext inference follows.

## Preserved evidence and replay

[The compact optional archive](../results/adjacent_guarded_return_attempt.json) preserves 17 exact new member byte strings: owner and controls; recipe, start record and result; both original tiny census sources/results; the independent structural proof source/result; the independent design source freeze/source/result; and the separate prepared verifier source/precheck/postcheck. Shared baseline/owner/helper/synthetic-fixture bytes are resolved through the exact prior [paired-return archive](../results/adjacent_paired_return_attempt.json), whose hash is bound below. No executables or game data are archived.

| Binding | SHA-256 |
| --- | --- |
| Guarded archive | `d52fd4f8d2b67658d2bc7ee555d4f4bcb04188d11f78401db1807d0431eb4ba8` |
| Prior paired archive | `4fbfa715bc4b2bfd754f7c452a904cf5d443dc37199fa9cd9fdae44a29092d03` |
| Frozen guarded recipe | `b78f09a067b1f865a43a94deb41d596fcc678593411989b278590574ca1070f3` |
| Frozen actual result | `9c604fe8134d0f4f2c5fdcbb0a8903e0eb2ea4a519ffd080067433d756d625bd` |
| Independent complete postcheck | `f250ab627929463b33392828e08afae88e17f757b07b80c37bd1ee4571abbd33` |
| Raw trigram CSV | `2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4` |
| Independently reconstructed guarded selection | `4105eb353efedfeb57b411f34f69e9402d3aec158f504257f42015a4b1f8b909` |

Run the stdlib-only default check:

```text
python scripts/adjacent_guarded_return_archive.py
```

It reads only the new archive, the prior paired archive and the public CSV. It verifies embedded member bytes and Python ASTs, source/recipe/result/audit bindings, all five result rows, the raw 414-factor and paired-window selection, captured trace/schedule/summary consistency, and the conditional prefix argument. It recomputes only the two five-card literal controls. **It does not execute archived source, import owners, regenerate 83-card supports or fixed points, access game files, invoke a solver/compiler/process, or use the network.**

The original 3745 short-domain fixtures, 106052 length-five domain fixtures and broader synthetic prechecks remain captured evidence. Their counts and bindings are checked, while their complete censuses and full-size synthetic procedures are not rerun by default. Likewise, default replay checks the saved post-audit against the captured real result; the complete 5384-support reconstruction is evidence from that frozen audit, not a regenerated default calculation.

The written FuryForged source lane is recorded separately in [VIDEO_WRITTEN_SOURCES.md](VIDEO_WRITTEN_SOURCES.md). It supplied no authored Eye operation or plaintext selector; narration remains unavailable. The broader all-nine solve remains open.

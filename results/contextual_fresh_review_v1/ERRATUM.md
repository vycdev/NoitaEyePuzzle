# Audit erratum

`REVIEW_RESULT_v11.json` is an incomplete audit attempt and must not be used as a pass. It used truth-side pool sizes when scoring channel probabilities, did not independently check every seed and finalist score, and did not verify that the selected finalist was the independent argmax.

`REVIEW_RESULT_v13.json` supersedes v11. Its source is `review_v13.py`, frozen before scoring in `STARTED_v13.json`. It derives each map's pool sizes from that map, verifies the prepared seed menu equals the baseline/soft map union, independently applies the legal filter and checks the complete seed set, compares raw/channel/joint scores for every legal seed and every finalist, verifies seed ranking/top-four order, and verifies the selection is the finalist argmax with the specified lexicographic tie break.

The evidence covers four generated synthetic controls only. Each case fits all eight bodies and has no held-out body. It is not an Eye, private-text, ninth-item, or real-world recovery claim.

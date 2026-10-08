# Completion record

The generic checker and revision 3 synthetic controls passed. Revision 3's checker, harness, menu, and specification hashes match `STARTED_REVISION_03.json`, which was written before that run. The earlier harness failures are preserved in `ATTEMPT_01.md` and `ATTEMPT_02.md`; they were control-harness assertions/menu lookup issues. No seed or menu changed, and the completed result is from the same frozen deterministic cases. No actual-data input was read or run.

The tiny control exhaustively covered all 24 body orders and all `6^4` axis assignments at B=2, 5, and 7. For every case, literal global dependency-group symbol sets exactly matched the cached factors. The bound matched the exhaustive minimum across body orders and stayed below exact global support. The control saw 57,024 and 67,392 singleton outputs from crossing blocks at B=5 and B=7; B=2 correctly had no such control event. B=5 and B=7 also ignored their 3- and 4-token incomplete tails.

All four full-size planted 30-codeword encoders round-tripped under independent literal decoding. The order-minimized bounds were 27, 20, 0, and 0 at B=115, 136, 170, and 203. The zero bounds at the last two widths show the remaining weakness: minimizing over order can avoid all singleton triples even though the planted global encoder has 30 output codewords.

Across five iid null fixtures, the bounds were 45–51 at B=115, 25–27 at B=136, and 0 at B=170 and B=203. Thus the synthetic null gate rejects all five B=115 streams and none at the other widths. This is a useful extension candidate at B=115 with a known blind spot at larger widths; it is not an actual-data result. The production CLI returns the full factor cache and minimizing-order witness for root review.

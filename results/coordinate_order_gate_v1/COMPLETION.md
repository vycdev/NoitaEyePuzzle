# Completion record

Status: synthetic controls passed. The checker, control harness, menu, and specification hashes match `STARTED.json`; the pins were written before execution. Python 3.12.10 was used. No actual-data input was created or read.

The generic factor cache and bottleneck DP matched the prior frozen independent implementation at all four tiny widths, including an exhaustive minimum over all 24 body orders. Five full-size planted encoders at B=17, 49, 68, 101, and 136 passed independent literal global round trips; each order-minimized bound was at most its 30-symbol codebook size. Bounds were 30, 29, 29, 30, and 0, respectively. The zero at B=136 is expected for this singleton-only bound: an order can place the unique 136-token body at a nonzero residue, leaving no wholly-contained width-136 window in any body.

Across the five iid null fixtures, the cap-30 bound exceeded the cap in 20 of 25 width/null cases: 5/5 at B=17, 49, 68, and 101; 0/5 at B=136. The B=136 misses are a concrete power limitation of the singleton-only factor family, not a failure of the planted-positive gate. Null results are descriptive synthetic controls only.

The output is a necessary bound minimized exactly over every body order. It is ready for root review; any first-eight input run remains separate and unperformed.

# Completion record

Frozen synthetic controls passed, with checker, harness, menu, and design hashes matching `STARTED.json`. No actual or saved message data was read.

The tiny cases exhaustively enumerated 24 body orders and all 1,296 per-body axis assignments at B=5 and B=7. Literal global dependency groups matched every factor bitset; antichain DP's minimum union size matched brute force at both widths. The minimum was zero for each tiny fixture, so these controls verify exactness and tail indexing but are not a useful cap-30 discrimination calibration.

Both planted full-size positives round-tripped and returned partial singleton witnesses under cap 30: B=136 had union size 26; B=150 had union size 3. All five iid nulls were excluded by the singleton-union gate at B=136. All five retained partial singleton witnesses of size 3 at B=150. A nonempty result does not imply a full cipher witness because multi-body outputs can add labels.

The largest positive run took 0.114 s, used 44,478 candidate transitions, peaked at 1,966 live nodes, and estimated 1,915,904 bytes; the B=150 positive took 0.084 s, 9,660 transitions, 457 nodes, and estimated 1,143,296 bytes. Every full-size run completed well below the frozen caps (100,000 live nodes, 20,000 per subset, five million transitions, and 128 MiB estimated memory). Null runs took about 0.08–0.13 s.

This prototype is a potentially stronger cap-30 necessary gate at B=136: it separates all five frozen iid nulls from the planted positives while preserving a valid partial witness. At B=150 it is inconclusive on all controls. It never claims to include outputs whose source coordinates span multiple bodies, and no actual-data result is recorded.

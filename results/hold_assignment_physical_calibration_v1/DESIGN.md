# Physical synthetic calibration

The calibration follows the source model literally: each message starts from the same initial deck; each step emits the selected card, swaps that position with the fixed hold, and then moves every old position `q` to `B[q]`. The script independently gauges the base and hold by relabeling each position with its initial card. It derives each `T_x` by replaying the ciphertext through literal hold-only swaps, with local step indices restarting at zero for every reset message.

For every event, the script verifies the documented recurrence `address(decoded_t) = address(frame_label_t) + t (mod L)` in the decoded label’s gauged base cycle. This directly checks that the generated model and extracted frame sets satisfy the premise behind the translated-residue bound. The generator plants a fixed 83-coordinate system with hold 0, nonhold cycle lengths 2,3,5,7,11,13,17,24, one shared 27-position plaintext support intersecting every cycle, and nine independently generated messages of lengths 114×8 and 115. Every message uses the same initial deck, hold, permutation, and support. All 82 nonhold labels are observed across 1027 events.

Both bounds are below the known support 27: the new eight-designated pair-overlap bound is 15; the existing four-heavy bound is 12. Their caller-combined maximum would be 15. This checks necessary-bound soundness on a genuinely generated physical instance and shows strict improvement in this sample. The menu and dependency/source hashes were frozen before generation. Runtime was 15.162 seconds, below the 60-second cap.

All messages and keys here are deterministic synthetic controls. This is not actual-input evidence and makes no claim about real data.

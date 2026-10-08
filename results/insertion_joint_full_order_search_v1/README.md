# Joint full-order search calibration

A native C++ search jointly changed the full initial deck permutation and insertion depth, scored all repeated and first-event ranks across eight reset bodies, and received only synthetic ciphertext plus inventory cap. Sources, cases and protocol were hashed before the trial schedule. Each of four cases received four deterministic 25,000-iteration restarts.

Both positives had complete 83-label coverage in every body. Their best supports were 82/83 against inventories 20/26; no positive fit or planted deck recovery occurred. The iid nulls had support 83 in every restart and no fit. One positive/null pair differs by one support rank, while the other pair ties, so this schedule shows negligible discrimination. Independent literal replay passed all saved outputs. Tiny round-trip controls passed 4,350 event checks.

This is weaker than the existing supplied-side calibration, which completed witnesses on 2/6 reused controls, though that was a different control set with sides supplied. It adds no actual-input evidence and supports no model exclusion. The same search schedule should not be repeated.

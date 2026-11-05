The timing-blind 1015 replay matched 24/24 canonical transcripts and caught 6/6 non-timing faults; the terminal remainder completed 3904 calls with 0 keys and 3 UNKNOWN caps, with no emitted text. tt1015_remainder_1050 was accepted; finnish_r1_a27_1009 was accepted.

|Tier|Item|Status|Evidence|Limits|
|---|---|---|---|---|
|1|1050 timing-blind replay|PASS:24/24 canonical,6/6 faults,zero restart repeats|`results/longjob_refill_1050_20261105/RUNNER_CONTROLS1050.json`|Implementation controls; no fresh gate credit|
|1|1015 frozen remainder|3,904 calls; 0 keys; 3 D1 caps UNKNOWN|`notes/LONGJOB_REFILL_20261105.md`; `results/longjob_refill_1050_20261105/COLLECTED1015.json`|No readable text or family exclusion; no cap retry|
|1|1009 frozen package handover|finnish_r1_a27_1009 accepted|`results/longjob_refill_1050_20261105/REQUEST1050.json`|Unchanged package; separate 44-hour job|

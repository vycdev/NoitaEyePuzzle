# Erratum: attempt_01 benchmark dimensions

Attempt_01 used eight bodies of length 914 (7,312 total events), rather than eight bodies totaling 914 events with lengths [98,102,117,101,136,123,118,119]. This made the rank-support objective unusually saturated and invalidates any same-dimension comparison to the intended problem. Its synthetic outcomes remain archived as a mismatched benchmark only. Do not use them to infer capability on the 914-total-event task. Attempt_02 uses the requested dimensions and a histogram overflow objective.

Separately, `insertion_first_event_design_v1/control.py`'s 564 checks count literal event comparisons across order configurations. They are not 564 unique events and should not be described as such; they validate the predicate over enumerated constructed configurations.

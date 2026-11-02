# A27 queue extrapolation — step946

No request submitted. Each rule still needs its own fresh, independently collected owner gate. All hours assume ideal future two-worker scaling; rates and workloads are synthetic estimates, not bounds or live ETAs. B2 R3 retains nine cases; the eight-case formula is also reported for comparability.

|Rule|Paired speedup|Old gate h|New gate h (8-case)|Package h|Eye proxy h|
|---|---:|---:|---:|---:|---:|
|T1|190.854x|no sound prior A27 package|0.521182|0.521182|0.513239|
|H2|224.327x|no sound prior A27 package|0.519298|0.519298|0.512061|
|B3|185.807x|no sound prior A27 package|0.508810|0.508810|0.505506|
|L1|182.114x|no sound prior A27 package|0.512747|0.512747|0.507967|
|B2|429.565x|29.368928089836153|0.606820|0.624922|0.581010|
|H3|410.822x|36.832615953857356|0.551965|0.551965|0.532478|

H3 old package is UNSOUND and supplies no authorization. Other four rules had no whole-key A27 package. B2 old 29.368928 h is the sound941 R_OFF forecast. The existing A30 queue and other lanes are untouched.

Suggested order by synthetic package hours: B3, L1, H2, T1, H3, B2.

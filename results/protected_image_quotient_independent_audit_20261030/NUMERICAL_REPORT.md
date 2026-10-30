# Exact numerical comparison

Producer projection deviations: 0.

| Carrier | Full P | q | Components | Lifts | Packet TV from global uniform at component stationarity |
|---|---:|---:|---|---:|---:|
| N3_unequal | 6 | 3 | [6] | 2 | 5/9 |
| N3_zero | 4 | 2 | [4] | 2 | 0 |
| N4_disconnected | 2 | 2 | [1, 1] | 1 | 1/2 |
| N4_empty | 24 | 1 | [24] | 24 | 0 |
| N5_fixed | 18 | 3 | [18] | 6 | 0 |
| N5_boundary | 72 | 3 | [72] | 24 | 1/6 |
| N6_unequal_lifts | 360 | 3 | [360] | 120 | 5/9 |
| N6_overlap | 192 | 96 | [192] | 2 | 3/28 |

For 2048 and 8192, the following bounds are exact symbolic upper bounds on full-state TV to the uniform reachable component, with lower bound zero. They do not certify the producer floating-point error estimate.

| Carrier | Upper bound at h |
|---|---|
| N3_unequal | (1 - 1/9^2)^floor(h/2) |
| N3_zero | (1 - 1/9^2)^floor(h/2) |
| N4_disconnected | 0 |
| N4_empty | (1 - 1/16^3)^floor(h/3) |
| N5_boundary | (1 - 1/25^4)^floor(h/4) |
| N5_fixed | (1 - 1/25^3)^floor(h/3) |
| N6_overlap | (1 - 1/36^5)^floor(h/5) |
| N6_unequal_lifts | (1 - 1/36^5)^floor(h/5) |

Positive cap-failure bound: 3*(3/4)^100000 < 3*2^-1022, for all positive per-body ideal and floor success probabilities, since each >=1/4.

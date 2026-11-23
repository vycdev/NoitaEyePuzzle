# Unsubmitted width-five long-job proposal

Keep the same 29 cards, floor readers, 1,027 supplied letters and recorded split coordinates. Use one solver worker. Extend the allowance per surviving leaf while keeping exact physical replay. Checkpoint open leaves and checked witnesses as the solver proceeds. To exhaust a root, classify every leaf by a verified witness or an exact refutation.

| Practice root | Open leaves | Measured post-filter SAT closure rate | Projected serial time, including observed work | Scenario if no closure was observed |
| --- | ---: | ---: | ---: | ---: |
| EN0 | 19 | 1045.21 leaves/h | 0.27 h | Unmeasured |
| EN1 | 48 | 336.84 leaves/h | 0.66 h | Unmeasured |

The projection charges all measured work, then estimates time per open leaf from the slower of the measured mean and one closure per elapsed interval since the last closure. If no SAT closure was observed, the scenario budgets a full observed SAT interval per open leaf. That scenario has no measured rate behind it. Leaves that survived are selected for difficulty, so any estimate can be low and supplies no upper bound. Exact coverage held by an incrementally learned solver must be reproduced or independently verified on restart. The previous solver's learned clauses are unavailable. Any fresh full exhaustion would also need to classify the rest of a root after its first key.

Run a longer job only on the named capped synthetic practice inputs. Verify a matched shuffle under the same coordinates and keep the actual puzzle input closed. This proposal has been recorded locally and remains unsubmitted. [Closure inputs](CLOSURE_FORECAST.json) · [Frozen search](FREEZE.json)

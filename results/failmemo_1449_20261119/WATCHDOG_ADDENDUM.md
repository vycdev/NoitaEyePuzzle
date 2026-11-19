# Controller addendum

Both validation children exited successfully at the 1,200 s native cap.
The parent watchdog lost access to RSS while each process was exiting and
recorded `live RSS unavailable`. Each reap returned 0. The final native
outputs, including the expansion count, branch records and certificate
counts, were complete and internally consistent. Measured and native peak
RSS were below 4 GiB. The raw receipts and log pins are preserved.
[EN_a](EXIT_RACE_validate_EN_a.json) · [fi0](EXIT_RACE_validate_fi0.json)

The supplementary controller accepts only that exact reason with a successful
exit, matching command and budget, and complete native outputs. Other
watchdog or exit failures still stop the stage. The frozen solver, timings,
assets, grades and bite rule are unchanged. Reconciliation adds no solver
calls to validation. It rescored the existing validation logs under the
selection code pinned in the original freeze. [Validation](VALIDATION.json)

```sh
export PYTHONDONTWRITEBYTECODE=1
~/eyeloop/venv/bin/python scripts/fm1449_watchfix.py validation
~/eyeloop/venv/bin/python scripts/fm1449_watchfix.py bite
```

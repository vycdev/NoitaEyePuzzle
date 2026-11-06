# Step1105 procedural corrections

All solver/model representation changes and control fixes below preceded Eye
access, whose pushed freeze is commit cbae37945 (subsequent commits may rebase
unrelated ancestry; receipt content and Git history retain the freeze).

- The initial extracted static oracle lacked CAP/LIMIT default globals and raised
  NameError before comparison. INITIAL_HARNESS_ERROR1105 retains the exception.
  Binding the missing globals fixed the harness; its calls retained their explicit10s/65536limits. All12class-set
  comparisons then passed; there was no scientific control disagreement.
- The first report-only arc timing serializer supplied the `domains` keyword
  twice. Its12support-oracle tests had already passed; the serializer was fixed
  before a timing receipt was accepted. No numerical method or input changed.
- Git's whitespace check rejected one blank line introduced by the compact CP
  adapter. Removing trailing spaces fixed delivery; the already passing schedule
  tests were not falsely counted as failed or as a second independent suite.
- Initial full-size legality probes spent15seconds in CP presolve with zero
  branches. The pre-Eye equivalent compact representation shares physical
  one-hot coordinates, reifies singleton tick membership, and guards derived
  equal-prefix tick constraints by their complete premises. All12exhaustive
  schedule projections and four independent minimal-core controls passed again
  before the final Eye freeze. Initial and compact code/timing artifacts remain.
- The provisional catalogue legality allowance was1800seconds. PRICE_OVER freed
  the conditional gate/sweep allocation, so the final pushed pre-Eye freeze uses
  5400seconds, a0.5sprefix call and2sfull call, all within the original3.5hcap.
  The model, full recovery census30sbudget, selector and inputs did not change.
- macOS denied `nice` setpriority for the two own Stage3launches. The commands
  continued under their inherited priority. No process was reprioritized and no
  other process, power setting or system setting was touched.

No post-Eye solver or model changes are authorized by these corrections. The
frozen Stage3binary/code/settings remain unchanged during the legality pass.

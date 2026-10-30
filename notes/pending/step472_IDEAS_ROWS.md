# Step 472 pending Tier 1 row

| Status | Direction | Result | Evidence |
|---|---|---|---|
| UNKNOWN / incomplete | Independently recount first-return hazard and E1/W1, b/bc sensitivity | One authorized byte read matched SHA-256 but the exact `messages['E1']` projection raised KeyError; frozen abort rule forbade a second read. No target counts, seal, sensitivity or comparison. | notes/EYE_FIRST_HAZARD_INDEPENDENT_RECOUNT_20261030.md |

The synthetic first-event and event-list counters agreed, including an early-to-late change, but the synthetic input failed to model the real target schema. The requested target recount remains unperformed; a fresh directed run should establish the public schema and complete all preaccess controls before any target read.

Continuation: 18 artificial passage witnesses and 36 witness corruption checks pass, as do independent synthetic mask/table rebuild and mock fraction comparison. Target work remains blocked by the frozen no-second-read rule and absence of a cached target projection; no additional Eye access occurred.

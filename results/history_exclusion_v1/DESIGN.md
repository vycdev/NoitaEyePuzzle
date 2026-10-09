# Unknown history length in a static-order rank encoder

Fix an arbitrary order of N distinct labels and one rank book A. Before each
selection, remove the k most recent distinct prior outputs, select a rank in A
from the remaining ordered list, and emit that label. The full order never
changes. The same unknown integer k in 0..N-1 applies to every record. Initial
history may contain any at-most-k distinct labels, listed most-recent-first;
there are no unobserved emissions or history resets within an observed record.
All observed symbols counted below are emitted data, not hidden framing.

If d is selected and h deleted labels precede the output's full-order position p,
then p=d+h and 0<=h<=k. Therefore all emitted positions lie in A+{0,...,k}.
With D distinct observed labels under a common order and book,

    D <= (k+1)|A|.

If A is a contiguous interval of K ranks, D<=K+k. These bounds quantify over
every static order, book, prehistory and input word. A full fixed book must
remain valid when k labels are excluded; our controls use ranks0..N-k-1.

Now take consecutive occurrences of one emitted label with exactly g distinct
labels strictly between them. If g<k, that earlier label is still in the
excluded history, so it cannot recur. Thus k<=g_min over all recorded returns.
A record without a return supplies no such bound. Combining the inequalities
gives |A|>=ceil(D/(g_min+1)), or K>=D-g_min for an interval book. A short return
can therefore close all larger memory lengths, leaving the old small-memory
support bound applicable without guessing k.

Pooling D requires a common order AND common book. If those vary by record but
k is common, the global minimum g still bounds that common k; apply each
record's distinct count separately. If k also varies by record, use its own
g and D; one record's short return says nothing about another record's k.

The unknown permutation is never inferred. A bound is not a compatible key,
an exact minimum, a language exclusion, or decoded text. Multiple ranks per
plaintext unit, changing order/book, hidden resets and unobserved interior
emissions require different models. No mod101 explanation follows.

This is a generalization of the repository's existing one-symbol-deletion
support theorem. Relevant prior notes/ledger were reviewed; no community-first
claim is made. The application reuses the first eight bodies and known inventory
observations, so it is a retrospective deterministic test, not a holdout.

Before packet access, 7,538 literal support cases / 51,366 transitions and
24,344 roundtrips passed. An initial sharpness fixture reversed its MRU starting
history; the original failed source and exact one-line repair are recorded in
CONTROL_CORRECTION.json. The family, suite size and 60-second budget did not
change; no Eye data was accessed by either control run.

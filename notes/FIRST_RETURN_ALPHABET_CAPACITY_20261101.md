# Fixed-menu alphabet capacity of the mod101 first-return rule

**THRESHOLD_CERTIFIED / BOUNDS_ONLY: a fixed 42-step menu is locally decodable
at every visible state, and the maximum lies between 42 and 52.** Both 27- and
30-letter alphabets therefore exist for this exact synthetic rule. The exact
maximum remains unresolved. No readable Eye text appeared; no Eye input was
read, hashed, reconstructed or fitted.

Step821, lane1, owner/orchestrator direction. Conservative UTC start
**2026-11-01T11:22:42Z**, hard awake limit14:22:42Z, science cutoff13:52:42Z.
The frozen [protocol](../results/first_return_alphabet_capacity_20261101/PROTOCOL.md)
and all scientific implementations/report consumers were committed as
**e79c9a23 at11:28:35Z**, before controls, pilot or native outcomes. One serial
scientific worker, one-thread environment, unchanged absolute boot754 bootstrap,
non-login pipes and repository-local temporary/cache/output storage were used.
Known step820 results were disclosed; this is its new alphabet-capacity question,
not an independent red-team of all step820 science. No822/823 science was
consulted or awaited before this certificate. Their ready handoffs arrived in
the delivery rebase and were folded administratively, preserving822's capped
pilot/no main/rebuild and823's native aggregate UNKNOWN/NOT_RUN.

## The theorem and its quantifiers

Take prime p=101, visible set S={0,...,82}, and a nonzero raw step b. Start at
visible coordinate x, repeatedly add b modulo101, emit the first visible return,
and retain that coordinate. Call the map F_b. Raw translation by b is a single
101-cycle. Deleting hidden positions from its cyclic order leaves one83-cycle,
and its successor is exactly F_b. In particular F_b has no fixed points.

The conflict graph has vertices1,...,100. Join distinct b,d exactly when there
is some x in S with F_b(x)=F_d(x). A fixed menu M admits a one-letter decoder
from the previous visible state and next emitted label **if and only if M is
independent in this graph**. Independence is exactly injectivity of
b->F_b(x) at every x. Conversely a conflict gives two next letters with the
same observation at the same state. Distinct entire permutations do not imply
this pointwise injectivity.

All-state necessity follows even from the single declared reset0. For any
nonempty menu select one b in M. Its powers visit all83 states, so some word
b^k reaches the conflicting x. The two words b^k b and b^k d then have identical
emissions and equal final state. This uses arbitrary permitted finite words,
including repeated letters, and therefore also gives whole-word ambiguity
when that assumption holds. A restricted source language can invalidate this
reachability premise; this task did not change the source permission or use a
state-dependent alphabet, variable rate, delayed workaround or hidden-set tuning.

These arguments also apply to the two frozen control cells (p,N)=(7,5),(11,7).
No other modulus, visible set or source menu law was searched.

## Complete graph and trust boundary

[GRAPH.json](../results/first_return_alphabet_capacity_20261101/GRAPH.json)
contains all8,300 native map values and all4,950 unordered pair records. The
graph has **162 edges and4,788 absent pairs**. Each edge supplies its first
physical collision (x,next-label); every absent pair is checked across all83
states, not inferred from an optimizer. One full graph construction performs
exactly **410,850 pair-state comparisons**:13,446 for edge pairs and397,404 for
absent pairs. The complete tiny/native build totals8,400 map states and411,240
pair-state comparisons. Primary map construction needs at most157,700 raw
additions natively; the independent orbit construction enumerates10,100 raw
orbit entries.

Primary arithmetic adds b until the first visible return at each x. The oracle
instead constructs the complete cyclic raw order j*b mod p, deletes hidden
entries, and derives successors from the remaining list. It receives no primary
map table. Every pair/state comparison is completed without an early exit.
Both validate full-cycle reachability. These are separately expressed arithmetic
algorithms, with common frozen literal parameters and serialization.

The lower certificate is a distinct legal list with no internal edge. A clique
cover of the conflict graph gives an upper bound, because an independent set
can use at most one vertex from each clique. The original search proof also
has explicit include/exclude branches, with child vertex sets reconstructed by
the checker and upper bound max(U_exclude,1+U_include). All leaf covers must
cover their exact remaining vertex sets, with no duplication or missing vertex.
One checker uses integer masks/recursion; the other uses sets and an iterative
postorder traversal. Neither trusts an OPTIMAL string, search bound or claimed
node count without checking it.

The checkers explicitly read candidate certificate data. They do not independently
discover the lower menu or trust search internals. The complete B reconstruction
shares the report schema and production formatting, but independently rebuilds
the maps/graph and verifies the proof. These dependencies are disclosed; there
is no claimed answer blinding or external/formally verified proof kernel.

## Native result, cap and compact certificate

Exactly one native optimization attempt ran. Its CPU was **18.533489seconds**,
below the90CPU allowance, and it stopped at the frozen proof-node cap with
**19,809nodes**, not a time timeout. Every unexpanded branch has a valid complete
cover leaf. Its checked bounds were **42..53**; its2,532,864-byte tree is retained
under ignored generated storage with hash
`f8d56deae2565ea4ae923fc1bbc19081f4c19a7cf2006a37214a460e06dc8a42`.
This capped attempt does not certify optimality and was not restarted.

The deterministic52-clique cover was already checked during the cold pilot.
Exporting that same frozen cover with the recovered42-step lower witness gives
the stronger final **42..52** bound. This export ran **zero optimizer calls**
and went through the same frozen verifier/decision/report/parser/consumer.
[CERTIFICATE.json](../results/first_return_alphabet_capacity_20261101/CERTIFICATE.json)
is only615bytes; the graph is92,540bytes. The retained capped flag prevents an
exact-maximum claim. The final checked
[report](../results/first_return_alphabet_capacity_20261101/FINAL_REPORT.md)
states THRESHOLD_CERTIFIED/BOUNDS_ONLY and YES for both thresholds.

The fixed42-step menu is:

```
1 2 3 6 9 14 15 16 17 18 22 23 26 29 31 33 37 38 41 47 49
53 54 56 57 60 61 63 64 68 70 72 73 78 80 83 84 88 91 92 93 100
```

The lexicographic27-step submenu ends at61; the30-step submenu adds63,64,68.
One can assign A–Z then SPACE to the former, and A–Z then Å,Ä,Ö,SPACE to the
latter, in those fixed orders. Enumeration used numeric source indices only,
with no natural text or language scoring. Reset is0; visible label naming is
supplied and tested in identity and reversal forms. The source alphabet is
fixed throughout a word.

For every word of length0..3, the inverse looks up the unique menu letter
leading from the previous visible coordinate to the next label. Its decoded
word exactly re-encrypts. The27 alphabet contributes20,440words/60,534symbols
per naming; the30 alphabet27,931words/82,830symbols. Together the complete
catalogue is **96,742words/286,728symbols**, with zero failures. Empty words are
included. Independence proves this inverse for arbitrary finite words; the
short catalogue is finite corroboration, not the source of the universal proof.

## Controls, pilot and complete rebuilds

The exact production route is raw arithmetic -> maps -> full pair graph ->
lower/upper verifier -> summarizer/decision -> report renderer -> parser ->
independent physical consumer. Every required control preceded the pilot.
Both tiny optima were completed by separate exhaustive subset enumeration:
**4 over64subsets** at7/5 and **6 over1,024subsets** at11/7.

Seventeen isolated faults were detected: wrong modulus, skipped first return,
omitted visible state, inverted edge meaning, one hidden collision inside a
two-member menu, illegal lower witness, invalid upper coverage, invalid branch,
unjustified reset-reachability premise, omitted pair, capped search labelled
exact, altered final bound, altered decision, altered report, suppressed verifier
error, false claimed optimum and false27-letter certificate. The reachability
mutation checks the declared arbitrary-word premise; the universal reachability
theorem is the paper proof above. The hidden-collision mutation is caught by
complete physical graph authentication. Legal relabelling and a legal smaller
subset both passed, with zero sensitivity credit. There were no failed control
attempts, pre-pilot scientific repairs, late required controls or production
scientific faults. All details are in
[CONTROLS.json](../results/first_return_alphabet_capacity_20261101/CONTROLS.json).

Cold pilot began11:28:47Z, after the controls. It traversed both complete tiny
cells and the entire native graph using a binary lower witness and trivial
cover; it made no native optimizer call. Both false certificates were rejected.
Worker CPU was0.399794seconds, with a conservative factor-two forecast
**452.276230CPU<600** including the90CPU native allowance, rebuild/verification
and delivery charges. No parameter, menu or threshold was changed from outcomes.

Native A began11:28:58Z. Separate B began11:30:20Z in previously nonexistent
storage, read only the explicit certificate as scientific input, rebuilt the
complete graph/certificate/report, and sealed before opening primary outputs.
All **2,628,549bytes** across OBJECT/DECISION/REPORT/CONSUMER matched. Tiny
exhaustive optima were also rebuilt. The compact cover export independently
rebuilt another **96,288bytes**, also exactly equal, with its own prior seal.
Original and compact receipt files preserve both bounds; the final compact
certificate does not erase the capped attempt.

## Runtime, artifacts and delivery

The own-handle SIGTERM rehearsal forwarded the signal and collected its child
with the expected exit23. All scientific and helper handles were collected;
there were no startup stalls, relaunches, missing attempts or unrelated process
lookups/interventions. Libraries were limited to one thread. The original proof
was initially saved at the result-directory root; delivery moved it byte-for-byte
to ignored generated storage and updated only the orchestrator's storage path.
The arithmetic, optimizer, checkers and production chain remain unchanged from
the pre-outcome seal. This was an artifact-placement correction, not a scientific
repair or rerun. [ARCHIVE.json](../results/first_return_alphabet_capacity_20261101/ARCHIVE.json)
records that correction and the unchanged hash.

The source code's fixed complete graph calls account for26native,12tiny7/5 and
48tiny11/7 reconstructions, plus84map values in the wrong-modulus control:
**219,604map-state values and10,698,120pair-state comparisons** across the planned
routes. This is analytic code-path accounting, not a separately instrumented
hardware counter. The15native roundtrip catalogue invocations represent
4,300,920catalogue symbols, including repeated primary/consumer checks. Each
catalogue's prospective bound was286,728symbols; inverse/reencryption and all
repeated checks are charged in measured worker CPU. Verification-byte counts
are the complete sealed objects above, not selected rows. Native proof cap was
12MB/20,001nodes prospectively; actual tree stayed below both caps.

At the11:38:47Z delivery checkpoint, measured inclusive CPU was
**44.887329seconds**; adding60preparation+60delivery+18launch-tail allowance gives
**182.887329seconds<600**. All **6/6supervised children** and3/3direct delivery
check children were collected, including the SIGTERM rehearsal; the checker
also waits its own short Git metadata descendants. No helper remains running.
These CPU totals, own-child counts and UTC closeout are recorded in
[RUNTIME_SUMMARY.json](../results/first_return_alphabet_capacity_20261101/RUNTIME_SUMMARY.json)
and its complete JSON-lines receipt. The committed
[manifest](../results/first_return_alphabet_capacity_20261101/MANIFEST.json)
pins ignored bulk and all closed logs; regeneration uses only Python3.12 standard
library and the unchanged boot754. No installation/download was needed.

Lane1 folded ready819/820 handoffs and removed their pending copies with source
size/hash receipts. Step819 remains SOURCE_RELATIVE_ONLY and rested without an
observational bridge. Step820's novelty is scoped to its inspected ledger;
cycle walking is prior, its eight-new preference and100000-case preference
including repeated physical construction were not met. Step818's corrected
every-point prefix theorem and step816's CONTROL_ORDER_MISSED/withdrawn density
claim remain unchanged. The normal map build passed (231nodes,7routes,
67scoped exclusions), all11normal map tests passed, and the staged artifact
budget passed. Results are recorded in DELIVERY_CHECKS.json; no unrelated
experiment was replayed. AGENTS.md was not changed and no new completed section
was added. Git operations use temporary low-thread/maintenance-off options.

The first push was rejected because another lane had advanced origin/main.
The required rebase and push succeeded. Original pre-outcome freeze e79c9a23
became public commit3a9abd34; FREEZE_PROVENANCE.json preserves the original
UTC/ID and verifies identical owned source blobs across the rebase. Delivery
results were pushed as99f6edc3 before the final administrative handoff fold.

## Scope and ranked unbuilt follow-ups

Native arithmetic reaches a text-sized fixed locally decodable alphabet. This
does not explain the full Eye structure, finite-reset flatness, arbitrary copied
passages, actual numeric mod101 summaries, source likelihood, unknown keys or
recovery. No raw-input comparison, family probability, automatic family points,
actual recovered bits or unknown-key recovery credit follows. The98% plus
proven-equivalence recovery gate is unchanged and unused. This graph concerns
only the exact fixed-menu first-return rule, not all mod101 mechanisms.

1. Derive a sharp algebraic or component-wise independence bound for this frozen
   graph, retaining the capped proof;45min, theory/certificate only.
2. Characterize exactly which step pairs collide for a consecutive hidden interval;
   40min, formula proof before computation, no new source-menu search.
3. Account for key and source-letter assignment costs of the certified menus;
   30min, theory only, no fitting.
4. Classify source restrictions under which the all-state necessity premise fails;
   40min, reachability theorem only.
5. Prove first-return delay bounds for the already-certified menus;30min, no
   stopped-law distribution or822/823work.
6. Analyze conditional copied-word conjugacy under supplied coordinates;45min,
   no arbitrary-copy or Eye claim.

None was started. NEXT: derive the sharp graph bound using the existing certificate.

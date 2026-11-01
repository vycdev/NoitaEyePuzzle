# Pre-outcome protocol and budgets, step843

Start UTC 2026-11-01T17:25:05Z; hard deadline20:25:05Z;
science cutoff19:55:05Z, preserving the final30minutes for delivery.
Paper precedes all outcomes and must finish before18:10:05Z.
No842/844 outputs are read or awaited. Rest EOF, occupancy and checksum/mod101.

## Domain, observation counts and recipes

Tiny domains: (N,A)=(3,2),(4,3), all words lengths0..3, lexicographic within
length. One no-change event and every position/replacement with replacement
different from its clean value, including invalid received words. Count is
sum_l A^l[1+3l(N-1)]: 219+958=1177. Native N83 with A27 and30 uses ONLY
epsilon,(0),(0,A-1),(0,A-1,0,A-1). Each alphabet contributes
1+247+493+985=1726; native3452; combined4629. There are63 source words
and40680 received-coordinate occurrences/catalogue. No source-pair/native
source search is allowed. All sources reset independently to0.

Four lawful full catalogues (cold A pilot, cold B pilot, A main, B independent
absent-storage reconstruction), plus two full physical mutants produce
6*4629=27774 physical/source observation occurrences. Source words are already
their no-change observations, not charged a second time. Separate source
construction transitions are metered. A/B each start with absent output
storage. B receives no A path and uses a modular cumulative-sum encoder and
candidate-codeword decoder, rather than chronological A and residue majority.
All semantic, decision, entire report, parser and consumer artifacts must be
sealed before ANY cross-catalogue comparison. Decoder candidates are sealed
before any oracle/expected-source comparison; decoders accept only received
coordinates, parameters, naming and the fault selector, never source text.

Small controls use the ENTIRE fixed domain N3/A2, lengths0..2:67 observations,
354 received coordinates, seven source words. This includes epsilon, real
no-change events, invalid received words, and zero-distance events.
Two fixed two-error limitation rows and one all-distinct residue rejection row
use separately announced channels, without expanding the guarantee. One legal
one-error-per-cell row has N4/A3 source(0,2,0), errors at positions0,5,8, all
replaced by (clean+1)mod4. This tests the induction channel, not body-radius1.

## Actual controls and full production path

Every route runs constructor -> semantic observer -> decision -> COMPLETE
Markdown renderer -> entire-document parser -> separate C final consumer.
All rows and zeros survive to the report; semantic faults must finish every
consumer row and cannot earn mechanism credit via exceptions/schema/hash.

Full physical mutants, one catalogue each, before main authorization:
1. previous_received: update next state from received c_2, retain all later
   cells and all4629 rows; require observed downstream propagation in rows
   with an end-of-cell error and a later cell.
2. omit_offset: decode with p=0 in EVERY cell, rather than corrected offset.
   Retain reset/no-change/empty rows. Require semantic rejection and failed
   later-cell states/sources, not just interface differences.

Small faults: wrong phase; drop final output; omit empty; omit no-change;
omit invalid received; false rate; false delay; accept an all-distinct residue
observation as corrected; confuse a lower witness with a universal upper bound;
alter the full report's received row; alter full report verdict; cap-as-exact.
Legal controls: identity and whole-rule reversal; honest cap2 INCOMPLETE;
two fixed limitation rows; all-distinct reject; one-error-per-cell correction.
No-change/naming are legal companions, not matched noise nulls. The scope is
physical/law sensitivity versus interface/integrity, not statistical power.

The report parser consumes the WHOLE document before C opens expected sources.
C independently replays wire law, every error, all decoded prefixes/states,
clean reconstruction, received-wire distance and costs, and recalculates the
decision. Corrected clean wire and corrupted received wire are distinct:
only the reconstructed clean wire must exactly re-encrypt. Ambiguity or no
candidate cannot be success. INCOMPLETE may pass honest interface checks but
earns no completed science. Every B launch uses absent storage; source and
wire generation/decoder algorithms differ. One author, common domain/schema,
renderer, fault plumbing and C consumer are explicitly shared.

## Inclusive budgets and stop rule

One serial scientific worker, one-thread libraries, supervisor owns/collects
one child at a time. Runtime uses absolute Python-I-S-B via unchanged boot754,
non-login pipes, entry marker/faulthandler, alarms disabled, task-local caches.
Rehearse SIGINT forwarding to a freshly owned probe; collect before replacement.
STARTUP_STALL: <1 own CPU second after90wall seconds; <=2 collected relaunches,
retaining attempts. No unrelated process inventory or intervention.

Hard caps:600 inclusive CPU seconds;100000 physical/source observations;
6000000 emitted/checked label coordinates. Additional separate caps:
2000000 transitions/incidences;200000 candidate-coordinate pair checks;
graph0 (no graph is built);2000000 parser/consumer row checks;
300000000 emitted/read/hashed bytes. These include preparations, failures,
controls, pilot routes, two mutants, main, rebuild and delivery.

Prospective count ceiling for full schedule plus small controls <=29000 rows;
received-coordinate count <=250000. Per full catalogue the implementation
charges <=20W+5000 label operations for A and <=24W+5000 for B, W=40680;
four A plus two B <=5237040. Small routes <=200000 labels and preparation/
delivery reserve100000 =>5537040<6000000. Actual per-function meters provide
the sharper counts. Each cell has at most3 candidates and3 pair checks; total
candidate pairs <=3*(six*13560+1000)=247080 would be an overly loose bound;
only TWO B full routes use candidate pair checks, bounded by81360+3000,
with a frozen pair cap200000. A and C use residue counts, not pair enumeration.
Transitions/incidences <=10*(six*13560+1000)+100000 delivery=923600;
parser/consumer <=20*29000+10000 delivery=590000; graph work is exactly0.
JSON/report files are conservatively <=50000000 bytes/catalogue aggregate
across all streams and seals; the implementation meters ACTUAL bytes and the
pre-main forecast must fit300MB (this size ceiling alone does not authorize).
Preparation/admin/tooling reserve200 CPU seconds, plus measured supervisor/
child CPU, one second per launch tail, plus20 final delivery seconds. Every
failed attempt is retained and charged at actual rows/meters or its full
prospective bound if meters are absent. No scientific run is authorized merely
because the rough analytical ceiling fits.

After small controls, cold full A/B pilot AND both full physical mutants must
pass their expected effects through C. Seal a spent+TWICE remaining(main A+B)
+delivery forecast for EVERY cap before main. Weak/failed pilot or budget
stops dependent science, without post-pilot repair, smaller selected domain,
new code or retrospective credit. Before pilot, repairs require retained
failure, new Git seal and repeated affected controls. If paper failed, a
theorem-only seal would replace the numerical branch; no replacement code.

## Delivery and unstarted questions

Own only this results directory, notes/CAUSAL_CORRECTION_STREAM_20261101.md,
and notes/pending/step843_IDEAS_ROWS.md. Bulk stays ignored with hash/size
manifest and exact regeneration commands. Commit staged artifact/whitespace
checks and push low-thread Git with maintenance disabled; rebase on rejection.
Preserve original Git freeze ID/UTC/source blobs across rebases.

Rank >=5 unbuilt questions without starting: (1) identify a concrete family
consumer that actually needs this paid framing/delay; (2) characterize unknown
phase synchronization with substitutions; (3) deletion/insertion framing;
(4) tight memory lower bounds under this fixed interface; (5) branch-dependent
termination side-information accounting; (6) finite-block high-rate decoder
construction. Rest coding extensions after delivery absent a concrete family
consumer; no automatic high-rate tuning. No automatic cadence renewal.

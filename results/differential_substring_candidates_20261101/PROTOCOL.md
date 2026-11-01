# Frozen complete protocol

Step856/new1063/852-U2, lane3. Start20:52:52Z, paper by21:37:52Z,
science cutoff23:22:52Z, hard end23:52:52Z, November1 2026. One serial scientific
worker, no subagents. No Eye or other native source/key/grammar search.

Read interfaces are public supplied model data only. Decoder input dictionary
contains N,A,rho,dfa,I,F,p0,wire and diagnostic id/name/grammar/b fields. rho is
a supplied bijection; dfa is a supplied complete deterministic transition table,
I is a set of valid (source-register,DFA-state) pairs, F valid DFA states. All
algorithms consume rho/dfa explicitly, so the theorem is not restricted to the
four named recipes. Diagnostic b is used to manufacture queries, not decode.
General arbitrary-table/I/F correctness is proved in PROOF; 12 fixtures alone
are not an application interface. Unknown predecessor or entry relation unpaid.

Fixed full domain: tiny N5/A3, p0=0; rho(q)=q and (q^3+7)modN (852's two
bijective names); all40 ternary b words of lengths0,1,2,3, in length/radix order.
Four grammars in order FREE,NOZERO,NOEQUAL,STARTZERO: 320 rows. Native N83,
A27 and30, both names, same grammars, ONLY b=[],[0],[1],[0,1],[A-1,0,1],
[0,0,1,0]:96 rows. Total416. No sampling, filtering or survivor-only report.

Literal complete DFA conventions (symbols0..A-1): FREE state0 loops, F={0}.
NOZERO start0, dead1; from0 symbol0->1, others->0; dead loops; F={0}.
NOEQUAL start0, last-symbol states a+1, deadA+1; start on a->a+1; statep+1
on a=p->dead else a+1; dead loops; F={0,...,A}. STARTZERO start0, live1,
dead2; from0 a0->1 else2, live/dead loop; F={0,1}. Epsilon accepted by all.
All full queries explicitly reset grammar only, I={(s,0):s in Z_A}; physical
s is unknown, never reset to0. Native no A^length enumeration. B's A^2 local
transition table compiles a one-event law, not source-word enumeration.

A chronologically propagates offset source registers and DFA states. B builds
a separate local inverse/product relation from forward source equations and
propagates its tagged entry paths. Both store ALL rejected paths too. Each path
records initial pair, source, entire DFA path, acceptance, physical replay wire
and full (s,p) states, then independent inverse of that replay. Physical replay
IS the candidate's forward construction; no redundant uncharged forward pass.
C independently enumerates at most A initial offsets per full query (general
I costs |I|), constructs sources by cumulative differences, checks every grammar
path, builds physical replays, inverses the ACTUAL reported replay, checks all
accepted/rejected groups, multiplicities, certificates, observer and decisions.
Source grouping is by distinct words, not entering states.

Oracle: ONCE per tiny name/grammar, enumerate all40 source words and3 entering
s,960 total rows,2448 events, even grammar rejects. Independent physical
equations and direct grammar predicates build a wire->distinct-source/pair
dictionary. No per-query enumeration, no native source enumeration. Shared
oracle tables are used by both complete streams; retained enumerations expose
the entire work. Cold/main each compares ALL320 tiny candidate sets.

Route: query -> candidate inverse/source -> physical forward/replay -> inverse
of replay for ALL paths -> observer -> decision -> COMPLETE entire report ->
ENTIRE JSON parser -> separate C full semantic consumer. Eight sealed streams:
query,candidate,physical,observer,decision,report,parsed,consumer. Every row,
including empty/rejected/ambiguous/unchanged, is retained. Parser reads all bytes
and rejects malformed/trailing data. No hash or schema rejection earns physical
sensitivity. C finishes all expected rows after mismatches, even omissions.

12 separately costed fixtures: FREE epsilon; NOZERO b011 (no candidate);
STARTZERO b10 (unique); FREE b01 (ambiguous); empty I; empty F/epsilon;
NOEQUAL actual reset prefix b1; suffix b01 with its supplied carried relation
and observed p2 (all source paths disagree with a silent grammar reset);
invalid N5/A3 digit3 (wire4 at p0); unknown label99; epsilon with entering
(0,0),(0,1),(1,1) in STARTZERO; supplied two-state parity DFA with I
{(0,0),(1,1),(2,0)}, F={0}, b11. The prefix is actually decoded/replayed and
its accepted terminal (s,q) pairs furnish suffix I. Extra prefix preparation
is paid. Three lawful routes: entire fixture bundle, transported naming using
B, actual cap0 path-work exhaustion with INCOMPLETE report. The latter yields
no complete uniqueness claim; owned OS interruption is a separate probe.

19 faults, regenerated baseline reports each: reset physical s0; ignore grammar;
ignore F; ignore I; count epsilon per initial pair; reduce invalid digit modA;
omit candidate; omit empty row; omit row; fabricated uniqueness; wrong grammar
reset on carried suffix; wrong physical predecessor; inverse corruption; verdict,
summary and report corruption; cap0 falsely COMPLETE; truncation; trailing JSON.
All must be rejected; two malformed reports receive parser credit only. Other
faults must reach the entire semantic C. Required failure stops dependent main.

Cold A/B entire416 both must pass C, exact dictionary agreement, FREE nonempty
ambiguity and NOEQUAL either zero or A candidates (epsilon one), and at least
one STARTZERO/NOZERO reduction. NOEQUAL is not required to remove ambiguity.
Two FULL physical mutants use A to regenerate every query and every physical
candidate replay: M1 uses b=(a+s)modA; M2 uses correct b=(a-s)modA but updates
physical s=b instead of actual a. Inverse/expectations remain lawful DIFF;
every empty/unaffected row remains and C checks all. Each must show actual
physical/source-law AND source-inverse failures, not merely counts/errors/schema.

After all pilot/control/oracle/bounds pass and independent arithmetic checks
spent+TWICE remaining+eight UNUSED equivalent reserves+delivery, unchanged mainA
and B run from absent directories. B never reads A outcomes. Compare all eight
streams only AFTER both seals. One author, known paper expectations, shared
recipes/schema/parser/grouping/assembly (C independently groups and observes),
and shared proof are disclosed. This is algorithmic diversity, not human or
theoretical independence or a new source-population experiment.

Postfreeze required proof/power/control/physical/accounting failure stops main;
no scientific repair, lower domain, reseal or observed-cost rescue. Original
files, UTC, SHA256, raw Git objects/source blobs remain pinned through rebase.
This extension earns no independent cadence: completed852/nextdue857 unchanged.
No Eye fit/read/hash, recovered text, source likelihood, weights/key bits, Tier2,
recovery-gate credit, natural grammar motivation or follow-up starts.

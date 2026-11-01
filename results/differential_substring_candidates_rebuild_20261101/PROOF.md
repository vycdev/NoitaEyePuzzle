# Independently derived supplied-interface decoder, before outcomes

New1071/856-R1, step859. This is a new implementation and freeze, not an
amendment to historical856/4d005dbb. Its failed-control status is immutable.

Assume supplied integers N>A>=2, a bijection rho on N coordinates, a complete
DFA delta:Q x Z_A -> Q, framing of the ENTIRE wire, predecessor coordinate p0,
entry relation I subset Z_A x Q and terminal set F subset Q. These are explicit
inputs and their validity is a precondition. Unknown key/rho, predecessor,
framing, entry relation and any natural-source justification are unpaid.
A missing transition must be represented by an absorbing nonaccepting dead
state. The literal experiment uses the exact856 four DFA conventions.

The physical rule is b=(a-s) mod A; p'=(p+1+b) mod N; emit rho(p'); s'=a.
Invert each entire wire label to a coordinate. Unknown labels reject. Let
b_t=(p_t-p_(t-1)-1) mod N. FIRST reject any b_t>=A; reducing such a value
modulo A would falsely admit a carrier increment that does not exist. Then
for each permitted offset s occurring in I, let c_t=sum_(j<=t)b_j mod A and
w_s[t]=(s+c_t) mod A. Follow the supplied DFA separately from EVERY compatible
(s,q) in I. Retain every accepting and rejecting path in the diagnostic report,
and group accepted paths by DISTINCT source word, preserving all entry pairs,
full DFA paths, physical states, actual emitted labels and actual replay inverse.

Induction proves necessity: a lawful physical step uniquely determines its
b in 0..A-1 because N>A. Since s'=a, the next register equals s+b mod A;
iterating gives exactly w_s. DFA determinism gives its unique grammar path
for each entering q. Sufficiency follows by substituting w_s back into every
physical step: differences are b, coordinates and emitted labels match the
ENTIRE supplied wire, and accepting endpoints are exactly F. Thus grouping
accepted paths is sound and complete, including empty I or F. Invalid digits
or labels give no source regardless of I,F. No likelihood or language model
is involved. The implementation enumerates at most |I| paths, never A^length
source words; O(n|I|) transition/output work with supplied finite key/DFA.

For epsilon all registers and DFA states stay unchanged. Every (s,q) in I
with q in F witnesses the SAME empty word. It is counted once if any such
pair exists, otherwise zero. State multiplicity can exceed source count.
For a nonempty valid wire the first source symbol s+b1 distinguishes offsets.
Consequently the source set is a singleton iff EXACTLY ONE source offset s
has at least one accepting entry q. Multiple compatible q at that offset do
not destroy source uniqueness. Epsilon needs existence, not one offset.

For nonempty ambiguity two different surviving offsets give different source
words and two full replays of the same wire. An ambiguity certificate contains
the two words, all compatible path indices, entries, grammar paths, physical
traces and inverse traces. C checks their distinctness and all equations.
A uniqueness certificate is the full accepted/rejected entry enumeration with
exactly one distinct accepted source (or the epsilon existence exception).
This is conditional finite source uniqueness, not state/key identifiability.

Translation by k of the entry register and every source symbol leaves all
b,coordinates and wire unchanged. If both translated entry/grammar/endpoint
paths are permitted, ambiguity persists. FREE and NOEQUAL are fully translation
invariant with reset grammar and all offsets; every nonempty FREE query has A
sources, and NOEQUAL has either zero or A. Epsilon has one. STARTZERO breaks
symmetry: a nonempty legal wire allows precisely offset -b1; NOZERO can reduce
surviving offsets, possibly to zero. These facts do not propose an Eye grammar.

For a nonreset suffix, carry BOTH the physical terminal s and the DFA terminal
q from actually accepted prefix paths, along with the observed boundary p.
Silently resetting either state changes the supplied interface. Our prefix b1
is physically decoded; its accepted endpoints form suffix I. C independently
derives that relation. A few fixtures test this implementation; the general
DFA/I/F theorem is proved here, not empirically certified by twelve examples.

Independent witness equations: reported states (s_t,p_t), source a_t, reported
physical digit d_t and actual output y_t must satisfy d_t=(a_t-s_t) mod A,
s_(t+1)=a_t, p_(t+1)=(p_t+1+d_t) mod N and y_t=rho(p_(t+1)). Under identity
rho, the last equality is y=p. Under named rho it is y=(p^3+7) mod N, NOT y=p
or a numeric label shift. C also re-inverts the ACTUAL emitted y from the
ACTUAL initial replay state. Its recovered source must equal the reported
source. Wrong predecessors additionally violate the supplied p0/entry boundary.

Report invariants are separate from physical laws: accepted paths partition
into exactly one group per distinct word; each group's indices refer to actual
accepted paths with that word; every accepted path appears; rejected paths
appear in none. The observer is total on the frozen path/group schema: empty,
missing or inconsistent joins yield diagnostics and null witnesses, not an
exception or recomputed repair. C reconstructs groups independently and visits
all expected rows even when rows or paths are missing. A coherent false-law
report can have internally consistent groups; it still fails physical checks.
Field corruption can preserve lawful physics but fails semantic checks. Neither
an exception nor parser/schema errors counts as physical sensitivity.

This consumer completes a conditional candidate-set obligation distinct from
852's all-window obstruction. Focused historical note/proof/protocol/failure
and the current IDEAS/map were reviewed; no857/858dependency or Eye inputs.
No recovery-gate or independent cadence credit follows from implementation.

# Independent finite transducer reciprocity proof (851, new1053/850-R1)

Start: 2026-11-01T20:02:55Z. This paper and DESIGN are derived from the owner task,
without opening step850's note, detailed proof, tables, code, certificates or bulk.
Outcomes in the task are disclosed. One author; algorithmic independence, not blindness.

Let A be a nonempty finite ordered alphabet and Q a nonempty finite state set.
Choose reset r in Q, permutations f_q:A->A, and any total source-attached
transition d:Q x A->Q. On source a, machine T emits b=f_q(a), then sets
q=d(q,a). Each application starts afresh at r. No constraint of local involution,
state minimality, reachability of every Q, or update invariance is assumed.
The empty source maps to empty source and has no failing edge.

## Composition theorem and complete finite certificates

Consider pairs (q,s), initially (r,r). For every source a, write
b=f_q(a), c=f_s(b), and take edge (q,s) --a--> (d(q,a),d(s,b)).
Let R be the least set containing the root and closed under ALL these edges.
Then T squared is identity on all finite source words if and only if
f_s(f_q(a))=a on every labelled edge out of every pair in R.

Proof: induction on source-prefix length identifies exactly these two running
states in the two applications. If all edges satisfy the equation, every
character is restored. Conversely, each reachable pair has a finite reaching
source; if its a-edge fails, the reaching source followed by a fails (possibly
already on an earlier character). Thus necessity holds without internal state
identity. A finite YES certificate lists the root, exactly R, all |A| outgoing
labelled edges and their local values, and a parent/depth for each nonroot
node. Parent chains prove reachability; complete closure proves no reachable
node is omitted. A checker must verify actual transitions, all labels exactly
once, parents at depth minus one, root depth zero and shortest BFS distances.
Unreachable declared states need not be reached; the INPUT domain must still
retain machines and declared words containing unchanged/empty cases.

For NO choose the shortest source word failing T(T(w))=w, breaking ties by the
SOURCE alphabet's lexicographic order. A shortest reaching path to the pair
before its first bad edge can be simple. Consequently 1 <= |w| <= |R| <= |Q|^2.
A BFS ordered by source labels returns this shortest source witness. A complete
NO certificate here also lists the entire reachable labelled graph, not just a
path. Its word is checked by two direct runs from reset, and minimality is
verified by independent shortest distances and source-shortlex search, not by
trusting a supplied length. A merely replayable word proves NO but NOT minimality.
A graph traversal capped before closure yields INCOMPLETE, never YES.

## Supplied inverse and an independent equivalence route

At inverse state q with received b, recover a=f_q^{-1}(b), emit a, then update
q=d(q,a), using RECOVERED SOURCE. Induction shows the original and inverse state
paths coincide, including epsilon, and both I T=id and T I=id. Updating from b
instead is unjustified. In particular T^2=id iff T=I as finite-word functions.

A separate generic equivalence engine runs T and explicitly constructed I on
the same input v, with state pair (u,s); compare f_u(v_i) with f_s^{-1}(v_i),
then update u=d(u,v_i) and s=d(s,f_s^{-1}(v_i)). All reachable comparison edges
must agree. This independently reconstructs I rather than importing composition
edges. A failing equivalence word v corresponds to source w=I(v): T(w)=v and
T(v)!=w. Length is preserved. Minimal LENGTH transfers, but lex order generally
does not. To select canonical SOURCE witnesses the equivalence search must
order path labels by their recovered-source sequence, or map ALL candidates of
the minimal length before choosing source-shortlex. Ordering v lex is wrong.
The implementation design uses recovered-source ordered shortest paths.

## Distinctions and counterexamples

Reciprocity concerns source composition from the SAME reset. It does not mean
wire output is an involution, reading backwards undoes the transform, local
maps must individually be involutions, internal pair states must be diagonal,
or raw final states must match. Observable residual equivalence compares all
future outputs; distinct named states may implement the same residual. A YES
proof only needs the reachable composition edge equation. A reachable local
3-cycle can be cancelled by a different state's inverse map, so a FORK fixture
with such reachable maps must be judged by composition, not excluded locally.
Conversely locally involutive maps can fail once their source-attached updates
drive the second application to a different state. Redundant and unreachable
states are legal. Reset changes can change the answer; renaming all source and
state labels while conjugating every map, transition and reset changes no law.
Naming is covariance, not a statistical null.

## Physical carrier

With N>|A| and position p initially supplied, first transform a to b, then emit
p'=(p+1+b) mod N, retaining p'. Every increment lies in 1..|A|, hence no adjacent
output equals p (including the supplied initial position). Carrier inverse
recovers b=(p'-p mod N)-1, checks b in A, then uses I with recovered a updates.
Replay reconstructs every wire position. Source reciprocity and this carrier's
invertibility are separate. Source/state/coordinate conjugacy must transport
reset, local maps, transitions, supplied starting position and arithmetic; no
unpaid inferred reset, alphabet naming, framing, state or natural-source prior.
No Eye claim, probability, key bits or recovery credit follows from this theorem.

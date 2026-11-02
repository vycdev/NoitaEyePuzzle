P retains the867 physical convention. Before output t, card c occupies
site s[b,c,t]. The transition first rotates s to x=(s−1) mod N, then applies
the involution T[a] of the FIFO3 leaving letter, when one exists. Each
T[a] has exactly three disjoint swaps on each confined support. Outside
these supports it is identity. An observed card is at a read-bank site;
when its plaintext letter and previous three letters are known, that site
is the single bank entry indexed by their summed naming shift.

The path pass starts every card at its supplied initial site, intersects
every occurrence with its observation-site set, and propagates site sets
forward and backward over the whole body. When a commit letter is not yet
known, its transition relation is the union of all letter-action domains.
This relaxation can add paths but cannot remove a legal trajectory. Reverse
steps use involution reciprocity and undo the rotation in the reverse order.

For a known commit letter a, if all surviving paths force pre-action site x,
the possible images of T[a,x] intersect the next site set. If the destination
y is forced, involution symmetry gives the corresponding constraint on
T[a,y]. A non-singleton source does not justify deleting arbitrary unused
action edges; the implementation does not do that. Image domains are made
reciprocal, assigned mates remove occupied endpoints, exact swap cardinality
is enforced, and singleton images become assignments. Every cut is trailed
and undone at the corresponding DFS branch boundary.

P repeats867's chronological plaintext propagation after these cuts until
the action-domain fixed point is reached. PE's detector output is soft under
the pre-main calibration decision, so it changes value order only. PEL's
excluded-book order-three language score also changes order only. PO alone
uses the source plan as hard classes, allowing known class values to determine
future observation sites or delayed commit letters. PO is an oracle.

Completeness/retention is checked against full finite catalogues, including
all completions of unused action images. These finite controls do not prove
practical full-size recovery or identify the Eye family. A selected complete
witness is accepted only after a separate decoder, physical encoder and
character recount agree. Capped partial traces have no recovery or exclusion
credit. Ciphertext equivalence means exact equality of every re-encrypted
message under a legal recovered key; it does not mean recovering the planted
key's unused action entries.

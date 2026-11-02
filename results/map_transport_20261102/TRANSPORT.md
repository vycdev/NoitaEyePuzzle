# Frozen I_ARC transport forecast (step 914)

Frozen before fresh validation. Source input is literal synthetic plaintext, lengths,
opening frame, alphabet, and frontier groups. The forecast function accepts **no
ciphertext and no test key**. It is a structural forecast, not an assertion that
key-dependent endpoint discovery is deterministic. K_N1 is report-only and is not
covered by this theorem because its guard can depend on a preceding output card.

## Exact rule and proof

All positions are zero-based and intervals half-open. Let body i have plaintext
p, body j have q, and p[s:e] = q[u:u+e-s], with d=u-s. In I_ARC window=delay=3,
output at t is D_t(read[(p_t + sum(p_h+1, max(0,t-3)<=h<t)) mod A]). After
output, D_(t+1)=D_t composed with U_(p_(t-3)), or S when t<3. Every U and S
is a permutation. Each body resets to the same initial deck; each read bank is
injective, has A positions, and the bank and actions are shared over the packet.
The irregular bank is independent of its one-step ring successor; this ensures
no adjacent repeats under the legal action construction, but is not needed for
this transport theorem. Reader order and action arrays are part of the key.

At relative time r=3, both naming windows contain exactly the same three copied
symbols. Their future delayed action inputs agree until the copied segment ends.
Let F = D_j,(u+3) composed with inverse(D_i,(s+3)), a permutation **of card
labels**, not sites. Induction gives D_j,(u+r)=F composed with D_i,(s+r) for
3<=r<=e-s, because both decks compose on the right with the same action.
The selected read sites also agree. Hence c_j[u+r]=F(c_i[s+r]) for
3<=r<e-s. The guaranteed isomorph core is [s+3,e) paired with [u+3,u+e-s),
length max(0,e-s-3), same offset d. This proves equality of both partition
signatures, irrespective of the earlier decks, reader bank, frame or offset.
It does **not** assert equality of the two complete decks or plaintext semantics.

For earlier starts, the exact necessary and sufficient condition for a block
[s+a,s+b) is equality of its ciphertext equality partitions: for every r,v in
[a,b), c_i[s+r]=c_i[s+v] iff c_j[u+r]=c_j[u+v]. Equivalently the output pairs
form an injective partial map. The three-character rule is a universal sufficient
condition; it is not necessary. Equal earlier naming sums alone are insufficient,
since unequal delayed actions can change the relative deck chart. If the two
entire preceding three-symbol histories match (including reset sentinels), the
common-chart induction starts at r=0 and loses no symbols. At two body starts,
identical reset histories also give identical decks and literal ciphertext;
these openings are excluded by the discovery cut and literal-overlap rule.
Copies touching only one body start still use the generic three-character core;
reset S steps and actual earlier characters cannot silently be identified.

With the same key, plaintext and ciphertext LCP lengths coincide. Through the
shared opening all states agree; at the first unequal plaintext character the
same naming sum selects distinct injective read sites in the same deck. Thus
core751's global cut[j]=max LCP(i,j), i<j, is known from plaintext alone. A core
must be clipped at max(cut[i],cut[j]-d). Literal source observers instead count
nonzero-offset runs without these cuts. Generated topology cells retain their
own frame/frontier in both observers; the default supplied frame is unchanged.

## Discovery, length thresholds, merging, and ciphertext-only blocks

A core must leave >=24 characters to be a candidate. Copies of length24..26
may therefore vanish; length27 yields only24 guaranteed characters. Even a long
core needs n-distinct>=3 and at most25% identical aligned ciphertext characters.
Those are key-dependent. Discovery grows each bijective map maximally rightward,
then rejects a start whose preceding pair is compatible. The 24/richness/literal
checks are applied to that maximal right extension; one must not filter a short
core and then assume it appears as a separate hit. A maximal extension can change
those filters too. These clauses and all M/R/J/largest/unused/confinement clauses
are exactly core751 plus 911's map code, not a new map definition.

A new character pair may be compatible with a partial chart despite a plaintext
mismatch: the source and target output labels may both be unused, or may agree
with an existing mapping. Thus a block can extend into the initial transient,
past the repeat's end, or across a mismatch separating two repeats. These are
ciphertext-only windows without requiring another literal length24 repeat.
Random equality-pattern matches also create windows. The exact partition
criterion above proves both possibility and how to reject a proposed extension.
No key-free universal endpoint formula exists: keys affect output equality
patterns, rich counts, literal overlap and accidental extensions. The initial
label deck alone cannot change equality patterns, but changing bank/actions can.

For each fixed (i,j,d), raw discovered intervals merge iff they overlap with
positive length (next.start < current.end), taking their union. Merely touching
intervals remain two merged passages. All raw windows, including overlapping
ones with potentially different charts, contribute edges to the positional
union-find. M counts merged passages; R/J/largest/unused/confinement come from
that same positional graph. Hence splitting and merging can change M without
changing the graph, and boundary changes can alter R/J or join graph classes.
This is proved directly by the edge-union definition and exercised by independent
recount and the disabled-merge fault. Offset is always target-source, d=u-s.

## TRANSPORT_FORECAST, frozen operational rule

Enumerate every maximal literal cross-body run of length>=24, including d=0.
Remove exactly three leading characters, clip at the plaintext-derived global
opening cuts, and discard resulting cores shorter than24. Admit every remaining
core (optimistic about key-dependent richness/literal filters), merge positive
overlaps at fixed pair/offset, then apply the unchanged six MAPW clauses. No
accidental extensions, short-copy rescue, or chance maps are forecast. Output is
a complete predicted passage list and packet MAPW. This deliberately explicit
key-free forecast can fail validation; measured ciphertext alone grades stage3.

Packet agreement is exact MAPW Boolean agreement. Passage agreement is strict
exact-coordinate Jaccard TP/(TP+FP+FN) on **merged** (i,j,s,e,d) windows; missing
and extra windows are errors, including endpoint changes. We also report
same-pair/offset core coverage as a diagnostic. Clopper-Pearson95% intervals
are reported as requested; passage clustering means those passage intervals
are descriptive, not independent-passage population confidence claims.
TRANSPORT_EXACT requires >=99% packet and >=98% strict passage agreement on
both fresh sets. Otherwise TRANSPORT_PARTIAL if stage1's <=5-unexplained gate
passes. Validation cannot modify the forecast or use held-out keys.

The 911 discordance receipt assigns a primary cause by the first sufficient
counterfactual transition (unclipped trim, then opening cuts, then measured
discovery), and gives nonexclusive transient/extension/mismatch/chance tags
with every passage witness. This decomposes the measured difference without
claiming a unique causal key parameter. Algebraic proof is primary; exhaustive
toy history/action checks and two full-size known-synchronisation plants are
supplementary. Each of three injected faults must reach FAILED_CONTROL in the
same final control reducer before fresh seeds are drawn.

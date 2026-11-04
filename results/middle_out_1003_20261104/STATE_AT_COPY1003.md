# State at a copy

The model uses a fixed injective reader bank r, one permutation U_a per
plaintext letter for each fixed action keyword, a free bijection q from public
glyphs to initial sites, and shared reset decks. Let F_t map current sites to
initial sites, so F_0=I, F_{t+1}=F_t U_a, and q(c_t)=F_t(r_a).
Composition is right to left. The A27 bank is 3a and the A30 bank is floor(83a/30).

For two entering maps F and H define Delta=F^-1 H. After letters a,b,

    Delta_next = U_a^-1 Delta U_b.

On an equal-plaintext passage b=a, this is conjugation. Its cycle type is
preserved; it does not become an identity or a known permutation. In glyph
coordinates the other relative map is

    rho = q^-1 H F^-1 q.

For a common letter the middle U_a U_a^-1 cancels, so rho remains constant
over the entire copy. Every aligned output satisfies c_right=rho(c_left).
This is the distinction in step198: the relative site map is conjugated,
while the relative label map is constant. No commutation of different
letter actions is assumed. The argument applies to CL and both A4 charts.

An isomorph supplies exactly a partial injection pi from left glyphs to right
glyphs, including all its repeated-glyph consistency requirements. If the
entering maps were known it would force

    q(pi(x)) = H F^-1(q(x))

for each observed left glyph x. For known F,H,q a copied position has

    {a : F(r_a)=q(c_left), H(r_a)=q(c_right)}

as its exact letter domain: zero or one letter, since r and F are injective.
For partial naming the same formula is interpreted as a finite-domain
constraint. Its domain can contain between zero and A letters. Before any
entering-state or naming information, the first copied position has A
letter choices; the remainder of the word can reduce those choices.

With freely unspecified entering maps an isomorph alone forces **zero
absolute q bindings**. To see this for every q, start with any legal local
deck and common word that generates the left trace. Complete pi to a full
glyph permutation and relabel the entering deck by it. This generates the
right trace on that same word. Convert the resulting decks to F,H using q.
Thus every absolute naming is compatible with the same local observation
when the entering decks are free. A second isomorphic trace has exactly
the same local-word domain as the first, with its free entering deck renamed.
This is an existential statement about local decks, not a claim that every
word has the observed equality pattern.

The shared reset and intervening prefixes restrict F and H to products of the
specified actions. Connecting the copy to that reset therefore supplies global
constraints which the unmodified 981/991 solver does not explicitly propagate
as plaintext ties. The verdict is **COPY_RELATIVE_STATE_ONLY**, not the stronger
COPY_ADDS_NOTHING stopping condition. It motivates testing whether starting in
that local chart makes those global connections practical.

More explicitly, for each fixed keyword and exact starts s,t the entering maps
must be F=U_{p_0}...U_{p_{s-1}} and H=U_{v_0}...U_{v_{t-1}} for legal prefixes
p,v, respecting every supplied opening and every observed prefix glyph under
the same q. The exact unknown word domain at copied offset j is the union of
the reader-domain formula above over all such prefixes, namings and earlier
common letters. It is not a uniform A-way domain at every offset. Given legal
F,H and a left word/trace, the partial-isomorph equations are necessary and
sufficient for the right trace of that same word: the constant full rho maps
each left emission to its specified right emission. The zero-binding claim
uses freely unknown entering maps; it does not discard these prefix-product
constraints from the actual whole-message problem.

Equal ciphertext patterns do not conversely prove equal plaintext. The middle
engine supports two precise predicates: without supplied copy equalities it
enumerates exactly 981/991's answer set; with copy equalities it enumerates the
subset satisfying those additional framing assumptions. Requiring the second
set to equal the unfiltered first set would be a different, generally false
mathematical requirement. The reduced controls compare both sets explicitly.
No true Eye plaintext equality is asserted here.

LEMMA1003.json records 12 reduced instances, 691,200 transition equations,
complete 32-word local-domain comparisons, and four true-key full-size plants.
The latter verify 18 copies and 612 paired positions each, with one joint letter
per position and exact physical re-encryption of all nine messages. The 612
pair comparisons reuse positions; they are not independent observations.

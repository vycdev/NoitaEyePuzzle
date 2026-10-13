# Rotation-shuffle GAK with an arbitrary initial deck

Status: completed Tier1 screen11, NOTHING. All1378 partial maps force invalid
mapped edges; all2118 paired merges conflict. No valid candidate reading.
Executed assumptions and original selected status are preserved in the
result package context snapshot; this status is an interpretation update.
Hard deadline: 2026-10-14 18:45:18 UTC. One actual run <=3600seconds.

Keep exact EN27/FI30/EN31/FI34 memberships and canonical ranks p. Initial
D0 is ANY83-card permutation. A letter chooses j=s*p+u mod83. Emit D[j],
rotate the entire deck left j, then pull3: newD[i]=rotated[3*i mod83]. Require
s nonzero and all valid letter cuts nonzero. The emitted card lands at0 and
cannot be selected next, giving no adjacent repeats. c0 is metadata; common
reset beforec1; carry15header events into the body. No body reset.

Normalize v=u/s and D0_normalized(k)=D0_original(s*k). This exact position
scaling covers every nonzero s, without recovering a complete key. Before
eventt: D_t(i)=D0(a_t+3^t*i), a0=0. Emitted original coordinate is
x_t=a_t+3^t*(p_t+v); next offset a_(t+1)=x_t. Thus
x_t=sum_(k=0..t)3^k*(p_k+v). Compile every known crib and match its exact
coordinate/ciphertext equality patterns. Passing derives only injective
partial assignments D0[x_t]=c_t. Join every compatible G24/G20 pair at the
same inventory/v, enforcing both slot agreement and inverse injectivity.
Check every shared member; imposing its repeated opening is compatibility.
There are40411supported singleclasses and2093035supported nominal joins.
Separate pattern preclusions, executed joins and conflicts in the counts.
Joined maps still leave>=39slots unknown. Do not fill or fit those slots.

The state can resynchronize after a gap. With two mapped adjacent cards,
p_t=3^(-t)*(x(c_t)-x(c_(t-1)))-v. Event0 uses known entry offset0. An unknown
card leaves its coordinate symbolic; a later mapped card establishes the
NEXT offset even when its own plaintext is unknown. The next mapped card
can decode. Keep global event indices, phase and explicit gaps; no fabricated
coordinate or character crosses a hole. An out-of-inventory rank/cut on a
fully mapped edge contradicts the partial map, including after a gap.
Retain known-invalid and underidentified maps separately. Re-encrypt only
identified runs with a stated known entry offset/phase; gaps give no ordinary
full/header/body plaintext credit. Human reading covers every generated valid
conditional fragment/full gap display, with origin references and supplied
opening echoes distinguished. No automatic language claim or null p-value.

Read-only preflight checked exact map/notes/source scopes: screen08 used
ordered D0(i)=i+rho; old modular/affine shuffle results used fixedASCII cuts
and body resets. The stopped hidden-wheel solver fits missing coordinates
in a different static-step model. None is reopened or imported here. This
is a historical rotate/common-shuffle mechanism with a new deterministic
crib/initial-deck leaf, not a new family or fitted-recovery-gate completion.
Pure synthetic preflight algebra earns0implementation/actual credit.

Before actual input require four NEW non-affine arbitrary full decks and
distinct admissible v values. Compare literal83-card rotate/scatter against
all coordinate/states and all82scale gauges; repeat/injectivity/joint conflicts,
unknown gaps and recovery of a known offset, known letter after gap, invalid
mapped edges, phase41, originalslot0/card0 vs physicalcut0, metadata/common
reset/header carry and strict sparseUnicode packet guards. Partial truth
assignments are implementation checks, not blind/full-key recovery.

Rotate agent owns scripts/tier1_arbitrary_rotate_deck_cribs.py and
results/tier1_arbitrary_rotate_deck_cribs_20261013/ in the existing isolated
geometryWT. Exact allowlist: primaryAGENTS.md,notes/SOLVE_GOAL.md,
notes/IDEAS.md,this plan,notes/{ROTATE_CUT_DECK_PLAN_20261012,
ARBITRARY_INITIAL_DECK_PLAN_20261012,MODULAR_SHUFFLE_EDGES,
AFFINE_SHUFFLE_FOUR}.md,data/research-map.json;08/09RESULT.json and
corresponding source TEXT only (copy/reuse with provenance, no old execution/
import); grimm_small_cribs_20261012/{COMPACT_PREFIXES,ALPHABETS,RESULT,
INPUTS,MANIFEST}.json. Canonicaldata/derived/messages.json only after held
final source/controls/preparation and root launch. Scientific source/settings/
packet/AGENTS/SOLVE/selected plan hold; progress notes are provenance.
Generated maps/traces/gap outputs have raw/decoded manifests and regeneration
commands. No privatefixture/run_all/broad searches, fitted solver, children,
reviewers, new map entry, downloads, Git or primary writes. Root integrates
the completed result and genuinely reads the resulting conditional fragments.

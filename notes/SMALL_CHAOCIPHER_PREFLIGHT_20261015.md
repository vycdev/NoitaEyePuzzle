# Small plaintext, two83-card books, reserved right card

Status: completed Tier1 NOTHING at12:23:01UTC,October15,2026. One0.031s
actual; all860 complete candidates fail E1 byc5. All21 diagnostic strings/
38 characters were read; no substantive text. Root owns source/results.
Budget12:15--13:15UTC met; actual cap300s. Original rules below.
Global deadline remains October17 05:46:59UTC. A read-only helper checked
scope/derivation with exact named notes/source only and owns no paths.

Use fixed EN27/FI30/EN31/FI34 memberships/orders from37; plaintext characters
have numeric card IDs0..N-1. Both books contain ALL numeric IDs0..82, but
right IDsN..82 are unused plaintext cards, not a83-character alphabet.
The historical P83 plaintext catalog is not an input or a new constraint.

Eight literal NFC-uppercase keys only: LUMIKKI,KOLMISILMÄ,NOITA,SAMPO,
KALEVALA,VÄINÄMÖINEN,ILMARINEN,LOUHI. A word unsupported by an inventory
stays unsupported; no accent deletion. L_base=stableunique(ord(ch)%83 for
the word, then0..82). R_base=stableunique(index_in_small_inventory(ch) for
the word, then0..82). One word determines both books; no independent second
keyword or seed/RNG. L_rho[i]=L_base[(i+rho)%83], R starts unrotated.

Before EVERY symbol, swap R[0] with the current location of reserved card82,
in the RIGHT book only. For plaintext card p, j=R.index(p), emit L[j].
Then use the declared Chaocipher mutation with final midpoint41: rotate L
leftj and move index1 to41; rotate R left(j+1) and move index2 to41.
All indices refer to the rotated book before extraction; insertion is final.
Same books/rho reset for allnine; c0metadata/c1text/header15carry.

Left mutation retains the last emitted card at L[0]. Reserved82 at R[0]
forces all valid plaintext selections to j>0, so adjacent text output cannot
repeat. The first text/metadata boundary is outside that guarantee. Shared
reset gives shared starts. A fixed relabeling of L commutes with the rule
for identical R states/plaintext, but arbitrary observed Eye isomorphs are
not automatically explained.83-range/flatness/mod101 have no claimed cause.

Pin R before first-character derivation. For known first character p and
first text label c1, rho=L_base.index(c1)-R_pinned.index(code(p)) mod83.
That is a COMPLETE word/inventory/rho key, with no free deck entries.

Pre-actual improvement,12:20UTC: enumerate ALL N first-character cribs, rather
than assume any of518 opening phrases. There are28 supported word/inventory
models and2324 nominal rotations.860 complete keys are derived from valid
first characters; the other1464 rotations necessarily decode E1's first text
card outside the small alphabet. Four unsupported word/inventory models add
332 unsupported rotations. This exhausts the declared word/rotation key space
without a phrase assumption. Book aliases and shared computations do not
supply independent evidence.

Check each derived key on E1, then allnine if it remains valid. Stop at the
first invalid/dummy ID, keeping its exact position/value, the valid prefix
and how many slots/messages are unexamined. Never reduce invalid IDs modulo
N, invent letters or claim the unexamined suffix was decoded. Cipher-controlled
states could continue, but that key is already outside the declared plaintext
inventory. Read every nonempty uncribbed valid prefix as a KNOWN_INVALID
diagnostic; the imposed first character is masked. For a fully valid key,
read allnine continuations, verify shared openings and ordinary re-encryption.
Only then may the old518 source guesses annotate an opening; they are not
required for an otherwise readable key. Credible text triggers Tier2 notice.

This is an invented adaptation of an old cipher, not a novelty/author claim.
Earlier equal83 tests lack this per-symbol right marker swap and use different
card/letter books. The old unequal83/82 rule has an82-card right book,
reads r and emits L[r+1]; it is not this83-card swap-to-pin update. The
plain unguarded candidate was withdrawn before data because it lacks the
no-repeat guarantee. No alternative variant will be tested in this screen.

Exact scientific input allowlist:
- scripts/tier1_lore_prefix_cuts.py,SHA256
  fe8d5b964fee3d9098bcbf8e89ab8a63ab2db57742a41f1e1502699aeae52f44;
  only four memberships and pinned crib-reader/known-prefix/spans helpers,
  never its book registry or actual mode.
- results/grimm_small_cribs_20261012/COMPACT_PREFIXES.json,
  SHA256192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3.
- results/english_kalevala_small_cribs_20261015/COMPACT_PREFIXES.json,
  SHA25673faaf796af2fff2b2a33dba4fce799c09aa57b391f635872278e31486d7801c.
- results/riddle_opening_small_cribs_20261015/COMPACT_PREFIXES.json,
  SHA256f940f75abb361455bc259f27242149b66227b9bed1c3fbc959505d573f802958.
- scripts/tier1_sourced_crib_chaocipher_c0.py,SHA256
  4d5dd274245be5624b812b484a16ae9391bca479894839eaf18f643c1150ae5d;
  only inspected pure oracle_deal/oracle_update AST for control comparison.
- results/chaocipher_rotation_source_20261011/CONTROL.json,1472B,
  SHA256e506f2adf43877242f786feccbf23a594c4f49e924411b4617c5d61a112ee3b3;
  published known26-letter implementation vector, not a blind answer fixture.
- data/derived/messages.json,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08.
Context: AGENTS.md,notes/{SOLVE_GOAL,IDEAS,PLAINTEXT_ALPHABETS}.md,
data/research-map.json and TEXT of tier1_keyword_chaocipher.py,
tier1_keyword_autokey.py,tier1_chaocipher_83_82.py,
tier1_chaocipher_header_state_body.py,tier1_crib_chaocipher_rotation.py.

Before actual access, verify the inherited unmodified mutation against the
published26 control and independent position oracle. Four fresh public83-card
given-word/rho fixtures must derive exact rho from one character, recover
full messages/tails, compare literal pin/move states, repeated letters,
spaces/punctuation, left relabeling, marker timing, invalid/dummy positions,
common reset/c0 exclusion/header carry and complete-key reencryption. These
are given-key deterministic controls,0 blind fitted-recovery gate credit.
Tier1 needs no freeze/reviewer/map entry. No stopped fitter, private fixture,
broad raw/results/scratch/truth search, run_all, download/login or external
posting. Keep bulk ignored/generated with exact manifests and reproduction.

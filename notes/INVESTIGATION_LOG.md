# Investigation log

## 2026-10-01: source acquisition and corpus verification

Inspected the repository: no files or commits, branch `main`, private remote
`vycdev/NoitaEyePuzzle`. No unrelated work to overwrite. Python 3.12.10;
standard-library tools only. No GUI or computer-use tools.

Archived the requested wiki, Xkeeper's 2021 engine-constant decoder, ngraham's
orientation JSON and numeric CSV, the original introduction, and first-party
community analyses by Capybar, Toboter, Lymm, and CodeWarrior0. See manifest.
Wiki browsing failed through the web reader; a direct command-line fetch
succeeded and preserved revision 84130. Google text exports lose figure
content; the introduction's HTML snapshot preserves its embedded figures.

Ported the integer decoder without executing downloaded code. Cross-checked
the orientation streams, every physical triangle, the numeric CSV, and the
introduction's digit rows. All agree: 3,108 eyes, 1,036 trigrams, nine messages.
Lengths are 99,103,118,102,137,124,119,120,114.

Next: quantify structure with matched null models; test physical reading
orders, successor constraints, cross-message sections, isomorphs, periodic
models, numeric feedback models, and game-coordinate alternatives.

## 2026-10-01: structural and algebraic experiments

The standard reading is unique among 36 up/down digit orders. Among all
4,320 digit-label/order settings, only the original labeling and its numeric
complement give a contiguous 83-value interval. Row-wise shuffled controls
(300 draws, all 36 orders searched each time) leave at least 188 values above
82, compared with zero observed. 144 alternative stream recuts recover only
the original trigram stream and its reversal; 39 columnar widths yield at
least five doubled symbols. Reversal is not excluded.

5,000 frequency-matched permutations reproduce the adjacency anomaly and
lag-4 excess. Conservative tails begin at index 51, omitting shared headers.
The lag-4 tail count is 15 versus a null mean 6.2584 (20-lag two-sided
Bonferroni p=0.04799). Under a uniform no-repeat Markov null it becomes
p=0.12797 after that correction. This limits period-4 conclusions.
Period-14 tail IoC=1.06998, pointwise p=0.36763; no scanned period 1..30
is significant against the family maximum. Equality-pattern mining remains
unusual against 500 prefix-preserving no-repeat nulls (maximum-score p=0.001996).

Exhaustive straight-numeric tests: 83 progressive slopes, 1,328 first-order
feedback settings (two directions, eight lags, 83 coefficients), 6,889
second-order settings, 27,306 shared arbitrary-keystream/affine-feedback
settings, and 7,200 direct binary-ASCII settings. Details and assumptions are
in `results/cipher_models.json`. Small plaintext alphabets are incompatible
with the stated numeric models. Mixed wheels and other encodings stay open.

Conditional unknown-wheel algebra reproduces a sharper contradiction:
the last-group 12-symbol core requires x26=x58 in any cyclic wheel if its
three occurrences have identical plaintext and constant relative shifts.
An explicit mod83 linear-combination certificate is checked by a unit test.
Dropping relative position 2 OR 6 removes the forced collision, showing how
an imperfect match could rescue this assumption. The first-group core has
six occurrences and rank20, with no forced collision. No pass establishes
a fully bijective wheel or a decoded plaintext.

An authored synthetic 83-card action model round-trips, visits all 83 labels,
forbids adjacent doubles, and preserves isomorphs. It is a mechanism witness
and positive control only; it is not fitted to the eye messages. Coordinates,
transition tables, and direction walks are preserved as CSV, without GUI use.

Raw source bytes are now explicitly exempt from Git newline conversion so
hashes remain valid after checkout. The initial commit used the account's
default newline conversion; the next commit restores all raw blobs exactly.

## 2026-10-01: construction leads

Independent reconstruction of maximal base-7 chunks reproduces all 150
published unsigned64 constants, including every boundary. This closes a
simple hidden-information hypothesis in variable storage chunk lengths.

A recent [mvelzel workbench](https://github.com/mvelzel/eye-vibe) reports
checksum and Snow White hash clues. Reproduced E1/E3/E5 sums 4040/5656/4545
and the marker-stripped prefix-trie sum 37774 over 918 edges: all divide by
101. First label-permutation nulls are recorded in `results/construction.json`;
the broader offset/direction sensitivity audit remains to be completed.

The usual reflected CRC32 of `lumikki` is 0x5bfc21b9 and does not match.
CRC-32/BZIP2 is 0x7486f6ac; its big-endian digest bytes 74 86 f6 ac match the
little-endian high word 0xacf68674 of E1 chunk0. Variant AND endianness matter.
This is an arithmetic match, not proof that the word was used as a key.

## 2026-10-01: wider construction and memory checks

Expanded the mod101 null to 14 forward/reverse prefix tries, offsets0..6,
plus primes3..257 and any zero-residue message subset of size at least3.
Both free-label and marker-fixed policies have 3/20,000 exceedances;
add-one p=0.00019999 for this declared family. The raw trie, nearby offsets
and reversed tries do not reproduce the selected forward offset1 closure.
The nine frequency vectors have F101 rank9; adding the trie gives rank10.
This is algebraic independence, not proof of probabilistically independent
checksum events. Historical search degrees of freedom remain unknown.

Tested straight affine adjacent-plaintext memory independently of message
initialization: 6,889 settings per message, optimizing each starting state.
The generous necessary lower bound on alphabet size is57. Letter-sized
models fail; large units and unknown mixed ciphertext lookups remain open.

The CRC catalogue independently confirms the implemented BZIP2 parameter
set and check vector. Archived the pinned mvelzel README and two lore pages,
bringing the raw source inventory to21. Related Finnish/English glyph systems
and tablet cribs do not establish the language of these messages.

Added LF-stable generated files and a Git-blob hash verifier. Full pipeline
passes all18 tests. The remaining release gate is fresh-checkout reproduction
and remote synchronization verification; its result will be recorded below.

## 2026-10-01: fresh-checkout release verification

Pushed research commit `244d8ce`, then cloned the configured GitHub remote
into ignored `scratch/reproduction-checkout`. Ran the complete offline
`scripts/run_all.py` pipeline there with Python3.12.10: all18 tests passed.
`scripts/verify_reproduction.py --git-snapshot` verified all21 source files
and all13 generated artifacts against their SHA-256 records and Git blobs.
The fresh checkout stayed clean after regeneration. The scratch transcript
is local diagnostic output; the permanent checks are the committed scripts,
hash manifest, test suite and this record.

The investigation meets the original objective's unsolved-case deliverables:
organized evidence, reproducible experiments, bounded exclusions, promising
leads, limits and prioritized next steps. No full decoder is claimed. Final
documentation is committed and pushed without rewriting shared history.

## 2026-10-01: full-solve stopping condition resumed

The user rejected the earlier fallback completion and explicitly required
a full solution. The active goal is now a verified decoder for all nine
messages. `COMPLETION_AUDIT.md` is marked historical; no research milestone
will satisfy the active stopping condition. See `SOLVE_GOAL.md`.

New independent header work reproduces the factoradic2/12,096 survivor
count, the East5-first graph trail, prefix-cluster collation and candidate
cyclic-BWT text `!Fi`. The common fixed centre is automatic for ranks<120.
The finite enumeration does not correct all retrospective representation
and semantic choices. No body decoding follows.

Final-row gap11 anchors75/81/48 reproduce their marker differences27/77/33.
A clean loop means11 distinct values then a return to the first. Exactly
two occurrences in the full trimmed body fails E4, and an unqualified
"unique gap11 pair" fails W4. The simple-loop qualifier selects the reported
records; this selection and trim21 remain retrospective. Their bridges
have lengths20/21/20 and equal first17 signatures; the late phase has a
shared30-symbol equality signature.

Local installed-game evidence now checks the raw constants directly:
all150 low words and146 nonzero high pairs match in the compiled initializer.
An isolated Unicorn emulator runs allnine constructor branches with three
coordinate inputs, substituting only vector append and stopping before
unpacking/rendering. All150 full words match in every relevant branch.
Noita is never launched. The installed EXE has `.detour` sections and is
not authenticated stock; the developer EXE lacks almost all payload words.

The next test broadened straight feedback to arbitrary lookup F rather
than linear coefficients. It checks mod83/101, lags1..4, raw and arbitrary
injective ciphertext coordinates. All raw combinations are inconsistent
under the registered same-plaintext correspondences. All combined mixed
versions force collisions, even after omitting the first lag positions of
every window to allow entry resets. Boundary-policy sensitivity is preserved.
Independently of motif correspondences, raw consecutive-alphabet bounds are
71..72 for a common F and54..56 for message-specific F (mod83); mod101 bounds
are80..83 and66..68. Large/nonconsecutive alphabets and hidden multi-symbol
state remain outside scope. Both fields pass raw/mixed planted controls.
Twenty-four tests now pass, including corpus-based certificate reconstruction.

The previous goal turn is progress: it changed authoritative source/data/code
state, added direct native-array evidence and narrowed body models. The
decoder remains unknown. The goal remains active.

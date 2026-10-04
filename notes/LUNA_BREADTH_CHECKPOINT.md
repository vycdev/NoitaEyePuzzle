# Luna breadth checkpoint

The user requested 100 Luna research workers. They are being dispatched in
waves under the limit of three workers plus the coordinating agent. This is
an intermediate checkpoint, **not a claim that all 100 workers have finished**.
The live local dispatch ledger is `scratch/luna_breadth_queue_v1.json`.
No Eye plaintext or complete generating mechanism has been recovered.

This checkpoint preserves five mathematical results from different branches.
The maintained verifier independently implements their calculations using
the eight bodies already stored in `results/breadth_first_eight_v1.json`.
It imports no worker implementations, checks that input's exact SHA-256, and
does not read RAW, private fixtures, or the ninth message. These eight bodies
have been examined repeatedly; they are not a fresh statistical holdout.

## Verified results and their limits

| Hypothesis | Result on eight bodies | Scope |
| --- | --- | --- |
| Periodic injective substitution, shared phase-zero reset | At each period 1–32, compute the largest distinct-label support of any phase. For a 30-character alphabet, only periods 25, 26, 28, 29, 30, 31, 32 pass this necessary bound. | Phase-specific injective encoders only. Long-period survivors are sparse-data compatibility, not recovered periods. Homophones and independent message phases are outside this test. |
| Coordinate register differences | All 124 nonzero elements of F5³ occur among 906 adjacent differences. | With canonical base-five coordinates and fixed lag one, differences cannot be a shared character codebook with at most 30 entries. Other register/feedback rules remain open. |
| Quinary pair-prefix grammar | Four of 50 settings consume all eight streams exactly; all four reverse the complete digit stream and use all 29 possible leaves. | Syntactic compatibility only. No character assignment or plaintext follows. |
| Two-character affine block encoding over F5 | All 3,906 projective nonzero linear forms were evaluated on 455 complete two-token blocks. Two forms have support 4; the other 3,904 have support 5. None has the required support at most 2. | Excludes the fixed canonical rank-0–29 plaintext encoding under a common invertible affine six-coordinate transform, forward pairing from offset zero. Arbitrary sparse codebooks, digit permutations, and other block sizes are outside scope. |
| Relative turtle commands with closed paths | Across all 120 bijections from five digits to forward, backward, left turn, right turn, and no-op, per-body closing counts are 0, 0, 4, 0, 0, 0, 0, 0. No assignment closes every body. | Canonical three-digit expansion, body reset, forward reading, unit movement and quarter turns. Closure is an additional hypothesis; this does not reject drawings generally. |

For periodic substitutions, the necessary surviving periods are:

- Alphabet size 26: 30, 31, 32.
- Alphabet size 27: 28, 30, 31, 32.
- Alphabet size 29: 26, 28, 29, 30, 31, 32.
- Alphabet size 30: 25, 26, 28, 29, 30, 31, 32.

In the prefix grammar, each ordinary digit pair is a leaf, except a chosen
escape pair that consumes one further digit and selects one of five leaves.
Thus there are 24 length-two leaves and five length-three leaves. Parsing
starts afresh for each body; dangling digits or an incomplete escape reject
the setting. The surviving escape pairs are (0,3), (1,0), (1,3), and (4,0),
each with full-stream reversal. Independent worker 14 and the maintained
verifier reproduce these results and all decoded leaf counts. This does not
identify a language. Exploratory surrogate checks are still under review;
their conditional tail rates must not be read as significance across the
many representations searched in this project.

The affine-block condition follows without enumerating matrices. For
plaintext ranks 0–29, each character's leading base-five coordinate lies in
{0,1}. Under an invertible affine map, recovering that coordinate is a
nonzero linear functional of the ciphertext plus a constant. It therefore
must take at most two values. Adding a constant or scaling by a nonzero
element does not change support size, so one representative per projective
class suffices. An odd final token is omitted, which relaxes the rejection.

The subsequent affine extension also allows every global orientation-digit
renaming and both pairing offsets, independently for each body. The 120 digit
permutations reduce to six representatives by post-affine normalization to
p(0)=0 and p(1)=1; that normalization is absorbed into the unknown affine block
map. All 96 body/renaming/offset cases have exact minimum support 4 across
3,906 forms each. The verifier establishes a lower bound by clipping support
counts at 4 and provides an explicit coordinate functional with support 4.
This remains a rejection even if each body selects its own settings and map.
It still does not cover arbitrary sparse plaintext codebooks, separate digit
permutations for each coordinate, or other block sizes. Worker 35's attempted
independent enumeration was incomplete and remains UNKNOWN; root's separate
enumeration completed all 96 cases and independently verified the extension.

## Research and verification provenance

The contributing workers were 6 (phase support), 7 (register differences),
13/14 (prefix grammar and independent replication), 15 (affine blocks), and
16 (turtle closure). Workers' complete local artifacts and attempt histories
remain in their individual `scratch/luna_*` directories. Worker 7 overwrote
its first start record after a schema repair; worker 15 hashed input bytes
before its start record, parsed afterward, and failed a final exclusive
marker reopen after successfully saving its result. Worker 16 retained
several parser, coordinate, and representation repairs before its final run.
These branches are **not described as flawless single-execution blind trials**.
The deterministic results above have been reimplemented and verified; that
verification does not erase those procedural limitations.

Other workers are checking source quotations, historical mechanisms,
language statistics, and controls for apparent leads. Synthetic roundtrips,
historical resemblance, alphabet sizes, and a worker's plausible narrative
are not treated as evidence of a solution. Broad language or cipher-family
exclusions do not follow from the bounded tests in this checkpoint.

A complete [fixed-width polygram quotation replication](HOMOPHONIC_FIXED_POLYGRAM_SCREEN.md)
is now preserved separately. Its 256 cases and 153,347,872 eligible offsets
have zero matches under the named source and encoding policies; its report
discloses the faulty earlier control and the independent replacement run.

## Reproduce

From the repository root, using the Python standard library:

```powershell
python scripts/luna_breadth_verify.py
```

The latest saved verification is `results/luna_breadth_invariants_v2.json`;
the earlier v1 result remains preserved. The script
prints JSON by default. `--output <new-path>` creates an output exclusively;
it will not replace an existing result. It does not rerun the campaign or
modify any worker's historical artifacts.

## Independent recurrence verification

`scripts/luna_recurrence_verify.py` independently audits direct autonomous
affine recurrences of orders 1 through 8. Its 32 cases cover the eight
canonical label streams over F83 and their 24 separate base-five coordinate
streams over F5. Coefficients, constants, and seeds may differ in every
stream. Every case is inconsistent: the exact augmented rank exceeds the
coefficient rank. An order-eight inconsistency also rules out lower orders,
which embed by setting the extra coefficients to zero. The saved result
contains a finite inconsistent prefix for each case.

All 18 independent synthetic controls pass: 16 planted recurrences and two
contradictions with identical preceding states. This does not exclude
hidden-state generators, recurrences driven by plaintext, arbitrary digit
renamings, or general stream ciphers. It independently confirms the bounded
claims of workers 32 and 49. Reproduce with a fresh output directory:

```powershell
python scripts/luna_recurrence_verify.py --output-dir results/luna_recurrence_new
```

The preserved run is `results/luna_recurrence_v1/result.json`.

## Withdrawn worker inference

Worker 50 initially filtered cumulative cube orientations by requiring all
eight messages to emit the same state at corresponding token positions.
A common state-to-character mapping imposes no such cross-message equality.
That extra-condition result has been withdrawn and does not reject the
cumulative model. Its original files and explicit correction remain local.

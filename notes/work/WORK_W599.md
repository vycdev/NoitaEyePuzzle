# W599 — Use the four achievement words as a reversible register (Codex worker, GPT-6, 2026-12-13 04:02:46–04:18:19 UTC)

## Result
I read all eight register decodes. None produced sustained English or Finnish.
The longest letters-and-spaces run was 13, matched or exceeded by 129 of 199 shuffled packets.
All eight settings reproduced every physical row. Positive plaintext feedback required special handling for backward reconstruction.
The negative result covers only the printed seeds and updates. Synthetic error propagation supplies no Eye lead.

## Test as fixed before running

04:03:44 UTC. Batch 29 L, E, K and N. G2265 F2265-10 and CHECK_2265 attest PRIDE TIME TRUTH DEATH on icons, with no numerical rule. I2244-1 in notes/IDEAS.md concerns partial IC with a fixed deck. Targeted searches there and in data/research-map.json for these words in sequence, achievement, reversible/feedback register and a+bc found no equivalent trial. The Lua linear-feedback entry tests raw bitplanes. Follow the W599 formula, without fitting.

Use W596 screen.inputs (corpus.py plus physical and CSV checks), natural order, sorted body ranks, preserve raw index zero and body head 66. Reset on each payload. W060 ALPHABET, zero-based. Evaluate words left to right with A=1 to Z=26 in base 27 mod 83. Listed then reversed cell order, signs + then −, feedback x then y. For each of eight settings decode x=y−σ(a+bc), advance to (b,c,d,a+feedback+d²), mod 83. Verify all cells by separate lag-array encryption and reconstruct backward from final state and recovered text/wire, checking initial state. Check wire-only reverse where unique and document singular cases.

K uses W372 verse boundaries in the two Batch 29 Kalevala texts, NFC uppercase alphabetic runs joined by single spaces within each runo (W060 letters only). Use first nine runos, one prefix each at corresponding payload length, in each language. Round-trip all eight and a ramp of all 83 ranks. At every K position raise one wire rank by one mod 83, demand exact prefix and changed current character, measure later mismatches over all available suffix cells and compare to constant-state control. Compare full running and constant ciphertexts and constant-state decodes of running ciphertext. Constant state only on development data.

Score maximum uninterrupted letters and spaces (alphabetic including lowercase) within one payload across all eight outputs. Draw 199 N packets using Python Random seeded by big-endian SHA256 of W599|N|i for i=0..198. In panel order shuffle fresh payload copies until no doubles including head. Inclusive plus-one upper tail, one menu test at .05. Read every distinct actual packet and strongest null packet (first replicate then menu order on ties). Require sustained clauses on two panels continuing coherently into a third, exact replay, no comparable readable null and significant maximum. Clean miss closes only these settings. Failed checks leave affected work unclear.

### Follow-up 1 — shared openings and independent replay

Primary read complete, maximum 13. N breaks shared openings. For a conditional sensitivity check draw 199 Wilson Euler suffixes per panel from body index 23 inclusive using scripts/lag4_isomorph_precision.EulerSampler, namespace Euler and the same replicate and panel order. Verify prefix [0,24), endpoints and directed bigrams. Report inclusive tails and Holm across N and Euler, with no rescue of primary misses. Read the first highest scoring Euler output. Independently recompute every N and actual score using eliminated-feedback recurrences and a streaming character test, compare complete actual and selected N packets. Independently put re-encoded ranks back through frame and triangle geometry including the first raw value. A discrepancy invalidates the affected calculation.

### Follow-up 2 — reversibility and corruption over all nonzero edits

04:06:43 UTC. On K only, take all 50 runos in each language, one packet per runo of nine disjoint payloads at the natural lengths at offsets floor(j × runo length / 9), j=0..8. In all eight settings at every position exhaust all 82 other ranks. Test both a wire substitution during decoding and a source substitution during encoding. Count changed later outputs, exact full-state mergers by lag, and faults invisible after their own position despite ≥4 later ticks. Recount +1 wire lag totals on the original K controls independently. A merge must persist to the end and be impossible under bijective fixed-input transitions. Test a predicted earliest merge at lag 4 for the singular update e=input−bc+d². Immediately after the edit write (A,B,C,D) for the original state, with D displaced by δ. Expect merge at lag 4 iff δ=−2D, C=0 and the next appended value is zero. Check all merges by separate direct replay and force an earliest-merge and near-miss pair, regardless of observed incidence. No statistical Eye claim or change to L.

### Follow-up 3 — can all later characters agree?

The K census measures typical spread. For a worst case over the full 83-rank domain, test whether an isolated substitution can be followed by identical outputs for an entire remaining payload, or forever. No Eye access. Number paired state entries from 0 immediately after the edit, baseline z and difference Δ, starting with Δ=(0,0,0,t), t≠0. Identical readouts at lag j+1 require Δj + z[j+1]Δ[j+2] + Δ[j+1](z[j+2]+Δ[j+2]) = 0. While this holds both feedback choices imply Δ[j+4]=Δj+Δ[j+3](2z[j+3]+Δ[j+3]). Lag 1 is automatic and lag 2 forces z2=0. Start at j=2 with all 83×82 choices of z3,t, then solve the linear equality for z[j+2] at each step, branching on a free value and stopping on contradiction. Count surviving initial pairs at 4, 24 and 134 subsequent identical outputs and seek a reachable cycle (unbounded agreement) or a longest path. Stop graph construction above two million vertices and mark undecided cases unknown. Directly realize any decisive witness from both printed seeds in every setting with unconstrained common subsequent inputs, and independently check short depths. This concerns detectability in the suffix alone, with the edited character itself always changed.

### Follow-up 4 — contract forced paths

The explicit Follow-up 3 graph reached the two-million-vertex cap before evaluation, so that implementation is UNKNOWN. Retain the same question and initial pairs. Store only vertices where the next baseline cell is free. Between them the equality forces a unique path. Each such segment must terminate because a destination with nonzero u=Δ[j+1] has a unique predecessor (solve the previous equality for the earlier baseline cell, then the update for the earlier difference). A forced cycle cannot be entered from outside, and every initial vertex has a predecessor with u=0. Up to 83³ free vertices are possible. Use native segment traversal with a five-billion-step safety cap, no expanded graph. Independently count the finite-horizon survivors by direct paths up to 134, with early exit on a witness. Verify selected finite and any unbounded witness by full direct replay from the printed seeds. No Eye claims.

### Follow-up 5 — independent upper bound and alphabet restrictions

The contracted graph reports a maximum of 863. Verify all 6,806 lifetimes independently using sums of paired entries instead of one baseline, recursively taking the longest continuation. Validate on direct replays. Then impose ranks 0–29 throughout both source paths and no adjacent equal wire ranks in either path, including the 66 join. One substitution at a common clock changes both x and y there and requires identical future x and y. For each sign and feedback find the largest possible number of identical later characters starting with an arbitrary pre-edit state, as an upper bound independent of seed. Enumerate the algebraically forced suffix from lag 3 onward, then check feasibility of the edit, first two lags and terminal two inputs exactly. Seek witnesses attaining the bound from each printed seed with legal prefixes (up to 135 total payload cells), using a bounded constructive search of at most 5 million prefix proposals per setting. If unreachable within budget, leave attainability UNKNOWN. A direct bidirectional replay is required for every claimed attainment. Synthetic only, with no change to L.

### Follow-up 6 — direct verification and reverse decoding

Independently verify the A30 upper bounds by propagating pairs of absolute states with common candidate inputs. Relax the first two lags by allowing any next two appended cells, except for negative y feedback where the necessary plaintext ranks are e−d² and f−e². Enforce equal masks two steps ahead by direct product equality at each append. Enforce A30 and no wire doubles from lag 3. Reject an upper bound if this relaxation exceeds it unless the excess is independently shown infeasible. Replay all eight attainment witnesses with lag-array encryption.

For every original Eye and K payload reconstruct plaintext backward from final state, known wire and printed seed without supplying any decoded letters. For positive x feedback use the preceding wire equation to recover the dropped cell whenever unique. On division by zero recompute that cell by a deterministic prefix pass from the supplied seed. Record all exceptions and verify recovered letters, full final states and initial cells. No fitting or new menu.

### Follow-up 7 — can the alphabet detect an edit without a known source?

On the same 900 Follow-up 2 K payloads, compare each running setting with its constant-state counterpart. First check whether the settings can be distinguished at a fixed early clock for every common source, using the first three masks and exhaustive first two ranks. Record clean no-double wire counts including the join to 66. For each such wire exhaust all substitutions that keep the wire double-free, tally those still decoding entirely within A30, and report the longest remaining suffix among survivors. This tests an alphabet check, weaker than exact comparison to the supplied source. Condition on clean wires separately by setting, without pooling settings as independent trials. Independently validate the full Follow-up 2 wire-edit totals, including illegal rows, by direct register updates and per-lag comparison. Read the other tied N maximum as well. Development only, no Eye fitting or claims from these rates.

### Follow-up 8 — survivor audit

Exactly one running survivor has more than ten later cells. Recount all Follow-up 7 eligible and surviving substitutions with a separate prefix-state decoder that rejects immediately at the first out-of-alphabet letter. For the longest survivor record differing offsets, earliest full-state equality, and direct forward re-encryption. If states merge, construct a legal 135-cell extension and prove arbitrary legal continuations exist. Otherwise make no inference beyond the replay. This checks alphabet membership and makes no readability claim.

## What was run

From repository root, Python 3.9.6 standard library and local clang. All native sweeps were single-threaded. Reproduce in this order.

```sh
mkdir -p generated/work_W599 results/work/W599
export TMPDIR="$PWD/generated/work_W599"
s=scripts/work/W599
for f in delta segment detect
do
  clang -O3 -dynamiclib "$s/$f.c" -o "$TMPDIR/$f.dylib"
done
for f in trial replay spread contract center restrict verify detect survivor
do
  python3 -B "$s/$f.py"
done
```

Measured seconds in that order, excluding compilation, were 18.72, 10.46, 150.06, 7.24, 5.78, 0.67, 2.02, 13.70 and 20.67. The earlier uncontracted experiment (`python3 -B scripts/work/W599/agree.py`, about 10 s) hit its cap. Its helpers are reused by the contracted version. No other caps. Compact results in `results/work/W599/` use the corresponding script names. The center check asserts equality to contract.json. Regenerated `generated/work_W599/read.json` holds the primary reading set, 10,472 bytes, SHA-256 `2ead63272b0eae0e9141258328dd9794bebcfa22821467d3280739dc09e7f336`. The temporary libraries and reading dump were removed after verification because Git listed them as untracked. The two additional null readings regenerate with replay.py and trial.test(trial.null(trial.inputs(),65))[0]['R+x'].

## Results

### Literal result and Follow-up 1

PRIDE, TIME, TRUTH and DEATH evaluate to (39,19,60,60). TRUTH and DEATH collide. L denotes that order and R the reverse. All 1,036 physical trigrams agreed with the CSV and the stored JSON. Each setting copied nine raw initial symbols and nine heads, then decoded 1,018 payload cells. All 72 panel replays reconstructed every pupil. All eight packets were distinct. I read all 72 panels, the entire N winners (replicates 7 L−x and 65 R+x, tied at 19), and the Euler winner (111 R+y, 22). None contained sustained English or Finnish. W3 payload [102,115) under L−x gave the longest actual run, `MgPGlWÅlFSocÖ`.

| Setting | Eye max | K running vs constant differences EN / FI | Later differences after +1 EN / FI |
|---|---:|---:|---:|
| L+x | 8 | 993 / 993 | 55889 / 55940 |
| L+y | 9 | 1000 / 1001 | 55945 / 55951 |
| L−x | 13 | 993 / 993 | 55972 / 55984 |
| L−y | 8 | 994 / 1003 | 55892 / 55992 |
| R+x | 10 | 1000 / 997 | 55963 / 55965 |
| R+y | 11 | 998 / 992 | 55976 / 55969 |
| R−x | 11 | 1000 / 997 | 55977 / 55955 |
| R−y | 12 | 993 / 1000 | 55964 / 55931 |

Each null packet repeated the eight settings on all nine panels. N had 129/199 maxima ≥13, p=130/200=.650. Euler had 137/199, p=138/200=.690, changing 711–767 payload positions per packet. Both Holm-adjusted values are 1. Independent Fisher–Yates replay and wire-driven updates matched every N menu score and every actual character. This is a literal miss under both the reading rule and the run test.

### Development controls and Follow-up 2

All 144 K panel round trips and eight 83-rank ramps passed. Middle column denominator is 1,018 in each language, identical for constant decoding of running wires versus source. Every panel differed. All 16,288 +1 edits preserved the prefix and changed the current rank by one. Last column denominator is 57,657 later cells per language per setting. Overall 97.05% changed versus zero with the register held constant. Lag 1 always agrees because the newly changed fourth cell has yet to enter the mask.

All-rank sweep over 900 disjoint K windows, eight settings and two directions gave 133,561,600 edits. Of 7,564,598,400 later cells, 7,341,835,366 changed. None of the 128,838,400 edits with ≥4 later cells left all of them unchanged. Direct absolute register simulation reproduced every wire lag count from the difference recurrence.

With wire fixed, the appended value is a+y+d² for y feedback and (1−σ)a+y−σbc+d² for x feedback. With source fixed, the coefficients of a are 1 for x and 1+σ for y. Thus only +x decoding and −y encoding can merge under a common remaining input. There were 1,548 wire mergers at lags 4–122 and 1,538 source mergers at lags 4–133. All were replayed directly. To merge at lag 4 the next three appended differences must vanish. In order they force δ(2D+δ)=0, Cδ=0 and Eδ=0 where E is the next clean append. The fourth difference then vanishes too. Exactly 23 wire and 21 source cases did so. Forced controls with D=1, C=E=0 merged at δ=81 and missed at 80.

### Follow-ups 3–6 — how long can a single edit stay hidden?

The explicit graph hit its cap. The contracted graph completed 8,491,510 forced steps through 1,148 reachable free vertices. For clarity the state is (p,q,z,u,v)=(Δ[j−1],Δ[j],z[j+1],Δ[j+1],Δ[j+2]). Solve uw=−q−(z+u)v and move to (q,u,w,v,p+v(2w+v)). A free choice has u=0 and q=−zv. For a destination with nonzero fourth entry the prior third entry follows from the prior mask equality, then the prior first entry follows by subtraction. Each start (0,0,D,t,t(2D+t)) has predecessor (0,0,0,0,t). Hence no forced-only cycle can be entered. Removing sinks on the contracted graph left zero vertices.

Conditional on C=0, of 6,806 (D,t) pairs, 6,724, 5,330 and 1,886 admit ≥4, ≥24 and ≥134 subsequent identical outputs respectively. The exact unrestricted maximum was 863 at D=0,t=41, verified directly in both directions for every setting. For C≠0 the second later output differs. Independent verification using m as the sum of the two entries instead of baseline z solved u·m_next=−2q−mv and updated the last difference to p+v·m_next. All 6,806 lengths agreed. These are adversarial continuations over the field.

With A30 (A–Z, ÅÄÖ, space) and no doubles in either wire, the sharp maximum is **11** for +x,+y,−x and **8** for −y. A30 forces min(t,83−t)≤29. After the first two lags the shifted state is (0,D,E,F), so baseline appends determine the required plaintext independently of earlier cells. For −y the first two plaintexts are already fixed by E−D² and F−E². At the end two inputs remain free because the mask ignores the fourth cell. A second calculation relaxed the earlier cells, enumerated D and its alternative and both next appends, then propagated absolute paired states for all 30 common plaintext ranks. Its upper bounds matched. All eight attained them from their printed seeds within 1–133 prefix proposals. See restrict.json for the constructed inputs and verify.json for the separate bounds.

Backward replay with known wire and final state recovered all 216 actual and primary K panels. For +x, e=y−bc+d² drops a. A single compatible step admits all 83 predecessor values if the seed and earlier wire are ignored. At tick i≥4 recover a=(y[i−1]+c²−d)/b if b≠0, otherwise recompute just that cell from the seed. Prefix recomputations for L / R were 12 / 18 Eye, 13 / 8 EN and 14 / 17 FI. The other six settings need none. This singular transition does not prevent unique text decoding from a known seed.

### Follow-ups 7–8 — checking an alphabet without a reference text

First masks including sign are 17,66,38,45 for L+,L−,R+,R−. Within each pair, the first two outputs agree and y feedback minus x feedback at tick 2 equals d(a+bc) modulo 83, always nonzero for both seeds. The third source rank cancels. All 6,889 initial source pairs confirmed eight distinct triples.

| K language | Clean panels of 450, running | Clean, constant | Legal edits retaining A30, running | Constant |
|---|---:|---:|---:|---:|
| EN | 101–131 | 48–49 | 0.815–0.827% | 33.781–33.793% |
| FI | 101–133 | 3 | 0.800–0.825% | 33.825–33.837% |

Ranges are across settings with separate eligible wires. The independent alternative-plaintext enumeration reproduced every suffix count over 20,437,672 eligible edits including constant controls. Only one running survivor had more than ten later cells. In English runo XL, first window, R+x, changing payload wire index 74 to 14 changed source offsets 0 and 4 relative to the edit. The states merged at lag 4 and 22 later cells were available in total. Both paths replayed through an extension to 135 cells. From equal states any common A30 input gives equal wires and at most one choice repeats the previous rank, so this alphabet ambiguity extends indefinitely. It is consistent with the 11-cell bound, which requires *every* later source rank to agree.

## Limits

The eight deterministic readings exhaust W599. The attestation supplies words only. Other seed derivations, alphabets and update laws remain open. No fitted recovery, gate, new structural Eye inference or readability inference from A30 membership. The K windows illustrate error behavior under supplied settings. They do not form independent estimates of a language law. I stopped before an hour because all specified readings and controls were complete, the apparent cap was resolved by contraction, and both unrestricted and A30 worst cases had matching upper bounds and witnesses. More keys or a new framing would change the printed trial.

## Next

No further run proposed for these eight settings.

WORK_SUMMARY id=W599 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16

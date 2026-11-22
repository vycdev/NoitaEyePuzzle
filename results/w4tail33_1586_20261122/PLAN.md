# Frozen W4 whole-text restart plan

Step 1586 revisits the same synthetic 33-card English case that capped at 900 s
in step 1584. The query supplies 1,027 known letters across nine messages,
floor readers, and zero copy ties, reset names, or move rows. Stage 0 verifies
the six staged 1584 pairs, independently checks the original 33/37 English and
Finnish plant/key/shuffle hashes, and replays the existing open 29-card snapshot.
All larger queries come from the original verified plant directory. The only
step 1581 generated file read is the named open 29-card English input in the
step 1584 receipt. The solver receives the open planted key only in Stage 1.
The parent grades after search. This is supplied-text practice.

| Variant | CaDiCaL seed | Variable permutation | Clause permutation | Phases |
| --- | ---: | ---: | ---: | --- |
| seed-a | 158601 | — | — | Existing W4 hints |
| renumber | 158602 | 1586102 | — | Existing hints, permuted IDs |
| shuffle | 158603 | — | 1586203 | Existing W4 hints |
| phase-flip | 158604 | — | — | Inverted W4 hints, negative default |
| mixed | 158605 | 1586105 | 1586205 | Seed 1586505 signs for W4 hints, negative default |
| lazy | 1409 | — | — | Committed step 1579 engine and hints |
| seed-b | 158606 | — | — | Existing W4 hints |
| phase-default | 158607 | — | — | Positive default, zero explicit hints |

The seven eager arms issue the same logical clauses. Python's seeded shuffle
renames IDs 2 through the final ID by a bijection. The signed literal mapping
also applies to assumptions, phase hints, model reads and later clauses. ID 1
serves the engine's Boolean constants. Clause order uses a seeded PCG64 shuffle
of the entire initial clause index array. Settings can change search order and
resource costs. The lazy arm uses the committed step 1579 exact refinement
proof. The solver adds physical guarded copies when a relaxed model disagrees
with the deck replay and accepts a model only after full verification. The
committed 128-round limit leaves any unfinished lazy search unresolved.

Before search, every arm must exactly enumerate the brute-force projected legal
keys on 5-, 6- and 7-card toys and satisfy the open 29-card planted key under
assumptions. Toy checks cover an unpinned single-letter orbit, three-letter
full and partial cribs with free key entries, and zero-key mutations. They
exercise the lazy suffix refinement. Eager 29-card counts must match 1584.
This plan, source and input pins, and those prechecks must be committed before
the pilot.

1. **Stages 0 and 1.** Allocate 900 s and 1,800 s awake respectively. Stop if
   either precheck fails and preserve a checkpoint.
2. **Stage 2.** In up to 2,400 s, run seven 300 s arms on the open 29-card
   English plant in this order: seed-a, renumber, shuffle, phase-flip, mixed,
   lazy, seed-b. Require at least six certified or capped arms. The maximum
   child CPU divided by the minimum is TAILED at 3× or more and FLAT at 1.5× or
   less. An intermediate ratio uses the portfolio without asserting a tail.
   This is an operational threshold for this input and arm set.
3. **Stage 3.** In up to 4,800 s, run 33 English in this predeclared order:
   seed-a, lazy, renumber, shuffle, phase-flip, mixed, seed-b, phase-default.
   Give each up to 600 s awake and stop at the first certificate. Reserve
   600 s for its same-arm matched shuffle. FLAT instead takes two 1,800 s
   English attempts, seed-a then lazy, with the same shuffle on the first
   certificate. Following a cleared shuffle in the portfolio branch, try up to
   four 600 s arms on 33 Finnish in the same order, stopping at the first
   certificate. Report the English child's cumulative CPU and time to first
   certificate, and compare with the previous 900 s, 698.62 CPU s cap.
4. **Stage 4.** Only after a 33 English certificate and cleared control. Try
   seed-a, lazy, renumber and shuffle on 37 English at up to 900 s each, stop
   at the first certificate and run its same-arm matched shuffle for up to
   900 s. Reserve its shuffle before launching each 37-card attempt.
   Stage 4 goes first when the overall time ceiling prevents later work.
   After that 33 Finnish goes, with a matched 33 English shuffle reserved
   throughout if earned. A shortened final attempt must have at least 60 s.

Every positive certificate must re-encrypt all nine messages, reproduce all
known letters, and match all emission-relevant planted move entries. A returned
shuffle key or rejected exact plant triggers a soundness stop. Shuffle UNSAT
and caps are distinct outcomes, and no cap proves impossibility. Record elapsed
awake time including build, child CPU and kernel RSS, and decisions from the
last native snapshot. Decisions from killed children are lower bounds.

Use the Mac awake clock from START.json. The total limit is 10,800 s,
including 360 s reserved for closeout. At each stage, record the available
resources and deadline. Launch one single-threaded child with at least 6 GiB
disk free and 7 GiB free plus inactive memory, monitor its own PID only, and
reap it at the awake cap or 6 GiB RSS. Logs, snapshots and caches stay inside
ignored generated/wt1586. Existing inputs and receipts stay preserved.

Verdicts are TAIL-READS-37 for a cleared 37 English certificate,
TAIL-READS-33 for a cleared portfolio certificate on 33 English,
TAIL-FLAT for the flat pilot and fallback unless 37 clears, and TAIL-WALL
for a spread with no 33 English portfolio certificate. STAGE0-FAIL identifies
a failed initial pin. Report a Stage 1, resource or soundness stop explicitly.
A proposed portfolio job spec is warranted only if it clears the 33 English
control and reaches the certificate below both the old awake cap and CPU cost.

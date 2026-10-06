# Recency exclusion: exact condition and scope

Rule R(r): each fixed plaintext class has one fixed disjoint pool; at each class occurrence, choose any pool symbol not among the preceding r symbols emitted for that class. Choice can be adversarial. History is arbitrary at message start. A pool of size <= r cannot emit indefinitely; larger pools can.

Necessary and sufficient trace condition for a *specified* pool partition and class trace: for each pool P, restrict the ciphertext to positions whose labels belong to P; every length-(r+1) window has distinct symbols. Necessity is the exclusion rule. Sufficiency follows by choosing the observed next symbol: the window condition says it was not among the preceding r. Thus it is an exact, plaintext-independent verifier once pool membership is proposed.

A repeated-endpoint window `A x1 ... xr A` in the projection onto P is a forbidden local pattern for that proposed pool. For r=3, `A B C A` is an obstruction although it has no adjacent equal symbols. This is a genuinely higher-order condition beyond the r=1 no-adjacent-repeat pair test and beyond fixed-cycle successor checks. It is also different from the shuffled-bag pair condition: it prohibits a repeat at short distance rather than enforcing alternating pairs per completed bag.

Limitation: with unrestricted number of pools, partition every observed label into its own singleton pool; the rule is vacuously satisfied (each pool's occurrences are separated in its own projection by zero other labels, and a singleton cannot emit twice under R(r), so this witness is for a finite observed trace only if each class is used once; repeat occurrences of the same singleton label do violate R(r) when they are consecutive in that pool projection). More generally, singleton partitions fail whenever any label repeats within the trace. Thus the general triviality argument does not hold for recurrent labels: a precise scope statement is only that the rule may be tested by candidate partitions, and a pool-count bound can be needed to force mergers. For any observed label repeated, its own pool is invalid when the class's projection has fewer than r distinct intervening symbols.

Synthetic controls (r=3):
* valid: pool trace `A B C D A` passes; A is reused after three intervening emissions.
* invalid: `A B C A` fails at the fourth symbol; the preceding three emissions include A.
* separation: `A B C A` has no adjacent equal pair, so r=1 passes; r=3 fails for this one-pool trace.

No actual data, ninth message, private fixture, GUI, or Git state was read. No decoder recovered. No corpus-level exclusion is claimed. A useful next step requires a frozen finite inventory/model and partition-feasibility search; this note does not assert unrestricted partitions are impossible or vacuous.

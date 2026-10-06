# Attempt 02: return-gap theorem

For a fixed symbol A, every occurrence belongs to its one fixed pool. Between two global A occurrences with d ciphertext events in between, at most d pool outputs can intervene, since some intervening events may belong to other pools. If d<r, fewer than r prior pool emissions separate the two A outputs, so the second A is still in the forbidden last-r memory. This holds for every pool partition.

For r=1 and global pattern A B A with A != B, if B is outside A's pool then projection onto A's pool is A A, which violates the rule. Thus B must share A's pool. Conversely, put every symbol in one pool: a word is legal under r=1 exactly when it has no adjacent equal symbols. Therefore this broad encoder accepts every such word and cannot identify plaintext or be rejected by any at-most-K pool bound with K>=1.

The script exhaustively checked all length-1..6 words over three labels, all set partitions of the three-label alphabet, and r=1,2,3 for the universal gap theorem; it also checked ABA forcing and one-pool r=1 sufficiency. Synthetic multi-body controls concatenate bodies without resetting state. No actual corpus was accessed.

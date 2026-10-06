# Fixed recency memory with globally designated opcodes

## Claim

Assume every ordinary label belongs to one fixed disjoint pool and every ordinary class uses the same r>=2. An ordinary output is forbidden if its label occurred among the last r outputs of that pool. A globally fixed opcode label is outside all ordinary pools; its occurrence may change/reset arbitrary pool memory. Ordinary outputs have no cross-pool effects and there are no other hidden resets or skips.

Consider an observed in-body A-B-A with A!=B. If both A and B are ordinary, the first A and final A are in the same pool. If B is in another pool, no output enters A's pool between the As, so the first A remains most recent. If B shares A's pool, it contributes one intervening ordinary output; with r>=2 the first A remains in the last two outputs. In either case the second A is forbidden. An opcode between endpoints could alter memory, but this observed triple has no such event. Therefore every witnessed pair {A,B} must contain at least one opcode label.

The saved first-eight census has five vertex-disjoint pairs: (0,37), (11,71), (12,21), (13,60), and (19,43). Any fixed opcode set hitting all five must contain at least five labels, even if each opcode can arbitrarily reset all ordinary memories. Thus q<=4 is excluded for this exact model. This is a hitting-set necessary condition, not a decoder, pool partition, or language result.

## Boundary and reset scope

The five patterns are internal to their respective bodies. An arbitrary interbody reset only changes history before a body begins; after the first A in an internal pattern, the one intervening ordinary event cannot evict it when r>=2. End-of-body state is irrelevant. A reset opcode inside the pattern would invalidate this proof, but no opcode occurs inside the observed A-B-A event triple. The proof depends on globally fixed opcode labels and no ordinary cross-pool side effects.

## Controls

The script checks all three-label A-B-A label permutations, all opcode markings and all set partitions of the remaining ordinary labels at r=2. It independently verifies that each ordinary A-B-A is rejected. A separate A-opcode-B-A local control confirms that an opcode between ordinary As can reset memory and permit that local return; it does not assert that any longer trace is feasible. Five disjoint edges have exact minimum hitting size five.

No actual input was read. The five edges were imported only from the saved census artifact named and hashed in STARTED.json.

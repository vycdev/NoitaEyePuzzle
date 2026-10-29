# Complete context-chart encoders

These are explicit synthetic candidates, not inferred Eye mechanisms. Every body resets all counters and history. There are 83 output labels, and 27 English or 30 Finnish input tokens including space. A key is newly drawn for each mechanical cell and trial, with the same key reused across repetition doses.

For token `a` at zero-based character counter `t`, let `w` be the number of spaces already emitted and `phase=t-w`. Select the base chart as below. Traverse chart entries `(j+phase) mod83`, `j=0..82`, apply a single common uniform random output-label permutation, remove the previous output if one exists, and emit entry `a` of the remaining list. The decoder constructs the same list and locates the observed label among its first A entries. This gives an injective current-token map, a universally different next output, and exact common-prefix behavior. It is a complete finite-state encoder with counters, rather than a claim that the emission is a traditional physical deck action.

* **U1**, register length 1 or 2: three independently shuffled 83-entry base charts. The current chart is indexed by the sum modulo3 of the last L completed-word hashes, initially0. A word hash is the sum of its nonspace token indices plus1, modulo3. On space, append the hash, retain the last L, reset the hash, and increment w.
* **U2**, wheel periods (3,5) or (5,7): three base charts I,S,T, with S and T independent random 83-cycles. At word count w, the chart is `T^(floor(w/p) modq) ∘ S^(w modp)`. Space advances w; character counter t still advances at every token. Independent second action permits noncommuting contexts.
* **U4**, packet size 24 or 36: each of three base charts is identity followed by three independent prefix reversals, each length uniformly selected from2..83. Chart index is `floor(t/packet_size) mod3`. Packets are measured in input characters. The common exclusion emission still applies across packet boundaries.

All updates use decoded plaintext only; no source/book index or future character is needed by the decoder. The opening tree therefore follows from shared resets and current-token injectivity. Natural adjacent plaintext doubles remain legal inputs.

The eleven menu laws use the unchanged step60 key and encoder functions, including their universal no-double restrictions. The pure-rotation law replaces every per-letter action with the same 83-cycle. Nonabelian letter permutations use the existing full_xgak encoder. Initial decks provide a random common output labelling.

All three doses begin with the unchanged manufactured P2 opening tree and 12% post-fork substitutions. Dose1 overwrites one 30-character source motif at body-index-dependent starts. Dose2 overwrites two copies with two different spacings, allowing four cross-pair offsets in the plaintext. Complete schedules, seeds, source pins, region rule and limitations are in PROTOCOL.json. No phrase or offset is selected by a detector score.

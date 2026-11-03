# Frozen naming and action definitions

These describe the executable definitions committed before any compilation or plant generation. They do not change a model or add a trial.

A naming word has length h in 4..12 and comes from the committed 3,030-entry WORDLIST.txt. Its symbols have values a=1 through z=26, ä=27, ö=28, å=29. Each construction returns the **site-to-label** initial deck D[0..82]. Labels are the fixed 933 glyph IDs 0..82. There is no fitted inverse, rotation, salt, seed, alphabet order or extra route choice.

|ID|Exact construction at N=83|
|---|---|
|KF, anchor new1326|For each word value v, append 3(v−1)+q mod 83 for q=0,1,2, keeping first occurrences. Append every remaining numeric label in ascending order. Treat this list as h ragged columns, and read columns in stable (word value, original column index) order.|
|CT|Write 0..82 rowwise in h ragged columns. Read columns in stable (word value, original column index) order.|
|JS|Pool starts 0..82, p=0. At removal t, set p=(p+v[t mod h]−1) mod current pool size, append pool[p], and remove it. Continue from that index.|
|DW|As a numbered removal pool, with p=0. At even removal t, use p=(p+v[t mod h]−1) mod size; at odd t use p=(p−v[t mod h]) mod size. Append and remove pool[p].|
|RS|Starting with 0..82, for each zero-based word position j and value v, sort by the pair ((label+v) mod (3+v mod 11), (label+jv) mod 83). The second key is total: the final pass overwrites earlier passes, leaving final-symbol/length dependence. Exactly 151 distinct decks occur in the frozen word domain.|
|FY|Set z=0 and fold each v as z=(31z+v) mod 2^32. For i=82 down to 1, advance z=(1664525z+1013904223) mod 2^32, set j=z mod (i+1), and swap deck[i],deck[j]. No platform PRNG is used.|
|DG|Apply the CT column reading to the current deck, then rotate left by the sum of the word values mod 83. Repeat with the reversed word's column order, followed by the same sum rotation.|
|RF|For each word value v, cut the current deck after 1+(3v mod 82) cards. Interleave right[0], left[0], right[1], left[1], etc., omitting entries from an exhausted half.|

Each word entry is a paid key choice, including aliases. CT has 2,370 distinct decks, DG 3,000, RS 151, and each other construction 3,030. Nominal domain is 3,030×27^4 = 1,610,266,230 keys, or 30.584652 bits per model. The corresponding distinct-naming/action-domain upper bounds are 30.230221 bits for CT, 30.570297 for DG, 26.257955 for RS and 30.584652 for the others. These are upper bounds because no additional action-table quotient is claimed. Pooling eight models adds three menu bits.

All eight use exactly the same CL letter actions from 968. Plaintext alphabet is a..z followed by space, with letter index a=0..26. The four independently paid action symbols w0..w3 each range over 0..26; action a uses w[a mod 4].

The reader bank B is {0,3,…,78}; its complement has 56 sites. Separately in each group of size n, sort rank r by ((r+a+3w) mod 5, (r+2w+floor(a/3)) mod n), giving route R. Map rank r to R[(index_R(r)+1+(a mod 3)) mod n]. This gives the group-preserving pull permutation T. Emit D[3a], then replace D[i] by D[T((i+1) mod 83)]. Reset to the named initial deck at every body.

The frozen production code is scripts/m67_974_models.py. PROPOSALS.json, ENGINE_FREEZE.json and the pre-Eye Git tree pin its exact bytes. The rank tables agree with the read-only 968 CL definition in all 60,507 group-table cells. MECHANICAL_CERTIFICATE.json proves no adjacent doubles and all-site reachability for every paid action key.

# Multiplicative plaintext F83 autokey:8 literal starter rows

One independently supplied word and ONE fixed rule. c0 is metadata;15 accepted header events carry state. Unsupported residue halts; prefix checks are not full ordinary re-encryption.

| ID | Literal word | Expected / test | Accepted / invalid / STATE_UNKNOWN slots | Full/body ordinary checks | FULL/header/body diagnostics read | Result |
| --- | --- | --- | ---: | ---: | ---: | --- |
| K0001 | lumikki | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 2/9/1016 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0002 | Kolmisilmä | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 6/9/1012 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0003 | Noita | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 7/9/1011 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0004 | Sampo | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 6/9/1012 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0005 | Kalevala | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 6/9/1012 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0006 | Väinämöinen | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 2/9/1016 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0007 | Ilmarinen | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 8/9/1010 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |
| K0008 | Louhi | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | 6/9/1012 | 0/0 | 9/9/9 | NOTHING: inspected,0 coherent |

8 distinct new literal family/key pairs;0 aliases/capacity skips. No other cipher, initial state, sign, alphabet, frame, score, null or fitted keyword tested.

U+FFFD is the unsupported event; U+25A1 is every subsequent STATE_UNKNOWN slot. Candidate accepted prefixes, first invalid wire indices and exact status vectors remain in ignored generated/TRANSCRIPTS.json. Full/header15/body boundaries preserve all events, excluding metadata only.

Negative result only for the8 declared supplied keys/rule; no family exclusion, fresh holdout, actual plaintext-equality, authored-Noita, flatness or mod101 claim.

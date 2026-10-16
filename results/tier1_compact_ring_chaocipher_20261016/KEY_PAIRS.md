Status: completed Tier1 literal menu; NOTHING, no continuation or reading items.

Every row uses one uppercase NFC word for both numeric LEFT and keyword-mixed
small RIGHT, plus the unique LEFT rotation derived from each possible first
plaintext character. RIGHT lengths28/31/32/35; plaintext EN27/FI30/EN31/FI34.
All27+30+31+34=122 complete keys per word are distinct; no old-size key aliases.
The exact mechanism, frame and limits are in [the model note](../../notes/COMPACT_RING_CHAOCIPHER_20261016.md).

| Hypothesis: one word keys the compact-ring decoder | Complete keys | Failure | Valid E1/allnine | Result |
| --- | ---: | --- | ---: | --- |
| LUMIKKI |122|all E1c3|0/0|NOTHING|
| KOLMISILMÄ |122|all E1c3|0/0|NOTHING|
| NOITA |122|all E1c3|0/0|NOTHING|
| SAMPO |122|all E1c3|0/0|NOTHING|
| KALEVALA |122|all E1c3|0/0|NOTHING|
| VÄINÄMÖINEN |122|all E1c3|0/0|NOTHING|
| ILMARINEN |122|all E1c3|0/0|NOTHING|
| LOUHI |122|all E1c3|0/0|NOTHING|

1952 valid-prefix events reencrypt, but every key has a known-invalid next
rank. No meaningful candidate text was produced; partial replay is not a
plaintext or full-message validation. Unknown LEFT orders remain open.

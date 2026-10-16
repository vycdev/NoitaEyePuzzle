#108 complete literal pairing-bank key rows

Status: completed Tier1 NOTHING;976 complete keys,0 full E1/plaintext.

Two independent key parameters: word and rho. Four exact canonical small alphabets; p selects k=p+1. Pair hashes use uppercase NFC UTF8 word+NUL+byte(k)+byte(max pair), SHA256 first-byte low bit; mandatory head-pair swap. c0metadata/c1text,15header carry/common reset. rho is derived for every possible first plaintext letter. Full rho/word/inventory origins are retained in generated/TRIALS.json.gz, pinned by MANIFEST; no unknown table entry is fitted.

| Literal word | Complete candidates | Longest valid E1 prefix | Full E1 / readable continuation |
| --- | ---: | ---: | --- |
| LUMIKKI | 122 | 3 | 0 / 0 |
| KOLMISILMÄ | 122 | 3 | 0 / 0 |
| NOITA | 122 | 4 | 0 / 0 |
| SAMPO | 122 | 5 | 0 / 0 |
| KALEVALA | 122 | 4 | 0 / 0 |
| VÄINÄMÖINEN | 122 | 8 | 0 / 0 |
| ILMARINEN | 122 | 8 | 0 / 0 |
| LOUHI | 122 | 6 | 0 / 0 |

All976 keys are distinct.1680 other nominal rotations fail first-card read-set membership, with no trial credit. All32 banks reach83 slots. Stop without new words/rounds/pairings/initial books/ranks/framing.

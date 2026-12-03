# W060 — Sealed recovery gate for the printed Kryha gear (Codex worker, GPT-6.2 Sol, 09:31:25–09:59:19 UTC, 2026-12-03)

## Result

The sealed recovery gate passed under the printed 17-step gear, a shared reset and an unknown affine alphabet.
Both English plants and both Finnish plants recovered all 1,027 characters and the exact key. Independent replay reproduced every ciphertext body.
All four matched controls preserved their directed bigram counts and endpoints. None contained sustained readable English or Finnish.
This establishes recovery on the declared held-out Kalevala plants. Applicability to the Eye Messages remains unknown, and the Eye files stayed unopened.

## Test as fixed before running

- Use only the two local Gutenberg editions, `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt`, for source text. Split by runes I–XXV and XXVI–L. Use verse lines, omitting rune headings, the English rune titles, and material outside the 50 runes. Join lines and runes with spaces within each half. Apply NFC, uppercase, replace runs outside the alphabet with one space, collapse spaces, and strip the halves. The ordered W004 alphabet is A–Z, Å, Ä, Ö, space, then the first unused printable ASCII characters in code-point order through 83 entries.
- For body position `t` starting at zero, `c[t] = (a*p[t] + b + g[t]) mod 83`. Reset `g[0]=0` for every body. After emitting each glyph add the next gear value, starting from the shared key phase. Use the F2257-10 sequence `7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9` cyclically. Enumerate `phase=0..16`, `a=1..82`, `b=0..82` in that order. The 115,702-key menu is the same for every packet.
- Train two conditional character-trigram models on the corresponding normalized first halves. Score each trigram by `log((count(x,y,z)+1)/(sum_u count(x,y,u)+83))`. Sum within the nine bodies, without crossing boundaries or adding boundary sentinels. Select the key with the greater of the two edition log likelihoods, with exact score ties going to the earliest `(phase,a,b)`. Release one full output per packet, capped at 300 solver process seconds. A cap, error, or incomplete key enumeration cannot qualify a plant.
- Freeze the protocol, code, edition bytes and score tables first. The evaluator then draws fresh secret OS-random seeds, two plants for each edition and one uniform legal key per case. From that edition's normalized second half, in the fixed order of lengths `(98,102,117,101,136,123,118,119,113)`, propose uniformly drawn start positions and reject overlaps with earlier accepted windows or adjacent ciphertext doubles. Allow 256 position proposals per body and hold the key fixed, with no case replacement. Draw one independent uniformly shuffled directed Euler trail per ciphertext body using labeled last-exit trees and shuffled exits. Preserve its endpoints, directed-bigram multiset and thus its symbol counts and absence of doubles. A degenerate draw identical to the plant in a whole packet is a broken control. A failed plant construction or failed control blocks a complete gate with no parameter changes.
- Shuffle the eight anonymous packet IDs, independently of source and condition. The solver receives the score tables and one anonymous ciphertext packet at a time. Seeds, plaintext, keys, edition and pairing stay in evaluator memory until all solver outputs and the anonymous readability review have been sealed. Read all selected texts in full. Flag sustained intelligible English or Finnish within a body, evidenced by connected phrases or clauses, with isolated words and proper names insufficient. Any readable or broken control prevents passing. For each plant, independently replay all nine streams under the planted and recovered legal keys. Gate pass requires exact recovered-key re-encryption and at least 1,007/1,027 matching characters on at least 3/4 plants, with every residual certified by the two full replays. A model with a singleton plaintext class requires exact text. This affine model admits other rank texts for every packet by changing `b` and compensating with a constant rank translation. Report exact plaintext and key recovery separately. A pass is a synthetic recovery lead. `readable` in the summary refers to Eye text.
- Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json` using Kryha, gear, affine progression and cumulative rotation terms. I2257-6 proposed a step-class tally, I2257-12 proposed cumulative setting groups, and the map's fixed-step wheel entries cover graph constraints. The check of I2257-12 distinguishes the cumulative shift from position-modulus pooling. No matching sealed affine recovery test surfaced. The existing directed Euler sampler supplies the null algorithm, ported to the available Python 3.9 standard library to avoid its unrelated SAT imports. W004 supplies the alphabet only. No Eye bytes, historical answers or private fixtures are inputs. [Gathering note, F2257-10](../gather/GATHER_2257.md) · [Checker, I2257-12](../check/CHECK_2257.md) · [W004](WORK_W004.md)

## What was run

The evaluator froze the protocol, code, edition bytes and score tables at 09:37:08 UTC, then released eight anonymous ciphertext packets at 09:37:14 UTC. All eight outputs were sealed at 09:57:24 UTC. The anonymous readability review was sealed at 09:58:08 UTC, before the evaluator revealed and graded the answers at 09:58:10 UTC. The solver ran one process at a time under Python 3.9.6 with the standard library.

Each packet used 1,027 characters across nine bodies. Each key scored 1,009 within-body trigrams in each edition model. All eight packets exhausted 115,702 keys each, for 925,616 key evaluations. Solver process time was 138.195–157.721 seconds per packet and 1,191.520 seconds in total. The eight invocations took 1,210.059 wall seconds. No packet capped. English supplied 414,692 normalized training characters and 319,189 held-out characters. Finnish supplied 293,309 and 251,085 respectively.

- `python3 -B scripts/work/W060/gate.py freeze` built and pinned the tables. `python3 -B scripts/work/W060/gate.py run` drew the evaluator seeds and invoked `solver.py` on each packet. `replay.py` independently encoded from the literal gear and checked matched trails. [Frozen inputs and menu](../../results/work/W060/freeze.json) · [Anonymous release](../../results/work/W060/release.json) · [Output seal](../../results/work/W060/selection_seal.json)
- `python3 -B scripts/work/W060/regenerate.py` restores missing ignored artifacts from the frozen files and revealed seeds, verifies hashes, and replays the grading of the sealed outputs. The regeneration audit verified the existing artifact hashes and reproduced all eight packets from the seeds. [Revealed seeds](../../results/work/W060/revealed_seeds.json) · [Grading receipt](../../results/work/W060/receipt.json)

## Results

| Plant edition and ID prefix | Recovered `(phase, a, b)` | Correct characters | Exact planted key | Paired control ID | Control bodies changed | Readable control bodies |
| --- | --- | ---: | --- | --- | ---: | ---: |
| English `efa7afd9` | `(2, 7, 70)` | 1,027/1,027 | Yes | `6e4aa5c6` | 9/9 | 0/9 |
| English `4b52fa9a` | `(5, 7, 27)` | 1,027/1,027 | Yes | `e3f233ca` | 9/9 | 0/9 |
| Finnish `541a4bee` | `(7, 70, 53)` | 1,027/1,027 | Yes | `15a36807` | 9/9 | 0/9 |
| Finnish `0ee6b8a1` | `(4, 10, 37)` | 1,027/1,027 | Yes | `094f90cd` | 9/9 | 0/9 |

All 36 source windows met the disjointness and no-double constraints. The hardest body took 42 position proposals. Independent replay matched 36/36 planted bodies under the planted keys, 36/36 under the recovered keys, and 36/36 selected control bodies under their respective selected keys. There were zero residual plaintext differences. All 36 control trails matched their parent endpoints, directed-bigram counts and symbol counts. Preflight passed 153 independent encoder/decoder round trips and 16 toy trail draws. A separate string-counter calculation reproduced all 16 selected edition scores with zero absolute difference. [Grading receipt](../../results/work/W060/receipt.json)

I read all 72 selected bodies before unmasking. The four English or Finnish packets with connected clauses turned out to be the four plants. For example, the English output in `4b52fa9a` reads “TILL THOU COMEST TO A RIVER, ON THY RIGHT HAND FLOWING EASTWARD” and the Finnish output in `541a4bee` reads “KUST' ON KOPPA KANTELETTA? HAUIN SUUREN LEUKALUUSTA.” The other four packets had scattered letter runs interrupted by digits and punctuation. [Anonymous readability review](../../results/work/W060/readability.json)

## Limits

The result covers this gear, affine rank chart, shared reset, source prior and conditional trigram selector at the declared lengths. The training and test halves come from the same editions, so shared vocabulary and verse formulas can help the selector. The four plants and four trail controls give finite validation on that source distribution. Exact re-encryption establishes legal decoding and replay. Readability and the planted-text comparison distinguish correct recovery because every legal key decodes some rank text. Recovery on unrelated prose, alternative gear tables, other framing and the actual Eye data remains unknown.

## Next

Submit the frozen receipts for owner review. If approved as a separate work item, run the single frozen menu on the Eye input with the W004 sorted ciphertext ranks and leading indicator removed, then inspect the selected output and replay the framing independently. Allow about 20 minutes including inspection.

WORK_SUMMARY id=W060 verdict=SIGNAL readable=no gate=passed eye_data=no minutes=28

# W022 — Pair named Eye subjects with fixed confirmers (Codex worker, GPT-6.2 Sol, 2026-12-03 08:33:13–08:42:50 UTC)

## Result

All three named pairs failed at body offsets 0 and 15 in all eight designated Eye panels.
SAMPO alone fit eight five-glyph windows because each window contains five distinct glyphs. The subject supplied zero compatible maps, so those windows leave the name unconfirmed.
The planted pairs transferred across branches, while the published Eye split at body offset 2 makes transfer under one map impossible at these field starts.
The result closes the three literal pairs at the declared offsets under a local one-to-one substitution. Other names, placements and mechanisms remain open.

## Test as fixed before running

Protocol first recorded at 2026-12-03T08:35:18Z, before opening either derived Eye file. The execution record below describes the panel-list transcription error in that first version. The primary input is `data/derived/trigrams.csv` in canonical forward and natural panel order. Drop raw glyph index 0 only. Cross-check all body rows with `data/derived/messages.json`. Use zero-based body offsets, so offset 0 is the glyph after the discarded frame. Take the subject at offset 0 and the confirmer at offset 15, using exactly the lengths of the declared tokens. Leave intervening and remaining cells unconstrained. Use only these ordered pairs from W022, normalized to NFC uppercase with spaces removed and Å, Ä and Ö kept separate.

| Pair | Subject | Confirmer |
| --- | --- | --- |
| 1 | KOLMISILMÄ | SAMPO |
| 2 | KOLMISILMÄ | PAHASILMÄ |
| 3 | PAHASILMÄ | KOLMISILMÄ |

The named entities come from the repository's F2253-19 record. Searches for the names and fixed confirmations in `notes/IDEAS.md` and `data/research-map.json` found earlier uses of KOLMISILMÄ and SAMPO as supplied keywords, along with SAMPO opening cribs under Hutton and ciphertext autokey. The title and fixed-confirmer ideas were recorded as unrun. The new check is the joint repeat pattern of two supplied names at these exact offsets under one local bijection and its transfer between branches. [F2253-19](../gather/GATHER_2253.md#information) · [Earlier SAMPO crib trials](../IDEAS.md#october-12-small-alphabet-batch-checkpoint) · [Title idea](../gather/GATHER_2223.md) · [Fixed confirmer](../gather/GATHER_2217.md)

Within each panel, require `letter[i] == letter[j]` exactly when `glyph[i] == glyph[j]` for every two selected positions, including positions in different fields. This is equivalent to a bijection on the observed letters and glyphs. Record separate subject-only and confirmer-only compatibility, including panels where both match separately and the joint map fails. For any compatible subject, count confirmer positions and distinct letters forced by the subject and those requiring new labels. An isolated name or an assignment of new labels supplies no transfer evidence.

Learn the joint relation only from each locally compatible initial panel in E1/W1/E2. Test the identical relation in E3/W3/E4/W4/E5, with no reassignment of glyph labels. W022 omits W2 from its designated menu. A qualifying link requires a locally compatible transfer panel on a different opening branch and at least four distinct glyph labels correctly predicted from the initial map. Define an opening branch by its prefix through body offset 24 inclusive, the last published opening fork. Count both distinct predicted labels and predicted positions. This gives three pair cells, 24 pair-by-panel checks, and 45 possible initial-to-transfer links. The primary score is the largest number of distinct branches incident to qualifying links within any one pair cell. A score of at least two requires support on both sides of the split.

The public opening tree already places every initial panel and every transfer panel on opposite sides of the fork at body offset 2. That offset lies in all three subjects, so the very same map for the same subject would have to produce both glyphs at that site. The fixed transfer criterion consequently has no power for this framing on the Eyes. The local compatibility checks can still reject the exact name pairs, even when each panel is allowed its own map. [Published opening lengths](../HEADERIN_20261126.md)

Before opening the Eye files, use a positive plant for each declared pair under a deterministic one-to-one alphabet map. Place the first split in the gap between the fields so that exact branch transfer is possible. Check correct re-encryption of both supplied spans and agreement with an independent all-position-pairs checker. Two fault types per plant test separate local field matches with a broken cross-field equality and successful local pairs joined by different maps. Require every control to give its intended outcome before scoring the Eyes. Independently replay the real compatibility checks from the JSON rows.

Use 999 null menus. Within each draw, keep the Eye sheet and subjects fixed and permute the distinct confirmer letters within equal-multiplicity groups. This preserves the exact confirmer length, letter multiset, and all repeat positions, while potentially changing the equalities linking it to the subject. Draw with replacement, including identity permutations, using Python `random.Random(20261203022)` in replicate order, then pair order 1–3, then increasing letter multiplicity, starting from sorted letters. Each replicate reruns the full menu. Compare the observed primary score with the upper tail of the 999 menu scores using `(1 + # null scores at least observed) / 1000`. Also tabulate local hits in the nulls as a descriptive check. The null is conditional on the Eye windows and the declared letter inventories.

Record `SIGNAL` only if a score of at least two has a menu-wide tail at most .05 and the qualifying local relations replay exactly. Zero local joint matches gives `NOTHING` for these specific pairs and fixed field starts. A local joint match without qualifying transfer, a failed control, or an unfinished menu gives `UNCLEAR`. The strings are supplied cribs. A pattern hit does not establish readable Eye plaintext or qualify any unknown-key recovery gate.

## What was run

The first pass at 2026-12-03T08:39:06Z mistakenly included W2 in the transfer set and returned 0/27 local matches. The exact menu specified in the queue removes W2, so every retained panel decision was already observed in that first pass. The replay restored the queue's original membership with no fresh-data claim. [First-pass receipt](../../results/work/W022/named_subjects_first_pass.json)

Ran `python3 -B -m scripts.work.W022.named_subjects` with Python 3.9.6 in one process. It reused the repository's CSV body loader and repeat-pattern helper. The eight-panel replay started at 2026-12-03T08:41:29Z and finished by 2026-12-03T08:41:30Z, with 1.196 seconds measured inside the script. It scored 24 Eye pair-by-panel cells and checked 45 possible initial-to-transfer links. The 999 null menus repeated the same 24 cells and 45 possible links per draw, for 23,976 null panel cells and 44,955 possible null links. The CSV and derived JSON agreed on all 1,027 body glyphs, of which 926 belonged to the eight tested panels. The direct equality/inequality checker agreed on all 72 separate field and joint decisions and all 45 transfer decisions. [Script](../../scripts/work/W022/named_subjects.py) · [Receipt](../../results/work/W022/named_subjects.json)

Each plant used the alphabet `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ` and mapped zero-based alphabet rank `r` to `(11 + 7r) mod 83`. Outside the fields, the plant used a `QW` filler with the first split at body offset 10. The three clean plants each passed all 15 links and exactly round-tripped 16 spans, for 45 links and 48 spans in total. For each pair, replacing one shared letter throughout the confirmer on the five transfer panels kept both isolated field matches and broke all five joint matches. Adding 1 modulo 83 to each transfer glyph preserved all eight local joint matches in each plant and yielded zero links under the initial relation.

## Results

The table gives compatible initial and transfer panels separately. The last column counts confirmer positions that would require new letter labels if the subject had matched.

| Ordered pair | Subject initial / transfer | Confirmer initial / transfer | Joint initial / transfer | Confirmer positions requiring new labels |
| --- | ---: | ---: | ---: | ---: |
| KOLMISILMÄ / SAMPO | 0 / 0 | 3 / 5 | 0 / 0 | 2 of 5 (A, P) |
| KOLMISILMÄ / PAHASILMÄ | 0 / 0 | 0 / 0 | 0 / 0 | 4 of 9 (A, H, P) |
| PAHASILMÄ / KOLMISILMÄ | 0 / 0 | 0 / 0 | 0 / 0 | 2 of 10 (K, O) |

KOLMISILMÄ needs the same glyph for L at body offsets 2 and 7. Those glyphs differ in every tested panel, including 48 and 24 in E1. PAHASILMÄ needs the same glyph for A at body offsets 1 and 3. Those glyphs also differ in every tested panel, including 5 and 62 in E1. These two witnesses reject every subject before the confirmer can contribute. The eight isolated SAMPO fits were the only unforced name matches. No candidate plaintext was produced or read.

All 15 initial-to-transfer panel combinations first differed at offset 2. The Eye branch score was 0. All 999 null menus also scored 0 branches and 0 local joint matches, giving a menu-wide upper-tail `p = 1.000`. In pair order the 999 menus sampled 120, 913 and 144 distinct confirmer permutations, with 6, 0 and 8 draws equal to the original strings. [Panel witnesses and null counts](../../results/work/W022/named_subjects.json)

## Limits

The zero local hits rule out only the three supplied pairs at the fixed starts and with a one-character-to-one-glyph relation over the two fields. Separate substitutions between fields, changing substitutions within a field, other name forms, and other offsets are outside this result. The conditional null preserves the observed windows and both single-field repeat patterns, so the incompatible subject patterns and the early fork force its scores to zero as well. Unknown-key recovery and the owner gate were outside this screen.

## Next

If the same three names merit another screen, predeclare the subject at body offset 3, immediately after the known root fork, and keep the confirmer at offset 15. Use the same plant and null checks to test a transfer that the root fork alone cannot rule out. Estimated cost 20 minutes.

WORK_SUMMARY id=W022 verdict=NOTHING readable=no gate=none eye_data=yes minutes=10

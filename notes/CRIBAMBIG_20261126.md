# Hidden W4 letters with crib-shaped supply

**837 supplied letters leave multiple legal continuations on three of four synthetic decks.** EN0 admits at least 140 texts (**7.13 bits**), including four from two independently combinable changes. Its witnesses vary 22 of 190 hidden positions and 10 of 61 sampled positions. The shortest witnesses for those targets change a median of 1.5 letters. Step 1837 found zero keys where many fit. No new readable puzzle text was recovered. [Pilot](../results/cribambig_1843_20261126/STAGE2.json) · [Step 1837](PREFIXW4_20261126.md)

The archived 720-letter reader recovered its floor EN1 deck exactly. The witness search completed both neighbourhoods there with 0/63 changed positions. EN0 cleared the frozen 10% pilot threshold. [Control](../results/cribambig_1843_20261126/CASE_floor720-floor-en1.json) · [Archived grade](../results/sealw4na2_1791_20261125/FLOOR_GRADE.json)

## Supply curve

The 192-letter mask takes the longer of 20 letters and each shared opening, giving 24 letters in the first three messages and 20 in the other six. The 450 and 837 masks give 50 and 93 per message. “Ruled out” applies within the searched neighbourhoods. Medians count changed letters per distinct witnessed text. The bit bound counts all certified texts, including the product from freely combinable changes. [Frozen masks and positions](../results/cribambig_1843_20261126/FREEZE.json) · [Curve](../results/cribambig_1843_20261126/STAGE3.json)

| Supplied | Deck | Witnessed | Ruled out | Capped | Hidden positions varied | Median changes | Bits / product | CPU s |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 837 | EN0 | 10/61 | 51 | 0 | 22 | 5 | 7.13 / 2 | 39.83 |
| 837 | EN1 | 2/61 | 59 | 0 | 7 | 1 | 4.58 / 1 | 6.89 |
| 837 | FI0 | 0/61 | 61 | 0 | 0 | — | 0.00 / 0 | 3.64 |
| 837 | FI1 | 1/61 | 60 | 0 | 4 | 1 | 3.91 / 2 | 4.19 |
| 450 | EN0 | 7/63 | 0 | 56 | 48 | 3 | 7.13 / 2 | 78.15 |
| 450 | FI0 | 0/63 | 63 | 0 | 0 | — | 0.00 / 0 | 7.30 |
| 192 | EN0 | 0/63 | 0 | 63 | 12 | 1 | 3.70 / 1 | 88.30 |
| 192 | FI0 | 0/63 | 0 | 63 | 0 | — | 0.00 / 0 | 84.16 |
| 720 | Floor EN1 | 0/63 | 63 | 0 | 0 | — | 0.00 / 0 | 3.88 |

The direct 192-letter EN0 witnesses vary 12 positions outside its sample. Carrying longer-crib certificates down to shorter cribs on the same deck gives EN0 at least **251 texts (7.97 bits)** at both 450 and 192. They vary 57 hidden positions, including 7/63 and 6/63 sampled positions, respectively. [Recount and carry-down audit](../results/cribambig_1843_20261126/AUDIT.json)

## What the certificates establish

We held the 27 readers fixed and varied planted reset names or move rows. The wider search allows coupled changes. Every retained key and counted combination re-encrypts all nine messages and preserves the crib. The two six-card controls agreed with brute force at 34 positions. Replay rejected a changed glyph, and the full-supply EN0 test ruled out all 1,027 changes. [Controls](../results/cribambig_1843_20261126/STAGE1.json) · [Finder freeze](../results/cribambig_1843_20261126/FREEZE_PUSH.json)

Exact wording on the ambiguous decks requires another constraint, such as a language prior. At 837, the largest certified difference is seven letters, within the recovery gate’s 20-letter tolerance. The 1837 shuffle preserved the cribs and glyph counts while changing 181 hidden glyphs. It offers no planted key for this test. [Input pins](../results/cribambig_1843_20261126/STAGE0.json)

| Step | Tier | Puzzle framing | Supply | Tracked result | Budget |
| ---: | ---: | --- | --- | --- | --- |
| 1843 | 1 | 83-card W4, supplied readers, planted-key witness search | 837, 450, 192 and 720-floor | Three 837 decks with certified alternatives. No blind recovery milestone. | 180 native CPU s per deck across both rounds, one worker |

Start **13:54:45 UTC**, curve complete after 1,187.75 awake seconds. The committed samples and key edits support 355 replays with `python -B scripts/ca1843_audit.py`. Ignored scratch holds the small finder binary. Initial filename discovery covered the results tree. Data reads used named synthetic files and receipts, and the Eye CSV stayed closed. [Timing and retention](../results/cribambig_1843_20261126/CLOSEOUT.json)

NEXT: Blind-rank equivalent W4 continuations on fresh English and Finnish practice decks at 192 and 450 supplied letters using a frozen language prior.

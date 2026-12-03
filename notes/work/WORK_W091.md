# W091 — Frozen eye run for W060 (Codex worker, GPT-6.2 Sol, 12:13:22–12:21:18 UTC, 2026-12-03)

## Result

The single frozen W060 run on the Eyes completed all 115,702 keys and selected phase 9, multiplier 79 and intercept 53.
I read the nine selected bodies in full. None contained sustained intelligible English or Finnish.
Independent re-encryption reproduced all 1,027 body values. Restoring the nine observed frame values reproduced all 86 rows and 3,108 physical glyphs exactly.
The frozen Kryha selector produced no readable Eye text. Other gear tables, framings and selection rules remain outside this result.

## Test as fixed before running

Recorded at 2026-12-03T12:14:17Z before opening either Eye data file.

- Use W060's frozen protocol and allowlist. Check the SHA-256 of its protocol section and the byte counts and SHA-256 of `gate.py`, `solver.py`, `replay.py`, both local Kalevala editions and both score tables against `results/work/W060/freeze.json`. Use matching existing tables if present. For missing tables use exactly W060's `halves` and `likelihood_table` to rebuild float64 little-endian arrays under `generated/work_W091/`, requiring the original pinned bytes. Check the W060 release, selection, readability and grading receipt links and the reported 4/4 exact plants and 4/4 unreadable matched Euler controls. Use the receipts without opening historical answer files or generating new plants for selection. [W060 protocol](WORK_W060.md) · [Frozen pins](../../results/work/W060/freeze.json)
- The only Eye inputs are `data/derived/trigrams.csv` and `data/derived/messages.json`. Read the CSV numeric values by zero-based index in order E1,W1,E2,W2,E3,W3,E4,W4,E5. Independently read the JSON rendered rows using the documented upper/lower triangle geometry and compare numeric values, including the frame, across both routes. Remove raw cell 0 only, retaining the shared 66 at raw index 1. Rank the 83 distinct body values in ascending numeric order, with a second rank construction from the physical route. Require exact agreement on `(98,102,117,101,136,123,118,119,113)` and all 1,027 ranks. [Data conventions](../../data/README.md)
- Run unchanged W060 `solver.py` exactly once on the rank packet under the 300 process-second cap. Use the W060 A–Z, Å, Ä, Ö, space and printable ASCII chart, the literal gear `7 6 7 5 6 7 6 8 6 10 5 6 5 7 6 5 9` and zero accumulated displacement at each body start. The 115,702-key menu is phase 0–16, multiplier 1–82 and intercept 0–82 in that order. The selector sums within-body conditional trigrams for each edition, uses the larger edition log likelihood, and gives exact ties to the earliest menu entry. Require all keys to be evaluated and all 1,009 within-body trigrams in each edition per key.
- Seal the sole selected output and read all nine bodies verbatim. Apply W060's readability criterion of sustained intelligible English or Finnish within a body, evidenced by connected phrases or clauses. Isolated words and names are insufficient. Replay the selected text with the pinned independent literal gear encoder, unrank the ciphertext, restore each observed raw cell 0, and reconstruct every physical row and delimiter from the numeric trigrams. Require exact equality with the source rows and rendered streams. Independently recompute both winner scores from character counts for the same training halves. A verified readable output is SIGNAL. A complete, verified run with no readable output is NOTHING for the frozen selection. A pin, framing, replay or completion failure is UNCLEAR. No second Eye invocation, alternate framing, selector change or tuning.
- The targeted ledger search found Kryha step-class tally I2257-6, periodic isomorph I2257-10 and cumulative-setting groups I2257-12. The map's fixed-step wheel entries cover graph constraints. W004 tested literal lore keys with a different schedule and removed 66. W060 passed on synthetic plants with the Eye files unopened. The documented menu and framing had no prior Eye execution in these records. [Ideas](../IDEAS.md) · [Prior literal trial](WORK_W004.md) · [Research map](../../data/research-map.json)

**Follow-up fixed before execution.** Test the independent framing and replay on synthetic glyph rows before Eye access. Include complete row pairs and both orientations, partial row pairs ending after an up triangle, and a gapped synthetic numeric chart including 66. Check all 17 gear phases with a streaming encoder against the literal-cycle replay. Deliberately change a rank, a physical glyph and the trim count in separate controls. Require that the first two changes fail full replay and the extra trim fail the frozen body lengths. These checks audit reconstruction and the most immediate framing risk without making another key selection.

## What was run

- `python3 -B scripts/work/W091/run.py preflight` verified the frozen protocol section, code and editions and reconstructed the two missing tables in W091 storage. Both 4,574,296-byte tables matched their pinned SHA-256 digests. The follow-up framing controls agreed at all 17 phases across 153 body replays and rejected all three deliberate corruptions. [Runner](../../scripts/work/W091/run.py) · [Framing](../../scripts/work/W091/framing.py) · [Controls](../../scripts/work/W091/controls.py) · [Pinned inputs](../../results/work/W091/invocation.json)
- `python3 -B scripts/work/W091/run.py run` invoked the unchanged W060 solver once on one packet. It started at 2026-12-03T12:17:56Z and completed at 2026-12-03T12:20:32Z in 151.840 process seconds and 155.558 wall seconds. It examined 115,702 keys in the frozen tie order, scoring 1,009 within-body trigrams in each edition per key. [Invocation](../../results/work/W091/invocation.json) · [Execution receipt](../../results/work/W091/execution.json)
- `python3 -B scripts/work/W091/run.py audit` verified the saved output and repeated the independent score and frame checks. The audit command consumes the saved selection without launching the solver. The two tables can be rebuilt with `preflight`. The ranked packet digest and the source pins are recorded in the invocation receipt. [Replay receipt](../../results/work/W091/replay.json)

## Results

The CSV and independent physical reads agreed on all 1,036 raw trigrams. Raw cell 0 was `50, 80, 36, 76, 63, 34, 27, 77, 33` in natural order. The score packet removed those nine values and retained the nine body-leading 66s. The ascending body chart was `0..82`. The selected key's English score was `-4515.293893520258` and its Finnish score was `-4477.563850362674`, which won the frozen edition comparison. The independent character-count calculation reproduced both scores exactly. [Invocation](../../results/work/W091/invocation.json) · [Replay](../../results/work/W091/replay.json)

The W060 receipt chain records four exact plants (two English and two Finnish, each 1,027/1,027) and four unreadable Euler controls with all 36 control bodies preserving endpoints and directed-bigram counts. All eight sealed outputs completed the frozen key menu within budget. W091 used that passed gate. [Release](../../results/work/W060/release.json) · [Selection seal](../../results/work/W060/selection_seal.json) · [Readability review](../../results/work/W060/readability.json) · [Grading](../../results/work/W060/receipt.json)

I inspected all 1,027 selected characters with their original spacing and punctuation. Short letter runs such as `HOF` and `POUR` occur between digits and punctuation. There were zero readable bodies by the connected-phrase criterion. The selected text follows in natural order. [Verbatim solver output](../../results/work/W091/selected.json)

````text
E1  >;FD=^k*#m$P)2g)l=Y^*^(J#N1V*ik.iNL/b3(DÅ2!lL\&CRhZ$K=IÅFP$=:E1`9!MWm1"E5Y9eV12nWÖbZaDÅ,ZaM 0N?Ö&&
W1  >;FD=^k*#m$P)2g)l=Y^*^(JYKHD*ik.>+iEb3(DÅ2!lL\&CRo2@>WIVjÅ5aVgÅ($ÖfDVGh\S`Å2l8O3/3O52DbN)h$V[ffA&!$3]c
E2  >;FD=^k*#m$P)2g)l=Y^*^(JO;.ia/-lc8)>8LJ\8ae.\\K,RjRM_6<Q+M?,!blh+H0.'+/!c*VY4j:cW3>*g#o`4Q1'R:X-Dh="ER+$324Rc?0.Tn*1Ö
W2  >;`[ÄZ8(2mjZABQdh34$]\`mmZ HOFb)\Dga76C4WZULD^'ecf:])d91)A$#9R86SAiÖ(Kb+-A]<ÖG 2m[(Wlk+Eimn):*74\NM;Ä
E3  >;`[ÄVIR=dS=O>*]*EV$W<K'V:#B;@P:#k>5([Å=k*B-JI/.3A=XS0JF#UD-&d6?8nl13ÖÖ@ÖÄ1Gm&[[gD?V?#A2dcUMÄEHN`a.KW-6'QjTN_JGhN4]NWY8)ÖK\(6%f%08-WjO.,
W3  >;`[Äk1\/-/GA>B4_gk2X][3GI_#*5@b\&PB*:+i2a<`Y@S=1/^HJH]a%7W6LÖ6\DLÖÖe+V>@Uj.N2P528+Oo1EclMQG\)E[N`L&Vb"4F_7+X jQRHPFm@ajkL5
E4  >;`[ÄVIR=HQ5 @f[S#\$ÄkTJGa(P!E`c_\iK$[,B8C_S#M5dÖÖVX.V.V<i%5lN+_/l7UÄW",M08AnA,Xd5&Oecfd#b,dT:4GP1WXH(Yb,(7a5?`diPOUR9
W4  >;`[ÄVIR=HQ5 @f[S#\$7\5J%o7(J`kWÖ-[UGO:Fhno'bO68o7Ä40D#XDl4%&Q+'(MgR9=5_mY@PW.c.:/j7= %cR&:L9Ö1`oZ^hBF5WO+!;]o=U!0o/fÖg
E5  >;`[ÄVIR=HQ5 @f[S#\$)\iTGa(W!E`/RCicn[,BYC]Z[7[N)O@g4!#$Rl]*R40'AHT2*\!_-]TVi5%9Vke5A>HV6X>;6/0B)Ve4VmBaBD]b)J=CU
````

## Limits

The result concerns the one candidate chosen by W060's two Kalevala trigram models on the frozen rank chart, affine menu, common reset and 1,027-body-cell framing. The other keys were scored for selection, and their readability remains unknown. Every legal key can re-encrypt its own rank text exactly, so the replay certifies implementation and framing. The W060 controls calibrated recovery on held-out passages from the training editions. The published gear's historical use on a different alphabet and the wider Kryha family are outside the test.

## Next

The single authorized Eye selection and its independent checks exhausted W091 before the hour. A further fit or different frame would be a separate work item.

WORK_SUMMARY id=W091 verdict=NOTHING readable=no gate=passed eye_data=yes minutes=8

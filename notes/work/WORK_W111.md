# W111 — Frozen eye run for W102 (Codex worker, GPT-6.2 Sol, 2026-12-03 14:11:11–14:20:06 UTC)

## Result

W102's frozen Wheatstone solver completed its single Eye run over all 5,647,320 tuples and found 50 legal keys.
It selected FRANCE counterclockwise, resetting both hands at each body start and again before zero-based body index 65.
I read all 1,027 selected characters across nine bodies. None contained connected Finnish or English.
The selected key re-encrypted all nine bodies and both physical reconstruction routes restored every row and frame glyph.
The negative applies to W102's frozen selection. Readability of its unselected projections and other Wheatstone configurations remains unknown.

## Test as fixed before running

Recorded at 2026-12-03T14:13:18Z, before reading either Eye data file for W111.

- The only recovery trial is W102 Follow-up 7, authorized by its sealed gate. Check the original W102 commit, freeze receipt, protocol excerpt and all frozen file and score-table byte pins. If either score table is unavailable at the original path, invoke W102's `gate_replay.py --tables-only` entry point with only the output destination redirected into `generated/work_W111/`. Require exact frozen size and SHA-256 for both tables before the Eye launch. Check the public gate receipt against its release, selection seal and blind readability pins. It must certify four exact 1,027-character plants and four unreadable matched Euler nulls, all with complete enumeration.
- Only `data/derived/trigrams.csv` and `data/derived/messages.json` supply Eye input. Use the pinned W091 framing in natural E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Independently walk the JSON's physical eye coordinates in both triangle orientations and compare every triangle's index, row pair, type, digits and numeric value with CSV. Require exact agreement on all raw cells and the frame at raw index 0. Keep raw index 1 (glyph 66) as the first body cell. Rank the 83 distinct body values in ascending numeric order, using sorted lookup for the pinned route and a cumulative count over the 125 base-5 values for the independent route. Require exact agreement on the 1,027 ranks in lengths (98,102,117,101,136,123,118,119,113). Retain the frame glyphs for inverse physical reconstruction.
- Run the pinned `gate_solver.py` exactly once with the complete Eye packet and the two pinned tables. Use all 5,647,320 tuples in the six literal head and direction settings (FRANCE, KIRJOKANSI, KOLMISILMÄ, clockwise then counterclockwise), body cut q=1..135, outer stop 0..83 and inner stop 0..82. Reset to the same pair at each start and at body index q wherever it exists. Keep the positive-travel convention, forbidden outer stop 83, complete nine-body legality test, and larger of the two frozen conditional add-one trigram log likelihoods. Include across-cut trigrams, with no cross-panel trigrams. Keep the lexicographically earliest literal tuple on an exact tie. Apply the 300 CPU-second cap and the same 360 wall-second watchdog. Keep the one solver output verbatim.
- Compare the legal-key count with W102's already recorded, physically checked body-clock legality total, after checking the matching inputs, menu and receipt provenance. This is an independent count check using a saved result. W102's eight Eye Euler legality controls and four sealed matched synthetic readability controls provide context. Conduct no new Eye or Eye-null selection, no alternate setting or ranking, and no new gate.
- If a key is selected, read all nine bodies in full under W102's connected English or Finnish criterion. Verify the selected scores with W102's direct text-counter calculation. Re-encrypt with W102's one-tooth physical encoder and independently decode the selected literal-glyph dial with unit steps on both hands. Restore the frame and reconstruct every raw row both with W091's rebuild and by assigning each digit to its physical coordinate. Use deterministic synthetic checks of both dial directions, reset boundaries and widths, and require the replay checks to detect a changed body glyph, frame or row assignment. If no key is selected, require the independent saved count to be zero and check the raw frame round trip from the verified packet.
- Sustained intelligible Finnish or English in the selected packet, supported by exact physical replay, is SIGNAL. The all-nine prediction requires sustained text in all nine bodies. An isolated word, name or short accidental token is insufficient. A completed run with no connected text and agreeing checks is NOTHING for the frozen selection. A cap, pin, frame or replay failure is UNCLEAR. Report the chosen text verbatim if a key is selected.

W102's fixed literal trial, reset relaxation and legality-only census overlap with the mechanism, and its sealed W102 recovery gate was synthetic. October's source preflight, reversed 82/83 wheels and small-driver ABA cancellation cover other configurations. The targeted ledger and research-map check located those prior lines and no earlier execution of this frozen real-input selector. This item executes the one authorized selection with the winning tuple read and replayed. [W102 protocol](WORK_W102.md) · [Earlier dispositions](../IDEAS.md) · [Freeze](../../results/work/W102/gate_freeze.json)

### Follow-up — Compare the retained score with the sealed calibration

Recorded at 2026-12-03T14:17:41Z, after the only Eye selection and before reading the saved calibration scores for this comparison. Use the maximum of the two frozen likelihoods for each existing selected packet, on the same 1,009 within-body trigrams. Tabulate the four W102 plant maxima, four W102 null maxima and the W111 maximum. Report whether W111 is within, below or above each observed range. In the retained Eye output only, diagnose how much of the score uses unseen trigrams and how many selected characters are outside the normalized training inventory for each language. Rebuild both training inventories from the pinned editions and check the score partition by an independent direct count. Treat these comparisons as diagnostics with four sealed nulls, never as a significance test or a change to the readability decision. No key enumeration, new score selector or alternative output is involved.

## What was run

| Command | Work | Wall seconds |
| --- | --- | ---: |
| `python3 -B scripts/work/W111/run.py prepare` | Checked W102's original commit and 15 frozen dependency files, linked gate seals and exact protocol pin. Ran W102's `gate_replay.py --tables-only` entry point to regenerate the two 4,574,296-byte score tables into the ignored W111 directory. Both SHA-256 pins matched. Checked both frame routes and the replay controls. | 2.616 |
| `python3 -B scripts/work/W111/run.py select-once` | Launched the unmodified W102 `gate_solver.py` exactly once at 14:16:41 UTC. Passed the sealed rank packet and the two verified tables. Used the original 300 CPU-second and 360 wall-second caps. | 0.785 |
| `python3 -B scripts/work/W111/run.py verify` | Checked the frozen output and legal count, both independently reconstructed scores, nine one-tooth encodes and nine independent literal-glyph decodes, and every physical cell. | 1.191 |
| `python3 -B scripts/work/W111/run.py calibration` | Compared the sealed calibration scores and independently counted seen and unseen trigram contributions for the one retained output. | 1.213 |

Python 3.9.6. The solver consumed 0.607 CPU seconds. Its verbatim stdout is under `generated/work_W111/`, pinned by the invocation receipt. The preflight receipt gives the exact input, packet and table digests. The SHA-256 of the flat 1,027-byte body rank stream is `d1fe098ef970b3c1d0b9dbc37dbeb38440666ed29d6549550c6ab4132d4bf005`. The executed solver path and arguments are pinned in the invocation record. [Preflight](../../results/work/W111/preflight.json) · [Invocation](../../results/work/W111/invocation.json) · [Verification](../../results/work/W111/verification.json)

## Results

| Measure | Result |
| --- | --- |
| Tuples evaluated | 5,647,320 of 5,647,320 |
| Legal keys | 50 |
| Distinct within-setting plaintext projections scored | 6 |
| Selected tuple (setting, cut, outer stop, inner stop) | (1, 65, 71, 34) |
| English / Finnish log likelihood | −4555.437449 / −4516.533404 |
| Readable under the frozen rule | 0 of 9 selected bodies |
| Body / complete raw / physical counts | 1,027 body ranks, 1,036 raw trigrams, 3,108 eye orientations, 86 rows |
| Physical replay | Exact in 9 of 9 panels, with 43,631 unit turns in the independent decode |

The older physically checked legality census also records 50 legal tuples, all FRANCE counterclockwise. Its eight directed-Euler Eye nulls had 19, 13, 37, 0, 58, 42, 0 and 183 legal tuples under the same body-clock menu. Those are legality controls. The sealed synthetic recovery gate separately recovered all 1,027 characters in each of four plants, and the four matched Euler null selections were unreadable. W111 used the prior gate authorization. [Earlier legality census](../../results/work/W102/repeated-reset.json) · [Sealed gate](../../results/work/W102/gate_receipt.json)

The pinned framing and coordinate walk agreed on every CSV index, row-pair ordinal, triangle direction, digit and value. The nine frame values were 50, 80, 36, 76, 63, 34, 27, 77 and 33. The first body value was 66 in all nine panels. Both physical reconstructions restored the frames and raw rows. The synthetic replay checks reproduced 108 characters across 18 cases and detected 18 changed ciphertexts, six forbidden landings, one frame change and one reversed coordinate assignment.

### Follow-up results

| Selected packets | Maximum of the two frozen log likelihoods |
| --- | --- |
| W102 exact plants, four | −2135.325209 to −1918.149404 |
| W102 unreadable matched nulls, four | −4505.034251 to −4441.561884 |
| W111 Eyes, one | −4516.533404 |

The Eye maximum was below both observed ranges. The English table had 1,004 of 1,009 Eye trigrams unseen in training and 616 of 1,027 Eye characters outside the training inventory. The Finnish counts were 1,001 and 639. Independent counts reproduced both likelihoods and their contribution from seen and unseen trigrams. With four controls per arm, these values describe the retained output against the sealed calibration. [Calibration receipt](../../results/work/W111/calibration.json)

### Selected output, read in full

````text
E1  U)DS9#c0TA ZVh>,\^+]i@N403G!4b?\KW(oeg/VSXR`YgYbÄ6K\adZ-6R%Å1DNSe16Å1!M["4 ]KAD,$PZ-0afKnm[AZm_$MS
W1  U)DS9#c0TA ZVh>,\^+]i@N4k;mT4b?\[mZaeg/VSXR`YgYbÄWE)</X?J91`N<J7mc1S'XB/i90=Å;_GÖSlY0`4(Å_:!)DL8L("iE<
E2  U)DS9#c0TA ZVh>,\^+]i@N4%-SfP%4g%ÄKU5[n!_WP;dh-HÖ/.h!MlGaÖdK[d1a3eJÅ<@]Z(Cng^96C%T>eV!Gg7)I5<k2e8YP3]'$mRÖZd)a_CW"*RN
W2  U)E"KÅDf-ATbIL-k5SZL?_@PVB?EeZY_jf$b9lRC%Ä<R;?U4a>;Å=Of.a`"03'_i7Q7C/IÄ`_gfXaliL;1:_BMIh-"&3<aP%dZ'$n
E3  U)E"K=Rco(GU'Ö$W]Ö[L]K+ZH2^Ö_5gFVLKf"UD4h94>".`knT0Z;'U-YmeE,Cl.IY*NLTZ5(<:5X@Å%h$c=j B@\d!9O$ÖK68i5IU[mb\=L:*@,2oWB)'Lm0*aÅ@7ak"o<?mXHi
W3  U)E"K^"3;db6IÖSoWmg(48n;7=K>4Kg"iQUDX4"lRW].;kKXDKSHKY7,S'd:<Go%"+jCo>8fciUl7m.oQo>C:c]9Ö3/H%<)=Q='!JgbFV$L\h+XÅ ^5N87#_J%6
E4  U)E"K=Rco?O_\T2 6o1K,IC47k.fC $Ö6?Å73VÖ!`),jZ!5;^f!Ö-8:_mÅ%\(>,Z(#]%M@M@R/$BTSÄXCKkCÖ.,\9hÖn0jZ)Jhlnb*OK0]N+&ad<.1;)=e
W4  U)E"K=Rco?O_\T2 6o1KY^05)Vg4CZ?8&;nK?19Mf7a`+S-+O=C^Ö'J6;H5'+*$:=8:=e_U,l5CÅHOlÖd'kSC-#; 1[fbU*0e:@+KCg%g<TFneSL@I#YhTJ
E5  U)E"K=Rco?O_\T2 6o1Km]XI6j-ZAÄ"3m^Y9UTÅÖZ'2/@$n&Z0"jNLJLeHAQ oO;+e!J[5Q+_5DA*7;_)>OÅ^FeH7L,dC+/_Df0<O'ÅR-+6)c,U_U
````

## Limits

Exact replay establishes that the selected tuple implements a legal mechanical encoding of the Eye bodies. The scores come from two normalized Kalevala training halves, and the sealed gate calibration used held-out windows from the same editions. The meanings of the frame and other possible charts, reset schedules and selectors remain outside this run.

## Next

The one authorized selection, full reading, independent re-encryption and saved-control checks are complete. Further Eye fitting or a different selector would require its own work item and authorization. The item ended before the hour because the remaining result-changing tests would exceed the frozen scope. The four compact receipts total 12,175 bytes. The final audit verified the original test declaration hash, bulk pins and verbatim text transcription.

WORK_SUMMARY id=W111 verdict=NOTHING readable=no gate=passed eye_data=yes minutes=8

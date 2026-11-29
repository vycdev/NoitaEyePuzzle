# Growing the replay horizon for deck descent · Step 2069

**Growing the replay horizon did not bring uniform random decks within reach of br2061-v1.** All eight handoffs had 77–81 wrong cards, versus the pilot requirement of 32 or fewer on at least four starts or an exact read. Both arms recovered 0/8 nine-body reads. The median paired change in final wrong cards was zero. [Sealed pilot grade](../results/horizondescent_2069_20261129/PILOT.json)

| Date | Step | Solver and family version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2069 | hd2069-v1 and br2061-v1 K on the Separator16 family, with the space move and site supplied in the pilot | 0 | Pilot failed. P13 and its controls did not run. | Two single-threaded workers. 600 CPU s per pilot arm and start, 9,600.060 CPU s total. The step started at 05:07:15 UTC with a 12,600-awake-second cap. |

## Score and pilot

The 2046 scorer and br2061-v1 matched their recorded build hashes. Full-horizon scores matched on 570 archived decks. Truncated scores agreed with physical replay on 24 toys and four development sheets, including all integer clocks on those sheets. Planted decks scored zero at every horizon. A 3,403-swap sweep took 1.02–1.77 CPU ms at 16 clocks, 2.62–2.67 ms at 24, 3.00–3.04 ms at 48 and 3.97–4.07 ms at 136. The closest ledger entries used whole-message scoring or supplied space decisions. [Correctness](../results/horizondescent_2069_20261129/STAGE0.json)

The pilot grew the horizon through 16, 24, 36, 48, 72 and 108 clocks. At each horizon the solver moved on after score zero or after at least 96 full swap sweeps without a lower retained score. Prefix scoring and conflict votes used the same truncated bodies. The unmodified br2061-v1 K took over for the full 136 clocks. The prefix stage had up to a third of the CPU allowance and used 8.35–15.31 CPU s per run. The baseline used the same starting decks, seeds and total allowance. [Preregistration](../results/horizondescent_2069_20261129/PILOT_PLAN.json) · [Output seal](../results/horizondescent_2069_20261129/PILOT_SEAL.json)

| Practice start | Start wrong | 16 | 24 | 36 | 48 | 72 | 108 / handoff | Curriculum final | Baseline final |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English 1a | 82 | 82 | 80 | 79 | 79 | 80 | 78 | 78 | 78 |
| English 1b | 79 | 80 | 79 | 80 | 79 | 77 | 77 | 78 | 78 |
| English 2a | 82 | 80 | 79 | 80 | 80 | 80 | 79 | 80 | 81 |
| English 2b | 82 | 81 | 80 | 81 | 81 | 80 | 81 | 81 | 80 |
| Finnish 1a | 83 | 83 | 82 | 79 | 80 | 80 | 79 | 81 | 78 |
| Finnish 1b | 81 | 82 | 81 | 81 | 81 | 81 | 81 | 79 | 79 |
| Finnish 2a | 82 | 81 | 81 | 79 | 79 | 79 | 79 | 79 | 76 |
| Finnish 2b | 82 | 82 | 82 | 81 | 81 | 81 | 80 | 80 | 83 |

The median wrong-card count stalled at 80 from 36 through 72 clocks. The best prefix median was 79 at the last raise, 108 clocks, and full descent ended at 79.5 (baseline 78.5). The curriculum ended at a lower score in six matched pairs and with fewer wrong cards in two.

At 24 clocks five decks reached zero. They had 3/61, 3/61, 2/60, 2/59 and 0/59 correct touched reset positions. These counts include one replacement card whose glyph occupied the same physical read site at every observed occurrence. Both the planted and candidate touched sets gave the same counts. No deck reached zero at 48 clocks. The advance count was 0/8, so P13 drew no sheets and ran no fresh baseline, W4, glyph-shuffle or random-key controls. [Gate checkpoint](../results/horizondescent_2069_20261129/STAGE2.json)

## Withheld-site check

Frozen br2061-v1 K started from a 24-card scramble on each of two fresh practice sheets. Each legal site had up to 10.7 CPU s. The English sheet's site 68 was ruled out by the supplied move because it would return the just-emitted space card to the separator on the next clock.

| Sheet | Sites tried | Planted and sole zero-score site | Best alternative score | Wrong cards left | Characters correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| English, 12-card move | 82 | 7 | 352 | 0 | 1,027 / 1,027 |
| Finnish, 14-card move | 83 | 45 | 362 | 0 | 1,027 / 1,027 |

Both named keys re-encrypted every body. All readable text came from these synthetic sheets. The all-site check used 1,756.189 CPU s, for 11,356.249 solver CPU s across the run. The research checkpoint was 7,988.494 measured awake seconds after start. The ignored task directory retains the verified builds, pilot plan and decks, two fresh site sheets, final decks and exact replay certificates. Retained files total 7.03 MB. [Site results](../results/horizondescent_2069_20261129/STAGE3.json) · [Retention](../results/horizondescent_2069_20261129/RETAINED.json)

NEXT: On fresh synthetic sheets with the move and space site supplied, use exact prefix constraints to count which reset positions are forced at clocks 24 and 48.

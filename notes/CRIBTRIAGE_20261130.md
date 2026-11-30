# Checked triage for 30-cell Separator openings

The ladder fell short on both fresh-run bars. It refuted 20 of 32 wrong openings, with a 75% median across sheets against an 80% bar. All four true openings survived and three of four shuffles were refuted.

| Sheet | Break | Merge | Split | Recolour | Two edits | Bank | Near-miss survivors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EN3 | 1/3 | 2/3 | 3/3 | 2/3 | 2/3 | 0/2 | 10 |
| FI1 | 2/3 | 1/3 | 3/3 | 3/3 | 2/3 | 0/2 | 11 |
| EN-A | 2/3 | 2/3 | 3/3 | 3/3 | 2/3 | 0/2 | 12 |
| EN-B | 2/3 | 2/3 | 3/3 | 2/3 | 1/3 | 0/2 | 10 |
| FI-A | 0/4 | 2/4 | 3/4 | 3/4 | 0/4 | 0/2 | 8 |
| FI-B | 2/3 | 2/3 | 3/3 | 3/3 | 1/3 | 0/2 | 11 |

Cells show range survivors / calls. Each sheet generated 22/22/22/28/54/2 candidates in column order. I kept the first nine near-miss calls and then balanced the remaining sample by edit type. Of 95 tested near misses, 62 capped at 30 CPU seconds. All six true openings stayed open and all 12 bank cribs were refuted. The four fresh sheets used the published forks and had zero adjacent repeats. [Stage 1](../results/cribtriage_2127_20261130/STAGE1.json), [Gutenberg 74103](https://www.gutenberg.org/ebooks/74103), [Gutenberg 71615](https://www.gutenberg.org/ebooks/71615), [Gutenberg 77285](https://www.gutenberg.org/ebooks/77285), [Gutenberg 76237](https://www.gutenberg.org/ebooks/76237).

At 08:48:01 UTC the checkout had 81.3 GiB free. The cs2122-v1 and range worker hashes matched. The watchdog used 125/3 nanoseconds per Mach tick. A fresh Separator16 sheet re-encrypted all 1,027 glyphs with zero doubles. Random and first-occurrence labels gave identical canonical inputs to the archived proofs, covering 18 size outcomes across EN3 and FI1. All six live range calls stayed open, and the released keys re-encrypted under each naming. Twelve brute-force toys agreed in 144 comparisons, including four late-suffix exclusions. [Stage 0](../results/cribtriage_2127_20261130/STAGE0.json), [toy checks](../results/cribtriage_2127_20261130/TOYS.json).

The pilot refuted 14/20 wrongs (70%), EN3 8/10 and FI1 6/10. Its two true sizes survived. Fresh refutations by sheet were EN-A 7/8, EN-B 6/8, FI-A 6/8 and FI-B 1/8. Mean wrong-case cost was 125.7 CPU seconds in each panel. Medians were 107.4 and 82.5 seconds. All cases, including truths, used a 300 CPU-second ceiling. The FI-B shuffle stayed open at sizes 10–16 after 272.7 CPU seconds. No wrong opening produced a whole-sheet key. No new readable text appeared. [Pilot](../results/cribtriage_2127_20261130/PILOT.json), [fresh run](../results/cribtriage_2127_20261130/MAIN.json), [preregistration](../results/cribtriage_2127_20261130/PREREG.json).

| Main horizon | Cumulative wrongs refuted | New sizes refuted | Caps | CPU seconds across wrongs |
| --- | ---: | ---: | ---: | ---: |
| 42 per body, all sizes | 12 | 108 | 20 | 458.1 |
| 68 per body, all sizes | 15 | 27 | 17 | 704.4 |
| Full bodies, all sizes | 20 | 45 | 12 | 1260.3 |
| Full bodies, fixed sizes | 20 | 18 | 90 | 1599.1 |

Every elimination required an independent LRAT check. Fixed-size caps at sizes 8 through 16 were 4/6/9/11/12/12/12/12/12. Of the 139 caps, 127 occurred in search, 11 in formula construction and one in checking. Seven of the 12 unresolved wrong openings were class splits.

At the main mean, two fully occupied workers would need 17.5 hours for 1,000 candidates and 174.6 hours (7.3 days) for 10,000. A 48-hour run covers about 2,749. At the full cap, 10,000 would take 416.7 hours. [Pricing](../results/cribtriage_2127_20261130/PRICING.json).

The run used 1 hour 53 minutes of measured awake time. The tracked files keep sheets, pools, protocols and proof receipts. The pinned build, books and checker logs stay in ignored storage. The verified panel CNFs and LRAT traces totalled 5.19 GiB across the run and were removed after recording receipts. Initial discovery listed sibling result filenames broadly. Later reads used named inputs and source-use metadata. No Eye glyphs were loaded. [Replay](../results/cribtriage_2127_20261130/REPRODUCE.md).

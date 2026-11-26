# Local move menus · Step 1863

**R5 alone passed practice power, and the Eyes rejected it in 50 of 884
windows.** W2 positions **21–23** contain the minimal forbidden pattern
`010`. This excludes every letter-consistent selection from R5 with a
27-site non-adjacent bank. R1–R4 and F1–F2 missed practice power.
No readable text appeared. [Power](../results/forbidmenu_1863_20261126/STAGE2.json) · [Eye check](../results/forbidmenu_1863_20261126/STAGE3.json)

## Exact check

Emit at the reader, advance the deck left by one, then apply a shape.
Read-relative offsets start at the emitted card's post-advance site.
Front offsets start at position 0. The census tracks unnamed cards from
an arbitrary window-start deck and chooses a reader and shape at each
position. Every non-adjacent set of at most 27 reader sites extends to
27 on the 83-cycle. A maximal set covers the cycle with neighborhoods
of at most three sites. Each window is tested independently, so failure
rules out a shared bank and letter-consistent shapes as well.
[Pins and ledger](../results/forbidmenu_1863_20261126/STAGE0.json) · [Freeze](../results/forbidmenu_1863_20261126/FREEZE.json)

All **4,014** toy decisions matched the full-deck brute oracle on
7–13 cards, covering **3,340,989,048** schedules including equivalent
final moves. An oracle array bound and an interior-pattern relabeling
check were fixed before the successful rerun and freeze. The first front
timing pilot reached length six. Projecting onto cards with adjacent
repeats extended F1 to length 12 and F2 to length 11. F2 length 12
hit the 180-second cap. The freeze was pushed before full-size draws.
All **70** supplied-key decks passed all **65,050** raw windows.
[Toy oracle](../results/forbidmenu_1863_20261126/TINY.json) · [Timing](../results/forbidmenu_1863_20261126/FRONT.json) · [Soundness](../results/forbidmenu_1863_20261126/SOUND.json)

## Power and Eye result

Each control column gives English and Finnish rejections out of ten
each. Power required eight per cell and acceptance of all 20 true-menu
plants. Controls used the first naturally zero-double key for each law.
Text, reset and bank were matched across both laws and the true plants.
True plants assigned one shape per letter without double conditioning.
All 180 selected decks and 249 other control draws round-tripped.
[Sources](../results/forbidmenu_1863_20261126/SOURCES.json) · [Power](../results/forbidmenu_1863_20261126/STAGE2.json)

| Menu | Shapes after advance | Length | W4 EN/FI | Free EN/FI | True accepted |
| --- | --- | ---: | ---: | ---: | ---: |
| R1 | Identity or swap (0,1) | 12 | 0/0 | 0/0 | 20/20 |
| R2 | Identity or one swap within offsets −2 through +2 | 12 | 0/0 | 0/0 | 20/20 |
| R3 | Any permutation of offsets 0,1,2 | 12 | 0/0 | 0/0 | 20/20 |
| R4 | Identity or move the emitted card forward 1–4 places | 12 | 0/0 | 0/0 | 20/20 |
| **R5** | Swap (0,1), optionally also (2,4) or (−3,−1) | 12 | **10/10** | **10/10** | **20/20** |
| F1 | R1 shapes at the front | 12 | 0/0 | 0/0 | 20/20 |
| F2 | R2 shapes at the front | 11 | 0/0 | 0/0 | 20/20 |

R1–R4 admitted every equality pattern through length 12. F2 did so
through length 11. F1 forbade 156,224 length-12 patterns, all containing
doubles. Pure advance witnesses every double-free pattern through length
12. Translate each label's one-step-per-clock track, most frequent first.
For a new label with (f) reads and (m) earlier reads, distinctness and
spacing forbid at most (2fm) offsets plus one per earlier label. The
bound is at most 77 here. Within each label, reads are separated by at
least two clocks.

R5 has one minimal forbidden pattern through length 12. Its first card
stays at reader (r) after the mandatory swap. The next distinct card
uses a reader (u) non-adjacent to (r). After that update, the first
card could only return at a site adjacent to (r) or (u). A separate
physical check exhausted all **720** eligible two-update branches.
Step 1804 reported the motif. This step extends the exclusion to R5.

The single Eye check found **50/928** raw violations and **50/884**
after counting shared opening windows once. The first full window was
**W2 12–23**, with core `010` at **21–23** after stripping the frame.
No powered menu was admitted, so the holdout and solver handoff stages
stayed closed. [Single Eye check](../results/forbidmenu_1863_20261126/STAGE3.json)

Start **17:54:08 UTC**, Eye check finished **18:11:23 UTC**.
Recorded compute **815.6 CPU seconds**. All owned ignored scratch was
removed after recording the receipts.
[Closeout](../results/forbidmenu_1863_20261126/CLOSE.json) · [Reproduction](../results/forbidmenu_1863_20261126/REPRODUCE.md)

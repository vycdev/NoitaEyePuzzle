# Step 1704 · COREHIT57

Contradictions guided the solver to an exact replay of the earlier 43-card English practice puzzle. The fresh 57-card Finnish pilot stopped at zero certificates after producing 51 contradictions, so the main Finnish case, English case and matched shuffle stayed gated off.

| Idea | Test | Result |
| --- | --- | --- |
| 1704-COREHIT57-CHECK | Compare the diagnosis loop with literal enumeration and rerun a two-row 43-card pilot. | PASS. All 16 subsets across three tiny decks agreed, with 2,253,959 literal move tuples evaluated. The 43-card certificate took 9.35 worker seconds and matched every reset name and move row. |
| 1704-COREHIT57-PILOT | Use contradiction cores to choose up to six freed rows on four fresh Finnish starts drawn from rank-three-or-later smoother alternatives. | UNCLEAR. 0/4 certificates. The three launched starts had 16, 21 and 14 cores and independently verified bounds of three rows each. The weighted selector stalled, and the true error sets stayed beyond the sizes tried. The real first choice replayed 487/1,027. |
| 1704-COREHIT57-MAIN | Run the two main plants and the matched Finnish suffix shuffle when the pilot reaches three certificates. | GATED OFF. The pilot failed and the 83-card follow-up also stayed gated. |

[Report](../COREHIT57_20261123.md)

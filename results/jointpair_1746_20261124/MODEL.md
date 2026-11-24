# JOINTPAIR1746 model and reproduction

The input is nine synthetic messages under the 57-card L1249 floor layout. A letter reads `floor(57*x/27)` before rotating one site and applying its own legal identity, three-cycle or two disjoint swaps. Row zero is identity, and each applied move ejects its just-read card from the reader bank. All messages use one reset naming. The original prefix-root masks are the existing necessary bounds for the 800 supplied letters.

For a message prefix, let `P` send a reset slot to its current slot and `Q` send a reset slot to its glyph. The glyph on the left goes to the glyph on the right under `Q P_right^-1 P_left Q^-1`. Common subsequent letters post-compose both prefixes with the same slot action, so the middle action cancels in this expression. An observed pair `g → h` requires the same current slot for `g` on the left and `h` on the right at every common-prefix offset. Injectivity in each direction is a necessary test on the public practice packet.

The archived 1738 generator projected the 18 S3 windows together and changed two cells. Each allowed edit pair splits affected copy runs at its holes. A solver-side scan considers all 940 published edit pairs and rejects only partial-bijection violations and supplied-letter equality contradictions. Every surviving pair remains available in the global formula. Within each pair, the formula posts all clean-run letter equalities and observed glyph relabellings at the start, at the supplied/hidden boundaries inside the run, and at the last position of runs at least ten cells long. The additional links are implied by exact transport and equality and can propagate information across distant prefixes early. Unobserved map entries are already fixed by the shared reset and the two prefix permutations.

The eager E+P bit-deck encoder supplies the legal row, reset, transport and letter variables. It materializes the complete physical read constraints and prefix card paths before search. The archived proposal supplies preferred truth values and binary equality tests for each preferred component. Every such test has a complementary branch containing all alternatives, including rows that never entered the v6 list. When a set of preferred component equalities is impossible, the failed-assumption core partitions the active case by its first false component and proves the all-true part empty. Each case stores the open partition and its certified closed Boolean volume. That volume counts assignments to equality flags, each of which can stand for vastly different numbers of physical keys.

The solver saves each completed partition query and every witnessed key. It also samples unresolved search at 30 awake seconds. The native search library does not serialize its internal learned clauses. A restart rebuilds the formula, restores witness exclusions and continues the unresolved partition. The partition checkpoint pins the source and solver. One worker is used in this pilot. With `LONGJOB_WORKERS=2`, the runner can work on two independent cases concurrently.

From the repository root, use the lane's Python 3.12 and PySAT CaDiCaL 3.0.0 build.

```sh
mkdir -p generated/jointpair_1746 results/jointpair_1746/generated
clang++ -std=c++17 -O2 -shared -fPIC scripts/jp1746_deadline.cpp \
  -o generated/jointpair_1746/jp1746_deadline.dylib
python -B scripts/jp1746_checks.py 0
python -B scripts/jp1746_checks.py exact
LONGJOB_WORKERS=1 python -B scripts/jp1746_solver.py --pilot --root-control --cpu-seconds 1760
```

Pass the recorded stage deadline with `--deadline` to reproduce the awake bound. The final 40 CPU seconds per case are reserved for the separate untied root comparison. The original 1738 packets, roots and proposed keys must be present at their recorded lane-local paths. The solver consumes the coordinate geometry, the repair coordinate list, and only those synthetic packets, roots and proposed keys. The public prose for independent grading is read separately after solver outcomes are saved.

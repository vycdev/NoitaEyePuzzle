# Panel A replay certificate

The intake witness and the three other archived 30-cell witnesses replay all
nine bodies under the frozen js2005 geometry. Their raw keys assign arbitrary
sites to unused readers, and all four fail the global bank condition in the
co2012 replay helper. The four archived keys each admit a replacement bank
that passes the global condition and reproduces all nine bodies and all 1,027
text cells. [Archive check](A_GRADER_ARCHIVE.json)

The original controller called the co2012 replay helper on raw js2005 keys.
The supplemental evaluator checks js2005's frozen replay constraints first,
then independently applies physical replay. It also attempts to complete the
unused reader sites under co2012's global zero-double condition. This
certificate keeps the space site, every used reader site, the deck, the move,
and every emitted glyph and plaintext cell. Space sits at zero, so eligible
unused sites form paths. Taking the earliest eligible site on each path and
skipping its neighbor yields a maximum nonadjacent set.

This implementation repair was recorded while Panel B was running, before the
Panel A draw. It grades the original sealed output according to the already
declared rules. The independent completion happens after output selection.
The initial grade is retained alongside the verified grade.

```sh
~/eyeloop/venv/bin/python -B scripts/pn2020_grade_a.py archive-check
~/eyeloop/venv/bin/python -B scripts/pn2020_grade_a.py finish
```

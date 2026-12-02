# Session-3 greps (all literal unless marked), run 2026-12-02 04:43-05:00Z
grep -c "EYE_EMPTY" notes/IDEAS.md                      -> 362
grep -c "two-window" notes/IDEAS.md                     -> 0     (the branch was run at 1481 under other words: "one injective reset")
grep -n "TIEDCRIB" notes/IDEAS.md                       -> 4 hits, rows at 41030, 41036-41038
grep -c "NAMING_NONAFFINE" notes/IDEAS.md               -> 0     (step 951 is held as "new1286/NF/*", 34189+)
grep -n "951" notes/IDEAS.md                            -> 8 hits, none a step-951 heading
grep -c "arbitrary naming" notes/IDEAS.md               -> 5     (the operative row is 36332, step 1130)
grep -c "dead famil" notes/IDEAS.md                     -> 0
grep -c "131 surviving" notes/IDEAS.md                  -> 0     (notes: M1GATE:84, MARATHON104:30 - it was run)
grep -c "seeded frontier" notes/*.md (excluding ADJACENT_SEEDED_FRONTIER) -> 1 (INVESTIGATION_LOG:1136)
grep -n "8,240" notes/IDEAS.md                          -> 43259, 43263, 43289, 43293, 43294 (held)
grep -n "2113\b" notes/IDEAS.md                         -> rows 43106-43116 (the P37 gate)
grep -n "reading order" notes/IDEAS.md | tail           -> 43123, 43127, 43135, 43139, 43146, 43150
grep -l "P37" ~/eyeloop/RESEARCH_STATE.md               -> 0 hits (the parked state does not name the current gate)

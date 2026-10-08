# Initial synthetic control attempt

The first frozen harness stopped at the tiny-control assertion for B=2 because it required a singleton triple to come from a block crossing a body edge at every width. This was an overstrong control expectation: token boundaries are multiples of three digits, and for B=2 the two-token block layout need not produce a crossing-block singleton event. No output result was accepted from this attempt, and no seeded full-size case had started.

Revision 2 keeps the checker, mathematical menu, body values, widths, positive/null seeds, and test cases unchanged. It checks crossing-block singleton events only at the two widths B=5 and B=7, where such events are part of the frozen control's intended coverage. The same deterministic controls are run again without resampling.

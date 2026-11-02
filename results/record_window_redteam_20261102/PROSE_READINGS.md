# Step 899: readings fixed before legacy-code or packet access

Start: 2026-11-02T11:43:00Z (conservative; all elapsed wall time charged awake).
Read restriction: before REBUILD_FROZEN.json, only step 894's note, LAWS.md,
PROTOCOL.md, BUDGET.md and INPUTS.json, step 891's note, owner instructions,
and the explicitly permitted committed encoder/key modules. No step 894/891
law, source, observer, counter or census implementation has been opened.

## Chosen readings supported by prose

1. Indices are zero based. The hard header includes OPEN+1 through OPEN+H,
   exactly H positions. It excludes OPEN itself. A free position outside this
   interval uses the already drawn private continuation, even if it happens to
   equal a common character. Appendix, opening and object positions are not free.
2. Absolute record starts are multiples of W, with their last position private
   (T1: eight common plus one status; T7: eleven common plus one status). This
   is a declared reading of the absolute-grid wording, not a recovered rule.
3. Drift draws one Bernoulli per (frontier group, absolute record start), shared
   by all bodies in that group. Probability is q**max(0,
   floor((record_start-min(OPEN[group])-1)/W)). No per-character redraw.
4. A null protects each complete maximal shifted literal window, both bordering
   source characters where present, openings, appendix and body lengths. It
   redraws only remaining common free positions independently per body, from the
   same public book. It must change at least one such character. Provenance,
   rather than accidental letter equality, defines prohibited retained sharing.
5. Lag bins are inclusive 1..4, 5..8, 9..16, 17..32, 33..64. The depth at a
   position is the consecutive backward aligned plaintext equality length ending
   at that position. Deep4+ means depth >=4, not strictly greater than4.
6. Joint means MAPW AND LATE5 on the same packet. Floor is max(.02,
   .5*(own MAPW/n)*(168/512 for I_ARC or 135/512 for K_N1)). Paired p is the
   exact one-sided binomial tail over discordant parent/null joint flags.
7. Final label precedence, cell sizes, seeds beginning 899|, fault types and
   conditional sample cuts are exactly the task prompt; no source/card tuning.
8. A missing card definition is unknown, never false, true, copied from a saved
   flag, or inferred by fitting comparison counts. Unknown integrity must prevent
   a graded final label. No statistical null result is assigned to a missing run.

## Essential contract absent from the permitted prose

These are specification gaps, not discretionary choices. None of the permitted
six source documents contains a complete definition of the following:

- C1_2_5_0: number, distribution, lengths, contents and placement of original
  phrase objects; which bodies share each object; the source rejection grammar;
  public-book normalization and window sampling; private-status selection.
- The nine body lengths and literal opening tree/OPEN array. The frontier groups
  alone do not determine either. The read restriction forbids fetching the old
  source implementation to fill them before this freeze.
- MAPW: maximal-window minimum length, which pairs/shifts are included, all
  geometry/card inequalities and named exceptions. The statement that a null
  preserves the map does not define the MAPW acceptance predicate.
- S2: the precise counted equality events, body-pair set, fork convention and
  opening exclusion. An observed target66 is not an algorithm.
- LATE5: its five inequalities can be read from the first-failure tables
  (S2 in45..95, bin0<=6, bin1>=8, bin2<=24, bin3>=28, bin4<=24), but the event
  definitions used to obtain S2 and the raw bin counts are not supplied.
- CMm5 and JOINT51: no complete acceptance predicates, closure rules, oriented
  cycle requirements or the referenced historical named-chart exceptions appear.
- REAL finalization: the saved plan encoding and historical759 null construction
  are not defined. Reference rates alone cannot generate a REAL control.

The implementation therefore exposes structural/card inputs as mandatory
contracts and fails closed when absent. Filling them from legacy code, saved
boolean flags, comparison outcomes or guessed probabilities would defeat the
requested prose-only independence. A new authoritative prose contract is needed
for an evaluable independent rebuild. This is not evidence that 894 is wrong.

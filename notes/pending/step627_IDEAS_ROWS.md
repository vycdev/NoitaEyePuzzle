# Step 627 handoff

| Tier | Idea | Result | Evidence |
|---|---|---|---|
| 1 | Remove only LF4_TC6's transient guard on fresh paired public-book sources and keys | GUARD_EFFECT_UNRESOLVED: triangle 25/128 in each arm, 4 discordances each way, exact p=1.0; NG 3,153 adjacent doubles versus 0 guarded. Structural joints 24/128 in both arms, legal joints 0/128 NG versus 24/128 guarded. | [Report](../LF4_GUARD_REMOVAL_FORWARD_20261030.md) |

The guard intervention did not resolve a change in triangle support in this synthetic study, though removing it produced adjacent doubles in every NG packet. All 256 original packets passed independent physical replay and eight balanced blocks passed regeneration and independent recount; bootstrap grouping was corrected after the main run, and individual rejected key proposals are not archived by the shared factory.

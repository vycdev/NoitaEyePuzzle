# Step905 frozen matched null

N=83 labels; nine body lengths98,102,117,101,136,123,118,119,113.
At each clock, merge bodies whose supplied opening has not yet forked, draw
one label per merged group, exclude its previous label, and draw sibling fork
groups without replacement. Other groups draw independently. This is the
uniform proper coloring of the fixed opening-tree forest with unequal fork
children; there is no frequency matching, language, planted key or text score.
FREE uses independent bodies with only adjacent-label exclusion. EYE uses the
fixed2/5/9/20/24 opening tree in counter905.TREE. Seeds and the literal sampler
are in run905.matched_null. The identical saved packet is counted for both
alphabets and all machines; this pairing is disclosed, not independent samples.

Pilot:64 nulls per framing; main:256 Eye-framed nulls. Exclusion is reachable
separately per machine/alphabet only if at least5% of its64 Eye pilot nulls
have an exact zero. Otherwise the one actual-input result is report-only,
even if zero. No threshold, null sample or framing is changed after pilot.

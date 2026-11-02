# Frozen genealogy laws, step 893

Written before the tree census. Inputs are the nine supplied body lengths,
public phrase providers, and a seed. No observed opening depth, group size or
body identity is used by a generated law. Body labels are exchangeable until
their supplied lengths impose caps. Each text proposal keeps its initially
drawn tree; rejection of aligned 24-character suffix runs redraws suffixes only.
There is no tree acceptance filter.

GL_COPY has one parameter, mu in {6,12,24}. Shuffle the nine body labels. A
new body chooses an earlier body uniformly and copies a geometric number of
opening characters (support 0,1,..., mean mu), capped at min(two lengths)-2.
Its LCP with any other earlier body is the minimum of this copy length and
that body's LCP with the selected parent. Equal-depth branchings become
polytomies. Later phrase rendering assigns distinct next characters to every
child of a fork. This is a copy/diverge genealogy, not independent prose whose
accidental LCPs are subsequently measured.

GL_SPLIT has one parameter, mu in {4,8,16}. Start with a single leaf; choose
a current leaf uniformly to split into two until there are nine leaves, then
randomly assign body labels. Root shared length is geometric on 0,... with
mean mu. Each internal child adds an independent geometric increment on
1,... with mean mu. Cap depths at the shortest descendant length minus two
minus the remaining internal height, ensuring strictly increasing internal
depths and a nonempty leaf suffix. This is a binary Yule topology; consequently
it cannot produce the exact polytomies on TREE_CARD.

Spare GL_HEADER has two parameters: K in {3,4,5} and mu in {6,12}, six settings.
Draw an independent uniform header-template tag 0,...,K-1 for each body.
All bodies share a root of geometric length (support zero, mean mu); each tag
with multiple bodies adds a positive geometric shared increment (mean mu),
capped at shortest length minus two. Singleton tags remain root children.
Only used, with its entire declared grid, if an original law's best certified
tree-only reachability is below 10%; replacement occurs before any text.

Generic frontier: recursively split every node with more than four leaves;
retain the others, including singletons. Pools are created only for frontier
nodes with at least two leaves, exactly as in 892. This threshold was chosen
with the Eyes exposed. The nine lengths and all MAPW clauses are also exposed.

For each setting: 4096 unconditional trees, then 256 pilot and 1024 selection
blocks per suffix source, and 2048 confirmation blocks for the selected
setting per source. Source factories, exact fork retries, no-aligned-run24
conditioning and structural null packing are copied from 892. Only tree and
frontier origin, plus root opening length, change. All seeds begin 893.

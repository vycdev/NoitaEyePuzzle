# Report-only supplied tree card

Committed facts in 871 common871.py and PROTOCOL.json: all nine share 2;
bodies 3,4,5,6,7,8 share 5; bodies 4,6,7,8 share 9;
E4/W4/E5 (indices 6,7,8) share 20; E1/W1/E2 (0,1,2) share 24.
These are exact fork depths: root children have sizes 3 and 6; the six-node
has children of sizes 1,1,4; the four-node has children of sizes 1 and 3;
both three-nodes split into singletons. Frontier sizes are 1,1,3,4.

Report both labelled exact pairwise LCP matrix equality and the same depth/
topology card up to any permutation of leaf labels. Neither affects selection
or rejection. Price is -log2(observed share); when zero, report the count and
the 95% one-sided binomial upper bound on probability, hence a lower bound
on price. A topology outside a law's support has infinite model price,
distinguished from a finite-sample zero. Confirmation card-conditioned MAPW
has denominator the number of trees passing the unlabelled card.

"""COUNTGATE1141 exact paid/all-text counts and fair conditioning bounds."""
from cm1164_z83 import *
def summary():
    opts=[len(shift_options(a)) for a in range(27)];assert set(opts)=={56}
    mech=56**27;names=math.factorial(83);N=mech*names
    q=math.log10(27/83)
    iid={str(k):dict(log10_expected=math.log10(N)+k*q,expression=f'(56^27*83!)*(27/83)^{k}') for k in (49,1027)}
    # Same opening-only trie; no fitted copies or literal numeric glyph values.
    ns=dict(globals());defs(ROOT/'scripts/rt1065_controls.py',{'opening'},ns);opening=ns['opening']
    tree=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)]
    mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    ns=dict(globals(),TREE=tree,COPIES=[],MASK=mask)
    defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},ns)
    cc,neq=ns['union_geometry'](copies=[],mask=mask);nb=collections.defaultdict(set)
    for a,b in neq:nb[a].add(b);nb[b].add(a)
    for row in cc:
        for a,b in zip(row,row[1:]):nb[a].add(b);nb[b].add(a)
    seen=set();lg=math.log10(N);counts=collections.Counter()
    for row in cc:
        for root in row:
            if root in seen:continue
            d=len(nb[root]&seen);seen.add(root);counts[d]+=1;lg+=math.log10(27/(83-d))
    cond49lo=math.log10(N)+math.log10(27/83)+48*math.log10(27/82)
    return dict(id='ADDITIVE_Z83',status='ADMIT',mechanical_count=str(mech),naming_count=str(names),N=str(N),mechanical_bits=math.log2(mech),naming_bits=math.log2(names),all_text_alias_classes=str(N),iid=iid,opening_conditioned=dict(log10_E49=cond49lo,log10_E1027_upper=lg,distinct_tree_cells=len(seen),previous_neighbour_counts=dict(counts),law='1151 sequential uniform allowed-colour opening trie,49-cell equalitymask,fork and adjacency inequalities; no copies. Not a uniform conditional-string law.'),passes=iid['49']['log10_expected']>=0 and iid['1027']['log10_expected']<=-6 and cond49lo>=0 and lg<=-6,proof=dict(paid='Each of27named actions has exactly56legal translations; common83!reset names; initialstate0fixed. No PRNG entropy or free coordinate gauge.',aliases='All legal shifts are nonzero. If two keys agree on every source, repeat any one letterj for r=0..82 then emit each lettera. The conjugacy of the two reset namings maps B[a]+r*d[j] to B[a]+r*e[j]. Since83is prime and d[j]!=0, a=0 makes this conjugacy a scalar. It fixes B[1]=3, forcing scalar1. Every naming and then every shift agrees. Thus all-text classes are singleton.',reach='Every fixed legal prefix gives exactly27distinct next glyphs and excludes the previous glyph. Iid expectation uses27/83bylinearity over keys, with no independent-key assumption.',conditioning='On a fresh trie node at most27accepted glyphs among at least83-davailable colours. Reused source prefixes add no factor; reused mask nodes may impose extra constraints which are dropped for an upper bound.49on first body has one83-choice and48steps with82choices; universal no-double gives exactly27accepted each.'),ranking='One selected commuting family: linear modular exact decoder. Affine/projective relabelling lifts require nonlinear state products; intransitive RAILRING fixes a reader glyph and adds a separate source-frequency mismatch. At most2allows1; all remaining budget serves this decoder.',owner_gate_credit=False)
if __name__=='__main__':write(R/'COUNTGATE1164.json',dict(rows=[summary()],unchanged_rule='E49paid>=1 AND Eclasses1027<=1e-6',empirical_horizons='Measured independently on the frozen8iid+8openingcomparisonpackets in Stage3; no empirical result is substituted for exact counts.'))

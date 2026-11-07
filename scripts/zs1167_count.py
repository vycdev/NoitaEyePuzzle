"""Exact paid-key count and all-text affine coordinate equivalence."""
from zs1167_common import *
def summary(model):
 mech=56**27
 if model=='M2':mech*=math.factorial(83)//math.factorial(56)
 names=math.factorial(83);N=mech*names;gauge=83*82 if model=='M2' else 1;classes=N//gauge
 q=math.log10(27/83);iid={str(k):dict(log10_expected=math.log10(N if k==49 else classes)+k*q) for k in (49,1027)}
 ns=dict(globals());defs(ROOT/'scripts/rt1065_controls.py',{'opening'},ns);opening=ns['opening'];tree=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)];mask=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 ns.update(TREE=tree,MASK=mask,COPIES=[]);defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},ns);cc,neq=ns['union_geometry'](copies=[],mask=mask);nb=collections.defaultdict(set)
 for a,b in neq:nb[a].add(b);nb[b].add(a)
 for row in cc:
  for a,b in zip(row,row[1:]):nb[a].add(b);nb[b].add(a)
 seen=set();lg=math.log10(classes);counts=collections.Counter()
 for row in cc:
  for root in row:
   if root in seen:continue
   d=len(nb[root]&seen);seen.add(root);counts[d]+=1;lg+=math.log10(27/(83-d))
 c49=math.log10(N)+math.log10(27/83)+48*math.log10(27/82)
 return dict(model=model,id='ADDITIVE_Z83' if model=='M1' else 'CYC83_BANK',paid_count=str(N),mechanical_count=str(mech),naming_count=str(names),all_text_classes=str(classes),coordinate_gauge=gauge,mechanical_bits=math.log2(mech),naming_bits=math.log2(names),iid=iid,opening_conditioned=dict(log10_E49_paid=c49,log10_E1027_classes_upper=lg,nodes=len(seen),previous_neighbour_counts=dict(counts)),passes=iid['49']['log10_expected']>=0 and iid['1027']['log10_expected']<=-6 and c49>=0 and lg<=-6,proof=dict(count='27 named distinct readers; each e excludes exactly27negatedreader sites and hence has56choices. M2 pays ordered83P27bank choices; both pay83!glyphnames. No PRNG entropy proxy.',reach='For every fixed key, each legal prefix has exactly27distinct next glyphs and excludes the last glyph. Iid expectation follows by linearity; no independence between key events.',aliases='M1 singleton all-text functions as1164. For M2, Bprime=uB+v,dprime=u*d,sigmaprime[x]=sigma[(x-v)/u], u!=0 gives83*82all-text aliases. Conversely repeat one named letterj: every d[j]!=0 so its prime-ring orbit covers83sites; agreement for all named texts forces the naming conjugacy to be affine. With two distinct named readers the affine parameters are unique. Thus this is the entire all-text gauge, not a plaintext-renaming quotient.',conditioning='Same901node sequentialallowedcolour opening/mask/fork/no-double law as1164; each newly coloured node has at least83-dchoices and at most27accepted. Drop repeated-node constraints for conservativeupperbound.',source_naming='M2 also permits arbitrary letter renaming with a corresponding bank/action permutation. Those are different all-text functions and remain paid. First legal witness may be unreadable; recovery still requires the owner test.'),owner_gate_credit=False)
if __name__=='__main__':write(R/'COUNTGATE1167.json',dict(rule='Epaid49>=1 AND Eclasses1027<=1e-6, iid and separately opening-conditioned',rows=[summary(m) for m in ('M1','M2')],empirical_horizons='8iid+8openingconditioned and4parentnull per model/horizon in frozenEye stage; unfinished comparisons remainUNKNOWN.'))

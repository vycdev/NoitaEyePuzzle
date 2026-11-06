"""Independent reduced quotient witnesses and exact historical-overlap accounting."""
from m88_1098_models import *
from m88_1098_independent import physical

def main():
 clock('stage4_quotient_supplement_before');reduced=[]
 for name in read(R/'PROPOSALS1098.json')['kept']:
  words=[];models=[]
  for key in [0,1]:
   m=member(name,key,8,3)
   # The keyword-bank analogue must retain two different gap words on small n.
   # Original reduced REED catalogues collapsed to one bank; that alias was kept
   # in KEY_QUOTIENT1098, not falsely called a distinct small-key witness.
   if name=='REED16':m['bank']=[0,2,5] if key==0 else [0,3,5]
   models.append(m);table=physical(m,[[0]*18 for _ in range(3)]);words.append([x for body in table for row in body for x in row])
  counts=[];checks=0
  for i,w in enumerate(words):
   for j,z in enumerate(words):
    count=0
    for sig in itertools.permutations(range(8)):
     checks+=1
     if all(sig[x]==y for x,y in zip(w,z)):count+=1
    assert count==int(i==j),(name,i,j,count);counts.append(dict(i=i,j=j,namings=count))
  reduced.append(dict(family=name,n=8,A=3,models=models,all_namings_per_pair=40320,checks=checks,counts=counts,distinct_normalized_members=2))
 # Pre49overlap forces identical ordered banks between any new and1094rule.
 # Thus only an exact bank match can alias a1094geometry; then the glyph gauge
 # is identity and an independent scalar full output table settles equivalence.
 old=read(ROOT/'results/banksweep_1094_20261106/FAMILY_DEFINITION1094.json')['members'];oldbybank={tuple(m['bank']):m for m in old};overlap=[];reviewed=0;gatedsig=[]
 def oldword(bank):
  word=[]
  for b in range(9):
   fixed={(x+49)%83 for x in bank};route=sorted(set(range(83))-fixed,key=lambda x:((x*x+(b+1)*x)%83,x));p=list(range(83))
   if b:
    for j,x in enumerate(route):p[x]=route[(j+7*b+1)%len(route)]
   for t in range(136):
    for a in bank:
     x=(a+t)%83;word.append(x if t<49 else p[x])
  return word
 oldcache={}
 for name in NAMES:
  size=SIZES[NAMES.index(name)]
  if size>1024:
   assert tuple(member(name,0)['bank']) not in oldbybank;continue
  for key in range(size):
   m=member(name,key);bank=tuple(m['bank']);reviewed+=1
   if bank in oldbybank or name in read(R/'GATES1098.json')['gated']:
    table=physical(m,[[0]*136 for _ in range(9)]);word=[x for body in table for row in body for x in row]
    if name in read(R/'GATES1098.json')['gated']:gatedsig.append(hashlib.sha256(bytes(pattern(word))).hexdigest())
    if bank in oldbybank:
     if bank not in oldcache:oldcache[bank]=oldword(bank)
     if word==oldcache[bank]:overlap.append(dict(family=name,key=key,old_gap4_indices=oldbybank[bank]['gap4_indices'],new_coverage=0))
 assert overlap==[dict(family='PULSE4',key=0,old_gap4_indices=[3,19],new_coverage=0),dict(family='RATE8',key=0,old_gap4_indices=[3,19],new_coverage=0)],overlap
 assert len(set(gatedsig))==len(gatedsig)==48
 dev=read(R/'SCREEN1098.json')['rows'];exposed=[dict(family=r['id'],case=c['case'],key=c['key'],new_coverage=0) for r in dev for c in r['cases'] if any(o['family']==r['id'] and o['key']==c['key'] for o in overlap)]
 write(R/'SUPPLEMENT1098.json',dict(status='PASS',reduced_quotient_oracles=reduced,reduced_naming_checks=sum(r['checks'] for r in reduced),historical_member_overlap=overlap,old_baseline_development_calls=exposed,baseline_members_excluded_from_new_coverage=True,neither_overlap_family_gated=True,distinct_gated_normalized_rules=48,reviewed_finite_members=reviewed,qualification='Late exact overlap check: two EXTENSION catalogues contain a known public-clock baseline; those members earn zero new coverage and were never owner-gated or Eye-swept. Original development receipts retained; their baseline screen passes are not new evidence. All7NEWrecipes and all3gatedfamilies are disjoint from351oldmembers by ordered-bank/preswitch proof and full scalar tables. No recovery setting, freeze, class, selection, grade or Eye authorization changed.',original_reduced_aliases='Original small-n REED/GAP banks can collapse; original off-diagonal equivalent counts are preserved. This independent8siteREEDanalogue explicitly varies the gap word and exhausts all8!namings, giving identity-only diagonal and0offdiagonal. Full83site distinctness already follows from normalized bank overlap proof/signatures.'))
 clock('stage4_quotient_supplement_complete',distinct_gated_rules=48,known_baseline_members=2);checkpoint('audit reduced naming quotient and exclude known extension baselines from new coverage')
if __name__=='__main__':main()

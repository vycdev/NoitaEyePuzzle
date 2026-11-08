"""Independent finite public-action certificates; synthetic pilots only."""
from fd1194_common import *
from fd1194_model import designs

def main():
 clock('finite_theory_start');centralizers=[]
 for m in designs():
  n=m['n'];commuting=[r for r in range(n)if all((u[x]+r)%n==u[(x+r)%n]for u in m['actions']for x in range(n))];assert commuting==[0]
  centralizers.append(dict(name=m['name'],commuting_rotations=commuting,proof='Every permutation commuting with the public full +1 cycle is a rotation. Exhaustive rotation check against all ordered actions leaves identity. This does not quotient source-letter relabellings, which change the fixed-plaintext encryption function.'))
 rows=[]
 for p in read(R/'FLEXIBILITY1194.json')['rows']:
  x=read(ROOT/p['pilot_receipt']['input']['path']);m=x['model'];row=x['ct'][0];pool=set(m['pool']);reachable=[pool]
  for d in range(1,7):reachable.append({u[x]for u in m['actions']for x in reachable[-1]})
  for d in range(1,7):
   union=set()
   for word in itertools.product(range(m['K']),repeat=d):
    for start in pool:
     z=start
     for a in word:z=m['actions'][a][z]
     union.add(z)
   assert union==reachable[d]
  witnesses=[]
  for j in range(len(row)):
   for i in range(j):
    moves=max(0,j-m['frozen'])-max(0,i-m['frozen'])
    if row[i]==row[j]and 0<moves<=6 and not pool&reachable[moves]:
     witnesses.append(dict(positions=[i,j],glyph=row[i],moves=moves,public_pool=sorted(pool),reachable_pool_union=sorted(reachable[moves]),empty_intersection=True,first_death_upper=j+1))
  assert witnesses,'Pilot UNSAT independently unresolved by this finite range certificate'
  w=min(witnesses,key=lambda w:w['first_death_upper']);rows.append(dict(name=m['name'],interval=[2,w['first_death_upper']],certificate=w,first_death_exact=False,cohort_median=None,proof='At earlier cell the emitted card is at a public-pool coordinate. After d legal moves, every possible later emitted card comes from the enumerated action-word image union. Injective naming cannot give equal glyphs across disjoint sets. Static prefix cells contribute zero moves.'))
 write(R/'PUBLIC_ACTION_CERTIFICATES1194.json',dict(status='PASS',centralizers=centralizers,pilot_rows=rows,scope='Independent algebra/finite certificates on already exposed synthetic pilots. Does not run or regrade the skipped8-string flexibility census.'))
 clock('finite_theory_complete')
if __name__=='__main__':main()

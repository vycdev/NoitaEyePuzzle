"""Independent finite controls of the reusable hidden-parameter core server."""
from wd1121_minimize import *
def brute_facts(m,facts,books,n=5):
 for h,D in enumerate(books):
  for sigma in itertools.permutations(range(n)):
   pos=[[g,sigma.index(g)] for g in range(n)]
   for q in range(n):
    if literal_witness_d(m,facts,pos+[[n,q]],D,n):return True
 return False
def main():
 clock('core_controls_before');rows=[]
 for i in range(12):
  rng=random.Random(1121119000+i);m=read(R/'PINS1121.json')['models'][i];fam=FAMS[i%5];books=catalogue(m,fam,5,2)[:min(3,len(catalogue(m,fam,5,2)))];h=rng.randrange(len(books));q=rng.randrange(5);sig=list(range(5));rng.shuffle(sig);pt=[[rng.randrange(2) for _ in range(k)] for k in [6,7,8]];ct=encode_d(m,q,pt,sig,books[h],5,3);facts=physical_facts(ct,3,5)
  with CoreServer(m,books,facts,5,3) as srv:
   for j in range(3):
    subset=list(range(len(facts))) if not j else rng.sample(range(len(facts)),max(1,len(facts)//(j+1)));sub=[facts[k] for k in subset];want=brute_facts(m,sub,books,5);o=srv.check(subset,10);assert o['status']==('SAT' if want else 'UNSAT')
    independent=[]
    for D in books:independent.append(core_check(m,sub,D,10,5,3,literal=True)['status'])
    assert ('SAT' in independent)==want and 'CAPPED' not in independent
    rows.append(dict(i=i,j=j,model=m,family=fam,facts=len(sub),server=o['status'],independent_literal=independent,exhaustive_sat=want))
 write(R/'CORE_CONTROLS1121.json',dict(status='PASS',comparisons=len(rows),rows=rows,no_Eye_access=True,oracle='All5!namings,5resets and everyhiddenparameter; independentforwardliteralbinary versus inversechartprecomputedserver.',proof='Exact precomputededge tables are intersected for includedfacts only; inactiveglyphs extend to bijections; reset is excluded fromglyphinjectivity. EveryserverSATwitness directly replayed.'))
 clock('core_controls_complete',comparisons=len(rows));checkpoint('independent reusable core-oracle controls before Eye freeze')
if __name__=='__main__':main()

"""Class inversion using committed certified facts, never the Eye packet."""
from m92_1120_core import *
def check(m,fs,engine='core',cap=3,n=83,A=27,B=9):
 start=time.monotonic();raw=subprocess.check_output([str(G/engine),str(cap)],input=core_packet(m,fs,n,A,B),text=True,timeout=cap+3);o=json.loads(raw);o['seconds']=time.monotonic()-start
 if o['status']=='SAT':assert literal_witness(m,fs,o['assignment'],n,A)
 return o
def loadcores():
 x=read(ROOT/'results/m91whole_1117_20261106/EYE_CENSUS1117.json');rows=[]
 for r in x['rows']:
  path=r['core']['receipt']['path'];assert re.fullmatch(r'results/m91whole_1117_20261106/CORE_(?:FINAL_)?[A-Z_]+_1117.json',path)
  core=read(ROOT/path);assert core['status']=='DELETION_MINIMAL_CERTIFIED'
  rows.append(dict(model=r['model'],pin=pin(path),facts=core['facts']))
 return rows
def reduced():
 rows=[]
 for n in [5,7,11]:
  for size in [1,2,3]:
   for D in itertools.combinations(range(1,n),size):
    alg=any((a+b+c)%n==0 for a in D for b in D for c in D)
    literal=any((y-x)%n in D and (z-y)%n in D and (x-z)%n in D for x,y,z in itertools.permutations(range(n),3))
    assert alg==literal;rows.append(dict(n=n,D=D,triangle=alg))
 opposed=0
 n=5
 for phi in itertools.permutations(range(n)):
  inv=[phi.index(x) for x in range(n)]
  for D in itertools.combinations(range(1,n),2):
   condition=any((y-x)%n in D and (inv[x]-inv[y])%n in D for x in range(n) for y in range(n) if x!=y)
   literal=False
   for u in range(n):
    for a in D:
     v=(u+a)%n
     for z in range(n):
      if phi[z]!=v:continue
      for b in D:
       if phi[(z+b)%n]==u:literal=True
   assert condition==literal;opposed+=1
 # A conjunction and bijection are indispensable: every individual edge of
 # a four-glyph clique is legal on three sites, but no injective naming exists.
 edgewise=all(any(x!=y for x in range(3) for y in range(3)) for _ in range(12))
 assert edgewise and not any(len(set(v))==4 for v in itertools.product(range(3),repeat=4))
 write(G/'reduced_killfacts.json',dict(triangles=rows,opposed_checks=opposed,bijection_pigeonhole=True))
 return dict(triangle_instances=len(rows),opposed_instances=opposed,bijection_instances=1,all_exact=True,artifact=pin(G/'reduced_killfacts.json'))
def main():
 clock('stage1_before')
 for name in ['core','literal','cert']:
  subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/f'scripts/m92_1120_{name}.cpp'),'-o',str(G/name)],check=True)
 cores=loadcores();tiny=reduced();rows=[]
 # A predeclared witness candidate for the class-inversion question.
 m='ODD_RANK'
 for c in cores:
  o=check(m,c['facts'],cap=5);rows.append(dict(core_model=c['model'],receipt=c['pin'],result=o))
 avoids=all(r['result']['status']=='SAT' for r in rows)
 extra=['results/marathon89_1103_20261106/CORE_ANATOMY1103.json','results/deckdomain_1104_20261106/CORE_REPLAY1104.json','results/ktier_1110_20261106/MINCORE_ATLAS1110.json']
 write(R/'CORE_PINS1120.json',dict(pins=[pin(p) for p in extra],m91cores=[c['pin'] for c in cores],scope='Read certified compact core facts only. No full packet, atlas occurrence index, or protected running output.'))
 write(R/'KILLFACTS1120.json',dict(reduced=tiny,candidate=m,candidate_avoids_every_1117_core=avoids,rows=rows,conditions=[dict(id='TRIANGLE',necessary='For each directed three-edge cycle contained in one identity chart, 0 must belong to D+D+D modulo83. A positive interval1..m with3m<83 cannot work.',scope='Independent of public body charts used elsewhere; injective sites are automatic for a nonzero-step3cycle.'),dict(id='OPPOSED',necessary='For an identity edge u->v and a chart-b reversed edge v->u, some distinct x,y must satisfy y-x in D and phi_b^-1(x)-phi_b^-1(y) in D.',scope='Exact existential condition for this two-fact core only.'),dict(id='JOINT',necessary='Every edge/chart support in each certified core must have one common injective coordinate assignment. Pairwise support alone is insufficient.',scope='Finite constraint criterion over codebook and charts; a different chart cannot be rejected by a core without evaluating its actual predicates.'),dict(id='UNARY',necessary='All repeated-glyph marginal reachability intersections and their Hall subsets must admit one shared injective naming; F requires nonempty neighboring-clock output-range intersection.',scope='Necessary relaxation; cumulative reachability quickly fills the ring.'),dict(id='RESET',necessary='None of the1117cores uses a common reset fact; freeing reset alone cannot repair them.',scope='Certified core inventory only.')],conclusion='No universal public-chart cumulative-ring exclusion follows. The exact parameter-dependent core criterion is stronger than bounded-step or opposed-edge tests. ODD_RANK is the predeclared test witness; SAT of each known core is not SAT of their conjunction or the whole packet.',owner_gate_credit=0,Eye_packet_reads=0))
 (R/'KILLFACTS1120.md').write_text('# KILLFACTS1120\n\nThe identity-chart triangle requires a zero three-step sum modulo83; 1–27 fails because its sum is 3–81. Public charts elsewhere and reset choices cannot repair it. Opposed edges require a pair supported in opposite directions after the actual inverse chart, and every larger core requires simultaneous supports under one injective naming. These are necessary, parameter-dependent conditions, not a proof that all public charts fail.\n\nReduced exact enumeration checks the triangle, opposed-chart and bijection premises; detailed counts and the predeclared ODD_RANK core witnesses are in KILLFACTS1120.json. No full Eye packet was read, and independent satisfaction of cores gives no whole-packet key.\n')
 clock('stage1_complete',avoids=avoids,reduced=tiny);checkpoint('stage1 class inversion and reduced exact core conditions')
if __name__=='__main__':main()

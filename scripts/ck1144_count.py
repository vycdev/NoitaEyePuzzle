"""Unchanged COUNTGATE1141 with exact chain/framing adapters."""
from ck1144_solver import *
import ctypes
CG=load_pure(ROOT/'scripts/m96_1141_countgate.py')
_LIB=None

def build():
 global _LIB
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/ck1144_count.cpp'),'-o',str(G/'count.dylib')],check=True)
 _LIB=ctypes.CDLL(str(G/'count.dylib'));_LIB.ck_pt_death.argtypes=[ctypes.c_int]*5+[ctypes.c_void_p]*5+[ctypes.c_int]*2

def arr(x):return (ctypes.c_int*len(x))(*x)
def pt_death(d,v,flat,lengths=L):
 global _LIB
 if _LIB is None:build()
 l0,l1=lengths[:2];B=M96['bank'](0,d['n'],d['A']);C=M96['chart'](1,d['n']);inv=[C.index(g) for g in range(d['n'])]
 val=_LIB.ck_pt_death(d['n'],d['A'],d['P'],['PT_LAST','PT_TAIL4','PT_SUM'].index(v),d['switch'],arr(B),arr([phase(d,0,t) for t in range(l0)]),arr([phase(d,1,t) for t in range(l1)]),arr(inv),arr(flat[:l0+l1]),l0,l1)
 if val:return val
 return None

_RX_CACHE={}
def rx_death(d,flat):
 tag=tuple(flat[:98])
 if tag in _RX_CACHE:return _RX_CACHE[tag]
 U=M93['actions']('READER_EXCHANGE',0);best=0
 for u,v in keyspace(d):
  s=tuple(range(83));at=0
  for g in flat[:98]:
   z=((g-v)*pow(u,-1,83))%83
   try:a=s.index(z)
   except ValueError:raise AssertionError('NOT_PERMUTATION')
   if a>=27:break
   at+=1;s=tuple(s[x] for x in U[a])
  best=max(best,at)
 if best==98:raise RuntimeError('RX_RANDOM_SURVIVES_FIRST_BODY_REQUIRES_CHAIN_CONTINUATION')
 _RX_CACHE[tag]=best+1;return best+1

def controls():
 from ck1144_controls import symbolic,addtree
 import z3
 rows=[]
 for v in ['PT_LAST','PT_TAIL4','PT_SUM']:
  for i in range(8):
   n=5+i%2*2;d=descriptor(HOSTS[0],n,2,1+i//2%2);rng=random.Random(1144020000+i);lengths=[3,3];flat=[rng.randrange(n) for _ in range(6)];expected=None
   for H in range(1,7):
    ct=prefix([flat[:3],flat[3:]],H);survives=False
    for key in keyspace(d):
     for word in itertools.product(range(2),repeat=H):
      p=[];at=0
      for r in ct:p.append(word[at:at+len(r)]);at+=len(r)
      if literal(d,v,key,p)==ct:survives=True;break
     if survives:break
    if not survives:expected=H;break
   got=pt_death(d,v,flat,lengths);assert got==expected,(v,i,got,expected)
   rows.append(dict(variant=v,case=i,first_death=got,all_keys_and_sources=True))
 write(R/'COUNT_ADAPTER_CONTROLS1144.json',dict(status='PASS',reduced_packets=len(rows),rows=rows,proof='For fixed q1, first-body source rank at every clock is a function of its single dial. Sum/last/tail primer is a separable sum f_p(k_p)mod83. Rotating-bitset DP computes its exact attainable residues across independent dial domains; no independence approximation or relaxation. All83(or27)q1 are enumerated. Every later constraint only intersects a single dial domain. First-two-body death is exact; survivors require full continuation.'))

def run():
 clock('stage2_count_before');build();controls();rows=[];proofs=read(R/'OPENING_PROOFS1144.json')['rows']
 for row in [r for r in proofs if r['status']=='COMPATIBLE']:
  host,v=row['host'],row['variant'];d=descriptor(host);paid=host==HOSTS[0]
  def death(x):
   if not paid:return rx_death(d,x)
   if v in CT_OR_PUBLIC:return first_death(d,v,x)
   q=pt_death(d,v,x)
   if q is None:
    return first_death(d,v,x)
   return q
  result=CG['admission_report'](label=host+'__'+v,mechanical_count=83**49 if paid else 1,naming_count=1 if paid else 6806,alias_classes=83**49 if paid else 6806,reach=[27],first_death=death,seed_base=1144200000,proof=dict(paid='49independent83arydials, no extra carry keys' if paid else 'FixedK0operator,6806sharedaffinenamings; no extra carry keys',reach='At every chronological legal state/cut and fixed key,27distinct readers followed by bijections give exactly27emissions. Previous-plaintext cuts are determined by the unique decoded past for that fixed key.',alias='Singletonall-textkeyclasses: E1resetfirst49visitsall49dials and distinguishes any changed dial with a fixed source rank.' if paid else 'E1firstemissionrank0determinesv;rank1determinesu. Noall-textaffinealiases.',expectation='Uniformiidnextglyph is accepted with probability27/83 for each fixed key and unique decoded past. Linear expectation does not assume independent key events.',framing='ActualninebodyLframing, openingstripped. First-bodyRXdeathcachedonlywhenall6806keysdieinsideE1. PTfirsttwobodyDPexact; anysurvivorusesfullCPcontinuation.'))
  result['extra_bits_against_1140']=49*math.log2(83/27)-math.log2(result['N']);rows.append(result);print('COUNT',host,v,result['admitted'],result['random_unconditioned']['mean'],flush=True)
 write(R/'COUNTGATE1144.json',dict(status='PASS',reports=rows,unchanged_function=pin(ROOT/'scripts/m96_1141_countgate.py'),unchanged_rule='E49>=1 and Eclasses1027<=1e-6',no_numeric_fixed_cells=True,paired_random_seeds=True,synthetic_only=True));clock('stage2_count_complete',pairs=len(rows))
if __name__=='__main__':run()
